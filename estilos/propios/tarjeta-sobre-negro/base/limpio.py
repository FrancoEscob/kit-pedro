"""limpio.py FUENTE SONIDO.wav SALIDA.mp4 — la imagen dentro del marco, sin nada escrito. Un fotograma cada vez en memoria."""
import os, subprocess, sys
from pathlib import Path
import cv2
import numpy as np
sys.path[:0] = [os.environ["DATOS"], str(Path(__file__).resolve().parents[4] / "herramientas" / "pedro")]
from comun import a_4k
from datos import *

fuente, sonido, salida = sys.argv[1:]
x0, y0, x1, y1 = MARCO
w, h = x1 - x0, y1 - y0
W, H = w * 2, h * 2
a, b, x, y = RECORTE
total, propios = round(DURA * FPS), round((HASTA - DESDE) * FPS)
lee = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{DESDE - 0.02:.3f}", "-i", fuente, "-frames:v", str(propios), "-an",
                        "-vf", a_4k(fuente) + f"crop={a}:{b}:{x}:{y},scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-"], stdout=subprocess.PIPE)
escribe = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-i", sonido,
                            "-map", "0:v", "-map", "1:a", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest", salida], stdin=subprocess.PIPE)
# Esquinas redondeadas, suavizadas: se dibujan a 8 veces y se achican.
k = 8
m = np.zeros((h * k, w * k), np.uint8)
r = RADIO * k
cv2.rectangle(m, (r, 0), (w * k - r - 1, h * k), 255, -1)
cv2.rectangle(m, (0, r), (w * k, h * k - r - 1), 255, -1)
for cx in (r, w * k - r - 1):
    for cy in (r, h * k - r - 1):
        cv2.circle(m, (cx, cy), r, 255, -1)
mascara = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
azar = np.random.default_rng(1)
ruido = [azar.random((h, w, 1), np.float32) - 0.5 for _ in range(5)]  # Medio nivel de ruido, para que lo oscuro no haga escalones.
f = None
for n in range(total):
    crudo = lee.stdout.read(W * H * 6) if n < propios else b""
    if len(crudo) == W * H * 6:
        f = np.frombuffer(crudo, np.uint16).reshape(H, W, 3).astype(np.float32) / 65535
    elif n < propios:
        raise SystemExit(f"faltan fotogramas: {n} de {propios}")
    z = 1 + ABRE * (1 - n / (total - 1))
    fx, fy = DESDE_DONDE[0] * W, DESDE_DONDE[1] * H
    g = cv2.warpAffine(f, np.float32([[z, 0, fx * (1 - z)], [0, z, fy * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    g = cv2.resize(g, (w, h), interpolation=cv2.INTER_AREA)
    g = np.power(g, 1 / GAMA)
    g = np.clip((g - 0.42) * CONTRASTE + 0.42, 0, 1) if CONTRASTE != 1 else g
    gris = g @ np.float32([0.2126, 0.7152, 0.0722])
    g = np.clip(gris[..., None] + (g - gris[..., None]) * COLOR, 0, 1)
    p = np.clip((DESDE + n / FPS - OSCURECE[0]) / (OSCURECE[1] - OSCURECE[0]), 0, 1)
    g *= 1 - (1 - QUEDA) * p * p * (3 - 2 * p)
    lienzo = np.zeros((1920, 1080, 3), np.uint8)
    lienzo[y0:y1, x0:x1] = np.clip(np.round((g * 255 + ruido[n % 5]) * mascara), 0, 255).astype(np.uint8)
    escribe.stdin.write(lienzo.tobytes())
escribe.stdin.close()
if escribe.wait() or lee.wait():
    raise SystemExit("ffmpeg falló")
print(f"{salida}: {total} fotogramas, los últimos {total - propios} sostenidos")
