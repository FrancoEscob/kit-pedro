// Cada plantilla recibe una parte de pieza.json y devuelve el dibujo. `se_lee` va siempre en el orden que dice referencias/formato.md.
const seguro = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
// El número no se separa de lo que cuenta: «1 hora», «30 min».
const letra = (s) => seguro(s).replace(/(\d) (?=\S)/g, '$1\u00a0').replace(/\*([^*]+)\*/g, (_, x) => `<em${x.length > 16 ? ' class="largo"' : ''}>${x}</em>`);
const t = (s, clase = '', zona = 'principal', estilo = '') => s ? `<div class="t ${clase}" data-zona="${zona}" style="${estilo}">${letra(s)}</div>` : '';
const bloque = (d, dentro) => `<div class="bloque" style="top:${d.y ?? 300}px">${dentro}</div>`;

const PLANTILLAS = {
  // titular, apoyo, apoyo
  frase: ([titular, ...resto], d) => bloque(d, t(titular, `titular ${d.cuerpo ?? ''}`) + resto.map((r) => t(r, 'apoyo', 'apoyo')).join('')),

  // titular, mensajes…, y la pregunta al final si `con_pregunta`. `quien` dice de quién es cada mensaje: «suyo», «mio» o «gastado» (mío y que no funciona).
  charla: ([titular, ...resto], d) => {
    const pregunta = d.con_pregunta ? resto.pop() : '';
    return bloque(d, t(titular, `titular ${d.cuerpo ?? 'medio'}`) + `<div class="charla">${resto.map((m, i) => t(m, `globo ${{ suyo: '', mio: 'mio', gastado: 'mio gastado' }[d.quien[i]]}`, 'apoyo')).join('')}</div>`
      + t(pregunta, 'titular medio', 'apoyo', 'margin-top:64px'));
  },

  // titular, y de cada opción el número y lo que cuenta: para una encuesta con dos caminos
  dos: ([titular, n1, q1, n2, q2, pie], d) => bloque(d, t(titular, `titular ${d.cuerpo ?? ''}`)
    + `<div class="dos">${[[n1, q1], [n2, q2]].map(([n, q]) => `<div>${t(n, 'numero')}${t(q, 'nota')}</div>`).join('')}</div>` + t(pie, 'apoyo', 'apoyo')),

  // titular, pasos… y el pie al final si `con_pie`
  pasos: ([titular, ...resto], d) => {
    const pie = d.con_pie ? resto.pop() : '';
    return bloque(d, t(titular, `titular ${d.cuerpo ?? 'medio'}`) + `<div class="pasos">${resto.map((r, i) => `<div class="paso">${t(String(i + 1), 'n', 'apoyo')}${t(r, 'suelto', 'apoyo')}</div>`).join('')}</div>`
      + t(pie, 'titular medio', 'apoyo', 'margin-top:44px'));
  },

  // titular, arriba, abajo, y los resultados como apoyo
  formula: ([titular, arriba, abajo, ...resto], d) => bloque(d, t(titular, `titular ${d.cuerpo ?? ''}`)
    + `<div class="formula">${t(arriba)}<hr>${t(abajo)}</div>` + resto.map((r) => t(r, 'apoyo', 'apoyo', 'margin-top:54px')).join('')),

  // Los subtítulos de un corte. `dice` es la línea que toca y `toma`, la toma a la que pertenece.
  clip: ([rotulo, pie], d, { dice, toma = {} }) => {
    const m = toma.marco === undefined ? d.marco : toma.marco, r = m?.radio ?? 0, caja = (toma.tinta ?? d.tinta) === 'caja' ? 'caja' : '';
    const hueco = m && `M0 0H1080V1920H0Z M${m.x + r} ${m.y}h${m.ancho - 2 * r}a${r} ${r} 0 0 1 ${r} ${r}v${m.alto - 2 * r}a${r} ${r} 0 0 1 -${r} ${r}h-${m.ancho - 2 * r}a${r} ${r} 0 0 1 -${r} -${r}v-${m.alto - 2 * r}a${r} ${r} 0 0 1 ${r} -${r}z`;
    const pone = (s, clase, y) => `<div class="t ${clase} ${caja}" data-zona="apoyo" style="top:${y}px">${caja ? `<span>${letra(s)}</span>` : letra(s)}</div>`;
    return (m ? `<div class="tapa ${m.fondo ?? ''}" style="clip-path:path(evenodd,'${hueco}')"></div>` : '')
      + (r ? `<div class="filo" style="left:${m.x}px;top:${m.y}px;width:${m.ancho}px;height:${m.alto}px;border-radius:${r}px"></div>` : '')
      + (m?.funde ? `<div class="velo" style="background:linear-gradient(transparent ${m.y + m.alto - m.funde}px, var(--fondo) ${m.y + m.alto}px)"></div>` : '')
      + (m?.funde_arriba ? `<div class="velo" style="background:linear-gradient(var(--fondo) ${m.y}px, transparent ${m.y + m.funde_arriba}px)"></div>` : '')
      + (d.titular ? bloque({ y: d.y_rotulo }, t(rotulo, `titular ${d.cuerpo ?? 'medio'}`)) : toma.rotulo ?? rotulo ? pone(toma.rotulo ?? rotulo, `rotulo ${d.rotulo_en ?? ''}`, d.y_rotulo ?? 290) : '')
      + (pie ? `<div class="bloque" style="top:${d.y_pie}px">${t(pie, 'apoyo', 'apoyo')}</div>` : '')
      + (dice ? pone(dice, 'dicho', toma.y ?? d.y ?? 1230) : '');
  },
};

function ponerTema(css) { document.getElementById('tema').textContent = css; }

// Una foto se recorta con [izquierda, arriba, ancho], de 0 a 1, y ocupa una franja de la pantalla. `funde` son los píxeles en que se deshace sobre el fondo.
async function foto(d, src) {
  const im = new Image(); im.src = src; await im.decode();
  const { y = 0, alto = 1920, funde = 0, funde_arriba = 0, velo } = d.franja ?? {}, [rx, ry, rw] = d.recorte ?? [0, 0, im.width > im.height ? im.height * 1080 / alto / im.width : 1];
  const ancho = 1080 / rw, largo = ancho * im.height / im.width;
  if (rx < 0 || ry < 0 || rx + rw > 1.0005 || ry * largo + alto > largo + 1) throw new Error(`El recorte se sale de la foto ${d.foto}`);
  const mascara = `linear-gradient(transparent, #000 ${funde_arriba}px, #000 ${alto - funde}px, transparent)`;
  return `<div class="imagen" style="left:0;top:${y}px;width:1080px;height:${alto}px;background-image:url('${src}');background-size:${ancho}px ${largo}px;background-position:${-rx * ancho}px ${-ry * largo}px;-webkit-mask-image:${mascara}"></div>`
    + (velo ? `<div class="velo" style="background:${velo}"></div>` : '');
}

async function pintar(parte, opciones = {}) {
  const d = parte.diseno, caja = document.getElementById('pantalla');
  document.body.className = '';
  caja.className = d.tomas ? `video ${d.fondo ?? 'oscuro'}` : d.fondo;
  let dentro = d.foto ? await foto(d, opciones.foto) : '';
  dentro += d.dibujo ? await (await fetch(`${opciones.base}/${d.dibujo}`)).text() : d.tomas || d.plantilla ? PLANTILLAS[d.tomas ? 'clip' : d.plantilla](parte.se_lee ?? [], d, opciones) : '';
  caja.innerHTML = dentro;
  // Un dibujo propio toma el texto de pieza.json con data-lee="0", "1"...
  caja.querySelectorAll('[data-lee]').forEach((n) => { n.classList.add('t'); n.dataset.zona ??= 'principal'; n.innerHTML = letra(parte.se_lee[n.dataset.lee] ?? ''); });
  await Promise.all([...document.fonts].map((f) => f.load().catch(() => {})));
  await Promise.all([...caja.querySelectorAll('img')].map((i) => i.decode()));
  return tiempo(opciones.segundo ?? null);
}

// Pone todas las animaciones en un segundo exacto; sin segundo, al final. Devuelve cuánto dura el movimiento.
function tiempo(segundo) {
  let fin = 0;
  for (const a of document.getAnimations()) {
    a.pause();
    const c = a.effect.getComputedTiming();
    fin = Math.max(fin, c.endTime);
    a.currentTime = segundo === null ? c.endTime : Math.min(segundo * 1000, c.endTime);
  }
  return fin / 1000;
}

// Lo que mide comprobar.mjs: dónde cae cada texto, con qué cuerpo, de qué color y sobre qué fondo propio.
function medir() {
  const caja = document.getElementById('pantalla'), rgb = (c) => c.match(/[\d.]+/g).slice(0, 3).map(Number), lleno = (n) => { const c = getComputedStyle(n).backgroundColor.match(/[\d.]+/g); return c.length < 4 || Number(c[3]) > .9; };
  return [...caja.querySelectorAll('.t')].filter((n) => n.textContent.trim()).map((n) => {
    const r = document.createRange();
    r.selectNodeContents(n);
    const dentro = n.querySelector('span') ?? n, s = getComputedStyle(dentro), cuerpo = parseFloat(s.fontSize);
    // El navegador da la caja de la letra con aire de más: se usa lo que ocupa la tinta, de la mayúscula a la cola de la «p».
    const lineas = [...r.getClientRects()].filter((q) => q.width > 1).map((q) => ({ left: q.left, right: q.right, top: (q.top + q.bottom) / 2 - cuerpo * .48, bottom: (q.top + q.bottom) / 2 + cuerpo * .48 }));
    const x = Math.min(...lineas.map((q) => q.left)), y = Math.min(...lineas.map((q) => q.top));
    const x2 = Math.max(...lineas.map((q) => q.right)), y2 = Math.max(...lineas.map((q) => q.bottom));
    return { texto: n.textContent, zona: n.dataset.zona, cuerpo, color: rgb(s.color), propio: lleno(dentro) ? rgb(s.backgroundColor) : null,
      acentos: [...n.querySelectorAll('em')].map((e) => rgb(getComputedStyle(e).color)), caja: [x, y, x2 - x, y2 - y].map(Math.round) };
  });
}
