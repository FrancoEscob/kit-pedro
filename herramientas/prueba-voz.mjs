#!/usr/bin/env node
// Comprueba voz.mjs y las medidas de sonido de revisar-cortes.mjs con la frase sintética prueba-voz.m4a.
// En «ciento» hay un hueco de 40 ms antes de «to»: cortar ahí parece cortar en silencio y se come la sílaba.
//   npm run prueba:voz
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { after, before, test } from "node:test";

const aqui = import.meta.dirname;
const frase = join(aqui, "prueba-voz.m4a");
const dir = mkdtempSync(join(tmpdir(), "voz-"));
after(() => rmSync(dir, { recursive: true, force: true, maxRetries: 5, retryDelay: 100 }));

const ffmpeg = (...args) => assert.equal(spawnSync("ffmpeg", ["-v", "error", ...args], { cwd: dir, stdio: "inherit" }).status, 0);
const correr = (herramienta, ...args) => {
  const r = spawnSync(process.execPath, [join(aqui, `${herramienta}.mjs`), ...args], { cwd: dir, encoding: "utf8" });
  return { codigo: r.status, texto: r.stdout + r.stderr };
};
const bordes = (carpeta, ...args) => {
  const r = correr("voz", "bordes", ...args, "--salida", carpeta);
  assert.equal(r.codigo, 0, r.texto);
  const { bordes } = leer(carpeta, "voz.json");
  return { ...r, bordes, estados: Object.fromEntries(bordes.map((b) => [b.id, b.estado])) };
};
const leer = (...ruta) => JSON.parse(readFileSync(join(dir, ...ruta), "utf8"));
const mapa = (nombre, tramos) => (writeFileSync(join(dir, nombre), JSON.stringify(tramos)), nombre);
const segundos = (...ruta) => readFileSync(join(dir, ...ruta)).readUInt32LE(40) / 2 / 48000;
const MALO = "0-1.62,1.9-5";
const BUENO = "0-1.85,1.9-5";
const DE_MALO = { "1.inicio": "seguido", "1.fin": "revisar", "2.inicio": "sin aviso", "2.fin": "sin aviso" };

before(() => {
  const unir = (hasta, nombre) => ffmpeg("-i", frase, "-filter_complex", `[0]atrim=0:${hasta}[a];[0]atrim=1.9:5,asetpts=N/SR/TB[b];[a][b]concat=v=0:a=1,volume=-6dB`, nombre);
  unir(1.62, "v1.wav");
  unir(1.85, "v2.wav");
  ffmpeg("-i", frase, "-f", "lavfi", "-i", "anoisesrc=a=0.05:d=6.8:seed=1", "-filter_complex", "amix=normalize=0", "ruido.wav");
});

test("marca la sílaba que quedó fuera, dice dónde suena y no avisa del corte bueno", () => {
  const r = bordes("malo", "--fuente", frase, "--tramos", MALO);
  assert.deepEqual(r.estados, DE_MALO);
  const { suena, imagen } = r.bordes[1];
  assert.ok(Math.abs(suena.desde_s - 1.64) <= 0.02 && suena.hasta_s > 1.75, JSON.stringify(suena));
  assert.match(r.texto, /1\.fin .*REVISAR/);
  assert.match(r.texto, /2\.fin .*al menos 0\.22 s callados/);
  assert.equal(readFileSync(join(dir, "malo", imagen)).toString("latin1", 1, 4), "PNG");
  assert.deepEqual(bordes("bueno", "--fuente", frase, "--tramos", BUENO).estados, { ...DE_MALO, "1.fin": "sin aviso" });
});

test("la marca aunque la misma frase vuelva entera después, o siga tras un hueco", () => {
  assert.equal(bordes("repetida", "--fuente", frase, "--tramos", `${MALO},0-1.85`).estados["1.fin"], "revisar");
  assert.equal(bordes("seguida", "--fuente", frase, "--tramos", "0-1.62,0-1.85").estados["1.fin"], "revisar");
  const hueco = mapa("hueco.json", [{ desde: 0, hasta: 1.62 }, { desde: 1.62, hasta: 1.85, en: 4 }]);
  assert.equal(bordes("hueco", "--fuente", frase, "--mapa", hueco).estados["1.fin"], "revisar");
});

test("da lo mismo grabado muy bajo, en otro formato, con un canal invertido o con el mapa en un archivo", () => {
  ffmpeg("-i", frase, "-af", "volume=-25dB", "-ac", "2", "-ar", "44100", "baja.wav");
  ffmpeg("-i", frase, "-af", "pan=stereo|c0=c0|c1=-1*c0", "invertida.wav");
  for (const fuente of ["baja.wav", "invertida.wav"]) {
    const r = bordes(`de-${fuente}`, "--mapa", mapa("mapa.json", [{ fuente, desde: 0, hasta: 1.62 }, { fuente, desde: 1.9, hasta: 5 }]));
    assert.deepEqual(r.estados, DE_MALO, fuente);
    assert.equal(/se anulan/.test(r.texto), fuente === "invertida.wav");
  }
});

test("nota si el montaje está corrido respecto del mapa o termina antes", () => {
  const con = (tramos, final, carpeta) => bordes(carpeta, "--fuente", frase, "--tramos", tramos, "--final", final).texto;
  assert.doesNotMatch(con(BUENO, "v2.wav", "suyo"), /OJO/);
  assert.match(con(MALO, "v2.wav", "ajeno"), /OJO: en v2\.wav no suena igual .*2\.inicio/);
  // La exportación perdió los últimos 0,23 s, con la sílaba adentro.
  ffmpeg("-i", frase, "-t", "1.62", "corta.wav");
  assert.match(con("0-1.85", "corta.wav", "corto"), /OJO: .*termina antes de 1\.fin \(1\.85\)/);
  const r = correr("voz", "muestras", "--informe", "corto/voz.json", "--solo", "1.fin", "--final", "corta.wav", "--salida", "oir-corto");
  assert.equal(r.codigo, 1);
  assert.match(r.texto, /termina antes/);
  assert.ok(!existsSync(join(dir, "oir-corto")));
});

test("con ruido de fondo dice que no se distingue y prepara una muestra por unión", () => {
  const r = bordes("ruido", "--fuente", "ruido.wav", "--tramos", BUENO);
  assert.equal(r.estados["1.fin"], "fondo alto");
  assert.match(r.texto, /no se distingue/);
  assert.equal(correr("voz", "muestras", "--informe", "ruido/voz.json", "--salida", "oir-ruido").codigo, 0);
  assert.deepEqual(leer("oir-ruido", "muestras.json").map((h) => h.cortes), [["1.fin", "2.inicio"], ["2.fin"]]);
});

test("prepara los audios de los cortes con aviso, o de los que se elijan, sin sugerir la respuesta ni pisar nada", () => {
  bordes("para-oir", "--fuente", frase, "--tramos", MALO);
  const pedir = (...args) => correr("voz", "muestras", "--informe", "para-oir/voz.json", ...args);
  assert.equal(pedir("--final", "v1.wav", "--salida", "oir").codigo, 0);
  const [h, ...otras] = leer("oir", "muestras.json");
  assert.deepEqual([h.cortes, otras], [["1.fin"], []]);
  assert.deepEqual([segundos("oir", h.quedo), segundos("oir", h.era[0])], [3, 3]);
  assert.doesNotMatch(readFileSync(join(dir, "oir", "escuchar.html"), "utf8"), /REVISAR|aviso|falta|fuera/i);
  assert.match(pedir("--salida", "oir").texto, /ya existe/);
  assert.equal(pedir("--solo", "2.inicio,2.fin", "--salida", "elegidas").codigo, 0);
  assert.deepEqual(leer("elegidas", "muestras.json").map((x) => x.cortes), [["2.inicio"], ["2.fin"]]);
  // Sin el video, la unión se arma con la pausa que dice el mapa.
  bordes("con-pausa", "--fuente", frase, "--mapa", mapa("pausa.json", [{ desde: 0, hasta: 1.62 }, { desde: 1.9, hasta: 5, en: 2.62 }]));
  assert.equal(correr("voz", "muestras", "--informe", "con-pausa/voz.json", "--solo", "1.fin", "--salida", "oir-pausa").codigo, 0);
  const pcm = readFileSync(join(dir, "oir-pausa", "01-quedo.wav")).subarray(44);
  const medio = new Int16Array(pcm.buffer.slice(pcm.byteOffset + 1.6 * 96000, pcm.byteOffset + 2.4 * 96000));
  assert.ok(medio.every((v) => v === 0), "la pausa del montaje tiene que seguir ahí");
});

test("dice qué falta y no deja carpeta", () => {
  ffmpeg("-f", "lavfi", "-i", "color=s=64x64:d=1", "mudo.mp4");
  const palabras = mapa("ms.json", [{ text: "seis", start: 960, end: 1120 }]);
  const otra = mapa("otra.json", { frases: ["seis"] });
  for (const [dice, ...args] of [[/no se puede comparar/, "--fuente", "no-esta.wav"], [/no tiene sonido/, "--fuente", "mudo.mp4"], [/no tiene la pista de audio 2/, "--fuente", frase, "--pista", "2"], [/parecen milisegundos/, "--fuente", frase, "--palabras", palabras], [/no trae una lista/, "--fuente", frase, "--palabras", otra]]) {
    const r = correr("voz", "bordes", ...args, "--tramos", "0-1", "--salida", "nada");
    assert.equal(r.codigo, 1);
    assert.match(r.texto, dice);
    assert.ok(!existsSync(join(dir, "nada")));
  }
});

test("revisar-cortes mide el pico de cada canal y cuenta aparte lo que hay que escuchar", () => {
  // Una nota igual en los dos canales, a −1,6 dB. En el segundo 2 baja 12 dB.
  const nota = (canal, nombre) => ffmpeg("-f", "lavfi", "-i", "color=s=160x90:r=25:d=4", "-f", "lavfi", "-i", `sine=f=300:r=48000:d=4,volume=8*0.832:eval=frame,volume='if(gte(t,2),0.25,1)':eval=frame,pan=stereo|c0=c0|c1=${canal}`,
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "pcm_f32le", nombre);
  nota("c0", "nota.mov");
  nota("-1*c0", "invertida.mov");
  const r = correr("revisar-cortes", "--video", "nota.mov", "--cortes", "1,2", "--contexto", "0.5", "--salida", "control");
  assert.equal(r.codigo, 0, r.texto);
  assert.match(r.texto, /1 cosa para escuchar/);
  const [, igual, baja] = leer("control", "informe.json").marcas.map((m) => m.audio);
  assert.ok(Math.abs(igual.pico_clip_dbfs + 1.6) < 0.15, `pico ${igual.pico_clip_dbfs}`);
  assert.deepEqual(igual.para_escuchar, []);
  assert.deepEqual(baja.para_escuchar, ["el volumen cambia -12 dB de un lado al otro de la marca"]);
  const inv = correr("revisar-cortes", "--video", "invertida.mov", "--cortes", "1", "--contexto", "0.5", "--salida", "control-inv");
  assert.equal(inv.codigo, 2, inv.texto);
  assert.match(inv.texto, /se anulan/);
});
