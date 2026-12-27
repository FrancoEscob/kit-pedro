#!/usr/bin/env node
// Convierte una página HTML en un JPG de página entera, con el navegador que ya usa el toolkit.
// La página se trata como ajena: no sale a internet, no ejecuta scripts y solo lee su carpeta.
//   node herramientas/hoja.mjs estilos/propios/<estilo>/hoja.html     hoja.jpg al lado, de 1080 px de ancho
//   node herramientas/hoja.mjs maqueta.html --ancho 1080 --escala 1   una maqueta al tamaño real del cuadro
import { execFileSync } from "node:child_process";
import { existsSync, readFileSync, realpathSync } from "node:fs";
import { dirname, isAbsolute, join, relative, resolve, sep } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { parseArgs } from "node:util";

const AYUDA = `Uso: node herramientas/hoja.mjs PAGINA.html [--ancho 720] [--escala 1.5] [--salida imagen.jpg]

--ancho   ancho de la página en píxeles de CSS.
--escala  píxeles de imagen por píxel de CSS. 720 × 1,5 da un JPG de 1080 px de ancho.
--salida  dónde guardar. Por defecto, el mismo nombre con .jpg.
Dice cómo queda la letra más chica en un teléfono y después de pasar por WhatsApp. No mide la letra dentro de
[data-muestra] ni de un SVG. Avisa de imágenes rotas, letras que no cargan, contenido que se sale por un lado y palabras
internas de la ficha.
La página solo carga lo que esté en su carpeta o, si es de una marca, en la carpeta que tiene MARCA.md. No carga nada de
internet ni ejecuta scripts: si pide algo de eso, avisa y sigue.`;

const { values, positionals } = parseArgs({
  allowPositionals: true,
  options: { ancho: { type: "string", default: "720" }, escala: { type: "string", default: "1.5" }, salida: { type: "string" }, help: { type: "boolean" } },
});
if (values.help || positionals.length !== 1) {
  console.log(AYUDA);
  process.exit(values.help ? 0 : 1);
}
const pagina = resolve(positionals[0]);
if (!existsSync(pagina)) {
  console.error(`No existe ${pagina}`);
  process.exit(1);
}
const salida = resolve(values.salida ?? pagina.replace(/\.html?$/i, "") + ".jpg");
const ancho = Number(values.ancho);
let escala = Number(values.escala);

const raiz = resolve(import.meta.dirname, "..");
let puppeteer, chrome;
try {
  puppeteer = (await import("puppeteer-core")).default;
  chrome = execFileSync(process.execPath, [join(raiz, "node_modules", "hyperframes", "bin", "hyperframes.mjs"), "browser", "path"], {
    encoding: "utf8", env: { ...process.env, HYPERFRAMES_NO_UPDATE_CHECK: "1", DO_NOT_TRACK: "1" },
  }).trim().split("\n").pop();
} catch {
  console.error("Falta el navegador de render. Ejecuta: npm run instalar");
  process.exit(1);
}

const origen = realpathSync(pagina);
const carpeta = existsSync(join(dirname(origen), "..", "MARCA.md")) ? dirname(dirname(origen)) : dirname(origen);
const dentro = (ruta) => {
  const r = relative(carpeta, ruta);
  return r !== ".." && !r.startsWith(`..${sep}`) && !isAbsolute(r);
};
function permitido(url) {
  if (/^(data|blob|about):/.test(url)) return true;
  try {
    const ruta = fileURLToPath(url); // falla con todo lo que no sea file:
    return dentro(ruta) && (!existsSync(ruta) || dentro(realpathSync(ruta)));
  } catch {
    return false;
  }
}

// El corte de pedidos no ve las conexiones que Chrome adelanta (preconnect): sin nombres que resolver, tampoco salen.
const args = ["--host-resolver-rules=MAP * ~NOTFOUND"];
const navegador = await puppeteer.launch({ executablePath: chrome, args })
  // Algunos Linux y los contenedores no dejan a Chrome crear su aislamiento.
  .catch(() => puppeteer.launch({ executablePath: chrome, args: [...args, "--no-sandbox"] }));
try {
  const pestana = await navegador.newPage();
  const cortados = new Set();
  const estilos = [origen];
  await pestana.setJavaScriptEnabled(false);
  await pestana.setRequestInterception(true);
  pestana.on("request", (r) => {
    if (!permitido(r.url())) {
      cortados.add(r.url());
      return r.abort();
    }
    if (r.resourceType() === "stylesheet" && r.url().startsWith("file:")) estilos.push(fileURLToPath(r.url()));
    return r.continue();
  });
  await pestana.setViewport({ width: ancho, height: 900, deviceScaleFactor: escala });
  await pestana.goto(pathToFileURL(origen).href, { waitUntil: "networkidle0" });
  await pestana.evaluate(() => document.fonts.ready);
  const v = await pestana.evaluate(() => {
    const textos = [];
    const recorre = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    for (let n = recorre.nextNode(); n; n = recorre.nextNode()) {
      const caja = n.parentElement;
      if (!n.textContent.trim() || !caja.getClientRects().length || caja.closest("svg, [data-muestra]")) continue;
      textos.push([parseFloat(getComputedStyle(caja).fontSize), n.textContent.trim().slice(0, 40)]);
    }
    textos.sort((a, b) => a[0] - b[0]);
    return {
      alto: document.documentElement.scrollHeight,
      desborde: document.documentElement.scrollWidth - window.innerWidth,
      rotas: [...document.images].filter((i) => !i.naturalWidth).map((i) => i.getAttribute("src")),
      // Una familia declarada en @font-face que no llegó a cargarse: ruta rota o sin uso.
      sinCargar: [...new Set([...document.fonts].map((f) => f.family))]
        .filter((familia) => ![...document.fonts].some((f) => f.family === familia && f.status === "loaded"))
        .map((familia) => familia.replace(/["']/g, "")),
      scripts: document.scripts.length,
      chico: textos[0],
      jerga: [...new Set(document.body.innerText.match(/gram[aá]tica|an[eé]cdotas?|\bcqw\b|\bfirma\b|frame\.md|estilo\.md|\btokens?\b|\bficha\b/gi) ?? [])],
    };
  });
  // Chrome descarta un @font-face con nombre reservado, así que se busca en el texto.
  const reservado = /@font-face\s*\{[^}]*font-family\s*:\s*(serif|sans-serif|monospace|cursive|fantasy|system-ui)\s*[;}]/i;
  if (estilos.some((f) => existsSync(f) && reservado.test(readFileSync(f, "utf8")))) v.sinCargar.push("una con nombre reservado");
  // Chrome no captura más de 16 384 px de alto.
  if (v.alto * escala > 16000) {
    escala = Math.floor((16000 / v.alto) * 100) / 100;
    await pestana.setViewport({ width: ancho, height: 900, deviceScaleFactor: escala });
  }
  await pestana.screenshot({ path: salida, type: "jpeg", quality: 88, fullPage: true });
  console.log(`${salida}\n${Math.round(ancho * escala)} × ${Math.round(v.alto * escala)} px. Ábrela y mírala antes de entregarla.`);
  const avisos = [];
  if (v.chico) {
    // Un teléfono muestra la imagen a unos 390 puntos de ancho. WhatsApp la reduce a 1600 px de lado mayor.
    const [letra, donde] = v.chico;
    const enTelefono = (letra * 390) / ancho;
    const enWhatsApp = letra * escala * Math.min(1, 1600 / (Math.max(ancho, v.alto) * escala));
    const n = (x) => x.toFixed(1).replace(".", ",");
    console.log(`Letra más chica: ${n(letra)} px («${donde}»). A lo ancho de un teléfono queda en ${n(enTelefono)} pt y, mandada por WhatsApp, en ${n(enWhatsApp)} px.`);
    if (enTelefono < 9) avisos.push("Esa letra no se lee en un teléfono sin ampliar. Agrándala hasta pasar de 9 pt.");
    if (enWhatsApp < 11) avisos.push("Después de WhatsApp esa letra no se lee. Acorta la página o agranda la letra hasta pasar de 11 px.");
  }
  const fallos = [];
  if (v.rotas.length) fallos.push(`Imágenes que no cargan: ${v.rotas.join(", ")}`);
  if (v.desborde > 1) fallos.push(`El contenido se sale ${v.desborde} px por la derecha.`);
  if (v.sinCargar.length) avisos.push(`Letras declaradas que no se usan o no cargan: ${v.sinCargar.join(", ")}. Revisa la ruta y el nombre (serif, sans-serif y monospace están reservados).`);
  if (v.jerga.length) avisos.push(`Palabras de la ficha que quien la reciba no conoce: ${v.jerga.join(", ")}.`);
  const deRed = [...cortados].filter((u) => !u.startsWith("file:")).map((u) => new URL(u).host || u);
  const deFuera = [...cortados].filter((u) => u.startsWith("file:"));
  if (deRed.length) avisos.push(`Pide cosas de internet y no se cargan (${[...new Set(deRed)].join(", ")}). Guárdalas al lado de la página.`);
  if (deFuera.length) avisos.push(`Pide archivos de fuera de su carpeta y no se cargan (${deFuera.join(", ")}). Cópialos al lado de la página.`);
  if (v.scripts) avisos.push("Trae scripts y no se ejecutan. Déjala solo con HTML y CSS.");
  for (const a of avisos) console.log(`Aviso: ${a}`);
  for (const f of fallos) console.error(`Error: ${f}`);
  if (fallos.length) process.exitCode = 1;
} finally {
  await navegador.close();
}
