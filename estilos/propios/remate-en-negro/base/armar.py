"""Monta un clip con el estilo «Remate en negro».

  node kit.mjs estilo remate-en-negro CARPETA

En CARPETA están fuente-1.mp4, que deja `preparar`, y `pieza.json`: se copia el de `ejemplo/` y se cambia. Qué es cada campo está en
«Los datos», al final de la ficha del estilo. Deja CARPETA/salida/clip.mp4.
"""
import os, subprocess, sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
if len(sys.argv) != 2 or not (Path(sys.argv[1]) / "pieza.json").is_file():
    raise SystemExit(__doc__)
d = Path(sys.argv[1]).resolve()
for orden in ([sys.executable, AQUI / "sonido.py", d / "pieza.json"], [os.environ.get("KIT_NODE", "node"), AQUI / "armar.mjs", d / "pieza.json", "--salida", d / "salida"]):
    if subprocess.run([str(x) for x in orden]).returncode:
        raise SystemExit(1)
print(f"{d / 'salida' / 'clip.mp4'}: en este estilo la palabra puede rozar la mejilla, así que no hay comprobación automática. Míralo en movimiento.")
