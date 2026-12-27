#!/usr/bin/env node
// Arma las pantallas de uno o varios días a partir de su pieza.json.
//   node armar.mjs semana/1-lunes [otro día…] [--reservados ARCHIVO]     o la carpeta de la semana entera
// Primero comprueba los permisos: sin permiso no dibuja nada. Una versión nueva copia lo que no cambió, byte por byte, y arma solo lo que cambió.
import { copyFileSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { tmpdir } from 'node:os';
import { basename, join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { diasDe, encargo, esClip, extension, leer, leerSi, materialDe, semanaDe } from './comun.mjs';
import { ALTO, ANCHO, CUADROS, abrirNavegador, correr } from './navegador.mjs';
import { permisos } from './permisos.mjs';

const SONIDO = ['-c:a', 'aac', '-b:a', '128k', '-ar', '48000', '-ac', '2'];
const IMAGEN = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-maxrate', '20M', '-bufsize', '30M', '-r', String(CUADROS), '-pix_fmt', 'yuv420p',
  '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-movflags', '+faststart'];
const A_BT709 = 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p';

export const huella = (archivo) => createHash('sha256').update(readFileSync(archivo)).digest('hex');
const igual = (a, b) => JSON.stringify(a) === JSON.stringify(b);
// El marco es de toda la pantalla, salvo que una toma traiga el suyo; `null` es pantalla completa.
export const marcoDe = (parte, toma) => toma.marco === undefined ? parte.diseno.marco : toma.marco;
// Dos tomas seguidas del mismo archivo, sin nada en medio, son un solo sonido con cambio de cámara.
export const seguidas = (a, b) => a && b && a.archivo === b.archivo && Math.abs(b.desde - a.hasta) < .001;

// El recorte de una toma, en píxeles del original. `x` es el centro del encuadre, de 0 a 1; `recorte` es [izquierda, arriba, ancho], también de 0 a 1.
export async function filtroDeToma(archivo, toma, marco) {
  const { sale } = await correr('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', archivo]);
  const [w, h] = String(sale).trim().split(',').map(Number), m = marco ?? { x: 0, y: 0, ancho: ANCHO, alto: ALTO }, par = (n) => 2 * Math.round(n / 2);
  let cw = par(h * m.ancho / m.alto), ch = h, cx, cy = 0;
  if (toma.recorte) { cw = par(toma.recorte[2] * w); ch = par(cw * m.alto / m.ancho); cx = par(toma.recorte[0] * w); cy = par(toma.recorte[1] * h); }
  else cx = par((toma.x ?? .5) * w - cw / 2);
  if (cx < 0 || cy < 0 || cx + cw > w || cy + ch > h) throw new Error(`El recorte se sale del original en ${basename(archivo)}: ${cw}×${ch} desde ${cx},${cy} en ${w}×${h}`);
  return `crop=${cw}:${ch}:${cx}:${cy},scale=${m.ancho}:${m.alto}:flags=lanczos,setsar=1,fps=${CUADROS}` + (marco ? `,pad=${ANCHO}:${ALTO}:${m.x}:${m.y}` : '') + ',format=yuv420p';
}

// Lo que cada línea de subtítulo ocupa, en segundos del archivo. La primera ya está en el cuadro 0, que es lo que se ve quieto. No toca la lista de pieza.json.
export function lineas(toma) {
  const d = toma.dice?.length ? toma.dice : [[toma.desde, '']], todas = d[0][0] > toma.desde + .5 ? [[toma.desde, ''], ...d] : [[toma.desde, d[0][1]], ...d.slice(1)];
  return todas.map(([desde, dice], k) => ({ desde: Math.max(desde, toma.desde), hasta: todas[k + 1]?.[0] ?? toma.hasta, dice }));
}

export const opcionesDe = (dia, parte, marca) => ({ base: pathToFileURL(resolve(dia)).href,
  foto: parte.diseno.foto && pathToFileURL(resolve(materialDe(dia, parte.diseno.foto, marca).archivo)).href });

async function armarImagen(pagina, parte, opciones, destino) {
  await pagina.pintar(parte, opciones);
  writeFileSync(destino, await pagina.foto({ formato: 'jpeg', calidad: 95 }));
}

async function armarMovimiento(pagina, parte, opciones, destino) {
  const dura = parte.dura ?? 5;
  const mueve = await pagina.pintar(parte, { ...opciones, segundo: 0 });
  const cuadros = Math.min(Math.ceil(mueve * CUADROS) + 1, dura * CUADROS);
  await correr('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(CUADROS), '-c:v', 'png', '-i', '-', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo',
    '-vf', `tpad=stop_mode=clone:stop_duration=${dura},${A_BT709}`, '-t', String(dura), ...IMAGEN, ...SONIDO, destino],
  async (entrada) => {
    for (let i = 0; i < cuadros; i++) {
      await pagina.evaluar(`tiempo(${i / CUADROS})`);
      if (!entrada.write(await pagina.foto())) await new Promise((r) => entrada.once('drain', r));
    }
    entrada.end();
  });
}

async function armarClip(pagina, parte, dia, marca, opciones, destino, temporal) {
  const { tomas } = parte.diseno, archivo = (t) => materialDe(dia, t.archivo, marca).archivo;
  const entradas = [], filtros = [], capas = [], voces = [];
  let inicio = 0;
  for (const [i, toma] of tomas.entries()) {
    entradas.push('-ss', String(toma.desde), '-t', String(toma.hasta - toma.desde), '-i', archivo(toma));
    filtros.push(`[${i}:v]${await filtroDeToma(archivo(toma), toma, marcoDe(parte, toma))}[v${i}]`);
    for (const l of lineas(toma)) capas.push({ toma, dice: l.dice, de: inicio + l.desde - toma.desde, a: inicio + l.hasta - toma.desde });
    if (seguidas(tomas[i - 1], toma)) voces.at(-1).hasta = toma.hasta; else voces.push({ archivo: archivo(toma), desde: toma.desde, hasta: toma.hasta });
    inicio += toma.hasta - toma.desde;
  }
  // El sonido va aparte de la imagen: un cambio de cámara no lo corta. Los fundidos son mínimos, porque el corte ya cae en un silencio.
  for (const [k, v] of voces.entries()) {
    const largo = v.hasta - v.desde;
    entradas.push('-ss', String(v.desde), '-t', String(largo), '-i', v.archivo);
    filtros.push(`[${tomas.length + k}:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.015,afade=t=out:st=${(largo - .025).toFixed(3)}:d=0.025[a${k}]`);
  }
  const union = [`${tomas.map((_, i) => `[v${i}]`).join('')}concat=n=${tomas.length}:v=1:a=0[v]`, `${voces.map((_, k) => `[a${k}]`).join('')}concat=n=${voces.length}:v=0:a=1[a]`];
  // Primero se mide el volumen y después se lleva a −14 LUFS sin deformar la voz.
  const medida = await correr('ffmpeg', ['-hide_banner', ...entradas, '-filter_complex', [...filtros, ...union, '[v]nullsink', '[a]loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json[b]'].join(';'), '-map', '[b]', '-f', 'null', '-']);
  const m = JSON.parse(medida.error.slice(medida.error.lastIndexOf('{'), medida.error.lastIndexOf('}') + 1));
  let ultima = '[v]';
  const sobre = [], primera = tomas.length + voces.length;
  for (const [k, c] of capas.entries()) {
    const png = join(temporal, `capa-${parte.n}-${k}.png`);
    await pagina.pintar(parte, { ...opciones, dice: c.dice, toma: c.toma });
    writeFileSync(png, await pagina.foto({ transparente: true }));
    entradas.push('-i', png);
    sobre.push(`${ultima}[${primera + k}:v]overlay=enable='gte(t,${c.de.toFixed(3)})*lt(t,${c.a.toFixed(3)})'[c${k}]`);
    ultima = `[c${k}]`;
  }
  await correr('ffmpeg', ['-v', 'error', '-y', ...entradas, '-filter_complex', [...filtros, ...union, ...sobre, `${ultima}${A_BT709}[f]`,
    `[a]loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=${m.input_i}:measured_TP=${m.input_tp}:measured_LRA=${m.input_lra}:measured_thresh=${m.input_thresh}:offset=${m.target_offset}:linear=true,aresample=48000[s]`].join(';'),
  '-map', '[f]', '-map', '[s]', '-t', inicio.toFixed(3), ...IMAGEN, ...SONIDO, destino]);
}

// Todas las pantallas del día en una sola imagen, una por fila. La primera columna es el cuadro 0: lo que se ve antes de que nada se mueva.
async function tira(pieza, destino) {
  const filas = await Promise.all(pieza.partes.map(async (q, i) => {
    const archivo = join(destino, `${q.n}.${extension(q)}`), fila = join(destino, `.fila-${i}.png`);
    if (q.tipo !== 'video') await correr('ffmpeg', ['-v', 'error', '-y', '-i', archivo, '-vf', 'scale=270:480,pad=1620:480', '-frames:v', '1', fila]);
    else {
      const cuantos = Number(String((await correr('ffprobe', ['-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', archivo])).sale));
      const cuales = [0, 1, 2, 3, 4, 5].map((k) => `eq(n\\,${Math.round(k * (cuantos - 1) / 5)})`).join('+');
      await correr('ffmpeg', ['-v', 'error', '-y', '-i', archivo, '-vf', `select=${cuales},scale=270:480,tile=6x1`, '-frames:v', '1', '-fps_mode', 'passthrough', fila]);
    }
    return fila;
  }));
  await correr('ffmpeg', ['-v', 'error', '-y', ...filas.flatMap((f) => ['-i', f]), '-filter_complex', filas.length > 1 ? `${filas.map((_, i) => `[${i}]`).join('')}vstack=inputs=${filas.length}` : 'null', '-q:v', '3', join(destino, 'mirar.jpg')]);
  for (const f of filas) rmSync(f);
}

async function armarDia(navegador, dia, reservados) {
  const pieza = leer(join(dia, 'pieza.json')), puede = permisos(dia, pieza, semanaDe(dia), reservados), { marca } = puede;
  if (!puede.arma) { console.error(`${basename(dia)}: no se arma.`); for (const x of [...puede.frena, ...puede.espera]) console.error('  ' + x); return false; }
  const destino = join(dia, 'pantallas', `v${pieza.version}`), anterior = join(dia, 'pantallas', `v${pieza.version - 1}`);
  if (pieza.version > 1 && !existsSync(join(anterior, 'pieza.json'))) throw new Error(`${dia}: es la versión ${pieza.version} y no está la ${pieza.version - 1}. Sin ella no se sabe qué cambió.`);
  const previa = pieza.version > 1 ? leer(join(anterior, 'pieza.json')) : null, hecha = leerSi(join(destino, 'pieza.json'), null);
  if (hecha?.publicado && !igual(hecha.partes, pieza.partes)) throw new Error(`${dia}: la versión ${pieza.version} ya se publicó. Un cambio va en la ${pieza.version + 1}.`);
  mkdirSync(destino, { recursive: true });
  const temporal = mkdtempSync(join(tmpdir(), 'historias-')), pagina = await navegador.abrirPagina(), cambios = [], iguales = [];
  await pagina.ponerTema(marca.css);
  for (const parte of pieza.partes) {
    const nombre = `${parte.n}.${extension(parte)}`, archivo = join(destino, nombre), mini = join(destino, `miniatura-${parte.n}.jpg`);
    const antes = previa?.partes.find((q) => q.n === parte.n);
    if (antes && igual(antes, parte)) {
      copyFileSync(join(anterior, nombre), archivo);
      copyFileSync(join(anterior, `miniatura-${parte.n}.jpg`), mini);
      iguales.push({ n: parte.n, archivo: nombre, sha256: huella(archivo) });
      continue;
    }
    if (previa) cambios.push({ n: parte.n, antes: antes && { se_lee: antes.se_lee, se_ve: antes.se_ve, archivo: `v${pieza.version - 1}/${parte.n}.${extension(antes)}` }, despues: { se_lee: parte.se_lee, se_ve: parte.se_ve, archivo: `v${pieza.version}/${nombre}` } });
    if (process.env.TODO !== '1' && existsSync(archivo) && igual(hecha?.partes.find((q) => q.n === parte.n), parte)) continue;
    const opciones = opcionesDe(dia, parte, marca);
    if (esClip(parte)) await armarClip(pagina, parte, dia, marca, opciones, archivo, temporal);
    else if (parte.tipo === 'video') await armarMovimiento(pagina, parte, opciones, archivo);
    else await armarImagen(pagina, parte, opciones, archivo);
    const cuando = parte.portada !== undefined ? ['-ss', String(parte.portada)] : parte.tipo === 'video' && !esClip(parte) ? ['-sseof', '-0.3'] : [];
    await correr('ffmpeg', ['-v', 'error', '-y', ...cuando, '-i', archivo, '-frames:v', '1', '-vf', 'scale=540:-2', '-q:v', '3', mini]);
    console.log(`${basename(dia)}: pantalla ${parte.n} armada (${(statSync(archivo).size / 1e6).toFixed(1)} MB)`);
  }
  // Una pantalla que estaba y ya no está se anota: nadie la pierde sin enterarse.
  const quitadas = previa?.partes.filter((q) => !pieza.partes.some((x) => x.n === q.n)).map((q) => ({ n: q.n, se_lee: q.se_lee, se_ve: q.se_ve })) ?? [];
  writeFileSync(join(destino, 'pieza.json'), JSON.stringify(pieza, null, 2) + '\n');
  if (previa) writeFileSync(join(destino, 'cambios.json'), JSON.stringify({ version: pieza.version, sobre_version: pieza.version - 1, nota: pieza.nota, cambiaron: cambios, quitadas, iguales }, null, 2) + '\n');
  await tira(pieza, destino);
  await pagina.cerrar();
  rmSync(temporal, { recursive: true });
  return true;
}

if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  const { carpetas, reservados } = encargo(process.argv.slice(2)), dias = diasDe(carpetas);
  if (!dias.length) { console.error('Falta decir qué día armar: node armar.mjs CARPETA'); process.exit(2); }
  const navegador = await abrirNavegador();
  // De a dos: cada uno usa hasta 1,7 GB.
  const cola = [...dias];
  try { await Promise.all([1, 2].map(async () => { while (cola.length) if (!await armarDia(navegador, cola.shift(), reservados)) process.exitCode = 1; })); } catch (e) { console.error(e.message); process.exitCode = 1; } finally { await navegador.cerrar(); }
}
