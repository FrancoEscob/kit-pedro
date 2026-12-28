"""Abre las láminas en un navegador invisible y las enseña."""
import base64, html, json, os, re, shutil, subprocess, tempfile
from pathlib import Path
from pieza import ALTO, ANCHO, FPS, fin

# Un JPG usa otra tabla de color que el vídeo: sin esto la piel cambia de tono.
A_JPG = "scale=in_color_matrix=bt709:out_color_matrix=bt601:out_range=pc,format=yuvj444p"


def corre(*a, **k):
    r = subprocess.run([str(x) for x in a], stdin=subprocess.DEVNULL, capture_output=True, **k)
    if r.returncode:
        fin(f"{a[0]} no pudo: {r.stderr.decode(errors='replace').strip()[-400:]}")
    return r.stdout


def mide(f):
    return json.loads(corre("ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration", "-of", "json", f))


class Navegador:
    def __init__(self):
        from playwright.sync_api import sync_playwright
        self.pw = sync_playwright().start()
        base = ["--mute-audio", "--allow-file-access-from-files", "--force-color-profile=srgb", "--disable-lcd-text", "--font-render-hinting=none", "--host-resolver-rules=MAP * ~NOTFOUND"]
        op = {"executable_path": os.environ["CARRUSELES_CHROMIUM"]} if os.environ.get("CARRUSELES_CHROMIUM") else {}
        try:
            self.b = self.pw.chromium.launch(args=base, **op)
        except Exception:  # dentro de otro encierro no puede hacer el suyo
            self.b = self.pw.chromium.launch(args=base + ["--no-sandbox"], **op)
        self.p = self.b.new_page(viewport={"width": ANCHO, "height": ALTO})
        self.fallos = []
        self.p.on("pageerror", lambda e: self.fallos.append(f"el dibujo da error: {e}"))
        self.p.on("requestfailed", lambda r: self.fallos.append("no encuentro " + r.url.removeprefix("file://")))

    def abre(self, P, f):
        """Deja la lámina abierta. Devuelve cuánto dura si es un vídeo, o None. Un vídeo lleva `data-dura` en el body, o un trozo con voz."""
        arma = P.dir / ".armado"
        arma.mkdir(exist_ok=True)
        pagina = arma / f"{f.stem}.html"
        pagina.write_text(P.html(f), "utf-8")
        self.fallos.clear()
        self.p.goto(pagina.as_uri())
        dura, clip = self.p.evaluate("()=>[+document.body.dataset.dura||null,document.querySelector('[data-clip]')?.dataset.clip||null]")
        cuadros = None
        if clip:
            if not (P.dir / clip).is_file():
                fin(f"{f.name}: no encuentro {clip}")
            dura = min(dura or 1e9, float(mide(P.dir / clip)["format"]["duration"]))
            cuadros = arma / f"clip-{f.stem}"
            shutil.rmtree(cuadros, ignore_errors=True)
            cuadros.mkdir()
            corre("ffmpeg", "-v", "error", "-i", P.dir / clip, "-t", dura, "-vf", f"fps={FPS},{A_JPG}", "-q:v", 2, cuadros / "%05d.jpg")
        self.p.evaluate("c=>window.__listo(c)", cuadros and cuadros.as_uri())
        if self.fallos:
            fin(f"{f.name}: " + "; ".join(dict.fromkeys(self.fallos)))
        return dura

    def cuadro(self, t=0, tipo="jpeg", **k):
        self.p.evaluate("async t=>{await window.__va(t);await new Promise(r=>requestAnimationFrame(()=>r()))}", t)
        return self.p.screenshot(type=tipo, **({"quality": 95} if tipo == "jpeg" else {}), **k)

    def dice(self):
        """Lo que se lee en la lámina abierta."""
        return re.sub(r"\s*\n\s*", "\n", self.p.evaluate("()=>document.body.innerText")).strip()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.b.close()
        self.pw.stop()


def momentos(nav, P, f, cuantos=2):
    """La lámina quieta, o un vídeo en varios momentos, del principio al final. Las que ya venían terminadas, como llegaron."""
    if f.suffix == ".html":
        dura = nav.abre(P, f)
        return [nav.cuadro(max(0, dura - 1 / FPS) * i / (cuantos - 1)) for i in range(cuantos)] if dura else [nav.cuadro()]
    if f.suffix != ".mp4":
        return [f.read_bytes()]
    dura = float(mide(f)["format"]["duration"])
    return [corre("ffmpeg", "-v", "error", "-ss", max(0, dura - .1) * i / (cuantos - 1), "-i", f, "-frames:v", 1, "-vf", A_JPG, "-f", "image2pipe", "-c:v", "mjpeg", "-q:v", 2, "-") for i in range(cuantos)]


def hoja(nav, filas, sale, ancho=390):
    """Junta imágenes en una sola. `filas`: listas de (imagen, qué es). A 390 px, cada lámina se ve como en un teléfono."""
    tipo = lambda b: "png" if b[:4] == b"\x89PNG" else "jpeg"
    cel = lambda b, que: f'<figure><img src="data:image/{tipo(b)};base64,{base64.b64encode(b).decode()}"><figcaption>{html.escape(que)}</figcaption></figure>'
    cuerpo = "".join("<div>" + "".join(cel(*x) for x in fila) + "</div>" for fila in filas)
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as t:
        t.write(f'<!doctype html><meta charset="utf-8"><style>body{{margin:0;padding:14px;background:#17191d;width:max-content}}div{{display:flex;gap:14px}}figure{{margin:0 0 10px}}img{{width:{ancho}px;display:block}}figcaption{{font:600 15px/1.7 sans-serif;color:#cfd6dc}}</style>{cuerpo}')
    nav.p.goto(Path(t.name).as_uri())
    nav.p.evaluate("()=>Promise.all([...document.images].map(i=>i.decode()))")
    q = nav.p.locator("body").bounding_box()
    nav.p.set_viewport_size({"width": int(q["width"]), "height": int(q["height"])})
    Path(sale).parent.mkdir(parents=True, exist_ok=True)
    nav.p.screenshot(path=str(sale), type="jpeg", quality=90)
    nav.p.set_viewport_size({"width": ANCHO, "height": ALTO})
    os.unlink(t.name)


def de_a(n, cosas):
    return [cosas[i:i + n] for i in range(0, len(cosas), n)]
