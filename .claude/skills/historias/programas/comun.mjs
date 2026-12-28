// Lo que comparten los programas: leer un día, su material y la carpeta de su marca.
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

export const SKILL = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const MARCAS = resolve(process.env.MARCAS ?? join(SKILL, '../marcas'));

export const leer = (a) => JSON.parse(readFileSync(a, 'utf8'));
export const leerSi = (a, vacio) => existsSync(a) ? leer(a) : vacio;
export const extension = (parte) => parte.tipo === 'video' ? 'mp4' : 'jpg';
export const esClip = (parte) => Boolean(parte.diseno?.tomas);
export const diasDe = (lista) => lista.flatMap((c) => existsSync(join(c, 'pieza.json')) ? [c]
  : readdirSync(c).filter((d) => existsSync(join(c, d, 'pieza.json'))).sort().map((d) => join(c, d)));

const trozo = (archivo, tipo) => readFileSync(archivo, 'utf8').match(new RegExp('```' + tipo + '\\n([\\s\\S]*?)\\n```'))?.[1];

// Todo lo de una cuenta sale de su carpeta: marca.md (común a todos los formatos) e historias.md (este formato).
export function marcaDe(cuenta) {
  const carpeta = join(MARCAS, String(cuenta)), ficha = join(carpeta, 'marca.md'), guia = join(carpeta, 'historias.md');
  if (!cuenta || !/^[a-z0-9-]+$/.test(cuenta) || !existsSync(ficha)) throw new Error(`No hay carpeta de marca para la cuenta «${cuenta}».`);
  if (!existsSync(guia)) throw new Error(`A la marca «${cuenta}» le falta historias.md.`);
  if (!trozo(ficha, 'json')) throw new Error(`A la marca «${cuenta}» le falta el bloque de datos en marca.md.`);
  const marca = JSON.parse(trozo(ficha, 'json'));
  const absolutas = (css) => css.replace(/url\((?!["']?(?:data|file|https?):)["']?([^"')]+)["']?\)/g, (_, r) => `url("${pathToFileURL(join(carpeta, r)).href}")`);
  const letras = Object.entries(leerSi(join(carpeta, 'letras/letras.json'), {})).flatMap(([familia, lista]) => lista.map((l) =>
    `@font-face{font-family:"${familia}";src:url(letras/${l.archivo});font-weight:${l.peso};font-style:${l.estilo}}`)).join('');
  const familia = (x) => `"${marca.letras[x]}","${marca.si_falta_la_letra?.[marca.letras[x]] ?? 'sans-serif'}"`;
  const fondos = Object.entries(marca.papeles).map(([n, p]) => `.${n}{${Object.entries(p).map(([k, v]) => `--${k}:${v}`).join(';')}}`).join('');
  return { ...marca, carpeta,
    css: absolutas(`${letras}:root{--titular:${familia('titular')};--letra:${familia('texto')};--enfasis:${familia('enfasis')}}${fondos}.titular{${marca.css?.h1 ?? ''}}.titular em{color:var(--acento);${marca.css?.['h1 b'] ?? 'font-weight:700'}}${trozo(guia, 'css') ?? ''}`) };
}

// Dónde está un archivo del día o de la marca.
export const archivoDe = (dia, ruta, marca) => ruta.startsWith('marca:') ? join(marca.carpeta, ruta.slice(6)) : join(dia, ruta);
