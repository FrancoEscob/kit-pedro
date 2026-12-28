"""Escribe los subtítulos de un clip en ASS, con la letra que se le diga.

  node ../../kit.mjs subtitulos SUBTITULOS.json TEXTOS.ass

  {"letra": "Inter Medium", "cuerpo": 57, "base": 1515, "espaciado": -0.05, "hasta": 43.5,
   "grupos": [{"desde": 0.32, "texto": "tenga tu cliente"},
              {"desde": 1.10, "texto": "más corta", "enDibujo": true},
              {"desde": 2.40, "palabras": [["Yo", 2.40], ["tengo", 2.61], ["un vendedor", 2.90]], "base": 1290}]}

  letra      por su nombre en `recursos/letras/LEEME.md`
  cuerpo     el tamaño real de la letra, en píxeles
  base       la y donde se apoyan las letras. Un grupo puede llevar la suya, y su `x`
  espaciado  entre letras, en partes del cuerpo
  sombra     cuánto se nota, de 0 a 1. 0.37 si no se dice
  apagado    para que cada palabra se encienda con la voz: la opacidad de lo que todavía no se dijo, como 0.38
  hasta      el segundo en que termina el clip
Un grupo se queda hasta que entra el siguiente, o hasta su propio `hasta`. Con `palabras`, cada una lleva su segundo. `enDibujo`: se oye, pero lo
que se ve es una palabra grande o un dibujo; queda escrito sin verse.

Los segundos de cada palabra están en el `palabras.json` que deja `tomas.py`.
"""
import sys

if len(sys.argv) != 3:
    raise SystemExit(__doc__)
from comun import CABECERA, FPS, LETRAS, lee
from fontTools.ttLib import TTFont

D = lee(sys.argv[1])
letras = {nombre: archivo for familia in lee(LETRAS / "letras.json").values() for nombre, archivo in familia.items()}
nombre = D["letra"]
if nombre not in letras:
    raise SystemExit(f"No hay ninguna letra «{nombre}». Están: {', '.join(letras)}")
t, cuerpo = TTFont(str(LETRAS / letras[nombre])), D["cuerpo"]
em, sube, baja = t["head"].unitsPerEm, t["OS/2"].usWinAscent, t["OS/2"].usWinDescent
reloj = lambda s: (lambda c: f"{c // 360000}:{c // 6000 % 60:02d}:{c // 100 % 60:02d}.{c % 100:02d}")(round(round(s * FPS) * 100 / FPS))
alfa = lambda ve: f"{round(255 * (1 - ve)):02X}"
sombra, apagado = D.get("sombra", .37), D.get("apagado")
lineas = [f"Style: Dicho,{nombre},{cuerpo * (sube + baja) / em:.1f},&H00FFFFFF,&H{alfa(apagado if apagado is not None else 1)}FFFFFF,&H{alfa(sombra)}000000,&H00000000,0,0,0,0,100,100,0,0,1,{3 if sombra else 0},0,2,80,80,0,1",
          "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
grupos = sorted(D["grupos"], key=lambda g: g["desde"])
for g, sigue in zip(grupos, [*grupos[1:], None]):
    fin = g.get("hasta", sigue["desde"] if sigue else D["hasta"])
    dice = g.get("texto") or " ".join(p for p, _ in g["palabras"])
    if g.get("enDibujo"):
        lineas.append(f"Comment: 0,{reloj(g['desde'])},{reloj(fin)},Dicho,,0,0,0,,{dice}")
        continue
    if "palabras" in g:
        cuando = [max(g["desde"], s) for _, s in g["palabras"]] + [fin]
        dice = f"{{\\k{round((cuando[0] - g['desde']) * 100)}}}" + " ".join(f"{{\\k{round((b - a) * 100)}}}{p}" for (p, _), a, b in zip(g["palabras"], cuando, cuando[1:]))
    # El pie de la caja no es el de las letras, y el espaciado negativo solo funciona dentro de cada línea.
    pie = round(g.get("base", D["base"]) + cuerpo * baja / em)
    lineas.append(f"Dialogue: 0,{reloj(g['desde'])},{reloj(fin)},Dicho,,0,0,0,,{{\\pos({g.get('x', 540)},{pie})\\fsp{D.get('espaciado', 0) * cuerpo:.1f}{'\\blur5' if sombra else ''}}}{dice}")
open(sys.argv[2], "w", encoding="utf-8").write("\n".join(CABECERA + lineas) + "\n")
print(f"{sys.argv[2]}: {len(grupos)} grupos")
