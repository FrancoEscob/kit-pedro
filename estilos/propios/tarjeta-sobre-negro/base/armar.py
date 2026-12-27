"""Monta un clip con el estilo «Tarjeta sobre negro».

  node kit.mjs estilo tarjeta-sobre-negro CARPETA

En CARPETA están `fuente-1.mp4`, que deja `preparar`, y `datos.py`, con todo lo que cambia de un clip a otro: se copia el de `ejemplo/` y se
cambian el tramo, los grupos de texto, el encuadre y el punto del texto. Los segundos son los de fuente-1.mp4.
Deja en CARPETA/salida: clip.mp4 y sus capas (limpio.mp4 y textos.ass).
"""
import os, subprocess, sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[3] / "herramientas" / "pedro"))
from comun import MUSICA, montar

if len(sys.argv) != 2 or not (Path(sys.argv[1]) / "datos.py").is_file():
    raise SystemExit(__doc__)
carpeta = Path(sys.argv[1]).resolve()
fuente, sal = carpeta / "fuente-1.mp4", carpeta / "salida"
sal.mkdir(exist_ok=True)
for orden in (["textos.py", "textos.ass"], ["sonido.py", fuente, MUSICA, "mezcla.wav"], ["limpio.py", fuente, "mezcla.wav", "limpio.mp4"]):
    if subprocess.run([sys.executable, str(AQUI / orden[0]), *map(str, orden[1:])], cwd=sal, env={**os.environ, "DATOS": str(carpeta)}).returncode:
        raise SystemExit(1)
sys.path.insert(0, str(carpeta))
from datos import MARCO
montar(sal, {"gancho": False, "dibujos": False, "marco": list(MARCO)})
