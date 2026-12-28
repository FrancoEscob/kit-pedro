"""Hace una capa con un dibujo que se mueve, escrito para ese clip.

  node ../../kit.mjs dibujar DIBUJO.py VIDEO CAPA.mov

DIBUJO.py define `pinta(s)`: recibe el segundo del clip y devuelve la capa de ese momento, o None si no hay nada. Se pinta con `pintar`:

  from pintar import *

  montones = letras("un montón de leads", 260, 700, 64, cursiva=True)
  persona = "M20 8a10 10 0 1 1 -.01 0 M2 52a18 20 0 0 1 36 0v14h-36z"          # el `d` de un <path> de SVG

  def pinta(s):
      if not 4.2 < s < 8.0:
          return None
      capa = encendida(lienzo(), montones * llega(s, 4.3))                       # un texto con resplandor
      for k in range(8):
          capa = encima(capa, LINEA, camino(persona, 100 + k * 60, 760, hasta=llega(s, 4.6 + k * .1, .5)))
      return capa

  lienzo()                                    una capa vacía
  encima(capa, color, forma)                  le suma una forma o un texto, de un color
  encendida(capa, forma)                      lo mismo, en crema y con resplandor cálido
  letras(texto, x, base, cuerpo, cursiva)     un texto centrado en x; `ancla="izquierda"` y `letra="InterMedium"` si hace falta
  camino(d, x, y, escala, grosor, llena, hasta)   una línea escrita como en SVG; `hasta`, de 0 a 1, qué parte ya se trazó
  caja(x, y, ancho, alto, esquina, llena)     un rectángulo de esquinas redondas
  llega(s, cuando, tarda)                     de 0 a 1 desde ese segundo
  ORO, LINEA, CREMA, BLANCO                   colores

Lo que no cambia de un cuadro a otro se calcula fuera de `pinta`. VIDEO dice cuánto dura la capa.
"""
import importlib.util, subprocess, sys
from pathlib import Path

if len(sys.argv) != 4:
    raise SystemExit(__doc__)
from comun import FPS, correr
import numpy as np

guion, video, salida = sys.argv[1:]
sys.path.insert(0, str(Path(guion).resolve().parent))
de = importlib.util.spec_from_file_location("dibujo_del_clip", guion)
dibujo = importlib.util.module_from_spec(de)
de.loader.exec_module(dibujo)
total = int(correr("ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", video)[0].decode().strip().strip(","))
o = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-c:v", "qtrle", "-pix_fmt", "argb", salida], stdin=subprocess.PIPE)
nada, con = bytes(1920 * 1080 * 4), []
for i in range(total):
    capa = dibujo.pinta(i / FPS)
    if capa is None:
        o.stdin.write(nada)
        continue
    con.append(i)
    f = np.dstack([np.clip(capa[0], 0, 255), np.clip(capa[1] * 255, 0, 255)]).round().astype(np.uint8)
    f[..., :3][f[..., 3] == 0] = 0
    o.stdin.write(f.tobytes())
o.stdin.close()
if o.wait():
    raise SystemExit(f"No se pudo escribir {salida}")
print(f"{salida}: {total / FPS:.2f} s, " + (f"con dibujo del {con[0] / FPS:.2f} al {(con[-1] + 1) / FPS:.2f}" if con else "sin nada: `pinta` siempre devolvió None"))
