"""Agrega al final una tarjeta que lleva a otro vídeo: la imagen se desenfoca y encima van un título, la miniatura y un pie.

  node ../../kit.mjs tarjeta VIDEO TARJETA.json SALIDA.mp4 CAPA.mov

  {"titulo": "Míralo completo aquí", "imagen": "miniatura.jpg", "pie": ["Comenta *VENTA* y te paso", "el vídeo por privado"], "dura": 3.6}

  imagen   la miniatura del vídeo o un buen fotograma suyo, horizontal. El botón de reproducir va en el centro: que no caiga sobre una cara
  titulo   si no entra en el ancho, se achica
  pie      uno o dos renglones, o ninguno. Lo que va entre asteriscos, una palabra o varias, en negrita
  dura     segundos que se ve entera

VIDEO es la imagen del clip, sin sonido. SALIDA.mp4 es la misma con la tarjeta al final; CAPA.mov, lo que va encima, transparente. Dice cuánto dura
ahora el clip: la música se mezcla hasta ahí, así sigue debajo de la tarjeta. Las palabras grandes y los dibujos se van antes de que empiece.
"""
import subprocess, sys

if len(sys.argv) != 5:
    raise SystemExit(__doc__)
from comun import FIEL, FPS, correr, lee
from pintar import encima, lienzo, letras, llega, renglon
import cv2
import numpy as np
from PIL import Image, ImageDraw

video, T, salida, capa_mov = sys.argv[1], lee(sys.argv[2]), sys.argv[3], sys.argv[4]
BT709 = ["-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
X, Y, W, H = 107, 706, 866, 488
N = int(correr("ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", video)[0].decode().strip().strip(","))
K = round((T.get("dura", 3.6) + .5) * FPS)

# El fondo: el último fotograma se desenfoca y se apaga mientras la cámara sigue entrando.
crudo = correr("ffmpeg", "-nostdin", "-v", "error", "-sseof", "-0.5", "-i", video, *FIEL, "-f", "rawvideo", "-pix_fmt", "bgr24", "-")[0]
ultimo = np.frombuffer(crudo, np.uint8).reshape(-1, 1920, 1080, 3)[-1]
o = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", video, "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-filter_complex",
                      "[0:v]format=yuv420p,setsar=1[a];[1:v]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1[b];[a][b]concat=n=2:v=1[v]", "-map", "[v]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "10", *BT709, salida], stdin=subprocess.PIPE)
for i in range(K):
    e, z = llega(i / FPS, 0, .4), 1 + .05 * i / K
    im = cv2.warpAffine(ultimo, np.float32([[z, 0, 540 * (1 - z)], [0, z, 960 * (1 - z)]]), (1080, 1920), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype("f4")
    if e:
        im = cv2.GaussianBlur(im, (0, 0), .4 + 27 * e, borderType=cv2.BORDER_REPLICATE)
    o.stdin.write(np.clip(im * (1 - .62 * e) + np.array([9, 11, 14]) * e, 0, 255).astype(np.uint8).tobytes())
o.stdin.close()
if o.wait():
    raise SystemExit(f"No se pudo escribir {salida}")

# La miniatura, con esquinas redondas y el botón de reproducir.
m = Image.open(T["imagen"]).convert("RGB")
r = max(W / m.width, H / m.height)
m = m.resize((round(m.width * r), round(m.height * r)), Image.LANCZOS)
x, y = (m.width - W) // 2, (m.height - H) // 2
m = m.crop((x, y, x + W, y + H))
b = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0))
dib = ImageDraw.Draw(b)
dib.rounded_rectangle([W - 66, H - 46, W + 66, H + 46], 26, fill=(24, 22, 21, 235), outline=(255, 255, 255, 90), width=3)
dib.polygon([(W - 19, H - 25), (W - 19, H + 25), (W + 26, H)], fill=(255, 255, 255, 255))
b = b.resize((W, H), Image.LANCZOS)
m.paste(b, (0, 0), b)
esquinas = Image.new("L", (W * 2, H * 2), 0)
ImageDraw.Draw(esquinas).rounded_rectangle([0, 0, W * 2 - 1, H * 2 - 1], 60, fill=255)
foto, sitio = lienzo()
foto[Y:Y + H, X:X + W], sitio[Y:Y + H, X:X + W] = np.asarray(m), np.asarray(esquinas.resize((W, H), Image.LANCZOS)).astype("f4") / 255

titulo, pie = letras(T["titulo"], 540, 628, 80, espaciado=-.05), np.zeros((1920, 1080), "f4")
sobra = np.ptp(np.flatnonzero(letras(T["titulo"], 540, 628, 20, espaciado=-.05).any(axis=0))) * 4 / 920
if sobra > 1:
    titulo = letras(T["titulo"], 540, 628, 80 / sobra, espaciado=-.05)
for k, texto in enumerate(T.get("pie", [])):
    palabras = texto.split(" ")
    cuales = [f"Inter{'Bold' if p.startswith('*') or ' '.join(palabras[:n]).count('*') % 2 else 'Medium'}" for n, p in enumerate(palabras)]
    pie = np.maximum(pie, np.max(renglon([p.replace("*", "") for p in palabras], 540, 1296 + 62 * k, 46, letra=cuales, espaciado=-.03), axis=0))
o = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-c:v", "qtrle", "-pix_fmt", "argb", capa_mov], stdin=subprocess.PIPE)
for _ in range(N):
    o.stdin.write(bytes(1920 * 1080 * 4))
for i in range(K):
    s, entra = i / FPS, llega(i / FPS, .28, .32)
    sube = lambda a: cv2.warpAffine(a, np.float32([[1, 0, 0], [0, 1, 26 * (1 - entra)]]), (1080, 1920))
    capa = encima(lienzo(), np.float32([255] * 3), titulo * llega(s, .2, .28))
    capa = encima(encima(capa, sube(foto), sube(sitio) * entra), np.float32([255] * 3), pie * llega(s, .4, .28))
    f = np.dstack([np.clip(capa[0], 0, 255), np.clip(capa[1] * 255, 0, 255)]).round().astype(np.uint8)
    f[..., :3][f[..., 3] == 0] = 0
    o.stdin.write(f.tobytes())
o.stdin.close()
if o.wait():
    raise SystemExit(f"No se pudo escribir {capa_mov}")
print(f"{salida}: {(N + K) / FPS:.2f} s, con la tarjeta desde el {N / FPS:.2f}")
