// Maneja Chromium sin instalar nada: Node 22 o más ya trae WebSocket.
import { spawn } from 'node:child_process';
import { existsSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

import { SKILL } from './comun.mjs';
export { SKILL };
export const ANCHO = 1080, ALTO = 1920, CUADROS = 25;

function ejecutable() {
  const lista = [process.env.CHROMIUM, '/usr/bin/chromium', '/usr/bin/chromium-browser', '/usr/bin/google-chrome',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'];
  const uno = lista.find((x) => x && existsSync(x));
  if (!uno) throw new Error('No aparece Chromium. Se ejecuta con «node kit.mjs historias …» y, si falta, «node kit.mjs instalar».');
  return uno;
}

export async function abrirNavegador() {
  const perfil = mkdtempSync(join(tmpdir(), 'historias-'));
  // Sin el encierro propio de Chromium: solo abre las plantillas de esta guía.
  const proceso = spawn(ejecutable(), ['--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files',
    '--force-color-profile=srgb', '--font-render-hinting=none', '--remote-debugging-port=0', `--user-data-dir=${perfil}`, 'about:blank'],
  { stdio: ['ignore', 'ignore', 'pipe'] });
  const direccion = await new Promise((ok, mal) => {
    let texto = '';
    const reloj = setTimeout(() => mal(new Error('Chromium no arrancó en 20 segundos:\n' + texto.slice(-800))), 20000);
    proceso.stderr.on('data', (d) => {
      texto += d;
      const m = texto.match(/DevTools listening on (ws:\S+)/);
      if (m) { clearTimeout(reloj); ok(m[1]); }
    });
    proceso.on('exit', () => mal(new Error('Chromium se cerró:\n' + texto.slice(-800))));
  });
  const canal = new WebSocket(direccion);
  await new Promise((ok, mal) => { canal.onopen = ok; canal.onerror = mal; });
  let turno = 0;
  const espera = new Map();
  canal.onmessage = ({ data }) => {
    const m = JSON.parse(data);
    if (!espera.has(m.id)) return;
    const [ok, mal] = espera.get(m.id);
    espera.delete(m.id);
    m.error ? mal(new Error(m.error.message)) : ok(m.result);
  };
  const pedir = (method, params = {}, sessionId) => new Promise((ok, mal) => {
    espera.set(++turno, [ok, mal]);
    canal.send(JSON.stringify({ id: turno, method, params, sessionId }));
  });

  async function abrirPagina(archivo = join(SKILL, 'plantillas/pantalla.html'), ancho = ANCHO, alto = ALTO) {
    const { targetId } = await pedir('Target.createTarget', { url: 'about:blank' });
    const { sessionId } = await pedir('Target.attachToTarget', { targetId, flatten: true });
    const p = (metodo, datos) => pedir(metodo, datos, sessionId);
    const evaluar = async (expression) => {
      const r = await p('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
      if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description ?? r.exceptionDetails.text);
      return r.result.value;
    };
    await p('Emulation.setDeviceMetricsOverride', { width: ancho, height: alto, deviceScaleFactor: 1, mobile: false });
    await p('Page.navigate', { url: pathToFileURL(archivo).href });
    while (await evaluar('document.readyState') !== 'complete' || await evaluar('location.href') === 'about:blank') await new Promise((r) => setTimeout(r, 25));
    return {
      evaluar,
      ponerTema: (css) => evaluar(`ponerTema(${JSON.stringify(css)})`),
      pintar: (parte, opciones = {}) => evaluar(`pintar(${JSON.stringify(parte)}, ${JSON.stringify(opciones)})`),
      async foto({ formato = 'png', calidad, transparente = false, recorte } = {}) {
        await p('Emulation.setDefaultBackgroundColorOverride', transparente ? { color: { r: 0, g: 0, b: 0, a: 0 } } : {});
        const { data } = await p('Page.captureScreenshot', { format: formato, quality: calidad, clip: recorte && { ...recorte, scale: 1 }, captureBeyondViewport: Boolean(recorte) });
        return Buffer.from(data, 'base64');
      },
      cerrar: () => pedir('Target.closeTarget', { targetId }),
    };
  }
  return {
    abrirPagina,
    async cerrar() {
      canal.close();
      const fin = new Promise((ok) => proceso.once('exit', ok));
      proceso.kill();
      await fin;
      rmSync(perfil, { recursive: true, force: true, maxRetries: 10, retryDelay: 200 });
    },
  };
}

export function correr(programa, argumentos, entrada) {
  return new Promise((ok, mal) => {
    const h = spawn(programa, argumentos, { stdio: [entrada ? 'pipe' : 'ignore', 'pipe', 'pipe'] });
    const sale = [], error = [];
    h.stdout.on('data', (d) => sale.push(d));
    h.stderr.on('data', (d) => error.push(d));
    h.on('error', mal);
    h.on('close', (c) => c === 0 ? ok({ sale: Buffer.concat(sale), error: String(Buffer.concat(error)) })
      : mal(new Error(`${programa} falló (${c}):\n${String(Buffer.concat(error)).slice(-1500)}`)));
    if (entrada) { h.stdin.on('error', () => {}); entrada(h.stdin); }
  });
}
