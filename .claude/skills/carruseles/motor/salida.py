"""Saca las láminas terminadas y guarda cada versión."""
import hashlib, os, re, shutil, subprocess, tempfile
from pathlib import Path
from pieza import ALTO, ANCHO, FPS, Pieza, fin
from ver import Navegador, de_a, hoja, momentos


def filma(nav, P, f, dura, sale):
    """Un MP4, cuadro por cuadro. Un trozo con voz lleva su sonido."""
    clip = nav.p.evaluate("()=>document.querySelector('[data-clip]')?.dataset.clip")
    voz = ["-i", str(P.dir / clip), "-map", "0:v", "-map", "1:a?", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000", "-c:a", "aac", "-b:a", "192k"] if clip else []
    # Los `flags` van en los dos pasos: sin ellos, el ffmpeg 8.0 de Ubuntu deja en negro los últimos 8 píxeles de cada fila.
    q = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(FPS), "-i", "-", *voz,
                          "-vf", "scale=in_range=pc:in_color_matrix=bt601:flags=bicubic+accurate_rnd+full_chroma_int,format=gbrp,scale=out_range=tv:out_color_matrix=bt709:flags=bicubic+accurate_rnd+full_chroma_int,format=yuv420p",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
                          "-movflags", "+faststart", "-t", str(dura), str(sale)], stdin=subprocess.PIPE)
    for i in range(round(dura * FPS)):
        q.stdin.write(nav.cuadro(i / FPS))
    q.stdin.close()
    if q.wait():
        fin(f"{f.name}: ffmpeg no pudo con el vídeo")


def pdf(nav, fotos, sale):
    """Una página por lámina, para LinkedIn."""
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as t:
        t.write(f"<style>@page{{size:{ANCHO}px {ALTO}px;margin:0}}body{{margin:0}}img{{display:block;width:{ANCHO}px;height:{ALTO}px;break-after:page}}img:last-child{{break-after:auto}}</style>" + "".join(f'<img src="{Path(f).as_uri()}">' for f in fotos))
    nav.p.goto(Path(t.name).as_uri())
    nav.p.evaluate("()=>Promise.all([...document.images].map(i=>i.decode()))")
    nav.p.pdf(path=str(sale), width=f"{ANCHO}px", height=f"{ALTO}px", print_background=True, prefer_css_page_size=True)
    os.unlink(t.name)


def huella(P, f):
    h = hashlib.sha256()
    for x in P.suyos(f):
        h.update(x.relative_to(P.dir).name.encode() + x.read_bytes())
    return h.hexdigest()


def ultima(d):
    """La carpeta de la última versión, o None."""
    v = sorted((x for x in (Path(d) / "versiones").glob("v*") if (x / "fuente/pieza.json").is_file()), key=lambda x: int(x.name[1:]))
    return v[-1] if v else None


def sacadas(v):
    """De una versión: el nombre de cada lámina en el carrusel, y su archivo terminado."""
    de = [f.stem for f in Pieza(v / "fuente").laminas]
    return dict(zip(de, sorted(f for f in v.iterdir() if re.fullmatch(r"\d\d\.(png|jpe?g|mp4)", f.name))))


def guarda(P, dst, hechas):
    """Escribe la versión: las láminas en orden (`hechas`, de su nombre a su archivo), el pie y con qué se hicieron."""
    dst.mkdir(parents=True)
    for i, f in enumerate(P.laminas, 1):
        shutil.copyfile(hechas[f.stem], dst / f"{i:02d}{Path(hechas[f.stem]).suffix}")
    if P.d.get("pie"):
        (dst / "pie.txt").write_text(P.d["pie"] + "\n", "utf-8")
    shutil.copytree(P.dir, dst / "fuente", ignore=lambda d, n: [x for x in n if Path(d) == P.dir and x in ("versiones", "pruebas", ".armado")])


def saca(P, con_pdf=False, avisa=lambda van, son: print(f"lámina {van} de {son}")):
    """Una versión nueva. La lámina que no cambió desde la anterior sale con el mismo archivo. Devuelve su carpeta y, por lámina, si cambió y qué dice."""
    antes = ultima(P.dir)
    A = Pieza(antes / "fuente") if antes else None
    mismo = A is not None and A.d.get("estilo") == P.d.get("estilo") and A.d["cuenta"] == P.d["cuenta"]
    viejas, de = (sacadas(antes), {f.stem: huella(A, f) for f in A.laminas}) if mismo else ({}, {})
    dst = P.dir / "versiones" / f"v{int(antes.name[1:]) + 1 if antes else 1}"
    tmp, hechas, ficha = Path(tempfile.mkdtemp()), {}, []
    with Navegador() as nav:
        for i, f in enumerate(P.laminas, 1):
            igual = de.get(f.stem) == huella(P, f)
            dice, dura = "", None
            if f.suffix != ".html":
                hechas[f.stem] = f
            else:
                dura = nav.abre(P, f)
                nav.cuadro(max(0, (dura or 0) - 1 / FPS))
                dice = nav.dice()
                if igual:
                    hechas[f.stem] = viejas[f.stem]
                else:
                    hechas[f.stem] = tmp / f"{f.stem}{'.mp4' if dura else '.png'}"
                    if dura:
                        filma(nav, P, f, dura, hechas[f.stem])
                    else:
                        hechas[f.stem].write_bytes(nav.cuadro(tipo="png"))
            ficha.append({"nombre": f.stem, "cambio": not igual, "texto": dice, "dura": dura})
            avisa(i, len(P.laminas))
        guarda(P, dst, hechas)
        fotos = [(momentos(nav, P, x)[-1], str(i)) for i, x in enumerate(sacadas(dst).values(), 1)]
        hoja(nav, de_a(5, fotos), dst / "hoja.jpg")
        if con_pdf:
            for i, (b, _) in enumerate(fotos):
                (tmp / f"{i:02d}.jpg").write_bytes(b)
            pdf(nav, sorted(tmp.glob("[0-9][0-9].jpg")), dst / "carrusel.pdf")
    shutil.rmtree(tmp)
    return dst, ficha
