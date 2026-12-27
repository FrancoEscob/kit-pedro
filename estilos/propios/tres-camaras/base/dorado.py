"""Con qué se pinta lo dorado de «Clase a tres cámaras». Lo usan `armar.py` y el `dibujo.py` de cada clip.

Se pinta solo en la franja de y = Y0 a y = Y1. Cada capa es su color (alto × 1080 × 3) y su opacidad (alto × 1080, de 0 a 1), y se
juntan con `encima`. Las medidas de las formas y de las letras son siempre las del clip, 1080 × 1920.
"""
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from comun import LETRAS

Y0, Y1 = 200, 1180
ALTO = Y1 - Y0
IZQ, DER = np.float32([226, 176, 124]), np.float32([168, 130, 92])  # El dorado, de izquierda a derecha: es la luz de la pared.
LINEA = np.float32([204, 158, 116])  # Las líneas de los dibujos.
CREMA, HALO = np.float32([255, 236, 206]), np.float32([214, 146, 78])  # La cursiva encendida y su resplandor.
CURSIVA = "PlayfairDisplay-Italic"
suave = lambda u: (lambda u: u * u * (3 - 2 * u))(np.clip(u, 0, 1))


def lienzo():
    return np.zeros((ALTO, 1080, 3), "f4"), np.zeros((ALTO, 1080), "f4")


def encima(capa, color, alfa):
    """La capa con otra encima. `color` puede ser uno solo o una imagen."""
    c, a = capa
    alfa = alfa.astype("f4")
    s = alfa + a * (1 - alfa)
    return (color * alfa[..., None] + c * (a * (1 - alfa))[..., None]) / np.maximum(s, 1e-4)[..., None], s


def letras(texto, x, base, cuerpo, cursiva=False, ancla="izquierda"):
    """Un texto como opacidad. `base` es el pie de las letras. La cursiva es la única letra con remates: solo desde 60 px."""
    F = ImageFont.truetype(str(LETRAS / f"{CURSIVA if cursiva else 'InterBold'}.ttf"), cuerpo * 2)
    if cursiva:
        F.set_variation_by_axes([450])  # El archivo trae todos los pesos y va tal como lo publican: el peso se elige aquí.
    esp, pos, ancho = (-.035 if cursiva else -.055 if ancla == "centro" else -.05) * cuerpo * 2, [], 0
    for c in texto:
        pos.append(ancho)
        ancho += F.getlength(c) + esp
    x0 = x * 2 - ((ancho - esp) / 2 if ancla == "centro" else 0)
    im = Image.new("L", (2160, ALTO * 2), 0)
    for c, p in zip(texto, pos):
        ImageDraw.Draw(im).text((x0 + p, (base - Y0) * 2), c, font=F, fill=255, anchor="ls")
    return np.asarray(im.resize((1080, ALTO), Image.LANCZOS)).astype("f4") / 255


def caja(x, y, ancho, alto, esquina, llena=False, grosor=3):
    im = Image.new("L", (2160, ALTO * 2), 0)
    ImageDraw.Draw(im).rounded_rectangle([x * 2, (y - Y0) * 2, (x + ancho) * 2, (y - Y0 + alto) * 2], esquina * 2, fill=255 if llena else 0, outline=255, width=0 if llena else grosor * 2)
    return np.asarray(im.resize((1080, ALTO), Image.LANCZOS)).astype("f4") / 255


def dorada(m, luz=1.):
    """El color de una letra dorada: se apaga de izquierda a derecha, y la luz de lo que tiene detrás se nota un poco."""
    x = np.flatnonzero(m.any(axis=0))
    r = np.clip((np.arange(1080) - x[0]) / max(1, x[-1] - x[0]), 0, 1)[None, :, None]
    return (IZQ * (1 - r) + DER * r) * np.ones((ALTO, 1, 1), "f4") * (.84 + .16 * luz)


def encendida(m):
    """La cursiva con brillo: centro crema y resplandor cálido. Devuelve color y opacidad."""
    h = np.clip(cv2.GaussianBlur(m, (0, 0), 5) * .62 + cv2.GaussianBlur(m, (0, 0), 16) * .62, 0, 1) * .62
    a = m + h * (1 - m)
    return (CREMA * m[..., None] + HALO * (h * (1 - m))[..., None]) / np.maximum(a, 1e-4)[..., None], a
