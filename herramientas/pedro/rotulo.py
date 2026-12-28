"""Suma a unos textos un rótulo chico y fijo arriba, como «Paso 3/11». Con cualquier estilo.

  node ../../kit.mjs rotulo TEXTOS.ass "Paso 3/11" DESDE HASTA [--x 80] [--y 270] [--cuerpo 44] [--calla 20.4-26.1]

DESDE y HASTA son segundos del clip. X e Y, la esquina de arriba a la izquierda de las letras. `--calla`, un rato en que no se ve; se puede
repetir. TEXTOS.ass queda cambiado.
"""
import argparse
from pathlib import Path
from comun import FPS, LETRAS
from fontTools.ttLib import TTFont

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("textos", type=Path)
p.add_argument("rotulo")
p.add_argument("desde", type=float)
p.add_argument("hasta", type=float)
for cual, vale in (("--x", 80), ("--y", 270), ("--cuerpo", 44)):
    p.add_argument(cual, type=int, default=vale)
p.add_argument("--calla", action="append", default=[], type=lambda r: tuple(float(s) for s in r.split("-")))
a = p.parse_args()
t = TTFont(str(LETRAS / "InterBold.ttf"))
em, o = t["head"].unitsPerEm, t["OS/2"]
reloj = lambda s: (lambda c: f"{c // 360000}:{c // 6000 % 60:02d}:{c // 100 % 60:02d}.{c % 100:02d}")(round(round(s * FPS) * 100 / FPS))
renglones = [r for r in a.textos.read_text("utf-8-sig").rstrip().split("\n") if not r.startswith("Style: Rotulo,") and ",Rotulo," not in r]
aire = a.cuerpo * (o.usWinAscent - o.sCapHeight) / em
estilo = f"Style: Rotulo,Inter Bold,{a.cuerpo * (o.usWinAscent + o.usWinDescent) / em:.1f},&H00FFFFFF,&H00FFFFFF,&H90000000,&H00000000,0,0,0,0,100,100,0,0,1,3,0,7,0,0,0,1"
renglones.insert(max(i for i, r in enumerate(renglones) if r.startswith("Style:")) + 1, estilo)
desde = a.desde
for b, c in [*sorted(a.calla), (a.hasta, a.hasta)]:
    if b > desde:
        renglones.append(f"Dialogue: 1,{reloj(desde)},{reloj(b)},Rotulo,,0,0,0,,{{\\pos({a.x},{round(a.y - aire)})\\fsp{-.03 * a.cuerpo:.1f}\\blur6\\fad(200,0)}}{a.rotulo}")
    desde = max(desde, c)
a.textos.write_text("\n".join(renglones) + "\n", "utf-8")
print(f"{a.textos}: «{a.rotulo}» del {a.desde} al {a.hasta}")
