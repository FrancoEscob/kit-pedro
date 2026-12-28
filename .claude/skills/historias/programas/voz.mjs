#!/usr/bin/env node
// Lo que se oye: dónde se puede cortar.
//   node voz.mjs material/x.mp4             palabras con su segundo y silencios para cortar
//   node voz.mjs material/x.mp4 3.2 14.8    cómo queda un corte: mide 0,4 s a cada lado
import { existsSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { leer } from './comun.mjs';
import { correr } from './navegador.mjs';

const PASO = .01, MARGEN = .4;
const CALLADO = -24, SUENA = -16; // dB por debajo de la voz: hasta −24 es silencio; por encima de −16, se está hablando

// Volumen cada 10 ms, medido contra la voz del propio trozo.
async function volumen(archivo, desde = 0, hasta) {
  const { sale } = await correr('ffmpeg', ['-v', 'error', '-ss', String(Math.max(0, desde)), ...(hasta ? ['-t', String(hasta - Math.max(0, desde))] : []), '-i', archivo, '-vn', '-ar', '16000', '-ac', '1', '-f', 's16le', '-']);
  const x = new Int16Array(sale.buffer, sale.byteOffset, sale.length >> 1), db = [];
  for (let i = 0; i + 160 <= x.length; i += 160) { let s = 0; for (let j = i; j < i + 160; j++) s += x[j] ** 2; db.push(10 * Math.log10(s / 160 / 32768 ** 2 + 1e-9)); }
  const voz = [...db].sort((a, b) => a - b)[Math.floor(db.length * .95)] ?? 0;
  return db.map((_, i) => 10 * Math.log10([-1, 0, 1, 2].reduce((t, k) => t + 10 ** ((db[i + k] ?? db[i]) / 10), 0) / 4) - voz);
}

function silencios(v, desde = 0) {
  const lista = [];
  for (let i = 0; i < v.length; i++) if (v[i] < CALLADO) { let j = i; while (j < v.length && v[j] < CALLADO) j++; if (j - i >= 6) lista.push([desde + i * PASO, desde + j * PASO]); i = j; }
  return lista;
}

// Un corte está bien si cae en un silencio. Si no, dice a cuánto está el más cercano por fuera, que es lo que quedó sin usar.
async function bordes(archivo, desde, hasta, oido) {
  const a = Math.max(0, desde - MARGEN), v = await volumen(archivo, a, hasta + MARGEN), nivel = (s) => Math.max(...v.slice(Math.max(0, Math.round((s - a) / PASO) - 1), Math.round((s - a) / PASO) + 1));
  const ultima = oido.filter((w) => w.start < hasta - .1).at(-1);
  const huecos = silencios(v, a), medir = (s, haciaAfuera) => {
    // Dentro del silencio, pegado a la voz que se usa: 30 ms antes de que empiece o 60 ms después de que acabe. A la salida, nunca antes de la última palabra.
    const cerca = huecos.filter(([, y]) => haciaAfuera < 0 || !ultima || y > ultima.end - .1).map(([x, y]) => haciaAfuera < 0 ? Math.max(x + .02, y - .03) : Math.min(y - .02, x + .06)).filter((c) => Math.abs(c - s) <= MARGEN).sort((x, y) => Math.abs(x - s) - Math.abs(y - s))[0];
    // Un bajón a menos de 50 ms es el paso entre dos palabras dichas de corrido: se puede cortar, pero hay que escucharlo.
    const entre = Math.min(...v.slice(Math.max(0, Math.round((s - a) / PASO) - 5), Math.round((s - a) / PASO) + 5)) < SUENA;
    const dentro = oido.find((w) => w.start + .06 < s && s < w.end - .06)?.text, rota = nivel(s) > SUENA && (dentro ?? (entre ? undefined : 'una palabra')) || undefined;
    return { nivel: Math.round(nivel(s)), rota, mejor: cerca === undefined ? null : Number(cerca.toFixed(2)) };
  };
  return { entra: medir(desde, -1), sale: medir(hasta, 1), margen: [desde - a, Math.max(0, a + v.length * PASO - hasta)] };
}

if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  const [archivo, desde, hasta] = process.argv.slice(2);
  if (!archivo) { console.error('Falta el archivo: node voz.mjs material/x.mp4 [desde hasta]'); process.exit(2); }
  const lista = archivo.replace(/\.\w+$/, '.palabras.json'), oido = existsSync(lista) ? leer(lista) : [];
  if (hasta) {
    const b = await bordes(archivo, Number(desde), Number(hasta), oido);
    for (const [k, x] of [['Entra', b.entra], ['Sale', b.sale]]) console.log(`${k}: ${x.nivel} dB de la voz${x.rota ? `, corta «${x.rota}»` : ''}. ${x.nivel < CALLADO + 3 ? 'En silencio.' : x.mejor === null ? 'No hay silencio a menos de 0,4 s.' : `Mejor en ${x.mejor}.`}`);
    if (Math.min(...b.margen) < MARGEN - .05) console.log('El archivo no guarda 0,4 s a cada lado del corte.');
  } else {
    const v = await volumen(archivo);
    console.log([...oido.map((w) => [w.start, w.text]), ...silencios(v).map(([a, b]) => [a, `\n   silencio ${a.toFixed(2)} a ${b.toFixed(2)}\n`])].sort((a, b) => a[0] - b[0]).map((x) => x[1]).join(' '));
    if (!oido.length) console.log(`No está ${lista}: van solo los silencios.`);
  }
}
