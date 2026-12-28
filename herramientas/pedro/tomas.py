"""Monta la imagen y la voz de un reel a partir de una lista de tomas, cada una con su encuadre.

  node ../../kit.mjs tomas TOMAS.json CARPETA      en la carpeta del clip, donde están las fuentes

TOMAS.json es una lista, en el orden en que se ve. Los segundos son los de cada fuente-N.mp4. Los encuadres van en píxeles de una fuente
de 3840 × 2160, mida lo que mida la que hay:

  [{"fuente": 1, "desde": 4.52, "hasta": 8.44, "cuadro": [1400, 750, 1410]},
   {"fuente": 2, "desde": 2.00, "hasta": 7.28, "cara": 540, "alto": [[2.0, 2160], [7.28, 2040]], "luz": 0.8}]

  cuadro   el recorte vertical: x, y y alto. El ancho sale solo
  cara     en lugar de `cuadro`, la cámara sigue la cara despacio: en qué x del clip, de 0 a 1080, queda su centro. Va con `alto`, el del
           recorte (2160 si no se dice), y con `y`, dónde empieza: "arriba" (si no se dice), "abajo" o un número
  luz      cuánta luz queda en todo el plano. 1, si no se dice, es como vino
  pared    lleva a marrón una pared gris o verdosa, y dice cuánta luz le queda a ella sola: 1 cambia el color y nada más, 0.6 además la
           oscurece. La piel y el pelo no entran, por su tono. Va con `cara`
  suena    lo que se oye, si no es lo mismo que se ve. [desde, hasta] de la misma fuente: la voz puede entrar antes que su imagen o seguir
           debajo de la que viene. [fuente, desde, hasta]: la voz de otra, desde que empieza la toma. null: nada
  quieto   segundos que se queda parado el último fotograma, sin voz. Si ahí parpadea, corta la imagen un poco antes y deja seguir la voz con `suena`

`cuadro`, `cara`, `alto`, `y` y `luz` pueden ser también una lista de [segundo, valor…]: la cámara va de uno a otro y frena. Si va rápido,
se ve movida, como en una cámara.

Deja en CARPETA `imagen.mp4`, sin sonido; `voz.wav`; `palabras.json`, cada palabra que se oye con su segundo del clip; y `encuadres.json`,
con lo que `iluminar.py` sigue a la cámara. Dice de qué segundo a qué segundo va cada toma y cuánta luz tiene, de 0 a 255.
"""
import json, os, subprocess, sys, wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

if len(sys.argv) != 3:
    raise SystemExit(__doc__)
from comun import FIEL, FPS, a_4k, correr, donde_suena, escribe, ff, lee
import cv2
import mediapipe as mp
import numpy as np

TOMAS, sal = lee(sys.argv[1]), Path(sys.argv[2])
sal.mkdir(parents=True, exist_ok=True)
fuente = lambda n: Path(f"fuente-{n}.mp4")
if falta := sorted({fuente(T["fuente"]).name for T in TOMAS if not fuente(T["fuente"]).is_file()}):
    raise SystemExit(f"No encuentro {', '.join(falta)} en {Path.cwd()}")
VISTOS = [round((T["hasta"] - T["desde"]) * FPS) for T in TOMAS]
CUADROS = [v + round(T.get("quieto", 0) * FPS) for v, T in zip(VISTOS, TOMAS)]
EMPIEZA = [sum(CUADROS[:i]) for i in range(len(TOMAS))]
TOTAL = sum(CUADROS)
HZ = 48000
CONTORNO = sorted({p for lado in mp.solutions.face_mesh.FACEMESH_FACE_OVAL for p in lado})
suave = lambda u: (lambda u: u * u * (3 - 2 * u))(np.clip(u, 0, 1))


# ---------- El encuadre ----------
def puntos(P, s):
    """El valor en el segundo S: `P` es uno solo o una lista de [segundo, valor…]."""
    if not isinstance(P, list) or not isinstance(P[0], list):
        return np.atleast_1d(np.array(P, "f8"))
    if s <= P[0][0]:
        return np.array(P[0][1:], "f8")
    for a, b in zip(P, P[1:]):
        if s <= b[0]:
            return np.array(a[1:], "f8") + (np.array(b[1:], "f8") - np.array(a[1:], "f8")) * float(suave((s - a[0]) / max(b[0] - a[0], 1e-6)))
    return np.array(P[-1][1:], "f8")


def leer(n, cuantos, filtro, ancho, alto):
    """Los fotogramas de la toma N, contados sobre una fuente de 3840 × 2160. Si la fuente se acaba, sigue el último."""
    f = fuente(TOMAS[n]["fuente"])
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{TOMAS[n]['desde']:.3f}", "-i", str(f), "-frames:v", str(cuantos), "-vf", a_4k(f) + f"fps={FPS},{filtro}", *FIEL, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    im = None
    for _ in range(cuantos):
        crudo = p.stdout.read(ancho * alto * 3)
        if len(crudo) == ancho * alto * 3:
            im = np.frombuffer(crudo, np.uint8).reshape(alto, ancho, 3)
        elif im is None:
            raise SystemExit(f"{f.name} no da imagen en el segundo {TOMAS[n]['desde']}")
        yield im
    p.stdout.close()
    p.wait()


def seguir(n):
    """El centro de la cara en cada fotograma, sin temblor, para que la cámara la siga despacio; y su contorno."""
    malla = mp.solutions.face_mesh.FaceMesh(max_num_faces=1, min_detection_confidence=.4, min_tracking_confidence=.4)
    caras = np.full((VISTOS[n], len(CONTORNO) * 2), np.nan)
    for i, f in enumerate(leer(n, VISTOS[n], "scale=1280:720", 1280, 720)):
        if r := malla.process(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).multi_face_landmarks:
            caras[i] = [v for k in CONTORNO for v in (r[0].landmark[k].x * 3840, r[0].landmark[k].y * 2160)]
    vistas = np.flatnonzero(~np.isnan(caras[:, 0]))
    if not len(vistas):
        raise SystemExit(f"En la toma {n + 1} no se ve ninguna cara: ahí el encuadre va con `cuadro`")
    caras = np.stack([np.interp(np.arange(len(caras)), vistas, c[vistas]) for c in caras.T], axis=1)
    k = np.exp(-.5 * (np.arange(-27, 28) / 9) ** 2)
    x = (caras[:, ::2].min(axis=1) + caras[:, ::2].max(axis=1)) / 2
    return np.convolve(np.pad(x, 27, mode="edge"), k / k.sum(), "valid"), caras.reshape(len(caras), -1, 2)


def encuadre(T, s, centro):
    """x, y y alto del recorte en la fuente, en el segundo S."""
    if "cuadro" in T:
        x, y, h = puntos(T["cuadro"], s)
    else:
        h, y = float(puntos(T.get("alto", 2160), s)[0]), T.get("y", "arriba")
        x = centro - float(puntos(T["cara"], s)[0]) * h / 1920
        y = 0 if y == "arriba" else 2160 - h if y == "abajo" else float(puntos(y, s)[0])
    return min(max(0, x), 3840 - h * 9 / 16), min(max(0, y), 2160 - h), h


# ---------- La imagen ----------
def al_borde(w, im):
    """Alisa la máscara W sin sacarla de los bordes que tiene la imagen: difuminada, deja un anillo claro alrededor de la persona."""
    chico, grande, caja = (lambda x: cv2.resize(x, (270, 480), interpolation=cv2.INTER_AREA)), (lambda x: cv2.resize(x, (1080, 1920))), (lambda x: cv2.blur(x, (9, 9)))
    G = im.astype("f4") / 255
    I, p = chico(G), chico(w)
    mi, mp_ = caja(I), caja(p)
    juntos = caja((I[..., None] * I[..., None, :]).reshape(480, 270, 9)).reshape(480, 270, 3, 3) - mi[..., None] * mi[..., None, :]
    a = np.linalg.solve(juntos + 2e-4 * np.eye(3, dtype="f4"), (caja(I * p[..., None]) - mi * mp_[..., None])[..., None])[..., 0]
    return np.clip((grande(caja(a)) * G).sum(axis=2) + grande(caja(mp_ - (a * mi).sum(axis=2))), 0, 1)


def pared_calida(im, cuanta, cara):
    """De gris o verdoso a marrón. Una pared así tiene casi tanto verde como rojo; la piel, el pelo y una luz cálida, mucho menos."""
    b, g, r = cv2.split(cv2.GaussianBlur(im, (0, 0), 1.5).astype("f4"))
    luz = .3 * r + .59 * g + .11 * b
    w = al_borde((suave((g / np.maximum(r, 6) - .76) / .12) * suave((luz - 8) / 20) * (1 - suave((luz - 100) / 60))).astype("f4"), im)
    piel = np.zeros((1920, 1080), np.uint8)  # Los ojos y los dientes son grises como una pared: la cara queda afuera.
    cv2.fillConvexPoly(piel, cv2.convexHull(cara.round().astype(np.int32)), 255)
    w *= 1 - cv2.GaussianBlur(cv2.erode(piel, np.ones((17, 17), np.uint8)), (0, 0), 4).astype("f4") / 255
    return im * (1 + (np.float32([.9, .83, 1]) * cuanta - 1) * w[..., None])


def toma(n):
    T, V, C = TOMAS[n], VISTOS[n], CUADROS[n]
    centros, caras = seguir(n) if "cuadro" not in T else (np.zeros(V), None)
    Q = [encuadre(T, T["desde"] + i / FPS, centros[i]) for i in range(V)]
    x0, x1 = int(max(0, min(q[0] for q in Q) - 4)) // 2 * 2, int(min(3840, max(q[0] + q[2] * 9 / 16 for q in Q) + 4)) // 2 * 2
    ancho = x1 - x0

    def encuadra(f, q):
        x, y, h = q
        z = 1920 / h
        return cv2.warpAffine(f, np.float32([[z, 0, (x0 - x) * z], [0, z, -y * z]]), (1080, 1920), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

    def imagen(f, i):
        z, antes = 1920 / Q[i][2], Q[max(0, i - 1)]
        if z < .9:
            f = cv2.GaussianBlur(f, (0, 0), .42 / z)
        corre = max(abs(Q[i][0] - antes[0]), abs(Q[i][1] - antes[1]), abs(Q[i][2] - antes[2])) * z
        im = encuadra(f, Q[i]) if corre < 14 else np.mean([encuadra(f, tuple(a + (b - a) * u for a, b in zip(antes, Q[i]))).astype("f4") for u in np.linspace(.2, 1, 7)], axis=0).round().astype(np.uint8)
        if "pared" in T and caras is not None:
            x, y, h = Q[i]
            im = pared_calida(im, float(T["pared"]), (caras[i] - [x, y]) * 1920 / h)
        # La luz baja en curva, igual en todo el plano, sin aplastar la cara. El negro no llega a cero.
        luz, im = float(puntos(T.get("luz", 1), T["desde"] + i / FPS)[0]), im.astype("f4")
        return im if luz == 1 else 255 * (im / 255) ** 1.06 * luz + 5 * (1 - im / 255) ** 8

    luces = []
    o = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "veryfast",
                          "-crf", "10", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(sal / f"toma{n}.mp4")], stdin=subprocess.PIPE)
    for i, f in enumerate(leer(n, V, f"crop={ancho}:2160:{x0}:0", ancho, 2160)):
        im = np.clip(imagen(f, i) + .5, 0, 255).astype(np.uint8)
        luces.append(im.mean())
        ultimo = im.tobytes()
        o.stdin.write(ultimo)
    for _ in range(C - V):
        o.stdin.write(ultimo)
    o.stdin.close()
    if o.wait():
        raise SystemExit(f"No se pudo escribir la toma {n + 1}")
    print(f"toma {n + 1:2d}  del {EMPIEZA[n] / FPS:6.2f} al {(EMPIEZA[n] + C) / FPS:6.2f}  fuente-{T['fuente']} de {T['desde']:.2f} a {T['hasta']:.2f}  luz {np.mean(luces):.0f}", flush=True)
    return Q + Q[-1:] * (C - V)


# ---------- La voz ----------
def lo_que_suena():
    """De cada toma: fuente, desde, hasta y en qué segundo del clip empieza."""
    for T, k in zip(TOMAS, EMPIEZA):
        s = T.get("suena", [T["desde"], T["hasta"]])
        if s is not None:
            yield (*s, k / FPS) if len(s) == 3 else (T["fuente"], *s, k / FPS + s[0] - T["desde"])


def voz():
    """La voz sola, con cada trozo al mismo nivel y 7 ms de entrada y de salida."""
    x = np.zeros(round(TOTAL / FPS * HZ) + HZ, "f4")
    for f, a, b, en in lo_que_suena():
        crudo = correr("ffmpeg", "-nostdin", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", fuente(f), "-vn", "-ac", "1", "-ar", HZ, "-f", "s16le", "-")[0]
        v = np.frombuffer(crudo, np.int16).astype("f4")
        k = np.linspace(0, 1, 336)
        v[:336] *= k
        v[-336:] *= k[::-1]
        e = np.array([((v[j:j + 4800] / 32768) ** 2).mean() for j in range(0, len(v) - 4800, 2400)])
        if (e > 10 ** -3.4).any():
            v *= 10 ** (float(np.clip(-15.5 - 10 * np.log10(e[e > 10 ** -3.4].mean()), -2.5, 2.5)) / 20)
        i = round(en * HZ)
        v = v[max(0, -i):]
        x[max(0, i):max(0, i) + len(v)] += v[:len(x) - max(0, i)]
    with wave.open(str(sal / "voz.wav"), "wb") as o:
        o.setnchannels(1), o.setsampwidth(2), o.setframerate(HZ)
        o.writeframes(np.clip(x[:round(TOTAL / FPS * HZ)], -32767, 32767).astype(np.int16).tobytes())
    return x / 32768


def palabras(x):
    """Quien transcribe estira hacia atrás la palabra que viene después de una pausa: si empieza en silencio, o con la cola de la anterior, se corre."""
    suena, dichas = donde_suena(x), []
    for f, a, b, en in lo_que_suena():
        if Path(f"palabras-{f}.json").is_file():
            for p in lee(f"palabras-{f}.json"):
                i, j = p["inicioMs"] / 1000, p["finMs"] / 1000
                if a <= (i + j) / 2 < b:
                    desde, hasta = max(0, en + i - a), en + min(j, b) - a
                    s = suena[round(desde * 100):round(hasta * 100)]
                    cola = int(np.argmin(s)) if len(s) else 0
                    pausa = int(np.argmax(s[cola:])) if len(s) else 0
                    if cola <= 10 and pausa >= 12:
                        desde += (cola + pausa) / 100
                    dichas.append({"texto": p["texto"], "desde": round(desde, 2), "hasta": round(hasta, 2)})
    (sal / "palabras.json").write_text("[\n" + ",\n".join(json.dumps(p, ensure_ascii=False) for p in sorted(dichas, key=lambda p: p["desde"])) + "\n]\n", "utf-8")


palabras(voz())
with ThreadPoolExecutor(max(2, min(4, (os.cpu_count() or 2) // 2))) as ex:  # Cada toma lee vídeo en 4K: más a la vez llenan la memoria.
    Q = list(ex.map(toma, range(len(TOMAS))))
escribe(sal / "encuadres.json", {"tomas": EMPIEZA, "cuadros": [[round(float(v), 1) for v in q] for de_una in Q for q in de_una]})
(sal / "tomas.txt").write_text("".join(f"file toma{n}.mp4\n" for n in range(len(TOMAS))), "utf-8")
ff("-f", "concat", "-safe", "0", "-i", sal / "tomas.txt", "-c", "copy", sal / "imagen.mp4")
for sobra in [*sal.glob("toma[0-9]*.mp4"), sal / "tomas.txt"]:
    sobra.unlink()
print(f"{sal}/imagen.mp4: {TOTAL / FPS:.2f} s")
