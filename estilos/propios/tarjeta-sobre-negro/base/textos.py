"""textos.py SALIDA.ass"""
import os, sys
from pathlib import Path
from PIL import ImageFont
sys.path.insert(0, os.environ["DATOS"])
from datos import *

LINEA = 1.762  # En ASS, Fontsize es el alto de línea de la letra (en Poppins, 1,762 veces el cuerpo), no el cuerpo.
letra = ImageFont.truetype(str(Path(__file__).resolve().parents[4] / "recursos" / "letras" / "Poppins-Bold.ttf"), CUERPO)
if anchos := [t for _, t in GRUPOS if letra.getlength(t) > ANCHO]:
    raise SystemExit(f"más anchos que {ANCHO} px: {anchos}")
hora = lambda s: f"0:{int(s // 60):02d}:{s % 60:05.2f}"
bgr = lambda c: f"&H{c[4:6]}{c[2:4]}{c[0:2]}&"
cuadro = lambda s: round(s * FPS) / FPS
y = round(CENTRO[1] + CUERPO * (0.3525 + LINEA / 2 - 1.135) + 0.5)  # Para que las mayúsculas queden centradas en CENTRO.
con = [f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Dicho,Poppins Bold,{CUERPO * LINEA:.1f},&H00FFFFFF,&H00FFFFFF,&HB8000000,&HB8000000,0,0,0,0,100,100,0,0,1,2,1,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"""]
entra = [max(0, cuadro(t - DESDE - ANTES)) for t, _ in GRUPOS] + [DURA]
for (t, texto), a, b in zip(GRUPOS, entra, entra[1:]):
    con.append(f"Dialogue: 0,{hora(a)},{hora(b)},Dicho,,0,0,0,,{{\\pos({CENTRO[0]},{y})\\blur3\\c{bgr(ROJO if t >= ROJO_DESDE else BLANCO)}}}{texto}")
open(sys.argv[1], "w", encoding="utf-8").write("\n".join(con) + "\n")
print(f"{len(GRUPOS)} grupos, {DURA} s, y={y}")
