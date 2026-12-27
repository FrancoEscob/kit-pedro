#!/usr/bin/env python3
"""Dibuja y comprueba miniaturas de YouTube de 1280 x 720. PIEZA es una carpeta con pieza.json, un N.html por opción e img/.

  candidatas VIDEO DESDE CUANTAS SALIDA.jpg   fotogramas seguidos, dos por segundo, con su segundo
  foto PIEZA                                  pruebas/hoja.jpg: cada una en grande y a tamaño de móvil, con su título
  comprueba PIEZA                             lo que se puede medir
  saca PIEZA CARPETA                          una N.jpg por opción
"""
import base64, html, json, os, re, subprocess, sys
from pathlib import Path

sys.dont_write_bytecode = True
MOTOR = Path(__file__).resolve().parent
sys.path.insert(0, str(MOTOR.parent.parent / "carruseles/motor"))
import pieza as comun  # la marca, con sus letras y colores, es la misma para todos los formatos

ANCHO, ALTO = 1280, 720
TELEFONO = 336  # lo que ocupa en la lista de un teléfono, a doble densidad
DURACION = (1130, 640)  # desde ahí hasta la esquina, YouTube pone cuánto dura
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

    def foto(self, calidad=93):
        return self.p.screenshot(type="jpeg", quality=calidad)


CAJAS = """()=>{const e=document.querySelector('#texto');if(!e)return null;const r=document.createRange();r.selectNodeContents(e);
 const s=getComputedStyle(e),c=s.color.match(/[\\d.]+/g).slice(0,3).map(Number);
 return {letra:parseFloat(s.fontSize),color:c,lineas:[...r.getClientRects()].filter(q=>q.width>2).map(q=>{const a=q.height*.14;return [q.left,q.top+a,q.right,q.bottom-a]})}}"""
PIXELES = """async([src,[x0,y0,x1,y1]])=>{const i=new Image();i.src=src;await i.decode();const o=new OffscreenCanvas(i.width,i.height),x=o.getContext('2d');x.drawImage(i,0,0);
 const w=Math.max(1,Math.round(x1-x0)),h=Math.max(1,Math.round(y1-y0)),d=x.getImageData(Math.round(x0),Math.round(y0),w,h).data,s=[];for(let k=0;k<d.length;k+=4*37)s.push([d[k],d[k+1],d[k+2]]);return s}"""


def luz(c):
    f = [(v / 255 / 12.92) if v / 255 <= 0.03928 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * f[0] + 0.7152 * f[1] + 0.0722 * f[2]


def del_texto(P):
    mal = []
    if not 1 <= len(P["miniaturas"]) <= 3:
        mal.append("van de una a tres miniaturas")
    if not 1 <= len(P["titulos"]) <= 5:
        mal.append("van de uno a cinco títulos")
    for t in P["titulos"]:
        n = len(t["texto"])
        if not 15 <= n <= 90:
            mal.append(f'el título «{t["texto"]}» tiene {n} letras: van de 15 a 90, mejor de 30 a 65')
        if re.search(r"[\U0001F300-\U0001FAFF]|[A-ZÁÉÍÓÚÑ]{4,} [A-ZÁÉÍÓÚÑ]{4,}", t["texto"]):
            mal.append(f'el título «{t["texto"]}» grita o lleva emojis')
    textos = [m["texto"].replace("\n", " ").lower() for m in P["miniaturas"]]
    if len(set(textos)) != len(textos):
        mal.append("dos miniaturas dicen lo mismo")
    for m in P["miniaturas"]:
        w = len(m["texto"].split())
        if w > 6:
            mal.append(f'la {m["n"]} lleva {w} palabras: como mucho seis')
    return mal


def comprueba(d, P, nav):
    mal = del_texto(P)
    for m in P["miniaturas"]:
        cual = f'la miniatura {m["n"]}'
        nav.abre(d, P, m)
        mal += [f"{cual}: {x}" for x in nav.fallos]
        cara = m.get("cara")
        if cara and cara[3] < 0.3:
            mal.append(f"{cual}: la cara ocupa el {cara[3]:.0%} del alto; en el móvil no se ve. Al menos un tercio")
        if not m["texto"].strip():
            continue
        q = nav.p.evaluate(CAJAS)
        if q is None:
            mal.append(f"{cual}: el dibujo no pone {{{{texto}}}}")
            continue
        if q["letra"] < 88:
            mal.append(f'{cual}: la letra mide {q["letra"]:.0f} px y en el móvil no se lee; el mínimo es 88')
        nav.p.add_style_tag(content="#texto,#texto *{color:transparent!important;text-shadow:none!important;-webkit-text-stroke:0!important}")
        fondo = "data:image/png;base64," + base64.b64encode(nav.p.screenshot(type="png")).decode()
        for x0, y0, x1, y1 in q["lineas"]:
            if x0 < 24 or y0 < 18 or x1 > ANCHO - 24 or y1 > ALTO - 18:
                mal.append(f"{cual}: el texto se sale o queda pegado al borde")
            if x1 > DURACION[0] and y1 > DURACION[1]:
                mal.append(f"{cual}: el texto queda debajo de la duración, abajo a la derecha")
            if cara:
                a, b, w, h = cara[0] * ANCHO, cara[1] * ALTO, cara[2] * ANCHO, cara[3] * ALTO
                if min(x1, a + w) - max(x0, a) > 6 and min(y1, b + h) - max(y0, b) > 6:
                    mal.append(f"{cual}: el texto pisa la cara")
            c = sorted((max(luz(q["color"]), luz(p)) + 0.05) / (min(luz(q["color"]), luz(p)) + 0.05) for p in nav.p.evaluate(PIXELES, [fondo, [max(0, x0), max(0, y0), min(ANCHO, x1), min(ALTO, y1)]]))
            if c and c[len(c) // 10] < 3:
                mal.append(f"{cual}: el texto se pierde con el fondo (contraste {c[len(c) // 10]:.1f}, mínimo 3)")
    return list(dict.fromkeys(mal))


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
    elif modo in ("foto", "comprueba", "saca"):
        d = Path(a[0]).resolve()
        P = lee(d / "pieza.json")
        with Navegador() as nav:
            if modo == "comprueba":
                mal = comprueba(d, P, nav)
                for x in mal:
                    print("ERROR    ", x)
                print(f"{len(mal)} errores")
                sys.exit(bool(mal))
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
