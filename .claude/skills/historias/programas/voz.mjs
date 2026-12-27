#!/usr/bin/env node
// Lo que se oye: dónde se puede cortar y si el subtítulo dice lo mismo que la voz.
//   node voz.mjs material/x.mp4             palabras con su segundo y silencios para cortar
//   node voz.mjs material/x.mp4 3.2 14.8    cómo queda un corte: mide 0,4 s a cada lado
import { existsSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { leer, palabras } from './comun.mjs';
import { correr } from './navegador.mjs';

const PASO = .01, MARGEN = .4;
export const CALLADO = -24, SUENA = -16; // dB por debajo de la voz: hasta −24 es silencio; por encima de −16, se está hablando

// Volumen cada 10 ms, medido contra la voz del propio trozo.
export async function volumen(archivo, desde = 0, hasta) {
  const { sale } = await correr('ffmpeg', ['-v', 'error', '-ss', String(Math.max(0, desde)), ...(hasta ? ['-t', String(hasta - Math.max(0, desde))] : []), '-i', archivo, '-vn', '-ar', '16000', '-ac', '1', '-f', 's16le', '-']);
  const x = new Int16Array(sale.buffer, sale.byteOffset, sale.length >> 1), db = [];
  for (let i = 0; i + 160 <= x.length; i += 160) { let s = 0; for (let j = i; j < i + 160; j++) s += x[j] ** 2; db.push(10 * Math.log10(s / 160 / 32768 ** 2 + 1e-9)); }
  const voz = [...db].sort((a, b) => a - b)[Math.floor(db.length * .95)] ?? 0;
  return db.map((_, i) => 10 * Math.log10([-1, 0, 1, 2].reduce((t, k) => t + 10 ** ((db[i + k] ?? db[i]) / 10), 0) / 4) - voz);
}

export function silencios(v, desde = 0) {
  const lista = [];
  for (let i = 0; i < v.length; i++) if (v[i] < CALLADO) { let j = i; while (j < v.length && v[j] < CALLADO) j++; if (j - i >= 6) lista.push([desde + i * PASO, desde + j * PASO]); i = j; }
  return lista;
}

// Un corte está bien si cae en un silencio. Si no, dice a cuánto está el más cercano por fuera, que es lo que quedó sin usar.
// `cuela`: segundos de voz que se oyen antes de la primera línea del subtítulo o después de la última palabra. Es el final de una frase que quedó afuera.
export async function bordes(archivo, desde, hasta, oido, dice = []) {
  const a = Math.max(0, desde - MARGEN), v = await volumen(archivo, a, hasta + MARGEN), nivel = (s) => Math.max(...v.slice(Math.max(0, Math.round((s - a) / PASO) - 1), Math.round((s - a) / PASO) + 1));
  const [antes, ultima] = oido?.filter((w) => w.start < hasta - .1).slice(-2) ?? [], es = (w) => palabras(w?.text ?? '').at(-1) === palabras(dice.at(-1)?.[1] ?? '').at(-1);
  const huecos = silencios(v, a), medir = (s, haciaAfuera) => {
    // Dentro del silencio, pegado a la voz que se usa: 30 ms antes de que empiece o 60 ms después de que acabe. A la salida, nunca antes de la última palabra.
    const cerca = huecos.filter(([, y]) => haciaAfuera < 0 || !ultima || y > ultima.end - .1).map(([x, y]) => haciaAfuera < 0 ? Math.max(x + .02, y - .03) : Math.min(y - .02, x + .06)).filter((c) => Math.abs(c - s) <= MARGEN).sort((x, y) => Math.abs(x - s) - Math.abs(y - s))[0];
    // Un bajón a menos de 50 ms es el paso entre dos palabras dichas de corrido: se puede cortar, pero hay que escucharlo.
    const entre = Math.min(...v.slice(Math.max(0, Math.round((s - a) / PASO) - 5), Math.round((s - a) / PASO) + 5)) < SUENA;
    const dentro = oido?.find((w) => w.start + .06 < s && s < w.end - .06)?.text, rota = nivel(s) > SUENA && (dentro ?? (entre ? undefined : 'una palabra')) || undefined;
    return { nivel: Math.round(nivel(s)), rota, mejor: cerca === undefined ? null : Number(cerca.toFixed(2)) };
  };
  const voz = (x, y) => v.slice(Math.round((x - a) / PASO), Math.max(0, Math.round((y - a) / PASO))).filter((d) => d > SUENA).length * PASO;
  // El transcriptor estira la última palabra: su final de verdad es el silencio que sigue.
  const acaba = es(antes) && !es(ultima) ? ultima.start : huecos.find(([, y]) => ultima && y > ultima.end - .1)?.[1] ?? hasta;
  return { entra: medir(desde, -1), sale: medir(hasta, 1), cuela: { antes: voz(desde, (dice[0]?.[0] ?? desde) - .05), despues: voz(acaba, hasta) }, margen: [desde - a, Math.max(0, a + v.length * PASO - hasta)] };
}

// Compara palabra por palabra lo escrito con lo que se oyó. `oido_mal` corrige lo que el transcriptor entendió mal, a la vista de todos.
// Recibe las tomas que van seguidas: para el oído son una sola. En los bordes el transcriptor se equivoca de tiempo, y esas palabras no se exigen.
const MULETILLAS = new Set(['vale', 'eh', 'em', 'mm', 'pues', 'y', 'o']), BORDE = .35;
export function cotejar(tomas, oido) {
  const desde = tomas[0].desde, hasta = tomas.at(-1).hasta, dice = tomas.flatMap((t) => t.dice ?? []), cambia = Object.assign({}, ...tomas.map((t) => t.oido_mal ?? {}));
  const medio = (w) => (w.start + w.end) / 2, cerca = oido.filter((w) => medio(w) > desde - .5 && medio(w) < hasta + .5);
  const marcas = cerca.map((w) => (medio(w) > desde + BORDE && medio(w) < hasta - BORDE ? '' : '~') + w.text.replace(/^[.,](?=\d)/, ''));
  let texto = ` ${marcas.flatMap((m) => palabras(m).map((x) => (m[0] === '~' ? '~' : '') + x)).join(' ')} `;
  for (const [mal, bien] of Object.entries(cambia)) texto = texto.replaceAll(` ${palabras(mal).join(' ')} `, ` ${palabras(bien).join(' ')} `);
  const oye = texto.trim().split(' ').filter(Boolean), suena = oye.map((x) => x.replace('~', '')), lee = palabras(dice.map((d) => d[1]).join(' '));
  // La sucesión común más larga, para saber qué sobra y qué falta.
  const deQuien = marcas.flatMap((m, k) => palabras(m).map(() => cerca[k])), t = Array.from({ length: oye.length + 1 }, () => new Uint16Array(lee.length + 1)), falta = [], sobra = [], fuera = [];
  for (let i = oye.length - 1; i >= 0; i--) for (let j = lee.length - 1; j >= 0; j--) t[i][j] = suena[i] === lee[j] ? t[i + 1][j + 1] + 1 : Math.max(t[i + 1][j], t[i][j + 1]);
  for (let i = 0, j = 0; i < oye.length || j < lee.length;) {
    if (i < oye.length && j < lee.length && suena[i] === lee[j]) { const w = Object.keys(cambia).length ? null : deQuien[i]; if (w && (w.start > hasta - .12 || w.end < desde + .08)) fuera.push(lee[j]); i++; j++; }
    else if (j >= lee.length || (i < oye.length && t[i + 1][j] >= t[i][j + 1])) { if (oye[i][0] !== '~' && !MULETILLAS.has(suena[i])) falta.push(suena[i]); i++; }
    else sobra.push(lee[j++]);
  }
  // Cuándo se oye cada línea: por su primera palabra o por la segunda, la que mejor cuadre.
  const corridas = [];
  for (const [seg, linea] of dice) {
    const d = palabras(linea).slice(0, 2).flatMap((p) => cerca.filter((w) => palabras(w.text)[0] === p).map((w) => w.start - seg)).sort((x, y) => Math.abs(x) - Math.abs(y))[0];
    if (d !== undefined && Math.abs(d) > .7) corridas.push([linea, d]);
  }
  return { falta, sobra, fuera, corridas };
}

if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  const [archivo, desde, hasta] = process.argv.slice(2);
  if (!archivo) { console.error('Falta el archivo: node voz.mjs material/x.mp4 [desde hasta]'); process.exit(2); }
  const lista = archivo.replace(/\.\w+$/, '.palabras.json'), oido = existsSync(lista) ? leer(lista) : [];
  if (hasta) {
    const b = await bordes(archivo, Number(desde), Number(hasta), oido);
    for (const [k, x] of [['Entra', b.entra], ['Sale', b.sale]]) console.log(`${k}: ${x.nivel} dB de la voz${x.rota ? `, corta «${x.rota}»` : ''}. ${x.nivel < CALLADO + 3 ? 'En silencio.' : x.mejor === null ? 'No hay silencio a menos de 0,4 s: elige otra frase.' : `Mejor en ${x.mejor}.`}`);
    if (Math.min(...b.margen) < MARGEN - .05) console.log('El archivo no guarda 0,4 s a cada lado del corte.');
  } else {
    const v = await volumen(archivo);
    console.log([...oido.map((w) => [w.start, w.text]), ...silencios(v).map(([a, b]) => [a, `\n   silencio ${a.toFixed(2)} a ${b.toFixed(2)}\n`])].sort((a, b) => a[0] - b[0]).map((x) => x[1]).join(' '));
    if (!oido.length) console.log(`No está ${lista}: sin él no se puede comprobar ningún subtítulo.`);
  }
}
