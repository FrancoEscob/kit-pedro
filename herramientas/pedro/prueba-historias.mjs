// Prueba corta de las historias: monta una pantalla en una carpeta aparte y mira que salga a su tamaño.
import { spawnSync } from "node:child_process";
import { existsSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { RAIZ } from "../../kit.mjs";

const d = mkdtempSync(join(tmpdir(), "prueba-historias-"));
try {
  writeFileSync(join(d, "pieza.json"), JSON.stringify({ cuenta: "secundaria", version: 1, funcion: "valor", idea: "Prueba", partes: [
    { n: 1, tipo: "imagen", funcion: "Prueba", se_lee: ["¿A quién le pasas *más contactos*?", "1.000.000", "con 100 contactos", "1.300.000", "con 190 contactos"], se_ve: "Dos cifras", diseno: { fondo: "oscuro", plantilla: "dos" } }] }));
  const r = spawnSync(process.execPath, [join(RAIZ, ".claude", "skills", "historias", "programas", "armar.mjs"), d], { encoding: "utf8" });
  const foto = join(d, "pantallas", "v1", "1.jpg");
  if (r.status !== 0 || !existsSync(foto)) throw Error(r.stderr || r.stdout || "No salió la pantalla.");
  const m = spawnSync("ffprobe", ["-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0", foto], { encoding: "utf8" }).stdout.trim();
  if (!m.startsWith("1080,1920")) throw Error(`La pantalla mide ${m}.`);
  console.log("una pantalla montada a 1080 × 1920");
} catch (e) { console.error(e.message); process.exitCode = 1; } finally { rmSync(d, { recursive: true, force: true, maxRetries: 5 }); }
