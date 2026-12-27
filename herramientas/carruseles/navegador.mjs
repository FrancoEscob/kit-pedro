// Navegador invisible para las herramientas de carruseles: el de render del kit (npm run instalar).
// Las páginas locales se tratan como ajenas: no salen a internet, no ejecutan scripts y solo leen las carpetas de `lee`.
import { execFileSync } from "node:child_process";
import { existsSync, realpathSync } from "node:fs";
import { dirname, isAbsolute, join, relative, resolve, sep } from "node:path";
import { fileURLToPath } from "node:url";

/** La carpeta de un HTML o, si es de una marca, la que tiene MARCA.md. */
export function carpetaDe(archivo) {
  const carpeta = dirname(realpathSync(archivo));
  return existsSync(join(carpeta, "..", "MARCA.md")) ? dirname(carpeta) : carpeta;
}

/** Si una dirección es https y del dominio o de un subdominio suyo. */
export function esDe(dominio, url) {
  if (!URL.canParse(url)) return false;
  const { protocol, hostname } = new URL(url);
  return protocol === "https:" && (hostname === dominio || hostname.endsWith(`.${dominio}`));
}

/** Con `sitio`, abre solo ese dominio de internet, también tras una redirección. Es para bajar.mjs. */
export async function abrirNavegador({ ancho = 1080, alto = 1350, lee = [], sitio = "" } = {}) {
  let puppeteer, chrome;
  try {
    puppeteer = (await import("puppeteer-core")).default;
    const cli = join(resolve(import.meta.dirname, "..", ".."), "node_modules", "hyperframes", "bin", "hyperframes.mjs");
    chrome = execFileSync(process.execPath, [cli, "browser", "path"], {
      encoding: "utf8", env: { ...process.env, HYPERFRAMES_NO_UPDATE_CHECK: "1", DO_NOT_TRACK: "1" },
    }).trim().split("\n").pop();
  } catch {
    console.error("Falta el navegador de render. Ejecuta: npm run instalar");
    process.exit(1);
  }
  const carpetas = lee.map((c) => realpathSync(c));
  const dentro = (ruta) => carpetas.some((c) => {
    const r = relative(c, ruta);
    return r !== ".." && !r.startsWith(`..${sep}`) && !isAbsolute(r);
  });
  const permitido = (url) => {
    if (/^(data|blob|about):/.test(url)) return true;
    try {
      const ruta = fileURLToPath(url); // falla con todo lo que no sea file:
      return dentro(ruta) && (!existsSync(ruta) || dentro(realpathSync(ruta)));
    } catch {
      return false;
    }
  };

  // El corte de pedidos no ve las conexiones que Chrome adelanta (preconnect): sin nombres que resolver, tampoco salen.
  const args = ["--force-color-profile=srgb", "--lang=es", ...(sitio ? [] : ["--host-resolver-rules=MAP * ~NOTFOUND"])];
  const navegador = await puppeteer.launch({ executablePath: chrome, args })
    // Algunos Linux y los contenedores no dejan a Chrome crear su aislamiento.
    .catch(() => puppeteer.launch({ executablePath: chrome, args: [...args, "--no-sandbox"] }));
  const pestana = await navegador.newPage();
  const cortados = new Set();
  const pasa = (r) => (sitio ? !r.isNavigationRequest() || r.frame() !== pestana.mainFrame() || esDe(sitio, r.url()) : permitido(r.url()));
  if (!sitio) await pestana.setJavaScriptEnabled(false);
  await pestana.setRequestInterception(true);
  pestana.on("request", (r) => {
    if (pasa(r)) return r.continue();
    cortados.add(r.url());
    return r.abort();
  });
  const pagina = {
    /** Lo que pidió la página y no se cargó. */
    cortados,
    tamano: (width, height) => pestana.setViewport({ width, height }),
    async ir(url, reposo = 500) {
      await pestana.goto(url, { waitUntil: "load", timeout: 30000 });
      await pestana.waitForNetworkIdle({ idleTime: reposo, timeout: 30000 }).catch(() => {});
    },
    evaluar: (expresion) => pestana.evaluate(expresion),
    async captura({ recorte, formato = "png", calidad = 90, completa = false } = {}) {
      // Puppeteer devuelve un Uint8Array, que desde Node 25 no pasa a base64 con toString.
      return Buffer.from(await pestana.screenshot({ type: formato, fullPage: completa, ...(recorte && { clip: recorte }), ...(formato === "jpeg" && { quality: calidad }) }));
    },
    esperar: (ms) => new Promise((r) => setTimeout(r, ms)),
    cerrar: () => navegador.close(),
  };
  await pagina.tamano(ancho, alto);
  return pagina;
}
