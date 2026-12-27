// Prueba corta de las historias: monta una pantalla del ejemplo de Escala en una carpeta aparte y mira que salga a su tamaño.
import { spawnSync } from "node:child_process";
import { cpSync, existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { RAIZ } from "../../kit.mjs";

const historias = join(RAIZ, ".claude", "skills", "historias"), d = mkdtempSync(join(tmpdir(), "prueba-historias-"));
try {
  cpSync(join(historias, "ejemplo-escala"), d, { recursive: true, filter: (f) => !/pantallas|material$|ver\.html/.test(f) });
  const pieza = join(d, "1-martes", "pieza.json"), p = JSON.parse(readFileSync(pieza, "utf8"));
  p.partes = p.partes.filter((x) => x.tipo === "imagen").slice(0, 1);
  writeFileSync(pieza, JSON.stringify(p));
  const r = spawnSync(process.execPath, [join(historias, "programas", "armar.mjs"), join(d, "1-martes")], { encoding: "utf8" });
  const foto = join(d, "1-martes", "pantallas", "v1", `${p.partes[0].n}.jpg`);
  if (r.status !== 0 || !existsSync(foto)) throw Error(r.stderr || r.stdout || "No salió la pantalla.");
  const m = spawnSync("ffprobe", ["-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0", foto], { encoding: "utf8" }).stdout.trim();
  if (!m.startsWith("1080,1920")) throw Error(`La pantalla mide ${m}.`);
  console.log("una pantalla montada a 1080 × 1920");
} catch (e) { console.error(e.message); process.exitCode = 1; } finally { rmSync(d, { recursive: true, force: true, maxRetries: 5 }); }
