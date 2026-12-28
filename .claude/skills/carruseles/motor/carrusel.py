#!/usr/bin/env python3
"""Dibuja un carrusel. CARPETA tiene pieza.json, laminas/1.html, 2.html… y img/.

  nuevo CARPETA --cuenta escala [--estilo escala-oscuro]     la carpeta, lista para empezar
  foto CARPETA [2 5]                                         las láminas en grande (pruebas/2.jpg) y todas juntas, a tamaño de teléfono (pruebas/hoja.jpg)
  tira CARPETA 3                                             una lámina que se mueve, en nueve momentos (pruebas/tira-3.jpg)
  fotogramas VIDEO 16:55 SALIDA.jpg                          doce cuadros alrededor de ese momento, con su segundo, para elegir una foto
  saca CARPETA [--pdf]                                       los archivos para publicar, en versiones/v1, v2…  Con --pdf, también el de LinkedIn
"""
import argparse, sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from pieza import Alto, Marca, Pieza, escribe, fin
from salida import saca
from ver import A_JPG, Navegador, corre, de_a, hoja, momentos


def nuevo(a):
    d = Path(a.carpeta)
    if (d / "pieza.json").exists():
        fin(f"{d} ya tiene un carrusel")
    Marca(a.cuenta)
    for x in ("laminas", "img"):
        (d / x).mkdir(parents=True, exist_ok=True)
    escribe(d / "pieza.json", {"cuenta": a.cuenta, "estilo": a.estilo, "pie": ""})
    print(f"{d}: faltan laminas/1.html, 2.html…, sus imágenes en img/ y el texto que lo acompaña, en `pie` de pieza.json")


def elegidas(P, cuales):
    for n in cuales:
        if not 1 <= n <= len(P.laminas):
            fin(f"No hay lámina {n}: son {len(P.laminas)}")
    return [(n, f) for n, f in enumerate(P.laminas, 1) if not cuales or n in cuales]


def foto(P, cuales):
    d = P.dir / "pruebas"
    d.mkdir(exist_ok=True)
    with Navegador() as nav:
        pedidas = [n for n, _ in elegidas(P, cuales)]
        # La hoja lleva todas: las que todavía no tienen foto se dibujan también.
        for n, f in elegidas(P, []):
            if n not in pedidas and (d / f"{n}.jpg").is_file():
                continue
            m = momentos(nav, P, f)
            (d / f"{n}.jpg").write_bytes(m[-1])
            if len(m) > 1:
                (d / f"{n}-empieza.jpg").write_bytes(m[0])
            print(d / f"{n}.jpg")
        todas = [(x.read_bytes(), str(n) + que) for n, _ in elegidas(P, []) for x, que in ((d / f"{n}-empieza.jpg", ", empieza"), (d / f"{n}.jpg", "")) if x.is_file()]
        hoja(nav, de_a(5, todas), d / "hoja.jpg")
    print(d / "hoja.jpg")


def tira(P, n):
    with Navegador() as nav:
        [(_, f)] = elegidas(P, [n])
        sale = P.dir / f"pruebas/tira-{n}.jpg"
        hoja(nav, de_a(5, [(b, f"{i + 1} de 9") for i, b in enumerate(momentos(nav, P, f, 9))]), sale)
    print(sale)


def fotogramas(video, cuando, sale):
    if not Path(video).is_file():
        fin(f"No encuentro {video}")
    s = sum(float(x) * 60 ** i for i, x in enumerate(reversed(cuando.split(":"))))
    T = [max(0, s - 3 + i * .55) for i in range(12)]
    q = [(corre("ffmpeg", "-v", "error", "-ss", t, "-i", video, "-frames:v", 1, "-vf", "scale=960:-2," + A_JPG, "-f", "image2pipe", "-c:v", "mjpeg", "-q:v", 3, "-"), f"{int(t // 60)}:{t % 60:05.2f}") for t in T]
    with Navegador() as nav:
        hoja(nav, de_a(3, [x for x in q if x[0]]), sale, 620)
    print(f"{sale}. El que elijas sale en grande con: ffmpeg -ss 16:55.20 -i VIDEO -frames:v 1 img/foto.png")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q = p.add_subparsers(dest="orden", required=True, metavar="ORDEN")
    x = q.add_parser("nuevo"); x.add_argument("carpeta"); x.add_argument("--cuenta", required=True); x.add_argument("--estilo", default="")
    x = q.add_parser("foto"); x.add_argument("carpeta"); x.add_argument("laminas", nargs="*", type=int)
    x = q.add_parser("tira"); x.add_argument("carpeta"); x.add_argument("lamina", type=int)
    x = q.add_parser("fotogramas"); x.add_argument("video"); x.add_argument("cuando"); x.add_argument("salida")
    x = q.add_parser("saca"); x.add_argument("carpeta"); x.add_argument("--pdf", action="store_true")
    a = p.parse_args()
    if a.orden == "nuevo":
        nuevo(a)
    elif a.orden == "foto":
        foto(Pieza(a.carpeta), a.laminas)
    elif a.orden == "tira":
        tira(Pieza(a.carpeta), a.lamina)
    elif a.orden == "fotogramas":
        fotogramas(a.video, a.cuando, a.salida)
    else:
        print(saca(Pieza(a.carpeta), a.pdf)[0])


if __name__ == "__main__":
    try:
        main()
    except Alto as x:
        sys.exit(str(x))
