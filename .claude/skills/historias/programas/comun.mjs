// Lo que comparten los programas: leer un día, su semana, su material y la carpeta de su marca.
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { basename, dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

export const SKILL = resolve(dirname(fileURLToPath(import.meta.url)), '..');
export const MARCAS = resolve(process.env.MARCAS ?? join(SKILL, '../marcas'));

export const leer = (a) => JSON.parse(readFileSync(a, 'utf8'));
export const leerSi = (a, vacio) => existsSync(a) ? leer(a) : vacio;
export const extension = (parte) => parte.tipo === 'video' ? 'mp4' : 'jpg';
export const esClip = (parte) => Boolean(parte.diseno?.tomas);
export const diasDe = (lista) => lista.flatMap((c) => existsSync(join(c, 'pieza.json')) ? [c]
  : readdirSync(c).filter((d) => existsSync(join(c, d, 'pieza.json'))).sort().map((d) => join(c, d)));
export const semanaDe = (dia) => leerSi(join(dirname(resolve(dia)), 'semana.json'), {});

export const aSegundos = (m) => String(m).split(':').reduce((t, x) => t * 60 + Number(x), 0);
export const aMinuto = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
export const sinTildes = (x) => String(x).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
export const palabras = (x) => sinTildes(x).replace(/(\d)[.,](?=\d{3}\b)/g, '$1').replace(/[^a-z0-9ñ%]+/g, ' ').trim().split(' ').filter(Boolean);
export const diaDe = (fecha) => sinTildes(new Date(fecha + 'T12:00:00Z').toLocaleDateString('es-ES', { weekday: 'long', timeZone: 'UTC' }));

const trozo = (archivo, tipo) => readFileSync(archivo, 'utf8').match(new RegExp('```' + tipo + '\\n([\\s\\S]*?)\\n```'))?.[1];

// Todo lo de una cuenta sale de su carpeta: marca.md (común a todos los formatos) e historias.md (este formato).
export function marcaDe(cuenta) {
  const carpeta = join(MARCAS, String(cuenta)), ficha = join(carpeta, 'marca.md'), guia = join(carpeta, 'historias.md');
  if (!cuenta || !/^[a-z0-9-]+$/.test(cuenta) || !existsSync(ficha)) return { falta: `No hay carpeta de marca para la cuenta «${cuenta}».` };
  if (!existsSync(guia)) return { falta: `A la marca «${cuenta}» le falta historias.md. No se usa la de otra.` };
  if (!trozo(ficha, 'json') || !trozo(guia, 'json')) return { falta: `A la marca «${cuenta}» le falta el bloque de datos en marca.md o en historias.md.` };
  const marca = JSON.parse(trozo(ficha, 'json')), historias = JSON.parse(trozo(guia, 'json'));
  const absolutas = (css) => css.replace(/url\((?!["']?(?:data|file|https?):)["']?([^"')]+)["']?\)/g, (_, r) => `url("${pathToFileURL(join(carpeta, r)).href}")`);
  const letras = Object.entries(leerSi(join(carpeta, 'letras/letras.json'), {})).flatMap(([familia, lista]) => lista.map((l) =>
    `@font-face{font-family:"${familia}";src:url(letras/${l.archivo});font-weight:${l.peso};font-style:${l.estilo}}`)).join('');
  const familia = (x) => `"${marca.letras[x]}","${marca.si_falta_la_letra?.[marca.letras[x]] ?? 'sans-serif'}"`;
  const fondos = Object.entries(marca.papeles).map(([n, p]) => `.${n}{${Object.entries(p).map(([k, v]) => `--${k}:${v}`).join(';')}}`).join('');
  return { ...marca, historias, carpeta,
    css: absolutas(`${letras}:root{--titular:${familia('titular')};--letra:${familia('texto')};--enfasis:${familia('enfasis')}}${fondos}.titular{${marca.css?.h1 ?? ''}}.titular em{color:var(--acento);${marca.css?.['h1 b'] ?? 'font-weight:700'}}${trozo(guia, 'css') ?? ''}`) };
}

// De quién es un archivo y con qué permiso: lo dice material.json, al lado del archivo, o fotos.json en la carpeta de la marca.
export function materialDe(dia, ruta, marca) {
  const archivo = ruta.startsWith('marca:') ? join(marca.carpeta, ruta.slice(6)) : join(dia, ruta), nombre = basename(archivo), junto = dirname(archivo);
  const ficha = leerSi(join(junto, 'material.json'), {})[nombre] ?? leerSi(join(junto, 'fotos.json'), []).find((f) => basename(f.archivo) === nombre);
  const oido = join(junto, nombre.replace(/\.\w+$/, '.palabras.json'));
  return { archivo, nombre, ficha: ficha && { que: ficha.de, ...ficha }, palabras: leerSi(oido, null) };
}

// Los mismos datos del encargo valen para armar y para comprobar: transcripciones por minuto y nombres que no se escriben (un archivo, uno por línea).
export function encargo(argumentos) {
  const saca = (k) => { const i = argumentos.indexOf(k); return i < 0 ? null : argumentos.splice(i, 2)[1]; }, donde = saca('--transcripciones'), nombres = saca('--reservados');
  return { carpetas: argumentos, reservados: nombres && readFileSync(nombres, 'utf8').split('\n').map((x) => x.trim()).filter(Boolean),
    fuentes: donde ? Object.fromEntries(readdirSync(donde).filter((f) => f.endsWith('.txt')).map((f) => [f, readFileSync(join(donde, f), 'utf8')])) : {} };
}
