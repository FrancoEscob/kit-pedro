"""Con qué se pinta sobre un clip. Lo usan `palabra.py`, `tarjeta.py` y el dibujo que se escribe para cada clip (`dibujar.py`).

Una capa es su color (1920 × 1080 × 3, de 0 a 255) y su opacidad (1920 × 1080, de 0 a 1). Una forma o un texto es solo su opacidad: el color se
le pone al sumarlo con `encima`. Todas las medidas van en píxeles del clip.
"""
import cv2
import numpy as np
from fontTools.pens.basePen import BasePen
from fontTools.svgLib.path import parse_path
from PIL import Image, ImageDraw, ImageFont
from comun import LETRAS

ORO, LINEA = np.float32([226, 176, 124]), np.float32([204, 158, 116])  # Un dorado lleno y el de las líneas finas, sobre algo oscuro.
CREMA, HALO = np.float32([255, 236, 206]), np.float32([214, 146, 78])  # La cursiva encendida y su resplandor.
BLANCO = np.float32([246, 243, 236])
suave = lambda u: (lambda u: u * u * (3 - 2 * u))(np.clip(u, 0, 1))


def llega(s, cuando, tarda=.24):
    """De 0 a 1 desde ese segundo: para que algo entre, crezca o se mueva."""
    return float(suave((s - cuando) / tarda))


def lienzo():
    return np.zeros((1920, 1080, 3), "f4"), np.zeros((1920, 1080), "f4")


def encima(capa, color, alfa):
    """La capa con otra encima. `color` puede ser uno solo o una imagen."""
    c, a = capa
    alfa = alfa.astype("f4")
    s = alfa + a * (1 - alfa)
    return (color * alfa[..., None] + c * (a * (1 - alfa))[..., None]) / np.maximum(s, 1e-4)[..., None], s


def _dibuja(como):
    """Lo que COMO dibuje en un lienzo del doble, reducido: así los bordes salen suaves."""
    im = Image.new("L", (2160, 3840), 0)
    como(ImageDraw.Draw(im))
    return np.asarray(im.resize((1080, 1920), Image.LANCZOS)).astype("f4") / 255


def renglon(palabras, x, base, cuerpo, cursiva=False, ancla="centro", letra="InterBold", espaciado=None):
    """Un renglón, con una opacidad por palabra: así cada una entra con su voz. `base` es el pie de las letras. `letra`, una o una por palabra."""
    fuentes = [ImageFont.truetype(str(LETRAS / f"{'PlayfairDisplay-Italic' if cursiva else una}.ttf"), round(cuerpo * 2)) for una in (letra if isinstance(letra, list) else [letra] * len(palabras))]
    esp, sitio, ancho = (espaciado if espaciado is not None else -.035 if cursiva else -.055) * cuerpo * 2, [], 0
    for p, F in zip(palabras, fuentes):
        if cursiva:
            F.set_variation_by_axes([450])  # El archivo trae todos los pesos: se elige aquí.
        sitio.append([])
        for c in p:
            sitio[-1].append((ancho, c))
            ancho += F.getlength(c) + esp
        ancho += F.getlength(" ") + esp
    ancho -= fuentes[-1].getlength(" ") + esp * 2
    x0 = x * 2 - (ancho / 2 if ancla == "centro" else 0)
    return [_dibuja(lambda d, una=una, F=F: [d.text((x0 + p, base * 2), c, font=F, fill=255, anchor="ls") for p, c in una]) for una, F in zip(sitio, fuentes)]


def letras(texto, x, base, cuerpo, cursiva=False, ancla="centro", letra="InterBold", espaciado=None):
    return np.max(renglon(texto.split(" "), x, base, cuerpo, cursiva, ancla, letra, espaciado), axis=0)


def caja(x, y, ancho, alto, esquina=0, llena=False, grosor=3):
    return _dibuja(lambda d: d.rounded_rectangle([x * 2, y * 2, (x + ancho) * 2, (y + alto) * 2], esquina * 2, fill=255 if llena else 0, outline=255, width=0 if llena else grosor * 2))


class _Trazo(BasePen):
    """Un camino de SVG, en líneas rectas muy cortas."""
    def __init__(self):
        super().__init__(None)
        self.tramos = []

    def _moveTo(self, p):
        self.tramos.append([p])

    def _lineTo(self, p):
        self.tramos[-1].append(p)

    def _curveToOne(self, a, b, c):
        o = self.tramos[-1][-1]
        self.tramos[-1] += [tuple((1 - t) ** 3 * o[k] + 3 * (1 - t) ** 2 * t * a[k] + 3 * (1 - t) * t * t * b[k] + t ** 3 * c[k] for k in (0, 1)) for t in np.linspace(0, 1, 17)[1:]]

    def _closePath(self):
        self.tramos[-1].append(self.tramos[-1][0])

    def _endPath(self):
        pass


def camino(d, x, y, escala=1, grosor=3, llena=False, hasta=1.):
    """Un dibujo de línea escrito como en SVG (`d` de un <path>), con su origen en X, Y. `hasta`, de 0 a 1: qué parte ya se trazó."""
    pluma = _Trazo()
    parse_path(d, pluma)
    tramos = [np.array([(x + a * escala, y + b * escala) for a, b in t]) * 2 for t in pluma.tramos if len(t) > 1]
    queda = hasta * sum(np.linalg.norm(np.diff(t, axis=0), axis=1).sum() for t in tramos)

    def como(dib):
        nonlocal queda
        for t in tramos:
            if llena:
                dib.polygon([tuple(p) for p in t], fill=255)
                continue
            for a, b in zip(t, t[1:]):
                largo = np.linalg.norm(b - a)
                if queda <= 0:
                    return
                b = a + (b - a) * min(1, queda / max(largo, 1e-6))
                queda -= largo
                dib.line([tuple(a), tuple(b)], fill=255, width=grosor * 2)
                for p in (a, b):
                    dib.ellipse([p[0] - grosor, p[1] - grosor, p[0] + grosor, p[1] + grosor], fill=255)
    return _dibuja(como)


def halo(m, detras=None):
    """El resplandor de una forma o un texto encendido: color y opacidad. Con `detras`, la imagen que tiene debajo, toma su tono."""
    a = np.clip(cv2.GaussianBlur(m, (0, 0), 5) * .62 + cv2.GaussianBlur(m, (0, 0), 16) * .62, 0, 1) * .62
    if detras is None:
        return HALO, a
    tono = cv2.GaussianBlur(detras, (0, 0), 20)
    return 214 * (tono / np.maximum(tono.max(axis=2, keepdims=True), 1)) ** 1.5, a


def encendida(capa, m, color=CREMA):
    """La capa con un texto o una forma encendidos: el centro claro y su resplandor cálido alrededor."""
    return encima(encima(capa, *halo(m)), color, m)
