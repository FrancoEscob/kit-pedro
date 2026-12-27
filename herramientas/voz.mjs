#!/usr/bin/env node
// voz.mjs · Enseña qué quedó fuera de cada corte de voz y prepara los audios para escucharlo.
// Node 22+ y FFmpeg, sin paquetes, modelos ni red. No mueve cortes ni dice si están bien: deja pruebas para que decidas.
import { spawn } from "node:child_process";
import { mkdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { basename, dirname, join, relative, resolve } from "node:path";
import { parseArgs } from "node:util";

const AYUDA = `Uso:
  node voz.mjs bordes --fuente toma.wav --tramos 10.4-12.76,13.44-18.64 --salida voz-v1
  node voz.mjs muestras --informe voz-v1/voz.json --final clip-v1.mp4 --salida voz-v1/oir

bordes compara cada entrada y cada salida con la grabación original y mide si vuelve a
sonar algo justo del otro lado del corte. Da igual con qué cortaste. Por cada corte dudoso
deja una imagen (onda, frecuencias, qué queda y qué sale) y todos quedan en voz.json.
  --fuente RUTA     grabación original, audio o video
  --tramos LISTA    lo que se conserva, en orden de montaje y en segundos de la grabación
  --mapa RUTA       en vez de --tramos, un JSON (o - para leerlo de la entrada):
                    [{"fuente":"a.wav","desde":1.2,"hasta":3,"en":0}]
                    Todo en segundos y en el orden del montaje. "en" es el segundo del
                    montaje; sin él, los tramos van seguidos. También admite "pista" y
                    "palabras". Las rutas parten del JSON.
  --palabras RUTA   transcripción en segundos, {text, start, end} o {texto, inicio, fin},
                    para ubicarte
  --final RUTA      el montaje exportado, para comprobar que el mapa es el de esa versión
  --pista N         pista de audio de la grabación, desde 0 (0)
  --ver LISTA       dibuja también estos cortes (2.inicio,3.fin) o todos

muestras saca de cada unión dudosa, o con fondo alto, dos audios cortos, cómo quedó y cómo
era, y una página para escucharlos. Sirve para una persona o para un agente que oiga.
  --informe RUTA    el voz.json de bordes
  --final RUTA      el montaje exportado. Sin él, la unión se arma desde la grabación
  --solo LISTA      los cortes que elijas tú (1.fin,4.inicio), con aviso o sin él, o todos
  --contexto S      segundos a cada lado (1.5)

Las carpetas de --salida tienen que ser nuevas. Un aviso no es un error: puede ser una
respiración, un ruido o la palabra que quitaste. «Fondo alto» quiere decir que hay música,
ruido u otra voz y que un final suave no se distingue: mide sobre la voz sola o escúchalo.
Termina en 0 aunque haya avisos, y en 1 si no pudo medir. Sin la grabación original, o si
hablan dos a la vez en la misma pista, no sirve: di que no se pudo comparar.`;

const HZ = 16000;
const VENTANA = 0.01; // Se mide cada 10 ms.
const VECINOS = 1.5; // A cada lado del corte: de ahí salen el fondo y la voz con que se compara.
const SOBRE_FONDO = 10; // dB
const BAJO_VOZ = 33; // dB
const CERCA = 0.08; // Lo que vuelve a sonar más lejos que esto es otra palabra.
const PAUSA = 0.22; // Un silencio así separa dos palabras.
const VISTA = 0.8; // Segundos a cada lado en la imagen.

const s2 = (x) => (Math.round(x * 100) / 100).toFixed(2);
const r3 = (x) => Math.round(x * 1000) / 1000;

function correr(bin, args, entrada) {
  return new Promise((listo, mal) => {
    const p = spawn(bin, args, { windowsHide: true });
    const partes = [];
    let error = "";
    p.stdout.on("data", (d) => partes.push(d));
    p.stderr.on("data", (d) => (error += d));
    p.stdin.on("error", () => {});
    p.on("error", (e) => mal(Error(e.code === "ENOENT" ? `No encuentro ${bin}. Instala FFmpeg y déjalo en el PATH.` : e.message)));
    p.on("close", (codigo) => (codigo === 0 ? listo(Buffer.concat(partes)) : mal(Error(`${bin}: ${error.trim().split("\n").at(-1)}`))));
    p.stdin.end(entrada);
  });
}
const local = (ruta) => ["-protocol_whitelist", "file", "-i", `file:${ruta}`];

const invertidos = new Set(); // Archivos cuyos dos canales se anulan al sumarlos.

/** El sonido de un archivo desde un segundo, en mono. Si el archivo termina antes, vuelve más corto. */
async function leer(archivo, pista, desde, dura, hz) {
  const crudo = await correr("ffmpeg", ["-nostdin", "-v", "error", "-ss", desde.toFixed(6), "-t", dura.toFixed(6), ...local(archivo),
    "-map", `0:a:${pista}`, "-af", `aresample=${hz}:async=1:first_pts=0`, "-ac", "2", "-f", "f32le", "-"]);
  const lr = new Float32Array(crudo.buffer.slice(crudo.byteOffset, crudo.byteOffset + (crudo.length & ~7)));
  const x = new Float32Array(lr.length / 2);
  let [izq, der, suma] = [0, 0, 0];
  for (let i = 0; i < x.length; i++) {
    const [l, r] = [lr[2 * i], lr[2 * i + 1]];
    x[i] = (l + r) / 2;
    izq += l * l, der += r * r, suma += x[i] * x[i];
  }
  // Con un canal invertido, la suma da silencio aunque haya voz. Se usa el canal más fuerte.
  const mayor = Math.max(izq, der);
  if (mayor / x.length > 1e-8 && suma < mayor / 10) {
    invertidos.add(archivo);
    for (let i = 0; i < x.length; i++) x[i] = lr[2 * i + (der > izq ? 1 : 0)];
  }
  return x;
}

/** El sonido entre dos segundos. Lo que cae fuera del archivo vuelve como silencio. */
async function sonido(archivo, pista, desde, hasta, hz = HZ) {
  const inicio = Math.max(0, desde);
  const x = new Float32Array(Math.round((hasta - desde) * hz));
  const salto = Math.round((inicio - desde) * hz);
  x.set((await leer(archivo, pista, inicio, hasta - inicio, hz)).subarray(0, Math.max(0, x.length - salto)), salto);
  return x;
}

/** Si el sonido de un archivo llega hasta un segundo. Se perdona un cuadro, que es lo que redondea una exportación. */
async function llega(archivo, segundo) {
  const antes = Math.min(0.5, segundo);
  return antes < 0.06 || (await leer(archivo, 0, segundo - antes, antes, HZ)).length >= (antes - 0.06) * HZ;
}

/** Mide el lado que se quitó de un corte. `x` es sonido a HZ con el corte en la muestra `corte`; `tope`, los segundos que hay hasta
 *  otro tramo conservado o el final del archivo. Una ventana suena si su volumen, o el de sus cambios rápidos (ahí se ven la f, la s y
 *  la t), destaca sobre el fondo y no queda muy lejos de la voz de alrededor. Por eso no importa si se grabó alto o bajo. */
export function medirBorde(x, corte, lado, tope) {
  const n = HZ * VENTANA;
  const cuantas = Math.floor(VECINOS / VENTANA);
  const nivel = (k, rapido) => {
    const a = corte + k * n;
    let suma = 0;
    for (let i = Math.max(1, a); i < Math.min(x.length, a + n); i++) suma += (rapido ? x[i] - x[i - 1] : x[i]) ** 2;
    return 10 * Math.log10(suma / n + 1e-12);
  };
  const ventanas = Array.from({ length: 2 * cuantas }, (_, i) => i - cuantas);
  const series = [false, true].map((rapido) => {
    const v = ventanas.map((k) => nivel(k, rapido));
    const orden = v.filter((d) => d > -119).sort((a, b) => a - b);
    const pct = (p) => orden[Math.floor((orden.length - 1) * p)] ?? 0;
    return { v, contraste: pct(0.95) - pct(0.02), umbral: Math.max(pct(0.1) + SOBRE_FONDO, pct(0.95) - BAJO_VOZ) };
  });
  // d cuenta ventanas hacia afuera del corte: 0 es la primera que se quitó y −1, la última que queda.
  const suena = (d) => {
    const i = (lado === "fin" ? d : -1 - d) + cuantas;
    return series.some((s) => s.v[i] > s.umbral);
  };
  const limite = Math.min(cuantas - 1, Math.floor(tope / VENTANA + 1e-6));
  const pausa = Math.round(PAUSA / VENTANA);
  let callado = 0; // El silencio que ya hay del lado que queda también es pausa.
  while (callado < pausa && !suena(-1 - callado)) callado++;
  const dentro = callado;
  let d = 0;
  while (d < limite && callado < pausa && !(suena(d) && suena(d + 1))) d++, callado++;
  // Si ni el momento más callado queda muy por debajo de la voz, el fondo puede tapar una sílaba suave.
  const medido = { silencio_dentro_s: r3(dentro * VENTANA), silencio_fuera_s: r3(d * VENTANA), fondo_alto: series[0].contraste < BAJO_VOZ };
  if (d >= limite || callado >= pausa || d > Math.round(CERCA / VENTANA)) return { ...medido, suena: null };
  let fin = d;
  for (let k = d; k < limite && k - fin < pausa / 2; k++) if (suena(k)) fin = k;
  return { ...medido, suena: { a_s: r3(d * VENTANA), dura_s: r3((fin + 1 - d) * VENTANA), hasta_el_limite: fin + 1 >= limite } };
}

// ---------- Imagen ----------
// Letra unscii-16, de Viznut, de dominio público. Va aquí porque muchas copias de FFmpeg no saben escribir texto.
const SIGNOS = [...Array.from({ length: 94 }, (_, i) => String.fromCharCode(33 + i)), ..."áéíóúüñÁÉÍÓÚÜÑ¿¡«»·–…"];
const LETRA = Buffer.from("ABgYGBgYGBgYAAAYGAAAAABmZmYAAAAAAAAAAAAAAAAAAGxsbP5sbGz+bGxsAAAAABgYPGZgMBgMBmY8GBgAAAAABsbMzBgYMDBmZsbAAAAAADhsbDgwet7MzMx2AAAAABgYGDAAAAAAAAAAAAAAAAAMGBgwMDAwMDAwGBgMAAAAMBgYDAwMDAwMDBgYMAAAAAAAAGZmPP88ZmYAAAAAAAAAAAAYGBh+GBgYAAAAAAAAAAAAAAAAAAAAOBgYMGAAAAAAAAAAAH4AAAAAAAAAAAAAAAAAAAAAAAAYGBgAAAADAwYGDAwYGDAwYGDAwAAAAAA4bMbGztbmxsZsOAAAAAAAGDh4GBgYGBgYGH4AAAAAADxmZgYGDBgwYGB+AAAAAAA8ZmYGBhwGBmZmPAAAAAAADBw8bMzM/gwMDAwAAAAAAH5gYGB8BgYGZmY8AAAAAAAcMGBgfGZmZmZmPAAAAAAAfgYGBgwMGBgYGBgAAAAAADxmZmZ2PG5mZmY8AAAAAAA8ZmZmZj4GBgYMOAAAAAAAABgYGAAAAAAYGBgAAAAAAAAYGBgAAAAAOBgYMGAAAAAABgwYMGAwGAwGAAAAAAAAAAAAfgAAAH4AAAAAAAAAAABgMBgMBgwYMGAAAAAAADxmZgYMGBgYAAAYGAAAAAAAfMbGxt7e3tzAwHwAAAAAABg8ZmZmfmZmZmZmAAAAAAB8ZmZmbHhsZmZmfAAAAAAAPGZmYGBgYGBmZjwAAAAAAHhsZmZmZmZmZmx4AAAAAAB+YGBgYHxgYGBgfgAAAAAAfmBgYHxgYGBgYGAAAAAAADxmZmBgbmZmZmY+AAAAAABmZmZmZn5mZmZmZgAAAAAAfhgYGBgYGBgYGH4AAAAAAAYGBgYGBgYGZmY8AAAAAADGxszM2PDYzMzGxgAAAAAAYGBgYGBgYGBgYH4AAAAAAMbu7v7W1sbGxsbGAAAAAADGxubm9v7ezs7GxgAAAAAAPGZmZmZmZmZmZjwAAAAAAHxmZmZmfGBgYGBgAAAAAAA8ZmZmZmZmZmZmPAwGAAAAfGZmZmZ8bGZmZmYAAAAAADxmZmAwGAwGZmY8AAAAAAB+GBgYGBgYGBgYGAAAAAAAZmZmZmZmZmZmZjwAAAAAAGZmZmZmZmY8PBgYAAAAAADGxsbGxtbW/u7uxgAAAAAAw8NmPBgYGDxmw8MAAAAAAMPDZmY8GBgYGBgYAAAAAAB+BgYMDBgwMGBgfgAAAAA8MDAwMDAwMDAwMDA8AADAwGBgMDAYGAwMBgYDAwAAADwMDAwMDAwMDAwMDDwAAAAQOGxsxsYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD/ABgYDAYAAAAAAAAAAAAAAAAAAAAAADwGPmZmZj4AAAAAAGBgYGB8ZmZmZmZ8AAAAAAAAAAAAPGZgYGBmPAAAAAAABgYGBj5mZmZmZj4AAAAAAAAAAAA8ZmZ+YGA8AAAAAAAeMDAwfjAwMDAwMAAAAAAAAAAAAD5mZmZmZj4GBnwAAGBgYGB8ZmZmZmZmAAAAAAAYGAAAeBgYGBgYHgAAAAAADAwAAAwMDAwMDAwMDHgAAGBgYGBmZmx4bGZmAAAAAAB4GBgYGBgYGBgYHgAAAAAAAAAAAMz+1tbW1sYAAAAAAAAAAAB8ZmZmZmZmAAAAAAAAAAAAPGZmZmZmPAAAAAAAAAAAAHxmZmZmZnxgYGAAAAAAAAA+ZmZmZmY+BgYGAAAAAAAAfGZmYGBgYAAAAAAAAAAAAD5gYDwGBnwAAAAAAAAwMDB+MDAwMDAeAAAAAAAAAAAAZmZmZmZmPgAAAAAAAAAAAGZmZmZmPBgAAAAAAAAAAADGxtbW1nxsAAAAAAAAAAAAxsZsOGzGxgAAAAAAAAAAAGZmZmZmZj4GBjwAAAAAAAB+BgwYMGB+AAAAAA4YGBgYGPAYGBgYGA4AABgYGBgYGBgYGBgYGBgYAAAA4DAwMDAwHjAwMDAw4AAAAHLWnAAAAAAAAAAAAAAAAAAADBgAADwGPmZmZj4AAAAAAAwYAAA8ZmZ+YGA8AAAAAAAMGAAAOBgYGBgYPAAAAAAADBgAADxmZmZmZjwAAAAAAAwYAABmZmZmZmY+AAAAAABmZgAAZmZmZmZmPgAAAAAAdtwAAHxmZmZmZmYAAAAMGAAYPGZmZn5mZmZmAAAADBgAfmBgYHxgYGBgfgAAAAwYAH4YGBgYGBgYGH4AAAAMGAA8ZmZmZmZmZmY8AAAADBgAZmZmZmZmZmZmPAAAAGZmAGZmZmZmZmZmZjwAAAB23ADGxub23s7GxsbGAAAAABgYAAAYMDBgYGZmPAAAAAAYGAAAGBgYGBgYGBgAAAAAAAAAADNmzGYzAAAAAAAAAAAAAADMZjNmzAAAAAAAAAAAAAAAAAAYAAAAAAAAAAAAAAAAAAAA/gAAAAAAAAAAAAAAAAAAAAAAAACSkgAAAA==", "base64");
const COLOR = { fondo: [247, 247, 243], tinta: [22, 38, 62], suave: [84, 100, 122], queda: [214, 236, 241], fuera: [250, 220, 204], corte: [226, 40, 40], mide: [246, 196, 0], palabra: [96, 134, 160], onda: [26, 62, 78] };
const FUEGO = [[0, 0, 4], [40, 11, 84], [101, 21, 110], [159, 42, 99], [212, 72, 66], [245, 125, 21], [250, 193, 39], [252, 255, 164]];

function lienzo(ancho, alto) {
  const px = Buffer.alloc(ancho * alto * 3);
  const caja = (x, y, w, h, [r, g, b]) => {
    for (let j = Math.max(0, Math.round(y)); j < Math.min(alto, Math.round(y + h)); j++)
      for (let i = Math.max(0, Math.round(x)); i < Math.min(ancho, Math.round(x + w)); i++) px.set([r, g, b], (j * ancho + i) * 3);
  };
  caja(0, 0, ancho, alto, COLOR.fondo);
  const texto = (x, y, frase, color = COLOR.tinta, escala = 2) => {
    [...frase].forEach((c, k) => {
      const s = SIGNOS.indexOf(c);
      if (s < 0) return;
      for (let j = 0; j < 16; j++) for (let i = 0; i < 8; i++) if (LETRA[s * 16 + j] & (128 >> i)) caja(x + (k * 8 + i) * escala, y + j * escala, escala, escala, color);
    });
  };
  return { px, ancho, alto, caja, texto };
}

/** Cuánto se parece el final de lo que queda de un corte (o el principio, en una entrada) a lo que suena ahí en el montaje: de 0 a 1.
 *  Aguanta música y cambios de volumen. No aguanta otra velocidad. */
async function parecido(tramo, borde, final) {
  const dura = Math.min(1, tramo.hasta - tramo.desde);
  const holgura = 0.06;
  const antes = borde.lado === "fin" ? dura : 0;
  const x = await sonido(tramo.fuente, tramo.pista, borde.fuente_s - antes, borde.fuente_s - antes + dura);
  const y = await sonido(final, 0, borde.montaje_s - antes - holgura, borde.montaje_s - antes + dura + holgura);
  let mejor = 0;
  for (let k = 0; k + x.length <= y.length; k++) {
    let [xy, xx, yy] = [0, 1e-12, 1e-12];
    for (let i = 0; i < x.length; i += 4) xy += x[i] * y[i + k], xx += x[i] ** 2, yy += y[i + k] ** 2;
    mejor = Math.max(mejor, Math.abs(xy) / Math.sqrt(xx * yy));
  }
  return Math.round(mejor * 100) / 100;
}

/** Energía por frecuencia (0 a 8 kHz) de 512 muestras alrededor de `centro`, en dB y con los agudos realzados: ahí están la f, la s y la t. */
function espectro(x, centro) {
  const N = 512;
  const re = new Float64Array(N);
  const im = new Float64Array(N);
  for (let i = 0; i < N; i++) {
    let j = 0;
    for (let b = 1, k = i; b < N; b <<= 1, k >>= 1) j = (j << 1) | (k & 1);
    const m = centro - N / 2 + i;
    re[j] = ((x[m] ?? 0) - 0.9 * (x[m - 1] ?? 0)) * (0.5 - 0.5 * Math.cos((2 * Math.PI * i) / N));
  }
  for (let largo = 2; largo <= N; largo <<= 1)
    for (let i = 0; i < N; i += largo)
      for (let k = 0; k < largo / 2; k++) {
        const a = (-2 * Math.PI * k) / largo;
        const p = i + k;
        const q = p + largo / 2;
        const r = re[q] * Math.cos(a) - im[q] * Math.sin(a);
        const m = re[q] * Math.sin(a) + im[q] * Math.cos(a);
        re[q] = re[p] - r, im[q] = im[p] - m, re[p] += r, im[p] += m;
      }
  return Array.from({ length: N / 2 }, (_, i) => 10 * Math.log10(re[i] ** 2 + im[i] ** 2 + 1e-9));
}

/** Un corte dibujado: palabras estimadas, onda, frecuencias, qué queda, qué sale y qué se midió fuera. */
async function dibujar(borde, x, centro, quedan, palabras, archivo) {
  const [ANCHO, M] = [1400, 20];
  const util = ANCHO - 2 * M;
  const t0 = borde.fuente_s - VISTA;
  const X = (t) => M + ((t - t0) / (2 * VISTA)) * util;
  const muestra = (px) => Math.round(centro + (((px - M) / util) * 2 - 1) * VISTA * HZ);
  const [yPal, yOnda, hOnda, hEsp] = [62, palabras.length ? 146 : 76, 130, 210];
  const yEsp = yOnda + hOnda + 14;
  const l = lienzo(ANCHO, yEsp + hEsp + 116);
  const verbo = borde.lado === "fin" ? "sale" : "entra";
  l.texto(M, 14, `${borde.id} · ${verbo} en ${s2(borde.fuente_s)} s de la grabación · ${s2(borde.montaje_s)} s del montaje`);

  const dentro = (t) => quedan.some((r) => t >= r.desde && t < r.hasta);
  for (let px = M; px < ANCHO - M; px += 2) {
    const color = dentro(t0 + ((px + 1 - M) / util) * 2 * VISTA) ? COLOR.queda : COLOR.fuera;
    l.caja(px, yOnda, 2, hOnda, color);
    l.caja(px, yOnda + hOnda, 2, 14, color);
  }
  // La onda va en raíz cuadrada para que se vea también lo suave.
  let mayor = 1e-6;
  for (let i = Math.max(0, muestra(M)); i < Math.min(x.length, muestra(ANCHO - M)); i++) mayor = Math.max(mayor, Math.abs(x[i]));
  const alto = (v) => Math.sign(v) * Math.sqrt(Math.abs(v) / mayor) * (hOnda / 2 - 6);
  for (let px = M; px < ANCHO - M; px++) {
    let [a, b] = [Infinity, -Infinity];
    for (let i = muestra(px); i <= muestra(px + 1); i++) a = Math.min(a, x[i] ?? 0), b = Math.max(b, x[i] ?? 0);
    l.caja(px, yOnda + hOnda / 2 - alto(b), 1, Math.max(1, alto(b) - alto(a)), COLOR.onda);
  }
  const columnas = [];
  for (let px = M; px < ANCHO - M; px += 2) columnas.push(espectro(x, muestra(px + 1)));
  const tope = Math.max(...columnas.map((c) => Math.max(...c)));
  columnas.forEach((c, i) => {
    for (let y = 0; y < hEsp; y++) {
      const v = Math.max(0, Math.min(0.9999, (c[Math.floor(((hEsp - 1 - y) / hEsp) * c.length)] - tope + 65) / 65)) * (FUEGO.length - 1);
      const [a, b] = [FUEGO[Math.floor(v)], FUEGO[Math.floor(v) + 1]];
      l.caja(M + i * 2, yEsp + y, 2, 1, a.map((n, k) => Math.round(n + (b[k] - n) * (v % 1))));
    }
  });
  if (borde.suena) {
    const [a, b] = [Math.max(M, X(borde.suena.desde_s)), Math.min(ANCHO - M, X(borde.suena.hasta_s))];
    l.caja(a, yOnda + hOnda + 1, b - a, 12, COLOR.mide);
  }

  const libre = [M, M]; // Dos renglones, para que las palabras cortas no se pisen.
  for (const p of palabras.filter((p) => p.end > t0 && p.start < t0 + 2 * VISTA)) {
    const [a, b] = [Math.max(M, X(p.start)), Math.min(ANCHO - M, X(p.end))];
    l.caja(a + 1, yOnda - 10, Math.max(3, b - a - 2), 5, COLOR.palabra);
    const w = p.text.length * 16;
    const donde = Math.max(M, Math.min(ANCHO - M - w, (a + b - w) / 2));
    const fila = libre[1] <= donde ? 1 : libre[0] <= donde ? 0 : -1;
    if (fila < 0) continue;
    l.texto(donde, yPal + fila * 34, p.text, COLOR.suave);
    libre[fila] = donde + w + 10;
  }
  for (const r of quedan) for (const t of [r.desde, r.hasta]) if (t > t0 && t < t0 + 2 * VISTA && t !== borde.fuente_s) l.caja(X(t) - 1, yOnda, 2, yEsp + hEsp - yOnda, COLOR.palabra);
  l.caja(X(borde.fuente_s) - 2, yOnda - 14, 4, yEsp + hEsp - yOnda + 14, COLOR.corte);
  const [izq, der] = borde.lado === "fin" ? ["QUEDA", "FUERA"] : ["FUERA", "QUEDA"];
  l.texto(X(borde.fuente_s) - 96, yOnda + 2, izq, COLOR.corte);
  l.texto(X(borde.fuente_s) + 16, yOnda + 2, der, COLOR.corte);
  for (let t = Math.ceil(t0 * 10) / 10; t < t0 + 2 * VISTA; t += 0.1) {
    l.caja(X(t), yEsp + hEsp, 2, Math.round(t * 10) % 2 ? 6 : 10, COLOR.suave);
    if (Math.round(t * 10) % 2 === 0) l.texto(X(t) - 40, yEsp + hEsp + 12, s2(t).padStart(5), COLOR.suave);
  }
  const pie = yEsp + hEsp + 66;
  l.caja(M, pie + 10, 30, 12, COLOR.mide);
  l.texto(M + 42, pie, borde.suena ? "medido: suena y quedó fuera" : borde.estado === "fondo alto" ? "fondo alto: no se distingue" : "medido: nada suena fuera, cerca", COLOR.suave);
  if (palabras.length) {
    l.caja(700, pie + 13, 30, 6, COLOR.palabra);
    l.texto(742, pie, "estimado: palabras transcritas", COLOR.suave);
  }
  await correr("ffmpeg", ["-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", `${l.ancho}x${l.alto}`, "-i", "-", "-frames:v", "1", "-update", "1", `file:${archivo}`], l.px);
}

// ---------- Órdenes ----------
const lista = (texto) => (texto ? texto.split(",").map((t) => t.trim()).filter(Boolean) : []);
const leerJson = (ruta) => {
  try {
    return JSON.parse(readFileSync(ruta === "-" ? 0 : ruta, "utf8"));
  } catch (e) {
    throw Error(`No pude leer ${ruta === "-" ? "el mapa de la entrada" : ruta}: ${e.message}`);
  }
};
function carpetaNueva(ruta) {
  if (!ruta) throw Error("Falta --salida, la carpeta nueva donde dejar todo.");
  try {
    mkdirSync(dirname(resolve(ruta)), { recursive: true });
    mkdirSync(resolve(ruta));
  } catch (e) {
    throw Error(e.code === "EEXIST" ? `La carpeta ${ruta} ya existe. Elige una nueva para no pisar nada.` : e.message);
  }
  return resolve(ruta);
}
async function deACuatro(cosas, hacer) {
  const cola = [...cosas.entries()];
  await Promise.all(Array.from({ length: 4 }, async () => {
    for (let c = cola.shift(); c; c = cola.shift()) await hacer(c[1], c[0]);
  }));
}
function elegir(bordes, pedidos) {
  if (pedidos.includes("todos")) return bordes;
  return pedidos.map((id) => bordes.find((b) => b.id === id) ?? (() => { throw Error(`No hay un corte ${id}. Van de 1.inicio a ${bordes.at(-1).id}.`); })());
}

function leerTramos(op) {
  if (Boolean(op.tramos) === Boolean(op.mapa)) throw Error("Dime qué se conserva con --tramos o con --mapa, uno de los dos.");
  const crudos = op.mapa ? leerJson(op.mapa) : lista(op.tramos).map((t) => {
    const m = /^(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)$/.exec(t);
    if (!m) throw Error(`--tramos: «${t}» no es un tramo. Van así, con punto decimal: 1.2-3,5-9.`);
    return { desde: +m[1], hasta: +m[2] };
  });
  if (!Array.isArray(crudos) || !crudos.length) throw Error("El mapa tiene que ser una lista de tramos.");
  const base = op.mapa && op.mapa !== "-" ? dirname(resolve(op.mapa)) : process.cwd();
  let [en, antes] = [0, 0];
  return crudos.map((t, i) => {
    if (!(t.desde >= 0) || !(t.hasta > t.desde)) throw Error(`El tramo ${i + 1} no tiene «desde» y «hasta» en segundos, o termina antes de empezar.`);
    const fuente = t.fuente ? resolve(base, t.fuente) : op.fuente && resolve(op.fuente);
    if (!fuente) throw Error(`No sé de qué grabación sale el tramo ${i + 1}: usa --fuente. Sin la grabación original no se puede comparar.`);
    if (!statSync(fuente, { throwIfNoEntry: false })?.isFile()) throw Error(`No encuentro la grabación ${fuente}. Sin ella no se puede comparar.`);
    const palabras = t.palabras ? resolve(base, t.palabras) : op.palabras ? resolve(op.palabras) : null;
    if (t.en < antes) throw Error(`El tramo ${i + 1} entra en el segundo ${t.en} del montaje, antes que el anterior. El mapa va en el orden del montaje.`);
    const tramo = { n: i + 1, fuente, pista: t.pista ?? Number(op.pista ?? 0), desde: t.desde, hasta: t.hasta, en: t.en ?? en, palabras };
    antes = tramo.en;
    en = tramo.en + t.hasta - t.desde;
    return tramo;
  });
}

/** Si un tramo empieza en el montaje donde termina el otro, sin un hueco en el medio. */
const juntos = (a, b) => Boolean(a && b) && b.en - (a.en + a.hasta - a.desde) <= 0.05;
/** Si además retoma la misma grabación más adelante. Entonces lo que se quitó es solo lo que hay entre los dos. */
const retoma = (a, b) => juntos(a, b) && a.fuente === b.fuente && a.pista === b.pista && b.desde >= a.hasta - 0.1;

async function bordes(op) {
  const tramos = leerTramos(op);
  const duracion = new Map();
  const pistas = new Map();
  for (const f of new Set(tramos.map((t) => t.fuente))) {
    const { format, streams } = JSON.parse(await correr("ffprobe", ["-v", "error", "-protocol_whitelist", "file", "-show_entries", "format=duration:stream=codec_type", "-of", "json", `file:${f}`]));
    pistas.set(f, streams.filter((x) => x.codec_type === "audio").length);
    duracion.set(f, Number(format.duration) || Infinity); // Lo que graba un navegador no trae duración.
  }
  for (const t of tramos) {
    const hay = pistas.get(t.fuente);
    if (!hay) throw Error(`${basename(t.fuente)} no tiene sonido.`);
    if (!(t.pista >= 0 && t.pista < hay)) throw Error(`${basename(t.fuente)} no tiene la pista de audio ${t.pista}. Se cuentan desde 0 y tiene ${hay}.`);
  }
  const textos = new Map();
  for (const f of new Set(tramos.map((t) => t.palabras).filter(Boolean))) {
    const j = leerJson(f);
    // HyperFrames escribe text, start y end. Los archivos hechos a mano, texto o palabra, inicio y fin.
    const palabras = (Array.isArray(j) ? j : j.words ?? j.palabras)?.map((p) => ({ text: p.text ?? p.texto ?? p.palabra, start: p.start ?? p.inicio, end: p.end ?? p.fin }));
    if (!palabras?.every((p) => typeof p.text === "string" && p.end >= p.start)) throw Error(`${f} no trae una lista de {text, start, end} o {texto, inicio, fin}.`);
    if (palabras.at(-1)?.end > 10 * Math.max(...tramos.filter((t) => t.palabras === f).map((t) => duracion.get(t.fuente)))) throw Error(`Los tiempos de ${f} parecen milisegundos y van en segundos.`);
    textos.set(f, palabras);
  }
  const todos = tramos.flatMap((t) => ["inicio", "fin"].map((lado) => {
    if (t.hasta > duracion.get(t.fuente) + 0.05) throw Error(`El tramo ${t.n} termina en ${t.hasta} s y la grabación dura ${s2(duracion.get(t.fuente))} s.`);
    const fuente_s = lado === "fin" ? t.hasta : t.desde;
    return { id: `${t.n}.${lado}`, tramo: t.n, lado, fuente_s, montaje_s: r3(lado === "fin" ? t.en + t.hasta - t.desde : t.en) };
  }));
  const pedidos = elegir(todos, lista(op.ver));
  const final = op.final && resolve(op.final);
  if (final && !statSync(final, { throwIfNoEntry: false })?.isFile()) throw Error(`No encuentro ${op.final}.`);
  const salida = carpetaNueva(op.salida);

  await deACuatro(todos, async (b) => {
    const t = tramos[b.tramo - 1];
    // Lo que se quitó llega hasta el tramo con el que se une o, si el montaje salta a otra cosa, hasta la punta del archivo.
    const [previo, siguiente] = [tramos[t.n - 2], tramos[t.n]].map((v, i) => (v && (i ? retoma(t, v) : retoma(v, t)) ? v : null));
    const tope = b.lado === "fin" ? (siguiente?.desde ?? duracion.get(t.fuente)) - t.hasta : t.desde - (previo?.hasta ?? 0);
    const x = await sonido(t.fuente, t.pista, b.fuente_s - VECINOS - 0.1, b.fuente_s + VECINOS + 0.1);
    const centro = Math.round((VECINOS + 0.1) * HZ);
    const m = medirBorde(x, centro, b.lado, tope);
    b.quitado_s = r3(Math.max(0, tope));
    b.silencio_dentro_s = m.silencio_dentro_s;
    b.silencio_fuera_s = m.silencio_fuera_s;
    if (final) b.parecido_montaje = (await llega(final, b.montaje_s)) ? await parecido(t, b, final) : null; // null: el video termina antes
    b.suena = null;
    if (m.suena) {
      const [a, z] = [m.suena.a_s, m.suena.a_s + m.suena.dura_s];
      const [desde_s, hasta_s] = b.lado === "fin" ? [b.fuente_s + a, b.fuente_s + z] : [b.fuente_s - z, b.fuente_s - a];
      b.suena = { desde_s: r3(desde_s), hasta_s: r3(hasta_s), a_s: a, hasta_el_limite: m.suena.hasta_el_limite };
    }
    const palabras = textos.get(t.palabras) ?? [];
    if (palabras.length) {
      const dentro = palabras.find((p) => p.start + 0.02 < b.fuente_s && p.end - 0.02 > b.fuente_s);
      const junto = [palabras.findLast((p) => p.end - 0.02 <= b.fuente_s), palabras.find((p) => p.start + 0.02 >= b.fuente_s)];
      b.estimado = dentro ? `dentro de «${dentro.text}»` : `entre «${junto[0]?.text ?? ""}» y «${junto[1]?.text ?? ""}»`;
    }
    b.estado = b.quitado_s < 0.005 ? "seguido" : b.suena ? "revisar" : m.fondo_alto ? "fondo alto" : "sin aviso";
    if (b.suena || pedidos.includes(b)) {
      b.imagen = `${b.id.replace(".", "-")}.png`;
      await dibujar(b, x, centro, [previo, t, siguiente].filter(Boolean), palabras, join(salida, b.imagen));
    }
  });

  const informe = {
    herramienta: "voz", version: 1,
    que_es: "Mide si vuelve a sonar algo del lado que se quitó. No sabe qué es ese sonido ni cambia ningún corte. Las palabras son una estimación del transcriptor. parecido_montaje va de 0 a 1, o es null si el video termina antes.",
    tramos: tramos.map((t) => ({ ...t, fuente: relative(salida, t.fuente), palabras: t.palabras && relative(salida, t.palabras) })),
    bordes: todos,
  };
  writeFileSync(join(salida, "voz.json"), `${JSON.stringify(informe, null, 2)}\n`);

  const dudosos = todos.filter((b) => b.estado === "revisar");
  const altos = todos.filter((b) => b.estado === "fondo alto");
  const faltan = final ? todos.filter((b) => b.parecido_montaje === null) : [];
  const ajenos = final ? todos.filter((b) => b.parecido_montaje !== null && b.parecido_montaje < 0.3) : [];
  console.log(`${todos.length} cortes medidos, ${dudosos.length} para revisar${altos.length ? `, ${altos.length} con fondo alto` : ""}. Informe: ${join(op.salida, "voz.json")}`);
  for (const b of todos) {
    const callado = b.silencio_dentro_s + b.silencio_fuera_s; // Se deja de medir al llegar a PAUSA.
    const donde = `${b.id.padEnd(9)} ${b.lado === "fin" ? "sale " : "entra"} ${s2(b.fuente_s)} (montaje ${s2(b.montaje_s)})`;
    const que = b.estado === "seguido" ? "de ese lado no se quitó nada"
      : b.suena ? `REVISAR: fuera suena de ${s2(b.suena.desde_s)} a ${s2(b.suena.hasta_s)}, a ${s2(b.suena.a_s)} s del corte${b.suena.hasta_el_limite ? ", hasta donde se quitó" : ""}.${b.estimado ? ` Cae ${b.estimado}, según el transcriptor.` : ""}`
      : b.estado === "fondo alto" ? "fondo alto: no se distingue si suena algo fuera"
      : `sin aviso, ${callado < PAUSA - 0.001 ? "" : "al menos "}${s2(callado)} s callados alrededor`;
    console.log(`${donde}  ${que}${b.imagen ? ` ${join(op.salida, b.imagen)}` : ""}`);
  }
  if (faltan.length) console.log(`OJO: el sonido de ${op.final} termina antes de ${faltan.map((b) => `${b.id} (${s2(b.montaje_s)})`).join(", ")}. Le falta un pedazo o el mapa es de otra versión.`);
  if (ajenos.length) console.log(`OJO: en ${op.final} no suena igual ${ajenos.map((b) => b.id).join(", ")}. ¿El mapa es de esa versión, a velocidad normal? Si no, esto no vale para ese video.`);
  if (altos.length) console.log("Fondo alto: hay música, ruido u otra voz. Mide sobre la voz sola, si la tienes, o prepara esos cortes para escuchar con muestras.");
  if (dudosos.length) console.log("Un aviso no es un error. Abre su imagen: si lo de fuera es de la palabra que querías, prueba otro corte; si no, anota por qué lo descartas.");
  avisarInvertidos();
}
const avisarInvertidos = () => {
  for (const f of invertidos) console.log(`OJO: en ${basename(f)} los dos canales se anulan al sumarlos. Usé el más fuerte. En un teléfono esa voz puede no oírse: invierte uno antes de exportar.`);
};

function wav(x, hz) {
  const pico = x.reduce((m, v) => Math.max(m, Math.abs(v)), 1e-6);
  const b = Buffer.alloc(44 + x.length * 2);
  b.write("RIFF", 0), b.writeUInt32LE(36 + x.length * 2, 4), b.write("WAVEfmt ", 8), b.writeUInt32LE(16, 16), b.writeUInt16LE(1, 20), b.writeUInt16LE(1, 22);
  b.writeUInt32LE(hz, 24), b.writeUInt32LE(hz * 2, 28), b.writeUInt16LE(2, 32), b.writeUInt16LE(16, 34), b.write("data", 36), b.writeUInt32LE(x.length * 2, 40);
  // Los dos audios suenan igual de alto, para comparar palabras y no volumen.
  x.forEach((v, i) => b.writeInt16LE(Math.round((v / pico) * 0.8 * 32767), 44 + i * 2));
  return b;
}

async function muestras(op) {
  if (!op.informe) throw Error("Falta --informe, el voz.json que dejó bordes.");
  const informe = leerJson(op.informe);
  const base = dirname(resolve(op.informe));
  const contexto = Number(op.contexto ?? 1.5);
  if (!(contexto >= 0.3 && contexto <= 10)) throw Error("--contexto va en segundos, entre 0.3 y 10.");
  const { tramos } = informe;
  const elegidos = op.solo ? elegir(informe.bordes, lista(op.solo)) : informe.bordes.filter((b) => ["revisar", "fondo alto"].includes(b.estado));
  if (!elegidos.length) return console.log("Ningún corte tiene aviso. Si dudas de alguno, pídelo con --solo 1.fin, o todos con --solo todos.");
  if (op.final) {
    if (!statSync(op.final, { throwIfNoEntry: false })?.isFile()) throw Error(`No encuentro ${op.final}.`);
    const ultimo = Math.max(...elegidos.map((b) => b.montaje_s));
    if (!(await llega(resolve(op.final), ultimo))) throw Error(`El sonido de ${op.final} termina antes del segundo ${s2(ultimo)}, donde el mapa pone un corte. Le falta un pedazo o el mapa es de otra versión.`);
  }
  const salida = carpetaNueva(op.salida);
  const hz = 48000;
  const grabado = (t, desde, hasta) => sonido(resolve(base, t.fuente), t.pista, desde, hasta, hz);
  const total = Math.max(...tramos.map((t) => t.en + t.hasta - t.desde));
  // El montaje entre dos segundos, puesto otra vez desde la grabación, con sus huecos.
  const armado = async (desde, hasta) => {
    const x = new Float32Array(Math.round((hasta - desde) * hz));
    for (const t of tramos) {
      const [a, b] = [Math.max(desde, t.en), Math.min(hasta, t.en + t.hasta - t.desde)];
      if (b <= a) continue;
      const donde = Math.round((a - desde) * hz);
      (await grabado(t, t.desde + a - t.en, t.desde + b - t.en)).forEach((v, i) => { if (donde + i < x.length) x[donde + i] += v; });
    }
    return x;
  };

  // La salida de un tramo y la entrada del que le sigue se oyen juntas: van en una sola muestra.
  const uniones = new Map();
  for (const b of elegidos.toSorted((p, q) => p.montaje_s - q.montaje_s || p.tramo - q.tramo)) {
    const clave = b.lado === "inicio" && juntos(tramos[b.tramo - 2], tramos[b.tramo - 1]) ? b.tramo - 1 : b.lado === "fin" ? b.tramo : `antes de ${b.tramo}`;
    uniones.set(clave, [...(uniones.get(clave) ?? []), b]);
  }
  const hechas = [];
  await deACuatro([...uniones.values()], async (bordes, i) => {
    const n = String(i + 1).padStart(2, "0");
    const marca = bordes[0].montaje_s;
    const [desde, hasta] = [Math.max(0, marca - contexto), Math.min(total, marca + contexto)];
    const quedo = op.final ? await sonido(resolve(op.final), 0, desde, hasta, hz) : await armado(desde, hasta);
    // Si lo quitado es corto, «cómo era» es un solo audio con todo. Si no, uno por lado.
    const [a, z] = bordes.map((b) => ({ s: b.fuente_s, t: tramos[b.tramo - 1] }));
    const seguido = z && retoma(a.t, z.t) && z.s - a.s <= 2 * contexto;
    const trozos = seguido ? [[a.t, a.s, z.s]] : [a, z].filter(Boolean).map((e) => [e.t, e.s, e.s]);
    const era = await Promise.all(trozos.map(([t, p, q]) => grabado(t, Math.max(0, p - contexto), q + contexto)));
    hechas[i] = { cortes: bordes.map((b) => b.id), montaje_s: marca, quedo: `${n}-quedo.wav`, era: era.map((_, k) => `${n}-era${k ? "-2" : ""}.wav`) };
    writeFileSync(join(salida, hechas[i].quedo), wav(quedo, hz));
    era.forEach((x, k) => writeFileSync(join(salida, hechas[i].era[k]), wav(x, hz)));
  });
  writeFileSync(join(salida, "muestras.json"), `${JSON.stringify(hechas, null, 2)}\n`);
  const audio = (titulo, archivo) => `<p>${titulo}</p><audio controls src="${archivo}"></audio>`;
  const eras = (h) => (h.era.length === 1 ? audio("Cómo era", h.era[0]) : audio("Cómo era, antes de la unión", h.era[0]) + audio("Cómo era, después de la unión", h.era[1]));
  writeFileSync(join(salida, "escuchar.html"), `<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Escuchar los cortes</title>
<style>body{font:18px/1.5 system-ui,sans-serif;max-width:640px;margin:32px auto;padding:0 20px;color:#16263e;background:#f7f7f3}section{padding:20px 0;margin-top:20px;border-top:1px solid #d5d8d3}h2{font-size:20px;margin:0 0 8px}audio{width:100%}p{margin:8px 0 4px}</style>
<h1>Escuchar los cortes</h1>
<p>En «Cómo quedó», ¿se oyen enteras todas las palabras? «Cómo era» es la grabación sin cortar y puede traer palabras que se quitaron a propósito.</p>
<p>Contesta en el chat con el número y «sí», «no» o «no sé».</p>
${hechas.map((h, i) => `<section><h2>${i + 1} · segundo ${s2(h.montaje_s).replace(".", ",")} del video</h2>${audio("Cómo quedó", h.quedo)}${eras(h)}</section>`).join("\n")}
</html>
`);
  console.log(`${hechas.length} ${hechas.length === 1 ? "unión" : "uniones"} para escuchar. Página: ${join(op.salida, "escuchar.html")}`);
  hechas.forEach((h, i) => console.log(`${i + 1}  ${h.cortes.join(" y ")}, segundo ${s2(h.montaje_s)} del montaje  ${[h.quedo, ...h.era].join("  ")}`));
  console.log("Falta escucharlos. «Cómo era» incluye lo que se quitó. Al preguntar, no digas qué esperas oír.");
  avisarInvertidos();
}

if (import.meta.main ?? process.argv[1] === import.meta.filename) {
  const texto = { type: "string" };
  try {
    const { values: op, positionals: [orden, ...sobra] } = parseArgs({
      allowPositionals: true,
      options: { fuente: texto, tramos: texto, mapa: texto, palabras: texto, pista: texto, ver: texto, salida: texto, informe: texto, final: texto, solo: texto, contexto: texto, help: { type: "boolean", short: "h" } },
    });
    if (op.help || !orden) console.log(AYUDA);
    else if (sobra.length || !["bordes", "muestras"].includes(orden)) throw Error("Las órdenes son bordes y muestras. Mira --help.");
    else await (orden === "bordes" ? bordes(op) : muestras(op));
  } catch (e) {
    console.error(`ERROR: ${e.message}`);
    process.exitCode = 1;
  }
}
