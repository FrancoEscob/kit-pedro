#!/usr/bin/env python3
"""Dibuja miniaturas de YouTube de 1280 x 720. PIEZA es una carpeta con pieza.json, un N.html por opción e img/.

  candidatas VIDEO DESDE CUANTAS SALIDA.jpg   fotogramas seguidos, dos por segundo, con su segundo
  foto PIEZA                                  pruebas/hoja.jpg: cada una en grande y a tamaño de teléfono, con su título
  saca PIEZA CARPETA                          una N.jpg por opción
"""
import base64, html, json, os, subprocess, sys
from pathlib import Path

sys.dont_write_bytecode = True
MOTOR = Path(__file__).resolve().parent
sys.path.insert(0, str(MOTOR.parent.parent / "carruseles/motor"))
import pieza as comun  # la marca, con sus letras y colores, es la misma para todos los formatos

ANCHO, ALTO = 1280, 720
TELEFONO = 336  # lo que ocupa en la lista de un teléfono, a doble densidad
lee = lambda f: json.loads(Path(f).read_text("utf-8"))


class Navegador:
    def __enter__(self):
        from playwright.sync_api import sync_playwright
        self.pw = sync_playwright().start()
        op = {"executable_path": os.environ["CARRUSELES_CHROMIUM"]} if os.environ.get("CARRUSELES_CHROMIUM") else {}
        self.b = self.pw.chromium.launch(args=["--no-sandbox", "--allow-file-access-from-files", "--force-color-profile=srgb", "--host-resolver-rules=MAP * ~NOTFOUND"], **op)
        self.p = self.b.new_page(viewport={"width": ANCHO, "height": ALTO})
        self.fallos = []
        self.p.on("requestfailed", lambda r: self.fallos.append("no se pudo cargar " + r.url.split("/")[-1]))
        return self

    def __exit__(self, *_):
        self.b.close()
        self.pw.stop()

    def abre(self, d, P, m):
        marca = comun.Marca(P["marca"])
        letras = marca.d["letras"]
        caras = "".join(f"@font-face{{font-family:'{k}';src:url({a['ruta'].as_uri()}) format('woff2');font-weight:{a['peso']};font-style:{a['estilo']};{'font-stretch:' + a['ancho'] + ';' if a.get('ancho') else ''}}}" for k, v in marca.letras.items() for a in v)
        papel = "".join(f"--{k}:{v};" for k, v in next(iter(marca.d["papeles"].values())).items())
        f = d / f'{m["n"]}.html'
        if not f.is_file():
            raise SystemExit(f"falta el dibujo {f.name}")
        texto = f'<span id="texto">{html.escape(m["texto"]).replace(chr(10), "<br>")}</span>'
        dibujo = f.read_text("utf-8").replace("{{texto}}", texto).replace("{{marca}}", marca.dir.as_uri())
        t = d / ".armado.html"
        t.write_text(f'<!doctype html><meta charset="utf-8"><base href="{d.resolve().as_uri()}/"><style>{caras}:root{{--titular:"{letras["titular"]}";--texto:"{letras["texto"]}";{papel}}}*{{margin:0;padding:0;box-sizing:border-box}}body{{width:{ANCHO}px;height:{ALTO}px;overflow:hidden;position:relative;background:#000;font-family:var(--texto)}}</style>{dibujo}', "utf-8")
        self.fallos.clear()
        self.p.set_viewport_size({"width": ANCHO, "height": ALTO})
        self.p.goto(t.as_uri())
        self.p.evaluate("()=>document.fonts.ready.then(()=>Promise.all([...document.images].map(i=>i.decode().catch(()=>{}))))")
        t.unlink()
        if self.fallos:
            raise SystemExit(f"{f.name}: " + "; ".join(dict.fromkeys(self.fallos)))

    def foto(self, calidad=93):
        return self.p.screenshot(type="jpeg", quality=calidad)


def hoja(nav, fotos, P, sal):
    u = lambda b: "data:image/jpeg;base64," + base64.b64encode(b).decode()
    titulo = html.escape(P["titulos"][0]["texto"]) if P["titulos"] else ""
    c = "".join(f'<div style="display:flex;gap:28px;margin-bottom:28px"><img src="{u(b)}" width="960"><div style="width:{TELEFONO}px"><img src="{u(b)}" width="{TELEFONO}" style="border-radius:16px"><p style="font:600 26px/1.3 sans-serif;margin-top:12px">{titulo}</p><img src="{u(b)}" width="168" style="margin-top:28px"></div></div>' for b in fotos)
    nav.p.set_content(f'<body style="margin:0;padding:24px;background:#fff;width:max-content">{c}')
    nav.p.evaluate("()=>Promise.all([...document.images].map(i=>i.decode()))")
    q = nav.p.locator("body").bounding_box()
    nav.p.set_viewport_size({"width": int(q["width"]), "height": int(q["height"])})
    Path(sal).parent.mkdir(parents=True, exist_ok=True)
    nav.p.screenshot(path=str(sal), type="jpeg", quality=88)
    print(sal)


def candidatas(video, desde, cuantas, sal):
    marca = "drawtext=text='%{pts\\:flt\\:" + str(desde) + "}':x=10:y=10:fontsize=30:fontcolor=white:box=1:boxcolor=black@0.6"
    filtro = lambda con: f"fps=2,scale=480:-2,{con}tile=4x{-(-cuantas // 4)}"
    orden = lambda con: ["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", str(desde), "-i", video, "-vf", filtro(con), "-frames:v", "1", "-q:v", "3", sal]
    # Un ffmpeg sin letras no sabe escribir el segundo: van seguidos, de a dos por segundo, y se cuenta.
    if subprocess.run(orden(marca + ","), capture_output=True).returncode:
        subprocess.run(orden(""), check=True)
        print(f"Van dos por segundo desde el {desde}, de izquierda a derecha.")
    print(sal)


if __name__ == "__main__":
    modo, *a = sys.argv[1:] or [""]
    if modo == "candidatas":
        candidatas(a[0], float(a[1]), int(a[2]), a[3])
    elif modo in ("foto", "saca"):
        d = Path(a[0]).resolve()
        P = lee(d / "pieza.json")
        with Navegador() as nav:
            fotos = []
            for m in P["miniaturas"]:
                nav.abre(d, P, m)
                fotos.append(nav.foto())
            if modo == "foto":
                hoja(nav, fotos, P, d / "pruebas/hoja.jpg")
            else:
                Path(a[1]).mkdir(parents=True, exist_ok=True)
                for m, b in zip(P["miniaturas"], fotos):
                    (Path(a[1]) / f'{m["n"]}.jpg').write_bytes(b)
    else:
        raise SystemExit(__doc__)
