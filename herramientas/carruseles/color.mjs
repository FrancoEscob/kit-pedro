#!/usr/bin/env node
// Dice los colores que más pesan en una imagen y el color exacto de los puntos que le indiques.
//   node herramientas/carruseles/color.mjs referencias/2026-01-01-ABC/02.jpg --punto 540,120 --punto 80,1250
import { readFileSync } from "node:fs";
import { extname, resolve } from "node:path";
import { parseArgs } from "node:util";
import { abrirNavegador } from "./navegador.mjs";

const { values, positionals } = parseArgs({
  allowPositionals: true,
  options: { punto: { type: "string", multiple: true, default: [] }, help: { type: "boolean" } },
});
if (values.help || positionals.length !== 1) {
  console.log(`Uso: node herramientas/carruseles/color.mjs IMAGEN [--punto x,y]...

Lista los ocho colores que más superficie ocupan, con su porcentaje, y el color de cada punto (promedio de 5 × 5 px,
en coordenadas de la imagen original). Sirve para sacar el fondo, el texto y el acento cuando no hay manual de marca.
Sobre una foto los porcentajes dicen poco: usa --punto sobre la letra y sobre el fondo liso.`);
  process.exit(values.help ? 0 : 1);
}
const archivo = resolve(positionals[0]);
const tipo = { ".png": "image/png", ".webp": "image/webp" }[extname(archivo).toLowerCase()] ?? "image/jpeg";
const dato = `data:${tipo};base64,${readFileSync(archivo).toString("base64")}`;
const pagina = await abrirNavegador({ ancho: 400, alto: 300 });
try {
  const r = await pagina.evaluar(`(async () => {
    const img = new Image();
    img.src = ${JSON.stringify(dato)};
    await img.decode();
    const hex = (r, g, b) => "#" + [r, g, b].map((v) => Math.round(v).toString(16).padStart(2, "0")).join("").toUpperCase();
    const c = document.createElement("canvas");
    c.width = img.naturalWidth; c.height = img.naturalHeight;
    const x = c.getContext("2d", { willReadFrequently: true });
    x.drawImage(img, 0, 0);
    const puntos = ${JSON.stringify(values.punto)}.map((p) => {
      const [px, py] = p.split(",").map(Number);
      const d = x.getImageData(Math.max(0, px - 2), Math.max(0, py - 2), 5, 5).data;
      let s = [0, 0, 0];
      for (let i = 0; i < d.length; i += 4) { s[0] += d[i]; s[1] += d[i + 1]; s[2] += d[i + 2]; }
      return p + " → " + hex(s[0] / 25, s[1] / 25, s[2] / 25);
    });
    const m = document.createElement("canvas");
    m.width = 108; m.height = Math.round((108 * img.naturalHeight) / img.naturalWidth);
    const y = m.getContext("2d");
    y.drawImage(img, 0, 0, m.width, m.height);
    const d = y.getImageData(0, 0, m.width, m.height).data;
    const cubos = new Map();
    for (let i = 0; i < d.length; i += 4) {
      const k = (d[i] >> 4) + "," + (d[i + 1] >> 4) + "," + (d[i + 2] >> 4);
      const v = cubos.get(k) ?? [0, 0, 0, 0];
      v[0] += d[i]; v[1] += d[i + 1]; v[2] += d[i + 2]; v[3]++;
      cubos.set(k, v);
    }
    const total = d.length / 4;
    const top = [...cubos.values()].sort((a, b) => b[3] - a[3]).slice(0, 8).map((v) => hex(v[0] / v[3], v[1] / v[3], v[2] / v[3]) + " " + Math.round((v[3] * 100) / total) + " %");
    return { tam: img.naturalWidth + " × " + img.naturalHeight, top, puntos };
  })()`);
  console.log(`${archivo} (${r.tam})\nColores que más ocupan: ${r.top.join(" · ")}`);
  for (const p of r.puntos) console.log(`Punto ${p}`);
} finally {
  await pagina.cerrar();
}
