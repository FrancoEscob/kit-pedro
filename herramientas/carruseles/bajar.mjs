#!/usr/bin/env node
// Baja los carruseles públicos de una cuenta de Instagram, sin iniciar sesión, para estudiar su estilo.
//   node herramientas/carruseles/bajar.mjs https://www.instagram.com/cuenta/ --carpeta referencias
//   node herramientas/carruseles/bajar.mjs https://www.instagram.com/p/CODIGO/ https://www.instagram.com/p/OTRO/ --carpeta referencias
import { mkdirSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { parseArgs } from "node:util";
import { abrirNavegador, esDe } from "./navegador.mjs";

const AYUDA = `Uso: node herramientas/carruseles/bajar.mjs ENLACE [más enlaces] [--carpeta referencias] [--max 10]

ENLACE es el perfil de una cuenta pública de Instagram o una publicación. Del perfil baja los carruseles que se ven sin
cuenta. --max es el tope entre el perfil y los enlaces sueltos: diez en total por cuenta ajena, aunque lo ejecutes varias
veces. Solo se sube para la cuenta de la propia marca.
Guarda cada carrusel en <carpeta>/<fecha>-<código>/ con 01.jpg, 02.jpg… y un info.json (fecha, enlace, texto).
De una lámina en video guarda solo su imagen fija. Si una lámina no baja, lo dice y la próxima vez lo intenta de nuevo.
No inicia sesión ni usa la cuenta de nadie. Si Instagram pide entrar, pídele las piezas a la persona
(capturas o los archivos originales) y sigue con eso.`;

const { values, positionals } = parseArgs({
  allowPositionals: true,
  options: { carpeta: { type: "string", default: "referencias" }, max: { type: "string", default: "10" }, help: { type: "boolean" } },
});
if (values.help || !positionals.length) {
  console.log(AYUDA);
  process.exit(values.help ? 0 : 1);
}
const ajenos = positionals.filter((e) => !esDe("instagram.com", e));
if (ajenos.length) {
  console.error(`Solo abre enlaces https:// de instagram.com. No vale: ${ajenos.join(", ")}`);
  process.exit(1);
}
const carpeta = resolve(values.carpeta);
mkdirSync(carpeta, { recursive: true });
const pagina = await abrirNavegador({ ancho: 1280, alto: 1600, sitio: "instagram.com" });
const codigoDe = (u) => u.match(/\/(?:p|reel)\/([\w-]+)/)?.[1];

const pideEntrar = () => pagina.evaluar(`location.pathname.startsWith("/accounts/login")`);
const SIN_CUENTA = "Instagram pide entrar con una cuenta para ver esto. Pídele las piezas a la persona: capturas o los archivos.";

const noAbre = (e) => ({ error: `no se pudo abrir (${e.message}).` });

async function listarPerfil(url) {
  await pagina.ir(url, 1500);
  await pagina.esperar(2500);
  if (await pideEntrar()) return null;
  return pagina.evaluar(`[...document.querySelectorAll('a[href*="/p/"]')]
    .filter((a) => a.querySelector('svg[aria-label="Carousel"], svg[aria-label="Carrusel"], svg[aria-label="Secuencia"]'))
    .map((a) => new URL(a.getAttribute("href"), location.origin).href)`);
}

/** La carpeta de una publicación, si ya hay una, y si está completa. info.json se escribe al final. */
function previa(codigo) {
  const nombre = readdirSync(carpeta).find((d) => d.endsWith("-" + codigo));
  try {
    return { nombre, completa: !JSON.parse(readFileSync(join(carpeta, nombre, "info.json"), "utf8")).faltan?.length };
  } catch {
    return { nombre, completa: false };
  }
}

async function bajarPublicacion(url) {
  const codigo = codigoDe(url);
  await pagina.ir(`https://www.instagram.com/p/${codigo}/`, 1200);
  await pagina.esperar(1500);
  const vistas = [];
  for (let paso = 0; paso < 30; paso++) {
    const ahora = await pagina.evaluar(`[...document.querySelectorAll("main ul li")].map((li) => {
      const v = li.querySelector("video");
      const i = [...li.querySelectorAll("img")].find((x) => x.naturalWidth >= 500);
      return v ? { video: true, src: v.poster || "" } : i ? { src: i.currentSrc || i.src } : null;
    }).filter(Boolean)`);
    for (const a of ahora) if (a.src && !vistas.some((v) => v.src === a.src)) vistas.push(a);
    const sigue = await pagina.evaluar(`(() => { const b = document.querySelector('main button[aria-label="Next"], main button[aria-label="Siguiente"]'); if (b) b.click(); return !!b; })()`);
    if (!sigue) break;
    await pagina.esperar(700);
  }
  if (!vistas.length) {
    // Publicación de una sola imagen o página bloqueada.
    const una = await pagina.evaluar(`(() => { const i = [...document.querySelectorAll("main img")].filter((x) => x.naturalWidth >= 500).sort((a, b) => b.naturalWidth - a.naturalWidth)[0]; return i ? i.currentSrc || i.src : null; })()`);
    if (!una) return { codigo, error: SIN_CUENTA };
    vistas.push({ src: una });
  }
  const meta = await pagina.evaluar(`({
    fecha: document.querySelector("main time[datetime]")?.getAttribute("datetime")?.slice(0, 10) ?? "",
    texto: document.querySelector('meta[property="og:description"]')?.content ?? document.querySelector("main h1")?.innerText ?? "",
    cuenta: document.querySelector('meta[property="og:url"]')?.content?.split("/")[3] ?? "",
  })`);
  if (!/^\d{4}-\d\d-\d\d$/.test(meta.fecha)) meta.fecha = "";
  const guardadas = [];
  const faltan = [];
  for (const [i, v] of vistas.entries()) {
    // Solo del servidor de imágenes de Instagram: la dirección la pone la página.
    const r = ["cdninstagram.com", "fbcdn.net"].some((d) => esDe(d, v.src)) && (await fetch(v.src, { redirect: "error" }).then(async (x) => x.ok && Buffer.from(await x.arrayBuffer())).catch(() => null));
    if (r) guardadas.push([i + 1, r]);
    else faltan.push(i + 1);
  }
  if (!guardadas.length) return { codigo, error: "Instagram no dejó bajar ninguna lámina. Prueba más tarde o pídesela a la persona." };
  const nombre = previa(codigo).nombre ?? `${meta.fecha || "sin-fecha"}-${codigo}`;
  const dir = join(carpeta, nombre);
  mkdirSync(dir, { recursive: true });
  for (const [n, datos] of guardadas) writeFileSync(join(dir, String(n).padStart(2, "0") + ".jpg"), datos);
  writeFileSync(join(dir, "info.json"), JSON.stringify({ enlace: `https://www.instagram.com/p/${codigo}/`, ...meta, laminas: guardadas.length, faltan, enVideo: vistas.map((v, i) => (v.video ? i + 1 : 0)).filter(Boolean) }, null, 2));
  return { nombre, laminas: guardadas.length, faltan };
}

try {
  let enlaces = [];
  for (const e of positionals) {
    if (codigoDe(e)) enlaces.push(e);
    else {
      const delPerfil = await listarPerfil(e).catch(noAbre);
      if (!Array.isArray(delPerfil)) {
        console.error(`${e}: ${delPerfil?.error ?? SIN_CUENTA}`);
        process.exitCode = 1;
        continue;
      }
      console.log(`${e}: ${delPerfil.length} carruseles a la vista sin cuenta.`);
      enlaces.push(...delPerfil);
    }
  }
  const codigos = [...new Set(enlaces.map(codigoDe))];
  if (!codigos.length) {
    if (!process.exitCode) console.error("No encontré carruseles a la vista en ese perfil. Pídele las piezas a la persona.");
    process.exitCode = 1;
  }
  const max = Number(values.max);
  if (codigos.length > max) console.log(`Bajo ${max} de ${codigos.length}: es el tope por cuenta ajena.`);
  let bajadas = 0;
  for (const codigo of codigos.slice(0, max)) {
    const ya = previa(codigo);
    if (ya.completa) {
      console.log(`${ya.nombre}: ya estaba.`);
      bajadas++;
      continue;
    }
    const r = await bajarPublicacion(`https://www.instagram.com/p/${codigo}/`).catch(noAbre);
    if (r.error) console.error(`${codigo}: ${r.error}`);
    else {
      bajadas++;
      console.log(`${r.nombre}: ${r.laminas} láminas.${r.faltan.length ? ` No bajaron: ${r.faltan.join(", ")}. Ejecútalo otra vez para reintentarlas.` : ""}`);
    }
    if (r.error || r.faltan.length) process.exitCode = 1;
    await pagina.esperar(1500);
  }
  if (bajadas) console.log(`Guardado en ${carpeta}. Míralas todas juntas con: node herramientas/carruseles/contacto.mjs ${values.carpeta}`);
} finally {
  await pagina.cerrar();
}
