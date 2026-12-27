#!/usr/bin/env node
// Mide en una lámina de referencia los renglones de texto y los márgenes, en px de una lámina de 1080 de ancho.
//   node herramientas/carruseles/medir.mjs referencias/2026-11-04-ABC/02.jpg --zona 0,0,1080,500
import { readFileSync } from "node:fs";
import { extname, resolve } from "node:path";
import { parseArgs } from "node:util";
import { abrirNavegador } from "./navegador.mjs";

const { values, positionals } = parseArgs({ allowPositionals: true, options: { zona: { type: "string" }, help: { type: "boolean" } } });
if (values.help || positionals.length !== 1) {
  console.log(`Uso: node herramientas/carruseles/medir.mjs LAMINA.jpg [--zona x,y,ancho,alto]

Busca los renglones de texto de la zona (toda la lámina si no das una) y dice de cada uno dónde empieza, cuánto mide
de alto y de dónde a dónde va. Todo en px de una lámina de 1080 de ancho, que es como se anota en la ficha; la zona
también se da en esa escala.
Para saber el tamaño de la letra: un renglón todo en MAYÚSCULAS mide 0,7 veces la letra (alto ÷ 0,7). Uno con
minúsculas que suben y bajan (b, p) mide más o menos lo mismo que la letra.
Solo vale sobre fondo liso o casi liso. Sobre una foto con detalle da renglones falsos: acota la zona al texto o mide a ojo.`);
  process.exit(values.help ? 0 : 1);
}
const archivo = resolve(positionals[0]);
const tipo = { ".png": "image/png", ".webp": "image/webp" }[extname(archivo).toLowerCase()] ?? "image/jpeg";
const pagina = await abrirNavegador({ ancho: 400, alto: 300 });
try {
  const r = await pagina.evaluar(`(async () => {
    const img = new Image();
    img.src = "data:${tipo};base64,${readFileSync(archivo).toString("base64")}";
    await img.decode();
    const alto = Math.round((1080 * img.naturalHeight) / img.naturalWidth);
    const c = document.createElement("canvas");
    c.width = 1080; c.height = alto;
    const x = c.getContext("2d", { willReadFrequently: true });
    x.drawImage(img, 0, 0, 1080, alto);
    const [zx, zy, zw, zh] = ${JSON.stringify(values.zona ? values.zona.split(",").map(Number) : null)} ?? [0, 0, 1080, alto];
    const d = x.getImageData(zx, zy, zw, zh).data;
    // Fondo: el color más repetido de la zona.
    const cubos = new Map();
    for (let i = 0; i < d.length; i += 16) { const k = (d[i] >> 3) + "," + (d[i + 1] >> 3) + "," + (d[i + 2] >> 3); cubos.set(k, (cubos.get(k) ?? 0) + 1); }
    const f = [...cubos.entries()].sort((a, b) => b[1] - a[1])[0][0].split(",").map((v) => v * 8 + 4);
    const tinta = (i) => Math.abs(d[i] - f[0]) + Math.abs(d[i + 1] - f[1]) + Math.abs(d[i + 2] - f[2]) > 110;
    const filas = [];
    for (let y = 0; y < zh; y++) {
      let n = 0, izq = -1, der = -1;
      for (let px = 0; px < zw; px++) if (tinta((y * zw + px) * 4)) { n++; if (izq < 0) izq = px; der = px; }
      filas.push(n >= Math.max(3, zw * 0.004) ? [izq, der] : null);
    }
    const renglones = [];
    let abierto = null, hueco = 0;
    filas.forEach((fila, y) => {
      if (fila) {
        if (!abierto) abierto = { y0: y, y1: y, izq: fila[0], der: fila[1] };
        abierto.y1 = y; abierto.izq = Math.min(abierto.izq, fila[0]); abierto.der = Math.max(abierto.der, fila[1]); hueco = 0;
      } else if (abierto && ++hueco > 3) { renglones.push(abierto); abierto = null; }
    });
    if (abierto) renglones.push(abierto);
    return { alto, zona: [zx, zy, zw, zh], renglones: renglones.filter((r) => r.y1 - r.y0 >= 8).map((r) => ({ y: zy + r.y0, alto: r.y1 - r.y0 + 1, izq: zx + r.izq, der: zx + r.der })) };
  })()`);
  console.log(`${archivo}: 1080 × ${r.alto} px (escalada). Zona ${r.zona.join(", ")}.`);
  if (!r.renglones.length) console.log("No encontré renglones. Si el texto va sobre una foto, acota la zona o mide a ojo.");
  for (const l of r.renglones.slice(0, 24)) {
    console.log(`Renglón en y=${l.y}: ${l.alto} px de alto (letra de unos ${Math.round(l.alto / 0.7)} px si son mayúsculas) · de x=${l.izq} a x=${l.der} · margen izquierdo ${l.izq}, derecho ${1080 - l.der}`);
  }
  if (r.renglones.length > 24) console.log(`…y ${r.renglones.length - 24} más. Acota con --zona.`);
  if (r.renglones.length) console.log(`Margen de arriba hasta el primer renglón: ${r.renglones[0].y}. De abajo desde el último: ${r.alto - (r.renglones.at(-1).y + r.renglones.at(-1).alto)}.`);
} finally {
  await pagina.cerrar();
}
