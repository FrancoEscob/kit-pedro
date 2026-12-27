#!/usr/bin/env node
// Exporta cada lámina de un carrusel escrito en HTML y la muestra al ancho de un teléfono.
//   node herramientas/carruseles/laminas.mjs carrusel.html            01.png, 02.png… y movil-1.jpg, movil-2.jpg… en salida/
//   node herramientas/carruseles/laminas.mjs plantilla.html --jpg     lo mismo en JPG
import { existsSync, mkdirSync, realpathSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { pathToFileURL } from "node:url";
import { parseArgs } from "node:util";
import { abrirNavegador, carpetaDe } from "./navegador.mjs";

const AYUDA = `Uso: node herramientas/carruseles/laminas.mjs CARRUSEL.html [--salida carpeta] [--jpg] [--minimo 30]

Cada lámina es un elemento con class="lamina" (1080 × 1350 px, o 1080 × 1440 si el CSS lo dice).
Guarda una imagen por lámina y tiras «movil-N.jpg» con cuatro láminas a 390 px de ancho cada una:
así se ven en un teléfono. Ábrelas y léelas en orden antes de entregar.

--salida   dónde guardar. Por defecto, salida/ al lado del HTML.
--jpg      exporta en JPG (calidad 92) en lugar de PNG.
--minimo   letra más chica admitida, en px de lámina. Por defecto 30 (unos 11 px en el teléfono).
           La letra dentro de un elemento con el atributo data-pie (fuente de un dato, «Render ilustrativo»)
           admite 24.
Avisa de: letra chica, poco contraste entre la letra y lo que tiene detrás, texto que se sale de la lámina o pisa
el margen (variable CSS --margen), láminas con demasiadas palabras, letras que no cargaron e imágenes rotas.
La página solo carga lo que esté en su carpeta o, si es de una marca, en la carpeta que tiene MARCA.md. No carga nada de
internet ni ejecuta scripts: si pide algo de eso, avisa y sigue. No ve si un elemento tapa a otro ni si una imagen se confunde: eso se mira.
El texto que forma parte de una imagen (el rótulo de un cuaderno dibujado) no se mide si su caja lleva data-imagen.`;

const { values, positionals } = parseArgs({
  allowPositionals: true,
  options: { salida: { type: "string" }, jpg: { type: "boolean" }, minimo: { type: "string", default: "30" }, help: { type: "boolean" } },
});
if (values.help || positionals.length !== 1) {
  console.log(AYUDA);
  process.exit(values.help ? 0 : 1);
}
const dado = resolve(positionals[0]);
if (!existsSync(dado)) {
  console.error(`No existe ${dado}`);
  process.exit(1);
}
// La ruta real: si pasa por una carpeta enlazada, el navegador la tomaría como de fuera.
const html = realpathSync(dado);
const minimo = Number(values.minimo);
const destino = resolve(values.salida ?? join(dirname(dado), "salida"));
mkdirSync(destino, { recursive: true });
const salida = realpathSync(destino);

const pagina = await abrirNavegador({ ancho: 1080, alto: 1350, lee: [carpetaDe(html), salida] });
let fallo = false;
try {
  await pagina.ir(pathToFileURL(html).href);
  await pagina.evaluar("document.fonts.ready.then(() => true)");
  const datos = await pagina.evaluar(`(() => {
    const laminas = [...document.querySelectorAll(".lamina")];
    const familias = new Set();
    const info = laminas.map((l, i) => {
      const c = l.getBoundingClientRect();
      const margen = parseFloat(getComputedStyle(l).getPropertyValue("--margen")) || 0;
      const textos = [];
      const fuera = [];
      let palabras = 0;
      const recorre = document.createTreeWalker(l, NodeFilter.SHOW_TEXT);
      for (let n = recorre.nextNode(); n; n = recorre.nextNode()) {
        const t = n.textContent.trim();
        const caja = n.parentElement;
        if (!t || caja.closest("svg, [data-imagen], [aria-hidden=true]")) continue;
        const estilo = getComputedStyle(caja);
        if (estilo.visibility === "hidden" || estilo.display === "none" || +estilo.opacity === 0) continue;
        const rango = document.createRange();
        rango.selectNodeContents(n);
        const r = rango.getBoundingClientRect();
        if (!r.width) continue;
        palabras += t.split(/\\s+/).length;
        familias.add(estilo.fontFamily.split(",")[0].trim().replace(/["']/g, ""));
        textos.push({ px: parseFloat(estilo.fontSize), pie: !!caja.closest("[data-pie]"), t: t.slice(0, 40), color: estilo.color,
          caja: [r.left - c.left, r.top - c.top, r.width, r.height].map(Math.round) });
        const d = { izq: r.left - c.left, der: c.right - r.right, arr: r.top - c.top, aba: c.bottom - r.bottom };
        const peor = Math.min(d.izq, d.der, d.arr, d.aba);
        if (peor < -1) fuera.push({ t: t.slice(0, 40), sale: Math.round(-peor) });
        else if (margen && peor < margen - 8 && !caja.closest("[data-sangre]")) fuera.push({ t: t.slice(0, 40), margen: Math.round(peor) });
      }
      return { n: i + 1, x: c.left + scrollX, y: c.top + scrollY, w: c.width, h: c.height, textos, fuera, palabras };
    });
    return {
      info,
      scripts: document.scripts.length,
      rotas: [...document.images].filter((i) => !i.naturalWidth).map((i) => i.getAttribute("src")),
      sinCargar: [...familias].filter((f) => {
        if (/^(serif|sans-serif|monospace|system-ui|cursive)$/.test(f)) return false;
        if ([...document.fonts].some((x) => x.family.replace(/["']/g, "") === f && x.status === "loaded")) return false;
        // Letra del sistema: existe si cambia el ancho de un texto frente a las genéricas.
        const lienzo = document.createElement("canvas").getContext("2d");
        const ancho = (familia) => { lienzo.font = "72px " + familia; return lienzo.measureText("Hamburgefonstiv 0123").width; };
        return ["monospace", "serif"].every((g) => ancho('"' + f + '", ' + g) === ancho(g));
      }),
    };
  })()`);

  if (!datos.info.length) {
    console.error('Error: no hay ningún elemento con class="lamina".');
    process.exit(1);
  }
  const ext = values.jpg ? "jpg" : "png";
  const archivos = [];
  for (const l of datos.info) {
    const nombre = String(l.n).padStart(2, "0") + "." + ext;
    const img = await pagina.captura({ recorte: { x: l.x, y: l.y, width: l.w, height: l.h }, formato: values.jpg ? "jpeg" : "png", calidad: 92 });
    writeFileSync(join(salida, nombre), img);
    archivos.push(nombre);
  }

  // Contraste: se captura cada lámina otra vez con el texto invisible y se compara el color de la letra con lo que tiene detrás.
  await pagina.evaluar(`(() => { const e = document.createElement("style"); e.textContent = ".lamina, .lamina * { color: transparent !important; -webkit-text-fill-color: transparent !important; text-shadow: none !important; }"; document.head.append(e); })()`);
  for (const l of datos.info) {
    const fondo = await pagina.captura({ recorte: { x: l.x, y: l.y, width: l.w, height: l.h }, formato: "jpeg", calidad: 80 });
    l.contraste = await pagina.evaluar(`(async () => {
      const img = new Image();
      img.src = "data:image/jpeg;base64,${fondo.toString("base64")}";
      await img.decode();
      const c = document.createElement("canvas");
      c.width = img.naturalWidth; c.height = img.naturalHeight;
      const x = c.getContext("2d", { willReadFrequently: true });
      x.drawImage(img, 0, 0);
      const lum = (r, g, b) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
      const razon = (a, b) => (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
      return ${JSON.stringify(l.textos.map((t) => ({ caja: t.caja, color: t.color })))}.map((t) => {
        const m = t.color.match(/[\\d.]+/g).map(Number);
        const [bx, by, bw, bh] = t.caja;
        if (bw < 2 || bh < 2) return null;
        const d = x.getImageData(Math.max(0, bx), Math.max(0, by), bw, bh).data;
        const alfa = m[3] ?? 1;
        let suma = 0, malos = 0, n = 0;
        for (let i = 0; i < d.length; i += 16) {
          const letra = lum(m[0] * alfa + d[i] * (1 - alfa), m[1] * alfa + d[i + 1] * (1 - alfa), m[2] * alfa + d[i + 2] * (1 - alfa));
          const k = razon(letra, lum(d[i], d[i + 1], d[i + 2]));
          suma += k; n++;
          if (k < 3) malos++;
        }
        return n ? { medio: suma / n, malos: malos / n } : null;
      });
    })()`);
  }

  // Tiras al ancho de un teléfono: cuatro láminas de 390 px, para verlas al tamaño real.
  const tiras = [];
  for (let i = 0; i < archivos.length; i += 4) {
    const grupo = archivos.slice(i, i + 4);
    const alto = Math.round((390 * datos.info[0].h) / datos.info[0].w);
    const tira = `<!doctype html><meta charset="utf-8"><body style="margin:0;background:#111;display:flex;gap:10px;padding:10px;width:max-content">${grupo
      .map((a) => `<img src="${pathToFileURL(join(salida, a)).href}" style="width:390px;height:${alto}px;display:block">`).join("")}</body>`;
    const ruta = join(salida, `_tira.html`);
    writeFileSync(ruta, tira);
    await pagina.tamano(grupo.length * 400 + 10, alto + 20);
    await pagina.ir(pathToFileURL(ruta).href);
    const nombre = `movil-${i / 4 + 1}.jpg`;
    writeFileSync(join(salida, nombre), await pagina.captura({ formato: "jpeg", calidad: 90 }));
    tiras.push(nombre);
  }

  console.log(`${archivos.length} láminas en ${salida} (${archivos[0]} a ${archivos.at(-1)}), ${datos.info[0].w} × ${datos.info[0].h} px.`);
  console.log(`Vista de teléfono: ${tiras.join(", ")}. Ábrelas y lee la secuencia en orden.`);
  const n = (x) => x.toFixed(1).replace(".", ",");
  const avisos = [];
  for (const l of datos.info) {
    if (Math.round(l.w) !== 1080 || ![1350, 1440].includes(Math.round(l.h))) avisos.push(`Lámina ${l.n}: mide ${Math.round(l.w)} × ${Math.round(l.h)}. Instagram usa 1080 × 1350 (4:5) o 1080 × 1440 (3:4).`);
    const chicas = l.textos.filter((t) => t.px < (t.pie ? 24 : minimo)).sort((a, b) => a.px - b.px);
    if (chicas.length) avisos.push(`Lámina ${l.n}: letra de ${n(chicas[0].px)} px («${chicas[0].t}»), ${n((chicas[0].px * 390) / l.w)} px en el teléfono. Agrándala o parte la lámina.`);
    for (const f of l.fuera.slice(0, 3)) avisos.push(f.sale ? `Lámina ${l.n}: «${f.t}» se sale ${f.sale} px.` : `Lámina ${l.n}: «${f.t}» queda a ${f.margen} px del borde, dentro del margen.`);
    const flojos = l.textos.map((t, i) => ({ ...t, k: l.contraste?.[i] })).filter((t) => t.k && (t.k.medio < (t.px >= 48 ? 3 : 4.5) || t.k.malos > 0.25)).sort((a, b) => a.k.medio - b.k.medio);
    for (const t of flojos.slice(0, 2)) avisos.push(`Lámina ${l.n}: «${t.t}» tiene poco contraste con lo que hay detrás (${n(t.k.medio)} de media${t.k.malos > 0.25 ? `, y el ${Math.round(t.k.malos * 100)} % cae sobre una zona donde casi no se distingue` : ""}). Mírala en la tira de teléfono.`);
    if (l.palabras > 60) avisos.push(`Lámina ${l.n}: ${l.palabras} palabras. Con más de 60 no se lee de una pasada.`);
  }
  if (datos.sinCargar.length) avisos.push(`Letras que no cargaron y se ven con otra: ${datos.sinCargar.join(", ")}.`);
  const deRed = [...pagina.cortados].filter((u) => !u.startsWith("file:")).map((u) => new URL(u).host || u);
  const deFuera = [...pagina.cortados].filter((u) => u.startsWith("file:"));
  if (deRed.length) avisos.push(`Pide cosas de internet y no se cargan (${[...new Set(deRed)].join(", ")}). Guárdalas en recursos/.`);
  if (deFuera.length) avisos.push(`Pide archivos de fuera de su carpeta y no se cargan (${deFuera.join(", ")}). Cópialos a recursos/.`);
  if (datos.scripts) avisos.push("Trae scripts y no se ejecutan. Déjala solo con HTML y CSS.");
  console.log(`Palabras por lámina: ${datos.info.map((l) => l.palabras).join(" · ")}`);
  for (const a of avisos) console.log(`Aviso: ${a}`);
  if (datos.rotas.length) {
    console.error(`Error: imágenes que no cargan: ${datos.rotas.join(", ")}`);
    fallo = true;
  }
} finally {
  rmSync(join(salida, "_tira.html"), { force: true });
  await pagina.cerrar();
}
process.exit(fallo ? 1 : 0);
