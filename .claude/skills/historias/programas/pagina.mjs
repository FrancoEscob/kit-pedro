#!/usr/bin/env node
// Una sola página para mirar todo desde el móvil o el ordenador: lleva dentro las pantallas en pequeño, así que se puede mandar como archivo.
//   node pagina.mjs CARPETA [CARPETA…] [--a ARCHIVO.html]     cada carpeta es una semana o un día suelto
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, renameSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { basename, dirname, join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { diasDe, esClip, extension, leer, leerSi, marcaDe } from './comun.mjs';
import { correr } from './navegador.mjs';

const NOMBRES = { dolor: 'Dolor', prueba: 'Prueba social', demostracion: 'Demostración', creencias: 'Cambio de creencias', invitacion: 'Invitación', ligera: 'Ligera', dia_a_dia: 'Día a día', valor: 'Valor', respuestas: 'Respuestas', campana: 'Aviso de campaña' };
const ESTADOS = { lista: ['Lista para revisar', 'bien'], espera: ['Espera una respuesta', 'ojo'], frena: ['No se puede publicar', 'mal'], sin_comprobar: ['Sin comprobar', 'ojo'] };
const s = (x) => String(x ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const fecha = (f) => { const d = new Date(f + 'T12:00:00Z').toLocaleDateString('es-ES', { weekday: 'long', day: 'numeric', month: 'long', timeZone: 'UTC' }); return d[0].toUpperCase() + d.slice(1); };
const adentro = (archivo, tipo) => `data:${tipo};base64,${readFileSync(archivo).toString('base64')}`;
const lista = (x, clase = '') => x?.length ? `<ul class="${clase}">${x.map((y) => `<li>${s(y)}</li>`).join('')}</ul>` : '';
const dato = (nombre, valor) => valor ? `<dt>${nombre}</dt><dd>${valor}</dd>` : '';

// Lo que Pedro dice sale de las mismas palabras que el subtítulo: la página y el vídeo no pueden decir cosas distintas.
const dicho = (q) => esClip(q) ? q.diseno.tomas.flatMap((t) => (t.dice ?? []).map((d) => d[1])).join(' ') : '';
const leido = (q) => (q.se_lee ?? []).join('\n').replace(/\*/g, '');

// La versión en chico se guarda en la carpeta temporal, con la huella del archivo: no ensucia la semana ni se hace dos veces.
async function chica(carpeta, q) {
  const grande = join(carpeta, `${q.n}.${extension(q)}`), donde = join(tmpdir(), 'historias-previas'), previa = join(donde, `${createHash('sha256').update(readFileSync(grande)).digest('hex')}.${extension(q)}`);
  mkdirSync(donde, { recursive: true });
  if (!existsSync(previa)) {
    const medio = previa.replace(/(\.\w+)$/, '.a-medias$1');
    await correr('ffmpeg', ['-v', 'error', '-y', '-i', grande, ...(q.tipo === 'video'
      ? ['-vf', 'scale=540:960', '-c:v', 'libx264', '-preset', 'medium', '-crf', '27', '-c:a', 'aac', '-b:a', '64k', '-ac', '1', '-movflags', '+faststart'] : ['-vf', 'scale=720:1280', '-q:v', '4']), medio]);
    renameSync(medio, previa);
  }
  return adentro(previa, q.tipo === 'video' ? 'video/mp4' : 'image/jpeg');
}

function pegatina(t) {
  if (!t) return '';
  const caja = `left:${t.x / 10.8}%;top:${t.y / 19.2}%;width:${t.ancho / 10.8}%;height:${t.alto / 19.2}%`;
  return `<div class="toca" style="${caja}">${t.opciones?.length > 1 ? t.opciones.map((o) => `<b>${s(o)}</b>`).join('') : `<b class="sola">${s(t.opciones?.[0] ?? t.que)}</b>`}</div>`;
}

async function unDia(dia) {
  const p = leer(join(dia, 'pieza.json')), v = join(dia, 'pantallas', `v${p.version}`), r = leerSi(join(dia, 'revision.json'), { estado: 'sin_comprobar', frena: [], espera: [], mirar: [] }), [nombre, clase] = ESTADOS[r.estado];
  const armado = existsSync(join(v, 'pieza.json')), cambios = leerSi(join(v, 'cambios.json'), null);
  const pantallas = armado ? await Promise.all(p.partes.map(async (q) => {
    const src = await chica(v, q), f = q.fuente;
    return `<figure><div class="marco" data-tipo="${q.tipo}">${q.tipo === 'video' ? `<video src="${src}" poster="${adentro(join(v, `miniatura-${q.n}.jpg`), 'image/jpeg')}" playsinline preload="none"></video><i class="play"></i>` : `<img src="${src}" alt="${s(leido(q))}">`}${pegatina(q.toca)}</div>
      <figcaption><strong>${q.n}. ${s(q.funcion)}</strong>${q.a_mano ? `<p class="mano">A mano: ${s(q.a_mano)}</p>` : ''}${q.pedro ? `<p class="mano">Si Pedro la graba (${s(q.pedro.para_cuando)}): ${s(q.pedro.graba)}</p>` : ''}
      <details><summary>Qué dice y de dónde sale</summary><dl>${dato('Se lee', s(leido(q)))}${dato('Pedro dice', s(dicho(q)))}${dato('Se ve', s(q.se_ve))}${dato('Sale de', `${f.url ? `<a href="${s(f.url)}${f.minuto ? `&amp;t=${f.minuto.split(':').reduce((t, x) => t * 60 + Number(x), 0)}` : ''}" target="_blank" rel="noopener">${s(f.que)}</a>` : s(f.que)}${f.minuto ? `, minuto ${s(f.minuto)}` : ''}`)}${dato('Números', Object.entries(q.cifras ?? {}).map(([k, x]) => `${s(k)}: ${s(x)}`).join('<br>'))}</dl></details></figcaption></figure>`;
  })) : [];
  const antes = cambios && p.nota ? `<div class="nota"><h4>Corrección de ${s(p.nota.quien)}, pantalla ${p.nota.parte}: «${s(p.nota.texto)}»</h4><div class="par">${cambios.cambiaron.filter((c) => c.antes).map((c) => `${[['Antes', c.antes], ['Ahora', c.despues]].map(([k, x]) => `<div><span>${k}</span><img src="${adentro(join(dia, 'pantallas', dirname(x.archivo), `miniatura-${c.n}.jpg`), 'image/jpeg')}" alt=""></div>`).join('')}`).join('')}<p>${s(p.nota.que_hice)}<br><br>Las demás (${cambios.iguales.map((i) => i.n).join(', ')}) son el mismo archivo de antes.${cambios.quitadas.length ? ` Se quitó la ${cambios.quitadas.map((q) => q.n).join(', ')}.` : ''}</p></div></div>` : '';
  return `<section class="dia"><header><span class="estado ${clase}">${nombre}</span><h3>${fecha(p.fecha)} · ${NOMBRES[p.funcion] ?? s(p.funcion)}</h3><p>${s(p.idea)}</p>
    ${r.frena.length ? `<div class="caja mal"><b>Hay que arreglar</b>${lista(r.frena)}</div>` : ''}${r.espera.length ? `<div class="caja ojo"><b>Falta para publicar</b>${lista(r.espera)}${p.si_falta ? `<p>Si no llega: ${s(p.si_falta)}</p>` : ''}</div>` : p.si_falta ? `<p class="chico">${s(p.si_falta)}</p>` : ''}
    ${armado ? '<button class="ver">▶ Ver seguidas, como en Instagram</button>' : '<p>Todavía no está armado.</p>'}</header><div class="tira">${pantallas.join('')}</div>${antes}
    <details class="mas"><summary>Para qué, qué mirar después y qué falta comprobar a ojo</summary><dl>${dato('Para qué', s(p.para_que))}${dato('Qué mirar después', s(p.mira))}${dato('Qué se pide', p.cierre ? `${s(p.cierre.pide)}. A cambio: ${s(p.cierre.entrega)}.` : 'Nada.')}${dato('A ojo y a oído', lista(r.mirar))}</dl></details></section>`;
}

async function unaSemana(carpeta) {
  const dias = diasDe([carpeta]), e = leerSi(join(carpeta, 'semana.json'), {}), r = leerSi(join(carpeta, 'revision.json'), null), hechos = [];
  for (const d of dias) hechos.push(await unDia(d));
  const cuenta = {};
  for (const d of dias) { const x = leerSi(join(d, 'revision.json'), { estado: 'sin_comprobar' }).estado; cuenta[x] = (cuenta[x] ?? 0) + 1; }
  const resumen = Object.entries(cuenta).map(([k, n]) => `<span class="estado ${ESTADOS[k][1]}">${n} ${{ lista: n > 1 ? 'listas para revisar' : 'lista para revisar', espera: n > 1 ? 'esperan una respuesta' : 'espera una respuesta', frena: n > 1 ? 'no se pueden publicar' : 'no se puede publicar', sin_comprobar: 'sin comprobar' }[k]}</span>`).join(' ');
  const cosas = [['Para decidir', lista(e.preguntas)], ['Qué tiene de particular', lista([...(e.cambios ?? []), ...(r?.mirar ?? [])])], ['Para mandarle a Pedro', e.pedido_a_pedro && `<pre>${s(e.pedido_a_pedro)}</pre>`], ['Guardado para otra semana', lista(e.para_otra_semana)]].filter(([, x]) => x);
  return !e.titulo ? hechos.join('') : `<article><div class="ancho"><h2>${s(e.titulo)}</h2><p class="sube">${s(e.resumen)}</p><p>${resumen}</p>
    ${r?.frena.length ? `<div class="caja mal"><b>La semana no cierra</b>${lista(r.frena)}</div>` : ''}${r?.espera.length ? `<div class="caja ojo"><b>Falta</b>${lista(r.espera)}</div>` : ''}
    <details class="cosas"><summary>${cosas.map(([k]) => k).join(' · ')}</summary><div class="arriba">${cosas.map(([k, x]) => `<div class="caja"><b>${k}</b>${x}</div>`).join('')}</div></details></div>${hechos.join('')}</article>`;
}

const ESTILO = `*{box-sizing:border-box;margin:0}body{font:400 17px/1.5 Letra,system-ui,sans-serif;color:#0a0a0a;background:#f1f3f5;padding:28px 0 80px}.ancho,.dia>header,.dia>.nota,.dia>.mas,h1,.intro{margin-left:auto;margin-right:auto;max-width:1240px;padding-left:20px;padding-right:20px}
h1{font-size:34px;line-height:1.1;letter-spacing:-.035em;font-weight:600}h2{font-size:27px;letter-spacing:-.03em;line-height:1.15;font-weight:600;margin-top:44px}h3{font-size:23px;letter-spacing:-.025em;line-height:1.2;font-weight:600;margin:10px 0 4px}a{color:#3d516c}.sube{color:#4b525b;margin:8px 0 14px}.cosas{margin-top:14px}.intro{color:#4b525b;margin-top:8px}.chico{font-size:15px;color:#4b525b;margin-top:6px}
.estado{display:inline-block;font-weight:600;font-size:14px;padding:4px 11px;border-radius:7px}.bien{background:#d5eadb;color:#114b26}.ojo{background:#ffe7ae;color:#5b3d00}.mal{background:#f9cfca;color:#7c1408}
.caja{background:#fff;border-radius:12px;padding:16px 20px;margin-top:14px}.caja.ojo{background:#fff4d6;color:#3d2a00}.caja.mal{background:#fde5e2;color:#5e1007}ul{padding-left:20px;margin-top:6px}li+li{margin-top:5px}pre{font:inherit;white-space:pre-wrap;margin-top:6px}.arriba{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:0 16px}
.dia{margin-top:44px}.ver{font:600 16px Letra,system-ui;background:#0a0a0a;color:#fff;border:0;border-radius:9px;padding:12px 18px;margin-top:14px;cursor:pointer}
.tira{display:flex;gap:16px;overflow-x:auto;scroll-snap-type:x proximity;padding:16px max(20px,calc((100vw - 1240px)/2 + 20px)) 8px}figure{flex:0 0 min(270px,66vw);scroll-snap-align:center}figcaption{font-size:15px;margin-top:10px}figcaption p{margin-top:6px}.mano{background:#ffe7ae;border-radius:8px;padding:7px 10px}
.marco{position:relative;border-radius:14px;overflow:hidden;background:#000;aspect-ratio:9/16;container-type:inline-size;cursor:pointer}.marco img,.marco video{display:block;width:100%;height:100%;object-fit:cover}.play{position:absolute;right:10px;bottom:10px;width:34px;height:34px;border-radius:50%;background:#000a}.play:after{content:"";position:absolute;left:13px;top:10px;border:7px solid transparent;border-left:11px solid #fff}
.toca{position:absolute;display:flex;flex-direction:column;gap:4%;justify-content:center;background:#fffffff2;border-radius:4cqw;padding:3cqw;outline:2px dashed #ffb300;outline-offset:2px}.toca b{flex:1;display:grid;place-items:center;background:#eceef1;border-radius:2.6cqw;font-weight:600;font-size:4.6cqw;line-height:1.15;color:#0a0a0a;text-align:center;padding:0 2cqw}.toca .sola{background:none}
details{margin-top:8px}summary{cursor:pointer;color:#3d516c;font-weight:600;font-size:15px}dl{margin-top:6px}dt{font-size:13px;font-weight:600;color:#3d516c;margin-top:8px}dd{margin:0;white-space:pre-line}
.nota h4{font-size:17px;font-weight:600;margin-top:12px}.par{display:grid;grid-template-columns:150px 150px 1fr;gap:16px;margin-top:10px}.par img{width:100%;border-radius:9px;display:block}.par span{font-size:14px;font-weight:600}@media(max-width:700px){.par{grid-template-columns:1fr 1fr}.par p{grid-column:1/3}}
#visor{position:fixed;inset:0;background:#000;display:none;z-index:9;touch-action:manipulation}#visor.si{display:block}#visor .marco{position:absolute;inset:0;margin:auto;height:min(100dvh,177.78vw);width:auto;border-radius:0}.barras{position:absolute;top:10px;left:10px;right:10px;display:flex;gap:4px;z-index:2}.barras i{flex:1;height:3px;border-radius:2px;background:#fff6;overflow:hidden}.barras i:after{content:"";display:block;height:100%;width:var(--va,0%);background:#fff}#visor .cerrar{position:absolute;top:24px;right:12px;z-index:3;width:44px;height:44px;border:0;border-radius:50%;background:#0008;color:#fff;font-size:22px;cursor:pointer}`;

// Un visor que pasa solo, como las historias: tocar a la derecha adelanta, a la izquierda vuelve.
const GUION = `const v=document.getElementById('visor');let todas=[],i=0,reloj=0,t0=0;
function poner(k){if(k<0)k=0;if(k>=todas.length)return cerrar();i=k;const m=todas[i].cloneNode(true);v.querySelector('.marco')?.remove();v.append(m);const b=document.createElement('div');b.className='barras';b.innerHTML=todas.map((_,j)=>'<i style="--va:'+(j<i?100:0)+'%"></i>').join('');m.append(b);const p=m.querySelector('video');m.querySelector('.play')?.remove();if(p){p.play().catch(()=>{p.muted=true;p.play()});p.onended=()=>poner(i+1)}t0=performance.now();cancelAnimationFrame(reloj);(function anda(){const a=p?p.currentTime/(p.duration||1):(performance.now()-t0)/6000;b.children[i].style.setProperty('--va',Math.min(100,a*100)+'%');if(!p&&a>=1)return poner(i+1);reloj=requestAnimationFrame(anda)})()}
function abrir(tira,k){todas=[...tira.querySelectorAll('.marco')];v.classList.add('si');document.body.style.overflow='hidden';poner(k)}
function cerrar(){cancelAnimationFrame(reloj);v.classList.remove('si');v.querySelector('.marco')?.remove();document.body.style.overflow=''}
v.onclick=(e)=>e.target.closest('.cerrar')?cerrar():poner(e.clientX<innerWidth*.33?i-1:i+1);addEventListener('keydown',(e)=>{if(!v.classList.contains('si'))return;if(e.key==='Escape')cerrar();if(e.key==='ArrowRight')poner(i+1);if(e.key==='ArrowLeft')poner(i-1)});
document.querySelectorAll('.tira').forEach((t)=>{t.querySelectorAll('.marco').forEach((m,k)=>m.onclick=()=>abrir(t,k))});document.querySelectorAll('.ver').forEach((b)=>b.onclick=()=>abrir(b.closest('.dia').querySelector('.tira'),0));`;

export async function escribirPagina(carpetas, destino = join(carpetas[0], 'ver.html'), titulo, intro) {
  const partes = [];
  for (const c of carpetas) partes.push(existsSync(join(c, 'semana.json')) || !existsSync(join(c, 'pieza.json')) ? await unaSemana(c) : `<article>${carpetas.length > 1 ? `<div class="ancho"><h2>${s(marcaDe(leer(join(c, 'pieza.json')).cuenta).nombre)}: un día suelto</h2></div>` : ''}${await unDia(c)}</article>`);
  const letras = join(marcaDe('secundaria').carpeta ?? '', 'letras'), letra = [400, 600].map((w) => existsSync(join(letras, `os${w}.woff2`)) ? `@font-face{font-family:Letra;font-weight:${w};src:url(${adentro(join(letras, `os${w}.woff2`), 'font/woff2')})}` : '').join('');
  const nombre = titulo ?? (existsSync(join(carpetas[0], 'semana.json')) ? '' : basename(resolve(carpetas[0])));
  writeFileSync(destino, `<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${s(nombre || 'Historias')}</title><style>${letra}${ESTILO}</style><body>${nombre ? `<h1>${s(nombre)}</h1>` : ''}${intro ? `<p class="intro">${s(intro)}</p>` : ''}${partes.join('')}<div id="visor"><button class="cerrar" aria-label="Cerrar">✕</button></div><script>${GUION}</script></body></html>\n`);
  return destino;
}

if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  const a = process.argv.slice(2), saca = (k) => { const i = a.indexOf(k); return i < 0 ? undefined : a.splice(i, 2)[1]; }, destino = saca('--a'), titulo = saca('--titulo'), intro = saca('--intro');
  if (!a.length) { console.error('Falta decir qué carpeta: node pagina.mjs CARPETA [--a ver.html]'); process.exit(2); }
  console.log(await escribirPagina(a, destino, titulo, intro));
}
