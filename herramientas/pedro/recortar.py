"""Separa a la persona del fondo, para poner una palabra o un dibujo DETRÁS de ella.

  node kit.mjs recortar VIDEO CARPETA [DESDE HASTA]

VIDEO es el limpio ya encuadrado. Deja en CARPETA una máscara PNG en gris por fotograma (blanco = persona) con el número de fotograma
del vídeo: 00000.png, 00001.png… DESDE y HASTA, en segundos, son el rato que hace falta: tarda alrededor de 1 s por fotograma. El borde es
blando: sirve para que la cabeza tape el pie de unas letras, no para un recorte fino del pelo.
"""
import os, subprocess, sys

import numpy as np
import onnxruntime as ort
from PIL import Image
from pathlib import Path

if len(sys.argv) not in (3, 5):
    raise SystemExit(__doc__)
MODELO = Path(os.environ.get("KIT_FUERA", Path.home() / ".kit-pedro")) / "persona.onnx"
if not MODELO.is_file():
    raise SystemExit("Falta el modelo que recorta a la persona: node kit.mjs instalar")
video, carpeta = sys.argv[1:3]
w, h, r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "csv=p=0", video],
                         capture_output=True, encoding="utf-8", check=True).stdout.strip().split(",")[:3]
w, h, fps = int(w), int(h), int(r.split("/")[0]) / int(r.split("/")[1])
desde, hasta = (round(float(x) * fps) for x in sys.argv[3:5]) if len(sys.argv) == 5 else (0, 10**9)
ajustes = ort.SessionOptions()
ajustes.intra_op_num_threads = max(1, min(4, (os.cpu_count() or 2) // 2))
red = ort.InferenceSession(str(MODELO), ajustes)
os.makedirs(carpeta, exist_ok=True)
p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{desde / fps:.4f}", "-i", video, "-frames:v", str(hasta - desde), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
n = desde
while len(crudo := p.stdout.read(w * h * 3)) == w * h * 3:
    x = np.asarray(Image.frombytes("RGB", (w, h), crudo).resize((320, 320), Image.LANCZOS)).astype("f4")
    x = ((x / max(x.max(), 1) - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]).transpose(2, 0, 1)[None].astype("f4")
    y = red.run(None, {red.get_inputs()[0].name: x})[0][0, 0]
    y = (y - y.min()) / max(y.max() - y.min(), 1e-6)
    m = np.asarray(Image.fromarray(y.astype("f4")).resize((w, h), Image.BICUBIC))
    Image.fromarray((np.clip((m - 0.25) / 0.6, 0, 1) * 255).astype("u1")).save(os.path.join(carpeta, f"{n:05d}.png"))
    n += 1
print(f"{n - desde} máscaras en {carpeta}, del fotograma {desde} al {n - 1}")
