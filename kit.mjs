#!/usr/bin/env node
// El mando del kit: un solo comando para todo, igual en Windows, Mac y Linux. Se ejecuta desde esta carpeta.
import { spawnSync } from "node:child_process";
import { existsSync, readdirSync, realpathSync } from "node:fs";
import { homedir } from "node:os";
import { delimiter, dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

export const RAIZ = dirname(fileURLToPath(import.meta.url));
export const FUERA = join(homedir(), ".kit-pedro"); // FFmpeg, uv y el modelo del recorte: lo que se baja una vez y no es de ningún proyecto
const windows = process.platform === "win32", exe = windows ? ".exe" : "";
export const PYTHON = join(RAIZ, ".venv", windows ? "Scripts" : "bin", `python${exe}`);
const habilidades = join(RAIZ, ".claude", "skills"), pedro = join(RAIZ, "herramientas", "pedro"), estilos = join(RAIZ, "estilos", "propios");

const AYUDA = `Uso: node kit.mjs ORDEN …

  instalar                        lo deja todo listo. Se puede repetir: salta lo que ya está
  revisar                         dice qué hay instalado y qué falta

  carrusel ORDEN …                carruseles de Pedro y de Escala. Sin nada más, explica sus órdenes
  miniatura ORDEN …               miniaturas y títulos de YouTube
  historias armar|comprobar|voz … historias de Instagram

  preparar VIDEO TRAMO … --en CARPETA   saca los trozos de un vídeo y escucha lo que se dice en cada uno
  escuchar ARCHIVO [SALIDA]             lo que se dice en un vídeo: por palabras (.json) o por minutos (.txt)
  estilos                               los estilos de reel que tienen programa
  estilo NOMBRE CARPETA                 monta el clip de esa carpeta con ese estilo y lo comprueba
  serie-y-cierre CARPETA                pone o cambia el rótulo de una serie y la tarjeta que lleva a un vídeo largo
  voz bordes|muestras …                 mide si un corte de voz se come una sílaba
  cara …                                mide la cara, o pone los textos y comprueba que nada la toque
  recortar …                            separa a la persona del fondo
  mezclar …                             pone la música debajo de la voz

  ffmpeg | ffprobe | hyperframes …      los programas que usa el kit, aunque no estén instalados en el ordenador
  PROGRAMA.py | PROGRAMA.mjs …          ejecuta un programa, tuyo o de herramientas/, con las librerías del kit`;

const prueba = (bin, ...args) => spawnSync(bin, args, { encoding: "utf8", maxBuffer: 1e8, windowsHide: true });
/** Un FFmpeg sirve si sabe escribir los textos (`ass`) y codificar. El de Homebrew, por ejemplo, ya no trae los textos. */
export function sirve(carpeta) {
  const f = prueba(join(carpeta, `ffmpeg${exe}`), "-hide_banner", "-filters"), c = prueba(join(carpeta, `ffmpeg${exe}`), "-hide_banner", "-encoders");
  return prueba(join(carpeta, `ffprobe${exe}`), "-version").status === 0 && / ass /.test(f.stdout ?? "") && / loudnorm /.test(f.stdout) && / libx264 /.test(c.stdout ?? "") && / libwebp /.test(c.stdout);
}
export function carpetaDeFFmpeg() {
  const lista = [join(FUERA, "ffmpeg"), ...(process.env.PATH ?? "").split(delimiter), "/opt/homebrew/opt/ffmpeg-full/bin", "/usr/local/opt/ffmpeg-full/bin"];
  return lista.find((d) => d && existsSync(join(d, `ffmpeg${exe}`)) && sirve(d));
}
/** El navegador invisible que baja el kit para montar vídeo. Sirve también para láminas, historias y miniaturas. */
export function navegador() {
  const base = join(homedir(), ".cache", "hyperframes", "chrome", "chrome-headless-shell"), nombre = `chrome-headless-shell${exe}`;
  if (existsSync(base)) for (const v of readdirSync(base).sort().reverse()) for (const d of readdirSync(join(base, v))) if (existsSync(join(base, v, d, nombre))) return join(base, v, d, nombre);
  const r = prueba(process.execPath, join(RAIZ, "node_modules", "hyperframes", "bin", "hyperframes.mjs"), "browser", "path");
  return r.status === 0 ? r.stdout.trim().split("\n").pop() : undefined;
}
export function entorno() {
  const ff = carpetaDeFFmpeg(), chrome = navegador();
  return { ...process.env, PATH: [ff, process.env.PATH].filter(Boolean).join(delimiter), PYTHONUTF8: "1", PYTHONDONTWRITEBYTECODE: "1", HYPERFRAMES_NO_UPDATE_CHECK: "1", HYPERFRAMES_NO_TELEMETRY: "1", DO_NOT_TRACK: "1",
    KIT_RAIZ: RAIZ, KIT_FUERA: FUERA, KIT_NODE: process.execPath, ...(chrome && { CARRUSELES_CHROMIUM: chrome, CHROMIUM: chrome }) };
}
const conPrograma = () => existsSync(estilos) ? readdirSync(estilos).filter((d) => existsSync(join(estilos, d, "base", "armar.py"))) : [];

function correr(bin, args) {
  const r = spawnSync(bin, args, { stdio: "inherit", env: entorno() });
  if (r.error) console.error(r.error.message);
  process.exit(r.status ?? 1);
}
const python = (...args) => existsSync(PYTHON) ? correr(PYTHON, args) : fallar("Falta instalar el kit: node kit.mjs instalar");
const node = (...args) => correr(process.execPath, args);
function fallar(m) { console.error(m); process.exit(1); }

const mismo = (r) => (windows ? realpathSync(r).toLowerCase() : realpathSync(r));
if (process.argv[1] && mismo(process.argv[1]) === mismo(fileURLToPath(import.meta.url))) {
  const [orden, ...a] = process.argv.slice(2);
  if (orden === "instalar" || orden === "revisar") node(join(pedro, "instalar.mjs"), orden, ...a);
  else if (orden === "carrusel") python(join(habilidades, "carruseles", "motor", "carrusel.py"), ...(a.length ? a : ["--help"]));
  else if (orden === "miniatura") python(join(habilidades, "miniaturas", "motor", "miniatura.py"), ...a);
  else if (orden === "historias") ["armar", "comprobar", "voz"].includes(a[0]) ? node(join(habilidades, "historias", "programas", `${a[0]}.mjs`), ...a.slice(1)) : fallar("Las órdenes de historias son armar, comprobar y voz.");
  else if (["preparar", "escuchar", "cara", "recortar", "mezclar", "serie-y-cierre"].includes(orden)) python(join(pedro, `${orden}.py`), ...a);
  else if (orden === "voz") node(join(RAIZ, "herramientas", "voz.mjs"), ...(a.length ? a : ["--help"]));
  else if (orden === "estilos") console.log(conPrograma().join("\n"));
  else if (orden === "estilo") conPrograma().includes(a[0]) && a[1] ? python(join(estilos, a[0], "base", "armar.py"), ...a.slice(1)) : fallar(`Va así: node kit.mjs estilo NOMBRE CARPETA. Los que tienen programa: ${conPrograma().join(", ")}`);
  else if (orden === "hyperframes") node(join(RAIZ, "node_modules", "hyperframes", "bin", "hyperframes.mjs"), ...a);
  else if (orden === "ffmpeg" || orden === "ffprobe") correr(join(carpetaDeFFmpeg() ?? fallar("Falta FFmpeg: node kit.mjs instalar"), `${orden}${exe}`), a);
  else if (orden?.endsWith(".py") && existsSync(orden)) python(orden, ...a);
  else if (orden?.endsWith(".mjs") && existsSync(orden)) node(orden, ...a);
  else { console.log(AYUDA); process.exit(orden && orden !== "--help" ? 1 : 0); }
}
