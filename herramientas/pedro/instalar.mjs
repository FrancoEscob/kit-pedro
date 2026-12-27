#!/usr/bin/env node
// Instala y prueba todo el kit. Se puede repetir: salta lo que ya está. No pide contraseña ni toca nada fuera de esta carpeta, de
// ~/.kit-pedro y de la caché del usuario. Uso: node kit.mjs instalar, o node kit.mjs revisar para mirar sin tocar.
import { spawn, spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { chmodSync, createReadStream, createWriteStream, existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, renameSync, rmSync, statSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { Readable } from "node:stream";
import { pipeline } from "node:stream/promises";
import { createGunzip } from "node:zlib";
import { FUERA, PYTHON, RAIZ, carpetaDeFFmpeg, entorno, navegador } from "../../kit.mjs";

const mirar = process.argv[2] === "revisar", windows = process.platform === "win32", exe = windows ? ".exe" : "";
const AQUI = join(RAIZ, "herramientas", "pedro"), uv = join(FUERA, `uv${exe}`), persona = join(FUERA, "persona.onnx");
const huella = (f) => new Promise((ok, mal) => { const h = createHash("sha256"); createReadStream(f).on("data", (d) => h.update(d)).on("end", () => ok(h.digest("hex"))).on("error", mal); });
const texto = (f) => existsSync(f) ? readFileSync(f, "utf8") : "";

async function bajar(url, destino, { suma, descomprime } = {}) {
  mkdirSync(join(destino, ".."), { recursive: true });
  for (let vez = 1; ; vez++) {
    try {
      const r = await fetch(url);
      if (!r.ok) throw Error(`${url} respondió ${r.status}`);
      await pipeline([Readable.fromWeb(r.body), ...(descomprime ? [createGunzip()] : []), createWriteStream(`${destino}.parcial`)]);
      if (suma && (await huella(`${destino}.parcial`)) !== suma) throw Error(`La descarga de ${url} no coincide con su huella.`);
      renameSync(`${destino}.parcial`, destino);
      return;
    } catch (e) {
      rmSync(`${destino}.parcial`, { force: true });
      if (vez === 3) throw e;
      await new Promise((ok) => setTimeout(ok, 3000 * vez));
    }
  }
}
const correr = (bin, args, opciones = {}) => new Promise((ok, mal) => {
  const h = spawn(bin, args, { cwd: RAIZ, env: { ...entorno(), UV_PYTHON_INSTALL_DIR: join(FUERA, "python"), UV_CACHE_DIR: join(FUERA, "cache-uv"), UV_NO_PROGRESS: "1" }, windowsHide: true, ...opciones });
  let sale = "";
  for (const s of [h.stdout, h.stderr]) s.on("data", (d) => (sale += d));
  h.on("error", mal);
  h.on("close", (c) => c === 0 ? ok(sale.trim()) : mal(Error(sale.trim().split("\n").slice(-25).join("\n") || `${bin} terminó con ${c}`)));
});
const python = (...a) => correr(PYTHON, a);

// Las huellas de FFmpeg 6.1.1 portátil (github.com/eugeneware/ffmpeg-static, licencia GPL). Son las del programa ya descomprimido.
const FFMPEG = JSON.parse(readFileSync(join(AQUI, "ffmpeg.json"), "utf8"));
async function ponerFFmpeg() {
  if (carpetaDeFFmpeg()) return "ya estaba";
  if (mirar) throw Error("No hay un FFmpeg que sepa escribir textos.");
  const cual = `${process.platform}-${windows ? "x64" : process.arch}`;
  if (!FFMPEG.sumas[`ffmpeg-${cual}`]) throw Error(`No hay FFmpeg portátil para ${cual}: instálalo con el gestor del sistema.`);
  await Promise.all(["ffmpeg", "ffprobe"].map(async (p) => {
    const destino = join(FUERA, "ffmpeg", p + exe);
    await bajar(`${FFMPEG.de}${p}-${cual}.gz`, destino, { suma: FFMPEG.sumas[`${p}-${cual}`], descomprime: true });
    if (!windows) chmodSync(destino, 0o755);
  }));
  if (!carpetaDeFFmpeg()) throw Error("El FFmpeg bajado no arranca en este ordenador.");
  return "puesto en ~/.kit-pedro";
}

async function ponerPython() {
  const pide = readFileSync(join(AQUI, "requisitos.txt"), "utf8"), marca = join(RAIZ, ".venv", "requisitos-puestos.txt");
  if (existsSync(PYTHON) && texto(marca) === pide) return "ya estaba";
  if (mirar) throw Error("Faltan las librerías de Python.");
  if (!existsSync(uv)) {
    const V = "0.14.0", cual = { win32: `${process.arch === "arm64" ? "aarch64" : "x86_64"}-pc-windows-msvc.zip`, darwin: `${process.arch === "arm64" ? "aarch64" : "x86_64"}-apple-darwin.tar.gz`, linux: `${process.arch === "arm64" ? "aarch64" : "x86_64"}-unknown-linux-gnu.tar.gz` }[process.platform];
    const base = `https://github.com/astral-sh/uv/releases/download/${V}/uv-${cual}`, tmp = mkdtempSync(join(tmpdir(), "kit-uv-")), paquete = join(tmp, "uv-" + cual);
    const suma = (await (await fetch(`${base}.sha256`)).text()).trim().split(/\s+/)[0];
    await bajar(base, paquete, { suma });
    await correr(windows ? join(process.env.SystemRoot ?? "C:\\Windows", "System32", "tar.exe") : "tar", ["-xf", paquete, "-C", tmp]);
    const dentro = [tmp, ...readdirSync(tmp, { withFileTypes: true }).filter((d) => d.isDirectory()).map((d) => join(tmp, d.name))].map((d) => join(d, `uv${exe}`)).find(existsSync);
    mkdirSync(FUERA, { recursive: true });
    writeFileSync(uv, readFileSync(dentro));
    chmodSync(uv, 0o755);
    rmSync(tmp, { recursive: true, force: true });
  }
  await correr(uv, ["venv", "--quiet", "--clear", "--python", "3.12", "--managed-python", join(RAIZ, ".venv")]);
  await correr(uv, ["pip", "install", "--quiet", "--no-deps", "--only-binary", ":all:", "--python", PYTHON, "-r", join(AQUI, "requisitos.txt")]);
  writeFileSync(marca, pide);
  return "Python 3.12 propio, sin tocar el del ordenador";
}

async function ponerPersona() {
  if (existsSync(persona) && statSync(persona).size > 1e8) return "ya estaba";
  if (mirar) throw Error("Falta el modelo que recorta a la persona.");
  await bajar("https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net_human_seg.onnx", persona, { suma: "01eb6a29a5c4d8edb30b56adad9bb3a2a0535338e480724a213e0acfd2d1c73c" });
}

// Los dos programas que escuchan en español, con las huellas de los archivos ya sacados.
const OIDO = JSON.parse(readFileSync(join(AQUI, "oido.json"), "utf8"));
async function ponerOido() {
  const sitio = join(FUERA, "oido"), listo = join(sitio, "listo.txt"), version = JSON.stringify(OIDO);
  if (texto(listo) === version) return "ya estaba";
  if (mirar) throw Error("Faltan los programas que escuchan en español.");
  const paquete = join(sitio, "rapido.tar.bz2"), w = OIDO.fino;
  await Promise.all([bajar(OIDO.rapido, paquete), ...w.archivos.map((f) => bajar(w.de + f, join(sitio, "whisper-turbo", f), { suma: OIDO.sumas[`whisper-turbo/${f}`] }))]);
  // Con Python y no con tar: el de Windows no siempre sabe abrir .bz2.
  await python("-c", `import sys,tarfile,pathlib
d=pathlib.Path(sys.argv[2]);d.mkdir(parents=True,exist_ok=True)
with tarfile.open(sys.argv[1]) as t:
    for m in t:
        n=pathlib.PurePosixPath(m.name).name
        if m.isfile() and (n.endswith('.onnx') or n=='tokens.txt'): (d/n).write_bytes(t.extractfile(m).read())`, paquete, join(sitio, "fastconformer-es"));
  for (const [f, suma] of Object.entries(OIDO.sumas)) if ((await huella(join(sitio, f))) !== suma) throw Error(`${f} no llegó entero. Repite la instalación.`);
  rmSync(paquete);
  writeFileSync(listo, version);
}

async function ponerKit() {
  const falta = ["node_modules/hyperframes/package.json", `herramientas/bin/yt-dlp${exe}`, "estilos/galeria.html"].filter((f) => !existsSync(join(RAIZ, f)));
  if (mirar) { if (falta.length || !navegador()) throw Error("Falta el motor de vídeo."); return "ya estaba"; }
  const sale = await correr(process.execPath, [join(RAIZ, "herramientas", "instalar.mjs")]);
  return sale.includes("Todo listo") ? "montaje, transcripción y descarga de enlaces, probados" : "";
}

async function probarLaminas() {
  const dice = await python(join(RAIZ, ".claude/skills/carruseles/motor/carrusel.py"), "prepara");
  if (!mirar) await python(join(RAIZ, ".claude/skills/carruseles/motor/carrusel.py"), "comprueba", join(RAIZ, ".claude/skills/carruseles/ejemplos/4-texto-la-tribu"));
  return dice.split("\n").pop();
}
const probarHistorias = () => correr(process.execPath, [join(RAIZ, "herramientas/pedro/prueba-historias.mjs")]);
const probarOido = async () => {
  const dice = await python(join(AQUI, "escuchar.py"), join(RAIZ, "herramientas", "prueba-voz.m4a"), join(FUERA, "prueba-voz.json"), "--contraste");
  return dice.split("\n")[0].slice(0, 80);
};
const probarCara = () => python(join(AQUI, "prueba-reel.py"));

function sitio() {
  if (Number(process.versions.node.split(".")[0]) < 22) throw Error(`Hace falta Node 22 o más nuevo y este es el ${process.versions.node}.`);
  // En Windows, las librerías que miden la cara no abren rutas con tildes, eñes o cirílico.
  for (const d of [RAIZ, FUERA]) if (windows && /[^\x20-\x7e]/.test(d)) throw Error(d === RAIZ ? `La ruta «${RAIZ}» lleva tildes u otros signos y en Windows algunas librerías no la abren. Mueve la carpeta a C:\\kit-pedro y repite.` : `Tu carpeta de usuario, «${FUERA}», lleva tildes: el recorte de la persona puede fallar. Avísame antes de seguir.`);
  if (/OneDrive|Dropbox|Google Drive|iCloud|Mobile Documents/i.test(RAIZ)) throw Error(`La carpeta está dentro de una nube («${RAIZ}»): sincronizaría miles de archivos. Muévela a una carpeta normal de tu ordenador.`);
  return `Node ${process.versions.node}`;
}

// Lo que no depende de lo demás va a la vez.
const tandas = [
  [["El sitio y Node", sitio]],
  [["FFmpeg, para el vídeo", ponerFFmpeg], ["Python y librerías (unos 700 MB)", ponerPython], ["Modelo que recorta a la persona (170 MB)", ponerPersona]],
  [["Motor de vídeo, transcripción y descargas (alrededor de 1 GB)", ponerKit], ["Los programas que escuchan en español (2 GB)", ponerOido]],
  [["Prueba de carruseles", probarLaminas], ["Prueba de historias", probarHistorias], ["Prueba de reels: medir la cara y poner textos", probarCara], ["Prueba de escucha", probarOido]],
];
let mal = 0;
for (const tanda of tandas) {
  await Promise.all(tanda.map(async ([nombre, hacer]) => {
    if (!mirar) console.log(`… ${nombre}`);
    try { const d = await hacer(); console.log(`✓ ${nombre}${d ? `: ${String(d).split("\n").pop()}` : ""}`); }
    catch (e) { mal++; console.error(`✗ ${nombre}\n${e.message}`); }
  }));
  if (mal && !mirar) break;
}
if (mal) { console.error(mirar ? "\nPara arreglarlo: node kit.mjs instalar" : "\nLee el error, arréglalo y repite: node kit.mjs instalar. Lo que ya está no se vuelve a bajar. Hay ayuda en «Si algo falla», en la guía herramientas."); process.exit(1); }
console.log(mirar ? "\nEstá todo." : "\nTodo listo. Abre estilos.html para ver los estilos.");
