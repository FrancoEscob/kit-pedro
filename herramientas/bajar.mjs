#!/usr/bin/env node
// Baja un video de Instagram, TikTok, YouTube, X y otros sitios para estudiarlo o editarlo.
import { spawnSync } from "node:child_process";
import { existsSync, mkdirSync, readdirSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { parseArgs } from "node:util";

const raiz = resolve(import.meta.dirname, "..");
export const rutaYtDlp = () => join(raiz, "herramientas", "bin", process.platform === "win32" ? "yt-dlp.exe" : "yt-dlp");

const AYUDA = `Uso: node herramientas/bajar.mjs 'ENLACE' ['más enlaces'] [--carpeta referencias] [--tramo 10:05-11:30]

Guarda cada video en MP4 (hasta 1080p) y, al lado, un .info.json con autor, título, fecha y texto.
Pon cada enlace entre comillas.
--carpeta    dónde guardarlo. Por defecto, referencias/ en la raíz del toolkit.
--tramo      baja solo ese pedazo. El segundo 0 del archivo es el primero que pediste.
--texto      no baja el video: solo los subtítulos en español o inglés, para elegir leyendo.
--miniaturas no baja el video: solo la portada y las tres imágenes que YouTube saca de cada uno.
--navegador  usa la sesión abierta en ese navegador (chrome, firefox, edge, safari, brave). Solo si
             el sitio pide entrar con una cuenta y la persona da permiso.

Si YouTube responde que eres un robot, se detiene en el primero: insistir alarga el bloqueo.`;

const pausa = (s) => new Promise((listo) => setTimeout(listo, s * 1000));

if (import.meta.main ?? process.argv[1] === import.meta.filename) {
  const { values, positionals } = parseArgs({
    allowPositionals: true,
    options: { carpeta: { type: "string" }, tramo: { type: "string" }, texto: { type: "boolean" }, miniaturas: { type: "boolean" }, navegador: { type: "string" }, help: { type: "boolean" } },
  });
  if (values.help || !positionals.length) {
    console.log(AYUDA);
    process.exit(values.help ? 0 : 1);
  }
  const fallar = (mensaje) => {
    console.error(mensaje);
    process.exit(1);
  };
  if (!positionals.every((u) => /^https?:\/\//.test(u))) fallar("Cada enlace tiene que empezar por https://");
  if (values.tramo && !/^[\d:.]+-[\d:.]+$/.test(values.tramo)) fallar("--tramo va así: 10:05-11:30, o en segundos, 605-690.");
  const carpeta = values.carpeta ? resolve(values.carpeta) : join(raiz, "referencias");
  mkdirSync(carpeta, { recursive: true });

  if (values.miniaturas) {
    for (const enlace of positionals) {
      const id = /(?:v=|youtu\.be\/|shorts\/|live\/)([\w-]{11})/.exec(enlace)?.[1];
      if (!id) fallar(`${enlace} no es un video de YouTube. En otros sitios, mira las portadas en el perfil.`);
      // Las verticales de un corto se llaman oar; las de un video horizontal, hq.
      const vertical = (await fetch(`https://i.ytimg.com/vi/${id}/oar1.jpg`)).ok;
      for (const cual of vertical ? ["oardefault", "oar1", "oar2", "oar3"] : ["hqdefault", "hq1", "hq2", "hq3"]) {
        const r = await fetch(`https://i.ytimg.com/vi/${id}/${cual}.jpg`);
        if (r.ok) writeFileSync(join(carpeta, `${id}-${cual}.jpg`), Buffer.from(await r.arrayBuffer()));
      }
      console.log(join(carpeta, `${id}-*.jpg`));
    }
    process.exit(0);
  }

  const bin = rutaYtDlp();
  if (!existsSync(bin)) fallar("Falta yt-dlp. Ejecuta: npm run instalar");
  const que = values.texto
    // Los del audio original. Pedir traducciones hace que YouTube corte.
    ? ["--skip-download", "--write-auto-subs", "--sub-langs", "es-orig,en-orig", "--sub-format", "json3/vtt/best"]
    : ["--format", "bv*+ba/bv*", "--format-sort", "res:1080,vcodec:h264,acodec:aac", "--merge-output-format", "mp4", "--remux-video", "mp4",
      // Sin forzar el corte, el archivo guarda segundos anteriores escondidos y algunos programas los muestran.
      ...(values.tramo ? ["--download-sections", `*${values.tramo}`, "--force-keyframes-at-cuts"] : [])];
  const nombre = `%(extractor_key)s-%(id)s${values.tramo ? `-${values.tramo.replaceAll(":", ".")}` : ""}.%(ext)s`;
  const bajar = (enlace) => spawnSync(bin, [
    "--ignore-config", "--no-update", "--quiet", "--no-warnings", "--no-playlist", "--playlist-items", "1:10",
    "--js-runtimes", `node:${process.execPath}`, ...que,
    "--write-info-json", "--restrict-filenames", "--output", join(carpeta, nombre),
    ...(values.texto ? [] : ["--print", "after_move:%(filepath)s"]),
    ...(values.navegador ? ["--cookies-from-browser", values.navegador] : []),
    "--", enlace,
  ], { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] });
  let actualizado = false;
  for (const [i, enlace] of positionals.entries()) {
    if (i) await pausa(5);
    let r = bajar(enlace);
    const dice = (re) => re.test(r.stderr);
    const bloqueo = () => dice(/not a bot|HTTP Error 429|Too Many Requests/i);
    const sinVideo = () => dice(/Requested format is not available/);
    if (r.status !== 0 && !bloqueo() && !sinVideo() && !actualizado) {
      // Los sitios cambian seguido. Casi siempre se arregla con la última versión.
      actualizado = true;
      spawnSync(bin, ["--ignore-config", "-U"], { stdio: "ignore" });
      r = bajar(enlace);
    }
    if (r.stdout) process.stdout.write(r.stdout);
    if (r.status === 0 && values.texto) {
      const datos = readdirSync(carpeta).filter((f) => /\.(json3|vtt)$/.test(f) && enlace.includes(/-([\w-]+)\.[\w-]+\.\w+$/.exec(f)?.[1] ?? " "));
      if (!datos.length) fallar(`${enlace} no trae subtítulos en español ni en inglés. Baja el video, o solo el --tramo, y transcríbelo.`);
      console.log(datos.map((f) => join(carpeta, f)).join("\n"));
    }
    if (r.status === 0) continue;
    if (bloqueo()) fallar(`El sitio pide confirmar que no eres un robot. No insistas: espera diez minutos y prueba una sola vez con ${enlace}. Mientras tanto, sigue con lo que ya tienes o pide el archivo a la persona.`);
    if (sinVideo()) fallar(`${enlace} no tiene video. Suele ser una publicación de fotos con música.`);
    fallar(`${r.stderr.trim()}
→ Si el video es privado o el sitio pide una cuenta, la persona puede guardarlo desde su app y pasarte el archivo, o darte permiso para usar --navegador.`);
  }
}
