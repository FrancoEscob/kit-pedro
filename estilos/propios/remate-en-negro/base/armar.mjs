#!/usr/bin/env node
// La imagen del estilo «Remate en negro». Lo llama armar.py. Las rutas de pieza.json parten de ese archivo.
import { execFileSync as run } from "node:child_process";
import { readFileSync, writeFileSync, mkdirSync, copyFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
const RAIZ = resolve(import.meta.dirname, "../../../.."), arg = process.argv.slice(2);
const pz = JSON.parse(readFileSync(arg[0])), D = dirname(resolve(arg[0]));
const S = resolve(arg[arg.indexOf("--salida") + 1]), A = join(S, "assets");
mkdirSync(join(A, "fonts"), { recursive: true });
copyFileSync(join(RAIZ, "recursos/letras/Arimo.ttf"), join(A, "fonts/Arimo.ttf"));
const ff = (...a) => run("ffmpeg", ["-v", "error", "-y", ...a], { stdio: "inherit" });
const n = x => (Math.floor(x * 1000 + 1e-6) / 1000).toString();
// CALCO: medidas de la tarjeta y de la letra (ver medidas.md)
const T = { x: 31, y: 675, w: 1018, h: 570, r: 110 }, L = { px: 158, ancho: .863, track: pz.track ?? -.0745, base: 1016 };
const FPS = 50, fin = pz.dura;
const luz = pz.luz ?? "0/0.04 0.08/0.06 0.2/0.20 0.35/0.37 0.55/0.60 0.75/0.87 1/0.965";
const planos = pz.planos ?? [];
planos.forEach((p, i) => ff("-ss", String(p.desde), "-t", String(p.a - p.de + .04), "-i", resolve(D, pz.fuente), "-an", "-vf",
  `crop=${p.recorte},scale=${T.w}:${T.h}:flags=lanczos,hue=s=0,curves=all='${luz}',fps=25,format=yuv420p`, "-c:v", "libx264", "-crf", "12", "-g", "5", join(A, `plano-${i}.mp4`)));
if (pz.sonido) copyFileSync(resolve(D, pz.sonido), join(A, "mezcla.wav"));
const inset = (izq, der = 0) => `inset(0px ${n(der * T.w)}px 0px ${n(izq * T.w)}px round ${T.r}px)`;
const ini = pz.apertura ? inset(1 - pz.apertura.parte) : inset(0);
let js = "";
if (pz.apertura) js += `tl.fromTo("#marco",{clipPath:"${ini}"},{clipPath:"${inset(0)}",duration:${pz.apertura.dura},ease:"none"},0);\n`;
for (const c of pz.apagados ?? []) js += `tl.fromTo("#marco",{clipPath:"${inset(0)}"},{clipPath:"${inset(c.parte)}",duration:${n(c.a - c.de)},ease:"none",immediateRender:false},${c.de});\n`;
const clip = (id, de, a, z, resto, dentro = "", clase = "") => `<div id="${id}" class="clip ${clase}" data-start="${n(de)}" data-duration="${n(a - de)}" data-track-index="${z}" ${resto}>${dentro}</div>`;
// De 18 letras en adelante no entra en 960 px: se achica entera, sin mover donde apoya.
const achica = p => { const k = Math.min(1, 960 / (p.length * 56)); return k < 1 ? ` style="transform:scale(${n(L.ancho * k)},${n(k)});transform-origin:50% 84.65%"` : ""; };
const html = `<!doctype html><html lang="es"><head><meta charset="utf-8"><title>${pz.nombre}</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script><style>
@font-face{font-family:"Letra";src:url("assets/fonts/Arimo.ttf");font-weight:400 700}
*{margin:0;padding:0;box-sizing:border-box}html,body{background:#000}
#root{position:relative;width:1080px;height:1920px;background:#000;overflow:hidden;isolation:isolate}
#tarjeta{position:absolute;left:${T.x}px;top:${T.y}px;width:${T.w}px;height:${T.h}px}
#marco{position:absolute;inset:0;overflow:hidden;clip-path:${ini}}
#marco video{position:absolute;left:0;top:0;width:${T.w}px;height:${T.h}px}
.negativo{position:absolute;inset:0;background:#fff;mix-blend-mode:difference;z-index:5}
.palabra{position:absolute;left:0;width:1080px;top:${n(L.base - .8465 * L.px)}px;height:${L.px}px;text-align:center;white-space:nowrap;mix-blend-mode:difference;z-index:9;color:#f6f2f6;font:400 ${L.px}px/1 "Letra";letter-spacing:${L.track}em;transform:scaleX(${L.ancho})}
.palabra span{margin-right:${L.track * -1}em}
</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="${n(fin)}" data-width="1080" data-height="1920">
${planos.length ? `<div id="tarjeta"><div id="marco">
${planos.map((p, i) => `<video id="plano-${i}" class="clip" muted playsinline src="assets/plano-${i}.mp4" data-start="${n(p.de)}" data-duration="${n(p.a - p.de)}" data-track-index="2"></video>`).join("\n")}
${(pz.negativos ?? []).map((x, i) => clip(`neg-${i}`, x[0], x[1], 3, "", "", "negativo")).join("\n")}
</div></div>` : ""}
${pz.palabras.map((p, i) => clip(`p-${i}`, p[1], p[2], 4, "data-layout-allow-overlap" + achica(p[0]), `<span>${p[0]}</span>`, "palabra")).join("\n")}
${pz.sonido ? `<audio id="mezcla" src="assets/mezcla.wav" data-start="0" data-duration="${n(fin)}" data-track-index="5"></audio>` : ""}
</div><script>window.__timelines=window.__timelines||{};const tl=gsap.timeline({paused:true});
${js}window.__timelines["main"]=tl;</script></body></html>`;
writeFileSync(join(S, "index.html"), html);
if (!arg.includes("--solo-html")) run(process.execPath, [join(RAIZ, "node_modules/hyperframes/bin/hyperframes.mjs"), "render", S, "--fps", String(FPS), "--quality", "high", "--output", join(S, "clip.mp4")], { stdio: "inherit" });
