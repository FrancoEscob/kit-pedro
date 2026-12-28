#!/usr/bin/env node
// Estilos de edición (FRAME.md). Node 22+ y las dependencias de package.json. Sin red.
//   node herramientas/estilos.mjs                    comprueba todos, y rehace estilos/INDICE.md y estilos/galeria.html
//   node herramientas/estilos.mjs --validar FRAME.md comprueba uno sin escribir nada (también una base de marca, MARCA.md)
import { existsSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { basename, dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";
import { parse as parseYaml } from "yaml";
import { z } from "zod";

const hex = z.string().regex(/^#[0-9A-Fa-f]{6}$/, "Color en formato #RRGGBB.");
const key = z.string().regex(/^[a-z][a-zA-Z0-9]{0,23}$/);
const format = z.enum(["9:16", "16:9"]);
const perFormat = (schema) => z.partialRecord(format, schema);
const cqw = z.union([z.number().min(1).max(40), perFormat(z.number().min(1).max(40))]);

const typeRole = z.strictObject({
  fontFamily: z.string().min(1).max(60),
  fallback: z.string().max(120).optional(),
  weight: z.number().int().min(100).max(900),
  cqw, // % del ancho del cuadro (1080 px en 9:16 → 1 cqw = 10,8 px)
  lineHeight: z.number().min(0.8).max(2).optional(),
  tracking: z.number().min(-0.1).max(0.3).optional(), // em; negativo, letras más juntas
  upper: z.boolean().optional(),
  italic: z.boolean().optional(),
  color: key.optional(), // una clave de colors
});

const captions = z.strictObject({
  grouping: z.strictObject({
    words: z.tuple([z.number().int().min(1).max(8), z.number().int().min(1).max(12)]),
    breakOnPauseMs: z.number().int().min(100).max(2000),
  }),
  emphasis: z.strictObject({
    triggers: z
      .array(z.enum(["number", "claim", "contrast", "name", "question", "promise"]))
      .min(1)
      .max(6),
    rate: z.string().regex(/^\d{1,2}\/\d{1,2}$/), // "1/4" = una palabra enfatizada cada 4 grupos
    neverConsecutive: z.boolean(),
    treatment: z
      .array(z.enum(["color", "weight", "scale", "italic-serif", "underline", "highlight-box"]))
      .min(1)
      .max(3),
  }).nullable(), // null: el estilo no destaca palabras
  entrance: z.strictObject({
    kind: z.enum(["none", "fade", "rise", "pop", "rise-fade-blur", "slide", "typewriter"]),
    ms: z.number().int().min(0).max(1500),
    ease: z.string().min(1).max(48),
    by: z.enum(["word", "group", "line"]),
    alignTo: z.enum(["word-onset", "group-onset"]),
  }),
  exit: z.strictObject({ kind: z.enum(["cut", "fade", "fall"]), ms: z.number().int().min(0).max(800) }),
  position: perFormat(
    z.strictObject({
      anchor: z.enum(["lower-third", "center", "upper-third"]),
      bottomPx: z.number().int().min(0).max(1200).optional(),
      maxWidthPx: z.number().int().min(200).max(1800),
      align: z.enum(["left", "center"]),
    }),
  ),
  case: z.enum(["sentence", "lower", "upper"]).optional(),
});

const rhythm = perFormat(
  z.strictObject({
    avgShotSec: z.number().min(0.3).max(3600), // una sola toma puede durar todo el video
    punchInEverySec: z.number().min(1).max(60).optional(),
    punchInScale: z.number().min(1).max(1.5).optional(),
    jumpCuts: z.enum(["none", "tight", "aggressive"]),
    maxSilenceMs: z.number().int().min(0).max(2000),
  }),
);

const motion = z.strictObject({
  transitions: z
    .array(z.enum(["cut", "whip", "zoom", "fade", "match", "slide", "mask"]))
    .min(1)
    .max(4),
  broll: z
    .strictObject({
      everySec: z.number().min(2).max(120),
      maxSec: z.number().min(0.5).max(15),
      kind: z
        .array(z.enum(["screen", "product", "proof", "graphic", "footage", "stock"]))
        .min(1)
        .max(4),
    })
    .optional(),
  zoomOnEmphasis: z
    .strictObject({ scale: z.number().min(1).max(1.3), ms: z.number().int().min(80).max(800) })
    .optional(),
});

const scene = z.strictObject({
  id: z.string().regex(/^[a-z][a-z0-9-]{1,31}$/),
  kind: z.enum(["text", "person", "object", "graphic", "split", "fullscreen"]),
  when: z.string().min(5).max(200),
  recipe: z.string().min(10).max(400),
});

const surfaces = z.strictObject({
  background: z.enum(["solid", "grid", "gradient", "texture", "footage"]),
  grain: z.number().min(0).max(0.3).optional(),
  shadow: z.enum(["none", "soft", "cast"]),
  radiusPx: z.number().int().min(0).max(64).optional(),
});

const audio = z.strictObject({
  musicUnderVoiceDb: z.number().min(-40).max(-6).nullable(),
  musicUnderAnimation: z.enum(["none", "bed", "full"]).optional(),
  lufs: z.number().min(-24).max(-8),
  sfx: z.enum(["none", "subtle", "punchy"]),
  sfxRule: z.string().max(200).optional(),
});

const fieldPath = z
  .string()
  .regex(/^[a-z][a-zA-Z0-9]*(\.[a-zA-Z0-9:_-]+)*$/)
  .max(80);

const esquema = z.strictObject({
  version: z.literal(1),
  name: z.string().trim().min(3).max(60),
  category: z.enum(["recorded", "animated"]),
  formats: z.array(format).min(1).max(2),
  description: z.string().trim().min(10).max(280),
  avoidFor: z.string().trim().max(280).optional(),
  colors: z.record(key, hex),
  typography: z.record(key, typeRole),
  captions: captions.nullable(),
  rhythm,
  motion,
  scenes: z.array(scene).max(8).optional(),
  surfaces: surfaces.optional(),
  audio,
  banned: z.array(z.string().trim().min(3).max(160)).min(1).max(12),
  measured: z.array(fieldPath).max(60).default([]),
  estimated: z.array(fieldPath).max(60).default([]),
});

/** Lo que un campo le pide a otro. */
function cruzar(fm, issue) {
  const unique = (list) => new Set(list).size === list.length;
  if (!unique(fm.formats)) issue(["formats"], "Los formatos no se repiten.");
  function requiredKeys(obj, path, required, max) {
    for (const key of required) if (!Object.hasOwn(obj, key)) issue([path, key], "Falta este campo.");
    if (Object.keys(obj).length > max) issue([path], `El máximo es ${max}.`);
  }
  requiredKeys(fm.colors, "colors", ["ground", "ink", "accent"], 12);
  requiredKeys(fm.typography, "typography", fm.captions?.emphasis ? ["base", "emphasis"] : ["base"], 8);
  for (const [key, role] of Object.entries(fm.typography)) {
    if (role.color && !Object.hasOwn(fm.colors, role.color))
      issue(["typography", key, "color"], "No aparece en colors.");
    const sizes = role.cqw;
    if (typeof sizes === "object" && fm.formats.some((f) => !Object.hasOwn(sizes, f)))
      issue(["typography", key, "cqw"], "Faltan tamaños para los formatos.");
  }
  const checkFormats = (path, values) => {
    if (Object.keys(values).sort().join() !== [...fm.formats].sort().join())
      issue(path.split("."), "Tiene que tener exactamente las claves de formats.");
  };
  checkFormats("rhythm", fm.rhythm);
  if (fm.captions) {
    checkFormats("captions.position", fm.captions.position);
    const [a, b] = (fm.captions.emphasis?.rate ?? "1/2").split("/").map(Number);
    if (!a || !b || a >= b) issue(["captions", "emphasis", "rate"], "Usa una fracción entre 0 y 1.");
    const [min, max] = fm.captions.grouping.words;
    if (min > max) issue(["captions", "grouping", "words"], "El mínimo de palabras supera el máximo.");
  }
  if (fm.category === "animated") {
    if ((fm.scenes?.length ?? 0) < 2) issue(["scenes"], "Un estilo animado necesita dos escenas.");
    if (!fm.surfaces) issue(["surfaces"], "Faltan las superficies del estilo animado.");
    if (!fm.audio.musicUnderAnimation) issue(["audio", "musicUnderAnimation"], "Indica la música de la animación.");
  }
  if (!unique((fm.scenes ?? []).map((s) => s.id))) issue(["scenes"], "Los ids no se repiten.");
  for (const group of ["measured", "estimated"]) {
    for (const p of fm[group] ?? []) {
      let value = fm;
      for (const key of p.split("."))
        value =
          value && typeof value === "object" && Object.hasOwn(value, key)
            ? value[key]
            : undefined;
      if (value === undefined) issue([group], `La ruta ${p} no existe.`);
      if (value === null) issue([group], `La ruta ${p} no aplica a este estilo.`);
      if (group === "measured" && fm.estimated?.includes(p)) issue([group], `${p} también está en estimated.`);
    }
  }
}

/** Cabecera y cuerpo de una ficha. Los problemas de la cabecera se suman a `problemas`, todos. */
function abrir(ruta, tope, esquema, problemas) {
  const texto = readFileSync(ruta, "utf8");
  const partes = /^---\r?\n([\s\S]*?)\r?\n---\r?\n([\s\S]*)$/.exec(texto);
  if (!partes) throw Error("Falta la cabecera YAML entre dos líneas --- al principio.");
  if (texto.length > tope) problemas.push(`Tiene ${texto.length} caracteres y el máximo es ${tope}.`);
  const crudo = parseYaml(partes[1], { schema: "core", uniqueKeys: true, maxAliasCount: 0 });
  const r = esquema.safeParse(crudo);
  for (const i of r.error?.issues ?? []) problemas.push(`${i.path.join(".") || "cabecera"}: ${i.message}`);
  return { datos: r.data ?? crudo, forma: r.success, cuerpo: partes[2] };
}

function leer(ruta) {
  const problemas = [];
  const { datos, forma, cuerpo } = abrir(ruta, 20000, esquema, problemas);
  if (datos?.version === 2) return { ...datos, aviso: "" }; // Las de Pedro: cuentan qué se busca y no pasan examen.
  try {
    cruzar(datos, (path, message) => problemas.push(`${path.join(".")}: ${message}`));
  } catch (e) {
    if (forma) throw e; // Con la forma rota puede faltar lo que hay que cruzar: ya está en la lista.
  }
  if (!/^## Intención\s*$/m.test(cuerpo)) problemas.push("El cuerpo necesita ## Intención.");
  const delCuerpo = revisarCuerpo(cuerpo, problemas);
  const avisos = delCuerpo ?? [];
  if (problemas.length) throw Error([...new Set(problemas)].join("\n  "));
  if (delCuerpo) {
    if (!existsSync(join(dirname(ruta), "base"))) avisos.push("Aviso: falta base/, con lo que ya funciona (guía crear-estilo).");
    // Lo que mide menos no se lee en un teléfono, aunque la referencia lo use.
    const cqwEn = (rol, f) => (typeof datos.typography[rol].cqw === "object" ? datos.typography[rol].cqw[f] : datos.typography[rol].cqw);
    const chicas = datos.formats.flatMap((f) => Object.keys(datos.typography).flatMap((rol) => {
      const minimo = f === "16:9" ? 2.5 : rol === "base" && datos.captions ? 4.5 : 3.5;
      return cqwEn(rol, f) < minimo ? [`${rol} ${cqwEn(rol, f)} en ${f} (mínimo ${minimo})`] : [];
    }));
    if (chicas.length) avisos.push(`Aviso: letra chica para un teléfono: ${chicas.join(", ")}. Si es un calco, déjala y dilo al entregar.`);
  }
  // Un estilo dentro de la carpeta de una marca toma de la base sus colores y sus letras.
  const base = join(dirname(ruta), "..", "MARCA.md");
  if (existsSync(base)) {
    const marca = leerMarca(base);
    const colores = new Set(Object.values(marca.colors).map((c) => c.toUpperCase()));
    const ajenos = [...new Set(Object.values(datos.colors).filter((c) => !colores.has(c.toUpperCase())))];
    const letras = [...new Set(Object.values(datos.typography).map((t) => t.fontFamily))].filter((f) => !marca.fonts.includes(f));
    if (ajenos.length) avisos.push(`Aviso: colores que no están en la base de marca: ${ajenos.join(", ")}.`);
    if (letras.length) avisos.push(`Aviso: letras que no están en la base de marca: ${letras.join(", ")}.`);
  }
  return { ...datos, aviso: avisos.join("\n") };
}

// Base de marca (MARCA.md): la identidad común a los formatos de una marca. La escribe la guía crear-marca.
function leerMarca(ruta) {
  const problemas = [];
  const { datos, cuerpo } = abrir(ruta, 8000, z.object({ name: z.string().min(1), colors: z.record(z.string(), hex), fonts: z.array(z.string().min(1)).min(1) }), problemas);
  const faltan = ["Letra", "Color", "Logo", "Imagen", "Tono", "Prohibido"].filter((s) => !new RegExp(`^## ${s}\\s*$`, "m").test(cuerpo));
  if (faltan.length) problemas.push(`A la base de marca le falta ## ${faltan.join(", ## ")}.`);
  if (problemas.length) throw Error(problemas.join("\n  "));
  return datos;
}

// Fichas escritas con la guía crear-estilo: firma, gramática y anécdotas. Las anteriores solo traen ## Intención y siguen valiendo.
function revisarCuerpo(cuerpo, problemas) {
  const seccion = (nombre) => new RegExp(`^## ${nombre}\\s*$([\\s\\S]*?)(?=^## |(?![\\s\\S]))`, "m").exec(cuerpo)?.[1];
  const partes = ["Firma", "Gramática", "Anécdotas", "Evidencia"];
  if (!partes.some((n) => seccion(n) !== undefined)) return null;
  const faltan = partes.filter((n) => seccion(n) === undefined);
  if (faltan.length) problemas.push(`Al cuerpo le falta ## ${faltan.join(", ## ")}.`);
  const piezas = /^Piezas estudiadas: (\d+)(.*)/m.exec(seccion("Evidencia") ?? "");
  if (!piezas && !faltan.includes("Evidencia")) problemas.push("## Evidencia necesita una línea «Piezas estudiadas: N».");
  const etiquetas = ["Función", "Cuándo entra", "Se mantiene", "Formas vistas", "Por qué", "En un tema nuevo"];
  for (const regla of (seccion("Gramática") ?? "").split(/^### /m).slice(1)) {
    const sin = etiquetas.filter((e) => !regla.includes(`**${e}:**`));
    if (sin.length) problemas.push(`A la regla «${regla.split("\n")[0].trim()}» le falta: ${sin.join(", ")}.`);
  }
  const n = Number(piezas?.[1]);
  // Copiar un video concreto se hace con uno. La manera de una cuenta, no.
  const provisional = n >= 1 && n < 5 && !/este video/i.test(piezas[2]);
  return provisional ? [`Aviso: se basa en ${n} ${n === 1 ? "pieza" : "piezas"}. Es provisional hasta tener 5 del mismo formato. Si copias un video concreto, escribe «Piezas estudiadas: ${n}, este video».`] : [];
}

const { values } = parseArgs({ options: { validar: { type: "string" } } });
if (values.validar) {
  try {
    if (basename(values.validar) === "MARCA.md") console.log(`Correcto: base de marca de ${leerMarca(values.validar).name}`);
    else {
      const ficha = leer(values.validar);
      console.log(`Correcto: ${ficha.name}${ficha.aviso ? `\n${ficha.aviso}` : ""}`);
    }
  } catch (e) {
    console.error(`${values.validar}\n  ${e.message}`);
    process.exit(1);
  }
} else {
  const raiz = join(dirname(fileURLToPath(import.meta.url)), "..", "estilos");
  const estilos = [];
  let fallos = 0;
  for (const grupo of ["propios", "lemo", "base"]) {
    // Una carpeta de propios/ con MARCA.md es una marca: sus estilos están un nivel más abajo.
    const carpetas = readdirSync(join(raiz, grupo)).sort().flatMap((slug) => {
      const marca = join(raiz, grupo, slug, "MARCA.md");
      if (grupo !== "propios" || !existsSync(marca)) return [slug];
      try {
        leerMarca(marca);
      } catch (e) {
        fallos++;
        console.error(`${grupo}/${slug}/MARCA.md\n  ${e.message}`);
        return [];
      }
      return readdirSync(join(raiz, grupo, slug), { withFileTypes: true }).filter((d) => d.isDirectory()).map((d) => `${slug}/${d.name}`).sort();
    });
    for (const slug of carpetas) {
      const dir = `${grupo}/${slug}`;
      if (!existsSync(join(raiz, dir, "FRAME.md"))) continue;
      try {
        const fm = leer(join(raiz, dir, "FRAME.md"));
        const hay = (f) => existsSync(join(raiz, dir, f));
        estilos.push({
          grupo, dir, nombre: fm.name.replace(/^Lemo Opuscar \d\d · /, ""), num: grupo === "lemo" ? slug.slice(0, 2) : "",
          animado: fm.category === "animated", formatos: fm.formats, texto: fm.description,
          colores: Object.values(fm.colors), portada: hay("portada.jpg"), clip: hay("muestra.mp4"),
        });
      } catch (e) {
        fallos++;
        console.error(`${dir}\n  ${e.message}`);
      }
    }
  }
  // El índice va en git y lista solo lo que trae el toolkit. La galería es local e incluye los propios.
  const celda = (t) => t.replaceAll("|", "\\|").replace(/\s+/g, " ");
  const tabla = (g) => estilos.filter((e) => e.grupo === g)
    .map((e) => `| \`${e.dir}\` | ${celda(e.nombre)} | ${e.animado ? "animado" : "grabado"} | ${e.formatos.join(" · ")} | ${celda(e.texto)} |`).join("\n");
  const cabecera = "| Carpeta | Nombre | Tipo | Formatos | Para qué |\n| --- | --- | --- | --- | --- |\n";
  writeFileSync(join(raiz, "INDICE.md"), `# Índice de estilos

Generado con \`node herramientas/estilos.mjs\`. No lo edites a mano. «Grabado» es para video con cámara y «animado» para piezas dibujadas desde cero. Los estilos propios están en \`estilos/propios/\` y no aparecen aquí.

## Base

Puntos de partida sin muestra. Sus valores son estimaciones.

${cabecera}${tabla("base")}

## Lemo Opuscar

Adaptaciones al español inspiradas en [Lemo-Opuscar](https://github.com/lemomo-ai/lemo-opuscar), de Lemomo (LemoLab). Cada carpeta trae \`portada.jpg\` y \`muestra.mp4\`.

${cabecera}${tabla("lemo")}
`);
  const plantilla = readFileSync(join(dirname(fileURLToPath(import.meta.url)), "galeria-estilos.html"), "utf8");
  writeFileSync(join(raiz, "galeria.html"), plantilla.replace("/*ESTILOS*/[]", () => JSON.stringify(estilos).replaceAll("<", "\\u003c")));
  console.log(`${estilos.length} estilos correctos${fallos ? `, ${fallos} con errores` : ""}. Abre estilos/galeria.html para verlos.`);
  if (fallos) process.exitCode = 1;
}
