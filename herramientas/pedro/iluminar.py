"""Enciende lo que se nombra en un papel, o desenfoca lo que ya se dijo. Es la imagen la que cambia: no se escribe nada encima.

  node ../../kit.mjs iluminar VIDEO LUCES.json SALIDA.mp4

LUCES.json es una lista, en segundos y píxeles del clip. `zona` es [x, y, ancho, alto], como se ve en el segundo `desde`:

  [{"desde": 5.8, "hasta": 7.2, "zona": [180, 760, 260, 120]},
   {"desde": 9.0, "hasta": 12.4, "zona": [120, 420, 700, 260], "efecto": "desenfoca"}]

  efecto   "enciende", si no se dice: los trazos quedan con un resplandor blanco alrededor y lo demás se apaga hacia los bordes. También
           enciende lo que tape la zona, como la mano o el rotulador.
           "ilumina": la zona entera guarda su luz y lo demás se apaga. "desenfoca": la zona se vuelve borrosa
  resto    cuánta luz le queda a lo demás. 0.6 si no se dice; 1 no lo toca

Entra y sale en 0,3 segundos. Si al lado de VIDEO está `encuadres.json`, el que deja `tomas.py`, la zona sigue el movimiento de la cámara y
se corta donde cambia la toma.
"""
import subprocess, sys
from pathlib import Path

if len(sys.argv) != 4:
    raise SystemExit(__doc__)
from comun import FIEL, FPS, lee
from pintar import suave
import cv2
import numpy as np

video, luces, salida = sys.argv[1], lee(sys.argv[2]), sys.argv[3]
camara = Path(video).with_name("encuadres.json")
camara = lee(camara) if camara.is_file() else None
yy, xx = np.mgrid[0:1920:2, 0:1080:2].astype("f4")


def donde(L, i):
    """La zona en el fotograma I, o None si ya es otra toma."""
    x, y, w, h = L["zona"]
    if camara is None:
        return x, y, w, h
    n = min(round(L["desde"] * FPS), len(camara["cuadros"]) - 1)
    de = lambda k: max(t for t in camara["tomas"] if t <= k)
    if i >= len(camara["cuadros"]) or de(i) != de(n):
        return None
    (ax, ay, ah), (bx, by, bh) = camara["cuadros"][n], camara["cuadros"][i]
    z = ah / bh
    return (ax + x * ah / 1920 - bx) * 1920 / bh, (ay + y * ah / 1920 - by) * 1920 / bh, w * z, h * z


def aplicar(im, L, zona, p):
    x, y, w, h = zona
    # Un rectángulo de bordes blandos.
    lejos = (((xx - x - w / 2) / (w / 2 + 40)) ** 4 + ((yy - y - h / 2) / (h / 2 + 40)) ** 4) ** .25
    m = cv2.resize((1 - suave((lejos - .8) / .4)).astype("f4"), (1080, 1920))[..., None] * p
    if L.get("efecto") == "desenfoca":
        return im * (1 - m) + cv2.GaussianBlur(im, (0, 0), 7) * m
    resto = L.get("resto", .6)
    if L.get("efecto") == "ilumina":
        return im * (1 - (1 - resto) * p * (1 - m / max(p, 1e-3)))
    gris = im.mean(axis=2)
    trazo = np.clip((cv2.morphologyEx(gris, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (45, 45))) - gris - 22) / 40, 0, 1)
    brillo = np.clip(cv2.GaussianBlur(cv2.dilate(trazo, np.ones((9, 9))), (0, 0), 8) * 1.25 + cv2.GaussianBlur(trazo, (0, 0), 30) * 1.1, 0, 1)[..., None] * m
    cerca = np.clip(1 - np.hypot((xx - x - w / 2) / 900, (yy - y - h / 2) / 1100), 0, 1)  # Lo demás se apaga más cuanto más lejos.
    im = im * (1 - (1 - resto) * p * (1 - cv2.resize(cerca, (1080, 1920))[..., None]) * 1.5 * (1 - m)).clip(.05, 1)
    return im + (np.float32([245, 252, 255]) - im) * brillo * (1 - trazo[..., None])


e = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", video, *FIEL, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
o = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "veryfast",
                      "-crf", "10", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", salida], stdin=subprocess.PIPE)
i = 0
while len(crudo := e.stdout.read(1080 * 1920 * 3)) == 1080 * 1920 * 3:
    s, im = i / FPS, None
    for L in luces:
        p = float(suave((s - L["desde"] + .1) / .3) * (1 - suave((s - L["hasta"]) / .3)))
        if p > 0 and (zona := donde(L, i)):
            im = aplicar(np.frombuffer(crudo, np.uint8).reshape(1920, 1080, 3).astype("f4") if im is None else im, L, zona, p)
    o.stdin.write(crudo if im is None else np.clip(im + .5, 0, 255).astype(np.uint8).tobytes())
    i += 1
o.stdin.close()
if o.wait() or e.wait():
    raise SystemExit(f"No se pudo escribir {salida}")
print(f"{salida}: {i / FPS:.2f} s, {len(luces)} luces")
