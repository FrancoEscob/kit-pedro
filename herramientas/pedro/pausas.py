"""Dice qué suena seguido en una fuente y dónde calla, para elegir por dónde cortar.

  node ../../kit.mjs pausas fuente-1.mp4 [SILENCIO]      en la carpeta del clip, donde está palabras-1.json

Un renglón por trozo: de qué segundo a qué segundo suena, cuánto calla después y las palabras que caen ahí. Los segundos salen del sonido, no de la
transcripción, que suele adelantar la palabra que viene después de una pausa. Donde suena algo que la transcripción no trae, lo dice.
SILENCIO es cuánto tiene que callar para separar dos trozos: 0.12 segundos si no se dice.
"""
import re, sys
from pathlib import Path

if len(sys.argv) not in (2, 3):
    raise SystemExit(__doc__)
from comun import correr, donde_suena, lee
import numpy as np

fuente, silencio = sys.argv[1], round(float(sys.argv[2]) * 100) if len(sys.argv) == 3 else 12
suena = donde_suena(np.frombuffer(correr("ffmpeg", "-nostdin", "-v", "error", "-i", fuente, "-vn", "-ac", "1", "-ar", "48000", "-f", "s16le", "-")[0], np.int16) / 32768)
trozos = []
for i in np.flatnonzero(suena):
    if trozos and i - trozos[-1][1] <= silencio:
        trozos[-1][1] = i + 1
    else:
        trozos.append([i, i + 1])
trozos = [(a / 100, b / 100, []) for a, b in trozos if b - a >= 4]
palabras = Path(fuente).with_name(re.sub(r"^fuente-(\d+)\..*$", r"palabras-\1.json", Path(fuente).name))
for p in lee(palabras) if palabras.is_file() and palabras.name != Path(fuente).name else []:
    fin = p["finMs"] / 1000 - .05  # El final de una palabra es más de fiar que su principio.
    min(trozos, key=lambda t: max(t[0] - fin, fin - t[1], 0))[2].append(p["texto"])
for (a, b, dice), sigue in zip(trozos, [*trozos[1:], None]):
    print(f"{a:7.2f} a {b:6.2f}  {f'calla {sigue[0] - b:.2f}' if sigue else 'termina':10s}  {' '.join(dice) or '(suena algo que no está en la transcripción)'}")
