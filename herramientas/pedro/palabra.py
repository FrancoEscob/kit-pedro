"""Escribe palabras grandes en la escena, detrás de la persona, con la luz de lo que tienen detrás.

  node ../../kit.mjs palabra VIDEO PALABRAS.json CAPA.mov

VIDEO es la imagen ya encuadrada. PALABRAS.json es una lista de frases, con los segundos y los píxeles del clip (1080 × 1920):

  [{"sale": 2.9, "lineas": [
      {"palabras": [["si", 0.10], ["te", 0.24], ["entran", 0.38], ["clientes", 0.70]], "cuerpo": 100, "base": 330},
      {"palabras": [["interesados", 1.12]], "cursiva": true, "cuerpo": 84, "base": 408}]},
   {"sale": 9.4, "lineas": [{"palabras": [["quebrar", 7.62]], "cuerpo": 148, "base": 386}]}]

  palabras  cada una con el segundo en que entra
  cuerpo    el tamaño, en píxeles
  base      la y del pie de las letras
  cursiva   true: Playfair Display cursiva, encendida. Si no, Inter Bold
  x         el centro del renglón. 540 si no se dice
En la frase:
  sale      cuándo se va: se desenfoca en el sitio, en 0,24 segundos
  detras    false: va delante de todo. Sirve donde no hay una persona, y tarda mucho menos

**El color no se elige.** Cada letra es lo que tiene detrás, aclarado: dorada sobre una pared cálida, rosada sobre el papel, blanca sobre una
mesa gris. La cursiva va casi blanca, con un poco de ese tono. `luz` dice cuántos niveles de 255 se aclara (70 si no se dice, 190 en la cursiva): en la parte
más oscura de una pared, entre 100 y 140 se lee mejor. `color`, como "#E2B07C", pone uno fijo.

Si al lado de VIDEO está `encuadres.json`, el que deja `tomas.py`, lo que entra o se va junto a un corte no pasa a la otra toma.

Buscar la silueta tarda cerca de un segundo por fotograma, y queda guardada en `siluetas`, al lado de VIDEO: cambiar el texto, el tamaño o la luz ya
no la busca de nuevo. Deja CAPA.mov, transparente y tan larga como VIDEO, y dice cuánto de cada renglón queda tapado.
"""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

if len(sys.argv) != 4:
    raise SystemExit(__doc__)
from comun import FIEL, FPS, correr, ff, lee, programa
from pintar import encima, halo, renglon, suave
import cv2
import numpy as np

video, frases, salida = sys.argv[1], lee(sys.argv[2]), sys.argv[3]
total = int(correr("ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", video)[0].decode().strip().strip(","))
camara = Path(video).with_name("encuadres.json")
CORTES = lee(camara)["tomas"] if camara.is_file() else []
SE_VA, LADO = .24, 1080  # Lo que tarda en irse, y el cuadrado donde se busca la silueta: da más detalle que el cuadro entero.


def preparar(F):
    """Las letras de una frase, su franja del cuadro, sus fotogramas y la silueta de quien está delante."""
    F["partes"] = [(L, m, entra) for L in F["lineas"] for m, (_, entra) in zip(renglon([p for p, _ in L["palabras"]], L.get("x", 540), L["base"], L["cuerpo"], L.get("cursiva", False)), L["palabras"])]
    filas = np.flatnonzero(np.any([m.any(axis=1) for _, m, _ in F["partes"]], axis=0))
    F["y0"], F["y1"] = max(0, filas[0] - 90), min(1920, filas[-1] + 110)
    F["partes"] = [(L, m[F["y0"]:F["y1"]], entra) for L, m, entra in F["partes"]]
    entra, sale = min(e for *_, e in F["partes"]), F["sale"]
    F["a"] = max([0, round((entra - .08) * FPS), *(c for c in CORTES if c <= round(entra * FPS))])
    F["b"] = min([total, round((sale + SE_VA) * FPS) + 1, *(c for c in CORTES if c >= round(sale * FPS))])
    F["silueta"] = None
    if F.get("detras", True):
        F["corte"] = min(F["y0"], 1920 - LADO)
        F["silueta"] = Path(video).resolve().with_name("siluetas") / f"{Path(video).stem}-{Path(video).stat().st_mtime_ns}-{F['a']}-{F['b']}-{F['corte']}"
        if len(list(F["silueta"].glob("*.png"))) != F["b"] - F["a"]:
            F["silueta"].mkdir(parents=True, exist_ok=True)
            trozo = F["silueta"] / "trozo.mp4"
            ff("-i", video, "-vf", f"trim=start_frame={F['a']}:end_frame={F['b']},setpts=PTS-STARTPTS,crop={LADO}:{LADO}:0:{F['corte']}", "-c:v", "libx264", "-crf", "8", "-preset", "veryfast", trozo)
            programa("recortar.py", trozo, F["silueta"])
            trozo.unlink()


def guiado(I, p, r=14, e=6e-4):
    """Afina el borde de la silueta con la propia imagen."""
    b = lambda a: cv2.boxFilter(a, -1, (r * 2 + 1,) * 2)
    mi, mp_ = b(I), b(p)
    a = (b(I * p) - mi * mp_) / (b(I * I) - mi * mi + e)
    return b(a) * I + b(mp_ - a * mi)


def persona(F, i, im):
    if F["silueta"] is None:
        return np.zeros(im.shape[:2], "f4")
    q = np.zeros((1920, 1080), "f4")
    q[F["corte"]:F["corte"] + LADO] = cv2.imread(str(F["silueta"] / f"{i - F['a']:05d}.png"), 0).astype("f4") / 255
    return np.clip((guiado(im.mean(axis=2) / 255, q[F["y0"]:F["y1"]]) - .12) / .62, 0, 1)


def pinta(F, i, im):
    """La franja de esta frase en el fotograma I: color y opacidad."""
    s, tapa = i / FPS, persona(F, i, im)
    libre = (1 - tapa)[..., None] + 1e-3
    detras = cv2.GaussianBlur(im * libre, (0, 0), 7) / cv2.GaussianBlur(libre, (0, 0), 7)[..., None]  # Lo de atrás, sin que el pelo lo manche.
    capa = np.zeros((*im.shape[:2], 3), "f4"), np.zeros(im.shape[:2], "f4")
    se_va = (s - F["sale"]) / SE_VA
    if i == min(F["b"] - 1, round((max(entra for *_, entra in F["partes"]) + .48) * FPS)):
        for L in F["lineas"]:
            m = np.max([m for de, m, _ in F["partes"] if de is L], axis=0)
            print(f"«{' '.join(p for p, _ in L['palabras'])}»: tapado el {(m * tapa).sum() / m.sum():.0%}", flush=True)
    for L, m, entra in F["partes"]:
        t = s - entra + .08
        if t <= 0:
            continue
        cursiva, x = L.get("cursiva", False), np.flatnonzero(m.any(axis=0))
        # Sube desde atrás, frena y se enciende de izquierda a derecha.
        frente = x[0] - 160 + (x[-1] - x[0] + 320) * t / .5
        A = cv2.warpAffine(m, np.float32([[1, 0, 0], [0, 1, 40 * (1 - min(1, t / .4)) ** 3]]), (1080, m.shape[0])) * float(suave(t / .44)) * np.maximum(.45, np.clip((frente - np.arange(1080)) / 160 + .5, 0, 1))[None, :].astype("f4")
        if t < .44:
            A = cv2.GaussianBlur(A, (0, 0), .3 + 3 * (1 - t / .44))
        if "color" in L:
            color = np.float32([int(L["color"][j:j + 2], 16) for j in (1, 3, 5)]) * np.ones_like(detras)
        else:  # El mismo aumento en los tres canales: por eso parece luz y no pintura.
            luz = detras @ np.float32([.3, .59, .11])
            if "por" not in L:
                L["por"] = 1 + L.get("luz", 190 if cursiva else 70) / max(8, float(np.median(luz[m > .5])))
            negro = np.clip((36 - luz) / 24, 0, .8)[..., None]  # Donde casi no hay luz, el tono es ruido: ahí va el de la pared en sombra.
            color = (detras * (1 - negro) + luz[..., None] * np.float32([1.22, .94, .73]) * negro) * L["por"]
            pasa = np.maximum(color.max(axis=2, keepdims=True) / 255, 1)  # Lo que ya no puede ser más claro se va al blanco sin cambiar de tono.
            color = color / pasa
            color += (255 - color) * np.minimum((pasa - 1) * .5, .6)
            if cursiva:
                color = color * .4 + np.float32([255, 254, 229]) * .6
        if cursiva:
            capa = encima(capa, *halo(A, detras))
        capa = encima(capa, color, A)
    if se_va > 0:
        capa = capa[0], cv2.GaussianBlur(capa[1], (0, 0), .5 + 20 * se_va ** 1.4) * float(1 - suave(se_va / .9))
    return capa[0], capa[1] * (1 - tapa)


with ThreadPoolExecutor(max(1, min(3, (os.cpu_count() or 2) // 2))) as ex:
    list(ex.map(preparar, frases))
e = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", video, *FIEL, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
o = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-c:v", "qtrle", "-pix_fmt", "argb", salida], stdin=subprocess.PIPE)
for i in range(total):
    im, cuadro = np.frombuffer(e.stdout.read(1080 * 1920 * 3), np.uint8).reshape(1920, 1080, 3), np.zeros((1920, 1080, 4), np.uint8)
    for F in frases:
        if F["a"] <= i < F["b"]:
            color, alfa = pinta(F, i, im[F["y0"]:F["y1"]].astype("f4"))
            zona = cuadro[F["y0"]:F["y1"]]
            color, alfa = encima((zona[..., :3].astype("f4"), zona[..., 3].astype("f4") / 255), color, alfa)
            zona[:] = np.dstack([np.clip(color, 0, 255), np.clip(alfa * 255, 0, 255)]).round().astype(np.uint8)
            zona[..., :3][zona[..., 3] == 0] = 0
    o.stdin.write(cuadro.tobytes())
e.stdout.close()  # Si el vídeo trae más fotogramas de los que dice, no se queda esperando a que los lean.
o.stdin.close()
if o.wait():
    raise SystemExit(f"No se pudo escribir {salida}")
print(f"{salida}: {len(frases)} frases, {total / FPS:.2f} s")
