#!/usr/bin/env node
// Lleva una imagen (una foto apaisada, una generada en 3:4) al tamaño de una lámina: 1080 × 1350 si no se indica otro.
//   node herramientas/carruseles/encajar.mjs gen/fondo.jpg --salida recursos/fondo.jpg
//   node herramientas/carruseles/encajar.mjs gen/fondo.jpg --salida recursos/fondo.jpg --corte arriba
import { readFileSync, writeFileSync } from "node:fs";
import { extname, resolve } from "node:path";
import { parseArgs } from "node:util";
import { abrirNavegador } from "./navegador.mjs";

const { values, positionals } = parseArgs({
  allowPositionals: true,
  options: { salida: { type: "string" }, corte: { type: "string", default: "centro" }, ancho: { type: "string", default: "1080" }, alto: { type: "string", default: "1350" }, help: { type: "boolean" } },
});
if (values.help || positionals.length !== 1 || !values.salida) {
  console.log(`Uso: node herramientas/carruseles/encajar.mjs IMAGEN --salida ARCHIVO.jpg [--corte centro|arriba|abajo|izquierda|derecha|N] [--ancho 1080 --alto 1350]

Recorta la imagen a la proporción de la lámina y la lleva a su tamaño.
Si es más alta que la lámina (una de 3:4 pierde un 6 % de alto), sobra arriba o abajo:
--corte centro  quita lo mismo de cada lado.
--corte arriba  conserva el borde de arriba y quita todo de abajo. --corte abajo, al revés.
Si es más ancha (una foto apaisada), sobra a los lados:
--corte izquierda  conserva el borde izquierdo y quita todo de la derecha. --corte derecha, al revés.
--corte N       quita N px de arriba, o de la izquierda si es más ancha (en px de la imagen original).
Dice cuánto se agrandó. Con más de 1,3 veces suele quedar blanda: ábrela a tamaño real y mira un detalle fino.`);
  process.exit(values.help ? 0 : 1);
}
const archivo = resolve(positionals[0]);
const tipo = { ".png": "image/png", ".webp": "image/webp" }[extname(archivo).toLowerCase()] ?? "image/jpeg";
const W = Number(values.ancho), H = Number(values.alto);
const pagina = await abrirNavegador({ ancho: 400, alto: 300 });
try {
  const r = await pagina.evaluar(`(async () => {
    const img = new Image();
    img.src = "data:${tipo};base64,${readFileSync(archivo).toString("base64")}";
    await img.decode();
    const w = img.naturalWidth, h = img.naturalHeight;
    let cw = w, ch = Math.round((w * ${H}) / ${W});
    if (ch > h) { ch = h; cw = Math.round((h * ${W}) / ${H}); }
    const corte = ${JSON.stringify(values.corte)};
    const donde = (sobra, inicio, fin) => corte === inicio ? 0 : corte === fin ? sobra : /^\\d+$/.test(corte) ? Math.min(sobra, Number(corte)) : Math.round(sobra / 2);
    const cx = donde(w - cw, "izquierda", "derecha"), cy = donde(h - ch, "arriba", "abajo");
    const c = document.createElement("canvas");
    c.width = ${W}; c.height = ${H};
    const x = c.getContext("2d");
    x.imageSmoothingEnabled = true; x.imageSmoothingQuality = "high";
    x.drawImage(img, cx, cy, cw, ch, 0, 0, ${W}, ${H});
    return { w, h, cx, cy, quitaDerecha: w - cw - cx, quitaAbajo: h - ch - cy, escala: ${W} / cw, datos: c.toDataURL("image/jpeg", 0.93).split(",")[1] };
  })()`);
  writeFileSync(resolve(values.salida), Buffer.from(r.datos, "base64"));
  const e = r.escala.toFixed(2).replace(".", ",");
  console.log(`${resolve(values.salida)}: ${W} × ${H}. De ${r.w} × ${r.h}, quitó ${r.cx || r.quitaDerecha ? `${r.cx} px a la izquierda y ${r.quitaDerecha} a la derecha` : `${r.cy} px arriba y ${r.quitaAbajo} abajo`}, y ${r.escala > 1 ? "agrandó" : "redujo"} ${e} veces.${r.escala > 1.3 ? " Es mucho: puede quedar blanda." : ""} Ábrela a tamaño real.`);
} finally {
  await pagina.cerrar();
}
