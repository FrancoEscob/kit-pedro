#!/usr/bin/env node
// Arma hojas de contacto: una fila por carrusel, con todas sus láminas, para ver muchas piezas de un vistazo.
//   node herramientas/carruseles/contacto.mjs referencias             contacto-1.jpg, contacto-2.jpg… dentro de referencias/
//   node herramientas/carruseles/contacto.mjs referencias --solo DfVK,Ddjg --salida estilo/grupo-criterio   una hoja por grupo
//   node herramientas/carruseles/contacto.mjs referencias --lado mio/salida   la última fila es otra carpeta (para comparar lo tuyo)
import { readdirSync, realpathSync, rmSync, statSync, writeFileSync } from "node:fs";
import { basename, join, resolve } from "node:path";
import { pathToFileURL } from "node:url";
import { parseArgs } from "node:util";
import { abrirNavegador } from "./navegador.mjs";

const AYUDA = `Uso: node herramientas/carruseles/contacto.mjs CARPETA [--filas 5] [--ancho 300] [--lado OTRA] [--solo a,b,c] [--salida nombre]

CARPETA contiene una subcarpeta por carrusel con sus láminas (01.jpg, 02.png…). Cada fila es un carrusel,
con el nombre de su carpeta. Cada lámina se ve entera, con su proporción. Las hojas se guardan en
CARPETA/contacto-N.jpg, o en <nombre>-N.jpg si das --salida (así una hoja no pisa a otra).
--filas  carruseles por hoja. Con más de 5 la imagen se achica demasiado para juzgar la letra.
--ancho  ancho de cada lámina en la hoja, en px.
--lado   añade al final una fila con las láminas de OTRA carpeta, para comparar una pieza tuya con las reales.
--solo   usa solo las subcarpetas cuyo nombre contiene alguno de estos trozos (separados por comas).
--salida ruta y nombre de las hojas, sin extensión. Úsalo para sacar una hoja por grupo.`;

const { values, positionals } = parseArgs({
  allowPositionals: true,
  options: { filas: { type: "string", default: "5" }, ancho: { type: "string", default: "300" }, lado: { type: "string" }, solo: { type: "string" }, salida: { type: "string" }, help: { type: "boolean" } },
});
if (values.help || positionals.length !== 1) {
  console.log(AYUDA);
  process.exit(values.help ? 0 : 1);
}
// Las rutas reales: si pasan por una carpeta enlazada, el navegador las tomaría como de fuera.
const carpeta = realpathSync(positionals[0]);
const esLamina = (f) => /^\d+\.(jpe?g|png|webp)$/i.test(f);
const laminasDe = (dir) => readdirSync(dir).filter(esLamina).sort((a, b) => parseInt(a) - parseInt(b)).map((f) => join(dir, f));
let filas = readdirSync(carpeta).filter((d) => statSync(join(carpeta, d)).isDirectory()).sort()
  .map((d) => ({ nombre: d, dir: realpathSync(join(carpeta, d)) }));
if (values.solo) filas = filas.filter((f) => values.solo.split(",").some((t) => t.trim() && f.nombre.includes(t.trim())));
if (values.lado) filas.push({ nombre: "→ " + basename(resolve(values.lado, "..")) + "/" + basename(resolve(values.lado)), dir: realpathSync(values.lado) });
filas = filas.map((f) => ({ ...f, laminas: laminasDe(f.dir) })).filter((f) => f.laminas.length);
if (!filas.length) {
  console.error("No hay subcarpetas con láminas (01.jpg, 02.jpg…).");
  process.exit(1);
}
const ancho = Number(values.ancho);
const porHoja = Number(values.filas);
const pagina = await abrirNavegador({ ancho: 1200, alto: 900, lee: [carpeta, ...filas.map((f) => f.dir)] });
const tmp = join(carpeta, `_contacto-${process.pid}.html`);
try {
  for (let i = 0; i < filas.length; i += porHoja) {
    const grupo = filas.slice(i, i + porHoja);
    const html = `<!doctype html><meta charset="utf-8"><body style="margin:0;padding:12px;background:#1c1c1c;color:#fff;font:15px monospace;width:max-content">${grupo
      .map((f) => `<div style="margin:0 0 6px">${f.nombre.replaceAll("&", "&amp;").replaceAll("<", "&lt;")}</div><div style="display:flex;gap:8px;margin-bottom:16px;align-items:flex-start">${f.laminas
        .map((l) => `<img src="${pathToFileURL(l).href}" style="width:${ancho}px;height:auto;display:block">`).join("")}</div>`).join("")}</body>`;
    writeFileSync(tmp, html);
    const max = Math.max(...grupo.map((f) => f.laminas.length));
    await pagina.tamano(max * (ancho + 8) + 24, 900);
    await pagina.ir(pathToFileURL(tmp).href);
    const salida = `${values.salida ? resolve(values.salida) : join(carpeta, "contacto")}-${i / porHoja + 1}.jpg`;
    writeFileSync(salida, await pagina.captura({ formato: "jpeg", calidad: 84, completa: true }));
    console.log(`${salida}: ${grupo.map((f) => f.nombre).join(", ")}`);
  }
} finally {
  rmSync(tmp, { force: true });
  await pagina.cerrar();
}
