// Lo primero, antes de armar nada y también al corregir: ¿se puede usar esto, en esta cuenta y en esta fecha?
import { esClip, marcaDe, materialDe } from './comun.mjs';

const textos = (x) => typeof x === 'string' ? [x] : x && typeof x === 'object' ? Object.values(x).flatMap(textos) : [];

// `arma: false` quiere decir que ni siquiera se dibuja una prueba.
export function permisos(dia, p, semana, reservados) {
  const marca = marcaDe(p.cuenta), frena = [], espera = [];
  if (marca.falta) return { marca, frena: [marca.falta], espera, mirar: [], arma: false };
  if (semana.cuenta && semana.cuenta !== p.cuenta) frena.push(`La semana es de «${semana.cuenta}» y este día es de «${p.cuenta}».`);
  if (!/^\d{4}-\d\d-\d\d$/.test(p.fecha ?? '')) frena.push('Falta la fecha en que se publica. Sin ella no se sabe si un permiso sigue valiendo.');

  let pregunta = false;
  const mirar = (n, que, f) => {
    if (!f?.que || !f.permiso) return frena.push(`${n}: no dice de dónde sale ${que} o con qué permiso.`);
    // La cuenta y la fecha se miran siempre que estén escritas, también en lo público.
    if (f.cuentas && !f.cuentas.includes(p.cuenta)) return frena.push(`${n}: ${que} se puede usar en ${f.cuentas.join(' y ')}, no en ${p.cuenta}.`);
    if (f.hasta && f.hasta < p.fecha) return frena.push(`${n}: el permiso de ${que} venció el ${f.hasta}.`);
    if (f.permiso === 'publico') return;
    if (f.permiso === 'preguntar') { pregunta = true; return espera.push(`Permiso para usar ${que} de «${f.que}» (${n.toLowerCase()}). Hasta el sí no se arma.`); }
    if (f.permiso !== 'autorizado') return frena.push(`${n}: ${que} tiene permiso «${f.permiso}».`);
    if (!f.autorizado_por || !f.fecha || !f.cuentas?.length) frena.push(`${n}: ${que} dice «autorizado» y falta quién, cuándo o para qué cuentas.`);
  };
  for (const parte of p.partes) {
    const n = `Pantalla ${parte.n}`;
    mirar(n, 'lo que se cuenta', parte.fuente);
    const archivos = [...(esClip(parte) ? parte.diseno.tomas.map((t) => t.archivo) : []), ...(parte.diseno.foto ? [parte.diseno.foto] : [])];
    for (const a of new Set(archivos)) mirar(n, a.split('/').pop(), materialDe(dia, a, marca).ficha);
  }
  if (p.cierre?.vence && p.cierre.vence.slice(0, 10) < p.fecha) frena.push(`Lo que se pide venció el ${p.cierre.vence}.`);

  // Con o sin tilde. En minúscula puede ser una palabra corriente («paz», por ejemplo): se avisa y lo mira una persona.
  const todo = textos(p).join(' \n ').normalize('NFD').replace(/[\u0300-\u036f]/g, ''), mirarlo = [];
  for (const r of reservados ?? []) {
    const m = todo.match(new RegExp(`(?<!\\p{L})${r.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}(?!\\p{L})`, 'iu'));
    if (m) (/\p{Lu}/u.test(m[0][0]) ? frena : mirarlo).push('Aparece un nombre reservado, en una pantalla o en las notas. No se escribe cuál.');
  }
  return { marca, frena, espera, mirar: mirarlo, arma: !frena.length && !pregunta };
}
