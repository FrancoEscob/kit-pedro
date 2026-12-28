#!/usr/bin/env node
// Comprueba el validador de fichas con el ejemplo de la guía crear-estilo.
//   npm run prueba:estilos
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { after, test } from "node:test";

const aqui = import.meta.dirname;
const dir = mkdtempSync(join(tmpdir(), "estilos-"));
after(() => rmSync(dir, { recursive: true, force: true }));
const guia = readFileSync(join(aqui, "..", ".claude", "skills", "crear-estilo", "plantilla.md"), "utf8");
const ejemplo = /```markdown\r?\n([\s\S]*?)```/.exec(guia)[1];

function validar(...cambios) {
  const ficha = cambios.reduce((t, [de, a]) => {
    assert.ok(t.includes(de), `el ejemplo ya no trae «${de}»`);
    return t.replace(de, a);
  }, ejemplo);
  writeFileSync(join(dir, "FRAME.md"), ficha);
  const r = spawnSync(process.execPath, [join(aqui, "estilos.mjs"), "--validar", join(dir, "FRAME.md")], { encoding: "utf8" });
  return { codigo: r.status, texto: r.stdout + r.stderr };
}

test("el ejemplo de la guía es válido", () => {
  mkdirSync(join(dir, "base"));
  const r = validar();
  assert.equal(r.codigo, 0, r.texto);
  assert.doesNotMatch(r.texto, /Aviso/);
});

test("un calco puede ser una sola toma larga, con letra chica y junta, sin destacar palabras y sin gramática", () => {
  const r = validar(["avgShotSec: 4", "avgShotSec: 69"], ["cqw: 5, color", "cqw: 3, tracking: -0.05, color"], [/  emphasis: \{fontFamily.*\r?\n/.exec(ejemplo)[0], ""], [/emphasis: \{triggers.*\}/.exec(ejemplo)[0], "emphasis: null"], [/## Gramática[\s\S]*?(?=## Anécdotas)/.exec(ejemplo)[0], "## Gramática\nNinguna: es un calco.\n\n"],
    ["Piezas estudiadas: 0.", "Piezas estudiadas: 1, este video."]);
  assert.equal(r.codigo, 0, r.texto);
  assert.equal(r.texto.match(/Aviso/g).length, 1);
  assert.match(r.texto, /base 3 en 9:16/);
});

test("dice todos los problemas juntos", () => {
  const r = validar(["version: 1", "version: 3"], ["lufs: -16", "lufs: alto"], ["color: accent", "color: dorado"], ["estimated: [rhythm.9:16.avgShotSec]", "estimated: [no.existe]"], ["- **Por qué:**", "-"], ["## Anécdotas", "## Otra"], ["Piezas estudiadas: 0.", ""]);
  assert.equal(r.codigo, 1);
  for (const p of ["version:", "audio.lufs:", "typography.emphasis.color:", "no.existe", "Por qué", "## Anécdotas", "Piezas estudiadas"]) assert.ok(r.texto.includes(p), `falta «${p}» en:\n${r.texto}`);
});
