#!/usr/bin/env node
// Mide lo que se puede medir de uno o varios días y dice si están listos, en espera o frenados.
//   node comprobar.mjs CARPETA [CARPETA…] [--transcripciones CARPETA] [--reservados ARCHIVO]
// Sale con 1 si algo frena. No reemplaza mirar y escuchar: al final lista qué falta por ver.
import { existsSync, mkdtempSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { basename, dirname, join, resolve } from 'node:path';
import { tmpdir } from 'node:os';
import { aMinuto, aSegundos, diaDe, diasDe, encargo, esClip, extension, leer, leerSi, materialDe, palabras, semanaDe, sinTildes } from './comun.mjs';
import { ALTO, ANCHO, CUADROS, abrirNavegador, correr } from './navegador.mjs';
import { filtroDeToma, huella, lineas, marcoDe, opcionesDe, seguidas } from './armar.mjs';
import { CALLADO, SUENA, bordes, cotejar } from './voz.mjs';
import { permisos } from './permisos.mjs';
import { escribirPagina } from './pagina.mjs';

// Zona segura, en píxeles. «principal» sale de la guía de Meta para anuncios en historias; «apoyo» llega hasta donde van los subtítulos de los reels.
const ZONAS = { principal: [65, 269, 1015, 1248], apoyo: [65, 269, 1015, 1500] };
// Hasta dónde tiene que llegar, por lo menos, lo último que se ve en un corte: el vídeo o el texto que va debajo.
const LLEGA = 1400;
const CUERPO_MINIMO = 40, CONTRASTE = 4.5, PALABRAS = 45;
export const FUNCIONES = ['dolor', 'prueba', 'demostracion', 'creencias', 'invitacion', 'ligera', 'dia_a_dia', 'valor', 'respuestas', 'campana'];
const VENDEN = ['invitacion', 'campana'];
// Para todas las cuentas. Lo propio de cada una está en `prohibido`, en su historias.md. Vale para lo que se escribe, no para lo que Pedro dice.
const PROHIBIDO = [
  [/\b(el secreto|la clave|nadie te (lo )?(cuenta|dice)|te han mentido|descubre|imprescindible|potencia(r)? tu|lleva tu negocio|siguiente nivel|sin esfuerzo|garantizad[oa]s?|libertad financiera|h[aá]ckea\w*)\b/i, 'suena a vendehumos'],
  [/\b(últimas plazas|solo quedan|plazas limitadas|no te lo pierdas|corre|hoy o nunca|antes de que sea tarde)\b/i, 'es urgencia fingida'],
  [/[#—]|\p{Extended_Pictographic}/u, 'lleva numeral, raya larga o emoji'],
  [/\b(link en (la )?bio|desliza hacia arriba|comenta)\b/i, 'pide algo que en una historia no se puede hacer'],
];
const NO_ES_DE_TU = /\b(vos|tenés|querés|podés|acá|plata|celular|vosotros|vosotras|ustedes)\b/i;
const PIDE = /\b(responde|respóndeme|escr[ií]be(me|nos)|toca el enlace|reserva|apúntate|rellena el formulario|entra en el enlace)\b/i;
const NUMERO = /\d[\d.,:]*\d|\d/g;

const luz = ([r, g, b]) => { const f = [r, g, b].map((v) => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }); return .2126 * f[0] + .7152 * f[1] + .0722 * f[2]; };
const choca = ([x, y, w, h], [x2, y2, w2, h2], aire = 0) => x < x2 + w2 + aire && x + w + aire > x2 && y < y2 + h2 + aire && y + h + aire > y2;

// Cuánto de la cita está, en orden, en la transcripción, a 45 segundos o menos de su minuto. Los subtítulos de internet se comen palabrotas y muletillas.
function parecido(cita, texto, minuto) {
  const cerca = texto.split('\n').filter((l) => { const m = l.match(/^(\d+:\d\d)/); return m && Math.abs(aSegundos(m[1]) - aSegundos(minuto)) <= 45; }).map((l) => l.replace(/^\d+:\d\d\s*/, '')).join(' ');
  const a = palabras(cita), b = palabras(cerca);
  let fila = new Array(b.length + 1).fill(0);
  for (const x of a) { const nueva = [0]; b.forEach((y, j) => nueva.push(x === y ? fila[j] + 1 : Math.max(fila[j + 1], nueva[j]))); fila = nueva; }
  return a.length ? fila[b.length] / a.length : 0;
}

async function pixeles(entrada, [x, y, w, h]) {
  return (await correr('ffmpeg', ['-v', 'error', ...entrada, '-frames:v', '1', '-vf', `crop=${w}:${h}:${x}:${y},scale=60:20:flags=area,format=rgb24`, '-f', 'rawvideo', '-'])).sale;
}
// El contraste de la letra contra el 10 % del fondo que menos la ayuda.
function contraste(color, crudo) {
  const l = luz(color), c = [];
  for (let i = 0; i + 2 < crudo.length; i += 3) { const f = luz([crudo[i], crudo[i + 1], crudo[i + 2]]); c.push((Math.max(l, f) + .05) / (Math.min(l, f) + .05)); }
  return c.sort((a, b) => a - b)[Math.floor(c.length * .1)];
}

// Dónde queda la cara de una foto en la pantalla, a partir de su ficha.
function caraDeFoto(d, ficha) {
  if (!ficha?.cara) return null;
  const { y = 0, alto = ALTO } = d.franja ?? {}, [rx, ry, rw] = d.recorte ?? [0, 0, 1], [ancho, largo] = ficha.mide ?? [16, 9], e = ANCHO / rw, eh = e * largo / ancho, [a, b, c, h] = ficha.cara;
  return [(a - rx) * e, y + (b - ry) * eh, c * e, h * eh].map(Math.round);
}

async function comprobarDia(navegador, dia, { fuentes, reservados }) {
  const p = leer(join(dia, 'pieza.json')), v = join(dia, 'pantallas', `v${p.version}`), semana = semanaDe(dia), sabe = permisos(dia, p, semana, reservados);
  const { marca } = sabe, frena = [...sabe.frena], espera = [...sabe.espera], mirar = [...sabe.mirar], usado = [], de = { dia, p, v, marca, frena, espera, mirar, usado };
  if (!sabe.arma) return de;
  for (const c of ['red', 'idea', 'para_que']) if (!p[c]) frena.push(`Falta «${c}».`);
  if (!FUNCIONES.includes(p.funcion)) frena.push(`La función «${p.funcion}» no existe.`);
  if (!existsSync(join(v, 'pieza.json'))) { frena.push(`Falta armar la versión ${p.version}.`); return de; }
  if (JSON.stringify(leer(join(v, 'pieza.json'))) !== JSON.stringify(p)) frena.push('El plan cambió después de armar. Hay que volver a armar.');

  // Lo que se pide
  const seLee = p.partes.flatMap((q) => q.se_lee ?? []).join(' ');
  if (p.cierre) {
    if (!VENDEN.includes(p.funcion)) frena.push('Se pide algo un día que no es de invitación ni de campaña.');
    if (!p.cierre.vence) frena.push('El cierre no dice hasta cuándo vale.');
    if (!p.cierre.confirmado_por) espera.push('Que alguien confirme lo que se pide, a dónde lleva y quién contesta.');
  } else if (PIDE.test(seLee)) frena.push('El texto pide una acción y el plan no tiene cierre.');
  for (const e of p.espera ?? []) espera.push(`${e.de}: ${e.que}`);

  const temporal = mkdtempSync(join(tmpdir(), 'historias-')), pagina = await navegador.abrirPagina();
  await pagina.ponerTema(marca.css);
  for (const parte of p.partes) {
    const n = `Pantalla ${parte.n}`, f = parte.fuente ?? {}, archivo = join(v, `${parte.n}.${extension(parte)}`), clip = esClip(parte), tomas = clip ? parte.diseno.tomas : [];
    const opciones = opcionesDe(dia, parte, marca), foto = parte.diseno.foto && materialDe(dia, parte.diseno.foto, marca).ficha;

    // De dónde sale
    const texto = fuentes[Object.keys(fuentes).find((k) => f.que && marcaDeVideo(f.que) && k.startsWith(marcaDeVideo(f.que)))];
    if (f.cita && f.minuto && texto) { const q = parecido(f.cita, texto, f.minuto); if (q < .8) frena.push(`${n}: la cita no está en el minuto ${f.minuto} (coincide el ${Math.round(q * 100)} %).`); }
    else if (f.cita && !clip) mirar.push(`${n}: la cita del minuto ${f.minuto} no se cotejó, falta la transcripción.`);
    if (foto?.boca === 'hablando') frena.push(`${n}: la foto lo coge a media palabra. Va una con la boca cerrada o sonriendo.`);
    if (foto?.quien && !foto.boca) frena.push(`${n}: la ficha de la foto no dice cómo tiene la boca.`);

    // Lo que se oye: el subtítulo, los bordes del corte y qué trozo del original se gasta
    for (const [i, t] of tomas.entries()) {
      const { archivo: fuente, ficha, palabras: oido, nombre } = materialDe(dia, t.archivo, marca), donde = tomas.length > 1 ? `${n}, toma ${i + 1}` : n;
      if (t.cara === undefined) frena.push(`${donde}: falta decir dónde está la cara («cara»), o null si no se ve.`);
      if (ficha.empieza !== undefined) usado.push({ que: ficha.que, desde: ficha.empieza + t.desde, hasta: ficha.empieza + t.hasta, fecha: p.fecha, cuenta: p.cuenta, dia: basename(dia), n: parte.n });
      else frena.push(`${donde}: material.json no dice en qué segundo del original empieza ${nombre}.`);
      if (!oido) { frena.push(`${donde}: no están las palabras de ${nombre}. Sin eso no se sabe si el subtítulo dice lo que se oye.`); continue; }
      const sigue = seguidas(t, tomas[i + 1]), viene = seguidas(tomas[i - 1], t), juntas = [t];
      for (let k = i; seguidas(tomas[k], tomas[k + 1]); k++) juntas.push(tomas[k + 1]);
      const c = viene ? { sobra: [], falta: [], fuera: [], corridas: [] } : cotejar(juntas, oido);
      if (c.sobra.length) frena.push(`${donde}: el subtítulo dice «${c.sobra.join(' ')}» y no se oye.`);
      if (c.fuera.length) frena.push(`${donde}: el subtítulo dice «${c.fuera.join(' ')}» y el corte lo deja fuera.`);
      if (c.falta.length) frena.push(`${donde}: se oye «${c.falta.join(' ')}» y no está en el subtítulo.`);
      for (const [linea, s] of c.corridas) frena.push(`${donde}: «${linea}» sale ${Math.abs(s).toFixed(1)} s ${s > 0 ? 'antes' : 'después'} de oírse.`);
      if (tomas[i + 1]?.archivo === t.archivo && !sigue && tomas[i + 1].desde - t.hasta < .3) frena.push(`${donde}: entre esta toma y la siguiente se pierden ${Math.round(1000 * (tomas[i + 1].desde - t.hasta))} ms de voz.`);
      const b = await bordes(fuente, t.desde, t.hasta, oido, t.dice);
      for (const [cuando, seg, salta] of [['antes de la primera línea', b.cuela.antes, viene], ['después de la última palabra', b.cuela.despues, sigue]]) if (!salta && seg >= .15) frena.push(`${donde}: se oyen ${seg.toFixed(1)} s de voz ${cuando}. Se cuela un trozo de otra frase.`);
      for (const [lado, x, salta] of [['entra', b.entra, viene], ['sale', b.sale, sigue]]) if (!salta && x.nivel >= CALLADO + 3) {
        const mal = x.rota, como = `${donde}: ${lado} ${mal ? 'con la voz sonando' : 'muy justo'} (${x.nivel} dB${x.rota ? `, corta «${x.rota}»` : ''}). ${x.mejor === null ? 'No hay silencio cerca: escúchalo, o elige otra frase.' : `Hay silencio en ${x.mejor}.`}`;
        (mal ? frena : mirar).push(como);
      }
      if (!viene && b.margen[0] < .35 || !sigue && b.margen[1] < .35) mirar.push(`${donde}: ${nombre} no guarda 0,4 s fuera del corte y no se puede comprobar si falta algo.`);
    }

    // Texto escrito
    const escrito = [...(parte.se_lee ?? []), ...tomas.map((t) => t.rotulo ?? ''), ...(parte.toca?.opciones ?? [])].join(' '), dicho = tomas.flatMap((t) => (t.dice ?? []).map((d) => d[1])).join(' ');
    for (const [r, por] of PROHIBIDO) { const m = escrito.match(r); if (m) frena.push(`${n}: «${m[0]}» ${por}.`); }
    for (const [frase, por] of Object.entries(marca.historias.prohibido ?? {})) if (sinTildes(escrito).includes(sinTildes(frase))) frena.push(`${n}: «${frase}»: ${por}.`);
    if (marca.historias.espanol === 'de_tu' && NO_ES_DE_TU.test(escrito)) frena.push(`${n}: «${escrito.match(NO_ES_DE_TU)[0]}» no es español de España de tú.`);
    // Un número escrito necesita su fuente. El que solo se oye es de Pedro, pero si es una cifra de peso se mira igual.
    for (const c of new Set(escrito.match(NUMERO) ?? [])) { const de = parte.cifras?.[c]; if (!de) frena.push(`${n}: el número ${c} no tiene su fuente en «cifras».`); else if (/por confirmar|sin confirmar|\?/i.test(de)) espera.push(`${n}: confirmar el número ${c} (${de}).`); }
    if (/[%€$]|\d{3}|mil(lones|lón)?\b/.test(dicho)) mirar.push(`${n}: Pedro da una cifra. ¿Sigue siendo verdad y se puede publicar en esta cuenta?`);
    if (!clip && palabras(escrito).length > PALABRAS) frena.push(`${n}: ${palabras(escrito).length} palabras; el tope es ${PALABRAS}.`);

    // Dónde cae cada texto, con el mismo dibujo que se exportó
    const vistas = clip ? tomas.flatMap((toma) => lineas(toma).map((l) => ({ toma, dice: l.dice, medio: (l.desde + l.hasta) / 2, largo: l.hasta - l.desde }))) : [{}];
    let peor = Infinity;
    const acaba = new Map(tomas.map((t) => { const m = marcoDe(parte, t); return [t, m ? m.y + m.alto : ALTO]; }));
    for (const vista of vistas) {
      await pagina.pintar(parte, { ...opciones, dice: vista.dice, toma: vista.toma });
      const textos = await pagina.evaluar('medir()'), cara = vista.toma ? vista.toma.cara : caraDeFoto(parte.diseno, foto);
      if (clip) acaba.set(vista.toma, Math.max(acaba.get(vista.toma), ...textos.map((t) => t.caja[1] + t.caja[3])));
      for (const [i, t] of textos.entries()) {
        const [x, y, w, h] = t.caja, z = ZONAS[t.zona] ?? ZONAS.apoyo, corto = t.texto.slice(0, 40);
        if (x < z[0] || y < z[1] || x + w > z[2] || y + h > z[3]) frena.push(`${n}: «${corto}» se sale de la zona segura (x ${x} a ${x + w}, y ${y} a ${y + h}).`);
        if (t.cuerpo < CUERPO_MINIMO) frena.push(`${n}: «${corto}» mide ${t.cuerpo} px; el mínimo es ${CUERPO_MINIMO}.`);
        for (const o of textos.slice(i + 1)) if (choca(t.caja, o.caja, -4)) frena.push(`${n}: se pisan «${corto}» y «${o.texto.slice(0, 40)}».`);
        if (parte.toca && choca(t.caja, [parte.toca.x, parte.toca.y, parte.toca.ancho, parte.toca.alto], 36)) frena.push(`${n}: «${corto}» cae donde va la ${parte.toca.que}, o a menos de 36 píxeles.`);
        if (cara && choca(t.caja, cara, 24)) frena.push(`${n}: «${corto}» toca la cara de Pedro.`);
      }
      if (cara && parte.toca && choca([parte.toca.x, parte.toca.y, parte.toca.ancho, parte.toca.alto], cara, 24)) frena.push(`${n}: la ${parte.toca.que} cae sobre la cara de Pedro.`);
      if (vista.dice && palabras(vista.dice).length / vista.largo > 7.5) frena.push(`${n}: «${vista.dice.slice(0, 40)}» no da tiempo a leerse (${vista.largo.toFixed(1)} s).`);
      // Contraste contra el fondo de verdad
      await pagina.evaluar("document.body.classList.add('sin-texto')");
      const fondo = join(temporal, 'fondo.png');
      writeFileSync(fondo, await pagina.foto({ transparente: clip }));
      let entrada = ['-i', fondo];
      if (clip && textos.length) {
        const cuadro = join(temporal, 'cuadro.png'), fuente = materialDe(dia, vista.toma.archivo, marca).archivo;
        await correr('ffmpeg', ['-v', 'error', '-y', '-ss', String(vista.medio), '-i', fuente, '-i', fondo, '-filter_complex', `[0:v]${await filtroDeToma(fuente, vista.toma, marcoDe(parte, vista.toma))}[v];[v][1:v]overlay`, '-frames:v', '1', cuadro]);
        entrada = ['-i', cuadro];
      }
      await Promise.all(textos.map(async (t) => {
        const [x, y, w, h] = t.caja; if (x < 0 || y < 0 || x + w > ANCHO || y + h > ALTO) return;
        const crudo = t.propio ?? await pixeles(entrada, t.caja);
        for (const color of [t.color, ...t.acentos]) { const c = contraste(color, crudo); peor = Math.min(peor, c); if (c < (t.cuerpo >= 60 ? 3 : CONTRASTE)) frena.push(`${n}: «${t.texto.slice(0, 40)}» se lee mal contra el fondo (contraste ${c.toFixed(1)}).`); }
      }));
    }
    for (const [i, y] of [...acaba.values()].entries()) if (y < LLEGA && !parte.toca) frena.push(`${tomas.length > 1 ? `${n}, toma ${i + 1}` : n}: el vídeo y el texto acaban en ${y} y debajo queda la pantalla vacía. El vídeo llega hasta el borde, o el texto va en la franja de abajo, hasta cerca de 1500.`);
    if (parte.toca) { const h = parte.toca; if (h.x < 65 || h.x + h.ancho > 1015 || h.y < 269 || h.y + h.alto > 1500) frena.push(`${n}: el sitio para la ${h.que} queda fuera de la zona segura.`); if (!parte.a_mano) frena.push(`${n}: hay sitio para la ${h.que} y no dice qué se pone a mano.`); }

    // El archivo
    if (!existsSync(archivo)) { frena.push(`${n}: falta el archivo.`); continue; }
    const d = JSON.parse((await correr('ffprobe', ['-v', 'error', '-show_streams', '-show_format', '-of', 'json', archivo])).sale), im = d.streams.find((x) => x.codec_type === 'video'), so = d.streams.find((x) => x.codec_type === 'audio'), pesa = statSync(archivo).size / 1e6;
    if (im.width !== ANCHO || im.height !== ALTO) frena.push(`${n}: mide ${im.width}×${im.height}.`);
    if (parte.tipo === 'video') {
      const dura = Number(d.format.duration);
      if (im.codec_name !== 'h264' || im.pix_fmt !== 'yuv420p' || im.r_frame_rate !== `${CUADROS}/1` || so?.codec_name !== 'aac') frena.push(`${n}: formato ${im.codec_name}, ${im.pix_fmt}, ${im.r_frame_rate}, sonido ${so?.codec_name}.`);
      if (dura < 3 || dura > 60 || pesa > 100) frena.push(`${n}: dura ${dura.toFixed(1)} s y pesa ${pesa.toFixed(0)} MB; Instagram admite de 3 a 60 s y hasta 100 MB.`);
      if (clip && dura > 20) mirar.push(`${n}: dura ${dura.toFixed(0)} s. ¿Se aguanta entera?`);
      if (clip) {
        const { error } = await correr('ffmpeg', ['-hide_banner', '-i', archivo, '-af', 'ebur128', '-vn', '-f', 'null', '-']), lufs = Number(error.match(/Integrated loudness:\s+I:\s+(-?[\d.]+)/)[1]);
        if (Math.abs(lufs + 14) > 1.5) frena.push(`${n}: suena a ${lufs} LUFS; van −14.`);
      }
    } else if (im.codec_name !== 'mjpeg' || pesa > 8) frena.push(`${n}: ${im.codec_name} de ${pesa.toFixed(1)} MB; va JPEG de hasta 8.`);
    if (peor < 6) mirar.push(`${n}: el contraste más justo es ${peor.toFixed(1)}. Mírala en un móvil al sol.`);
  }
  await pagina.cerrar();
  rmSync(temporal, { recursive: true });

  // Una corrección toca solo lo que dice la nota
  if (p.version > 1) {
    const c = leerSi(join(v, 'cambios.json'), { cambiaron: [], quitadas: [], iguales: [] }), nota = p.nota ?? {}, otras = nota.tambien ?? {};
    if (!nota.texto || !nota.quien || !nota.que_hice) frena.push('A la versión nueva le falta la nota: quién, qué dijo y qué se hizo.');
    if (!existsSync(join(dia, 'pantallas', `v${nota.sobre_version}`, 'pieza.json'))) frena.push(`La nota es sobre la versión ${nota.sobre_version}, que no existe.`);
    else if (nota.sobre_version !== p.version - 1) mirar.push(`La nota se escribió viendo la versión ${nota.sobre_version} y la última era la ${p.version - 1}. ¿Lo que pide sigue ahí?`);
    for (const x of c.cambiaron) if (x.n !== nota.parte && !otras[x.n]) frena.push(`La pantalla ${x.n} ${x.antes ? 'cambió' : 'es nueva'} y la nota no lo pide ni se explica por qué.`);
    for (const x of c.quitadas) if (!otras[x.n] && !(nota.quita ?? []).includes(x.n)) frena.push(`La pantalla ${x.n} estaba en la versión ${p.version - 1} y ya no está. La nota no pide quitarla.`);
    if (![...c.cambiaron, ...c.quitadas].some((x) => x.n === nota.parte)) frena.push(`La nota es sobre la pantalla ${nota.parte} y esa no cambió.`);
    for (const i of c.iguales) if (huella(join(v, i.archivo)) !== huella(join(dia, 'pantallas', `v${p.version - 1}`, i.archivo))) frena.push(`La pantalla ${i.n} no es el mismo archivo de antes.`);
  }
  return de;
}

const marcaDeVideo = (que) => { const m = que.match(/(\d{1,2}) (ene|feb|mar|abr|may|jun|jul|ago|sep|oct|nov|dic)\b/); return m && `${m[1]}-${m[2]}`; };
const seTocan = (a, b, aire = 0) => a.que === b.que && a.desde < b.hasta + aire && b.desde < a.hasta + aire;

function comprobarSemana(carpeta, dias) {
  const e = leer(join(carpeta, 'semana.json')), frena = [], espera = [], mirar = [], plan = dias.find((d) => !d.marca.falta)?.marca.historias ?? {};
  const normales = dias.filter((d) => d.p.funcion !== 'campana').sort((a, b) => a.p.fecha.localeCompare(b.p.fecha)), quiere = { ...plan.dias, ...e.dias };
  for (let f = e.desde; e.hasta && f <= e.hasta; f = new Date(Date.parse(f + 'T12:00:00Z') + 864e5).toISOString().slice(0, 10)) {
    const ese = normales.filter((x) => x.p.fecha === f), dia = diaDe(f), toca = quiere[dia];
    if (ese.length > 1) frena.push(`El ${dia} ${f} tiene ${ese.length} secuencias: ${ese.map((d) => basename(d.dia)).join(' y ')}. Va una.`);
    if (!ese.length && toca && toca !== 'nada') frena.push(`Falta el ${dia} ${f}.`);
    // La alternativa es de la función, no del día: si la invitación se mueve, su «si falta» va con ella.
    for (const d of ese) if (toca && toca !== 'nada' && d.p.funcion !== toca && d.p.funcion !== plan.si_falta?.[toca]) d.frena.push(`El plan dice «${toca}» para el ${dia} y esto es «${d.p.funcion}».`);
  }
  // Las ventas: una por semana, y las de una campaña que alguien confirmó, con su tope de avisos
  const ventas = normales.filter((d) => d.p.cierre).length, avisos = dias.filter((d) => d.p.funcion === 'campana').length, c = e.campana, tope = c?.sustituye_invitacion ? 0 : plan.ventas_por_semana ?? 1;
  if (ventas > tope) frena.push(`Hay ${ventas} días que piden algo; ${c?.sustituye_invitacion ? 'en esta campaña solo piden los avisos' : `va ${tope} por semana`}.`);
  if (avisos && !c) frena.push(`Hay ${avisos} aviso${avisos > 1 ? 's' : ''} de campaña y semana.json no dice cuál es, hasta cuándo ni quién la confirmó.`);
  if (c && avisos > (c.avisos ?? 0)) frena.push(`Hay ${avisos} avisos de «${c.que}» y se acordaron ${c.avisos ?? 0}.`);
  if (c && avisos && !c.confirmado_por) espera.push(`Que alguien confirme la campaña «${c.que}»${c.avisos > 1 ? ` y sus ${c.avisos} avisos` : ''}.`);

  // Aire: ni la misma toma dos veces en la semana, ni el mismo ejemplo dos días seguidos, ni la misma foto
  const gastado = dias.flatMap((d) => d.usado), minutos = (d) => d.p.partes.filter((q) => q.fuente?.minuto && q.fuente.que).map((q) => ({ que: q.fuente.que, desde: aSegundos(q.fuente.minuto), hasta: aSegundos(q.fuente.minuto) + 5 }));
  gastado.forEach((a, i) => { const b = gastado.slice(0, i).find((x) => seTocan(a, x) && !(x.dia === a.dia && x.n === a.n)); if (b) dias.find((d) => basename(d.dia) === a.dia).frena.push(`Pantalla ${a.n}: repite el trozo ${aMinuto(b.desde)} de ${b.dia}.`); });
  normales.slice(1).forEach((d, i) => {
    const antes = normales[i], m = minutos(d).find((x) => minutos(antes).some((y) => seTocan(x, y, 45)));
    if (m && antes.p.fecha !== d.p.fecha) d.frena.push(`Usa el mismo ejemplo que ${basename(antes.dia)} (${m.que}, ${aMinuto(m.desde)}).`);
    const a = antes.p.partes[0].diseno, b = d.p.partes[0].diseno;
    if (!esClip(d.p.partes[0]) && a.fondo === b.fondo && a.plantilla === b.plantilla && Boolean(a.foto) === Boolean(b.foto)) d.mirar.push(`Abre con la misma composición que ${basename(antes.dia)}.`);
  });
  const fotos = new Map();
  for (const d of dias) for (const q of d.p.partes) if (q.diseno.foto) { const f = basename(q.diseno.foto); if (fotos.has(f)) d.frena.push(`Pantalla ${q.n}: repite la foto de ${fotos.get(f)}.`); fotos.set(f, basename(d.dia)); }
  const conToque = normales.filter((d) => d.p.partes.some((q) => q.toca)).length;
  if (normales.length >= 5 && conToque < 3) mirar.push(`Solo ${conToque} de ${normales.length} días tienen algo que tocar: falta una encuesta o una caja de preguntas.`);

  // Lo que ya salió otras semanas
  if (!e.ya_salio) mirar.push('Sin comprobar si algo de esto ya salió: nadie dijo qué se publicó antes («ya_salio» en semana.json).');
  else for (const x of e.ya_salio.flatMap((r) => typeof r === 'string' ? leer(join(carpeta, r)) : [r]).map((x) => ({ ...x, desde: aSegundos(x.desde), hasta: aSegundos(x.hasta) }))) for (const g of gastado) if (seTocan(g, x)) {
    const d = dias.find((y) => basename(y.dia) === g.dia), como = `Pantalla ${g.n}: ese trozo ya salió el ${x.fecha} en ${x.cuenta}.`;
    (x.cuenta === g.cuenta ? d.frena : d.mirar).push(como);
  }
  writeFileSync(join(carpeta, 'usado.json'), JSON.stringify(gastado.map(({ dia, n, ...x }) => ({ ...x, desde: aMinuto(x.desde), hasta: aMinuto(x.hasta) })), null, 1) + '\n');
  return { frena, espera, mirar };
}

const { carpetas: lista, reservados, fuentes } = encargo(process.argv.slice(2)), carpetas = diasDe(lista);
if (!carpetas.length) { console.error('Falta decir qué comprobar: node comprobar.mjs CARPETA'); process.exit(2); }
const navegador = await abrirNavegador();
try {
  const hechos = [], cola = [...carpetas];
  // De a tres, para no llenar la memoria.
  await Promise.all([1, 2, 3].map(async () => { while (cola.length) hechos.push(await comprobarDia(navegador, cola.shift(), { fuentes, reservados })); }));
  hechos.sort((a, b) => a.dia.localeCompare(b.dia));
  const decir = (nombre, r) => {
    const estado = r.frena.length ? 'frena' : r.espera.length ? 'espera' : 'lista', x = { estado, frena: [...new Set(r.frena)], espera: [...new Set(r.espera)], mirar: [...new Set(r.mirar)] };
    console.log(`\n${nombre}: ${estado.toUpperCase()}`);
    for (const [k, t] of [['frena', 'FRENA  '], ['espera', 'ESPERA '], ['mirar', 'MIRAR  ']]) for (const y of x[k]) console.log(`  ${t} ${y}`);
    if (estado === 'frena') process.exitCode = 1;
    return JSON.stringify(x, null, 2) + '\n';
  };
  const semanas = lista.filter((c) => existsSync(join(c, 'semana.json')));
  for (const c of semanas) writeFileSync(join(c, 'revision.json'), decir('La semana', comprobarSemana(c, hechos.filter((h) => resolve(dirname(h.dia)) === resolve(c)))));
  for (const h of hechos) writeFileSync(join(h.dia, 'revision.json'), decir(basename(h.dia), h));
  for (const c of new Set([...semanas, ...hechos.filter((h) => !existsSync(join(dirname(h.dia), 'semana.json'))).map((h) => h.dia)])) console.log(`\nPara mirar: ${await escribirPagina([c])}`);
} finally { await navegador.cerrar(); }
