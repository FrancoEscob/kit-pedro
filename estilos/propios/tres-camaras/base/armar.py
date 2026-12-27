"""Monta un clip con el estilo «Clase a tres cámaras».

  node kit.mjs estilo tres-camaras CARPETA [--letras]

En CARPETA están fuente-N.mp4 y voz-N.wav, que deja `preparar`; `datos.py`, con todo lo que cambia de un clip a otro; y, si el clip lleva
dibujo, `dibujo.py`. Se copian los de `ejemplo/` y se cambian. El rótulo de serie y la tarjeta de cierre van en `serie-y-cierre.json`.
Con `--letras` rehace solo los textos y lo dorado, si la imagen no cambió.
Deja en CARPETA/salida: clip.mp4 y sus capas (limpio.mp4, textos.ass y dibujos.mov). Tarda unos cinco minutos.
"""
import os, shutil, subprocess, sys, wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent
if len(sys.argv) < 2 or not (Path(sys.argv[1]) / "datos.py").is_file():
    raise SystemExit(__doc__)
d = Path(sys.argv[1]).resolve()
sal = d / "salida"
sys.path[:0] = [str(d), str(AQUI), str(AQUI.parents[3] / "herramientas" / "pedro")]
from comun import FPS, LETRAS, a_4k, escribe, ff, lee, montar, programa
from datos import GANCHO, TOMAS
from dorado import ALTO, Y0, dorada, encendida, encima, letras, lienzo, suave
import cv2
import mediapipe as mp
import numpy as np
from fontTools.ttLib import TTFont

pinta = __import__("dibujo").pinta if (d / "dibujo.py").is_file() else None
CUADROS = [round((t["hasta"] - t["desde"]) * FPS) for t in TOMAS]
EMPIEZA = [sum(CUADROS[:i]) for i in range(len(TOMAS))]
TOTAL = sum(CUADROS)
CON_CARA = [n for n, t in enumerate(TOMAS) if t["camara"] != "papel"]
CON_SILUETA = [n for n, t in enumerate(TOMAS) if t["camara"] == "frontal" and ("dorada" in t or GANCHO and n == 0)]
LADO, CHICO = 1500, 700  # El cuadrado de la fuente donde se busca la silueta, y a qué tamaño: da más detalle que la imagen entera.
en = lambda n, s: EMPIEZA[n] / FPS + s - TOMAS[n]["desde"]  # De segundo de la fuente a segundo del clip.
caras = {}


# ---------- El encuadre ----------
def puntos(P, s):
    """El valor en el segundo S de una lista de (segundo, valor…): arranca y frena suave entre uno y otro. Un número solo no cambia."""
    if not isinstance(P, list):
        return np.array([P], "f8")
    if s <= P[0][0]:
        return np.array(P[0][1:], "f8")
    for a, b in zip(P, P[1:]):
        if s <= b[0]:
            return np.array(a[1:], "f8") + (np.array(b[1:], "f8") - np.array(a[1:], "f8")) * float(suave((s - a[0]) / (b[0] - a[0])))
    return np.array(P[-1][1:], "f8")


def leer(n, cuantos, filtro, ancho, alto, salta=0):
    """Los fotogramas de la toma N, contados sobre una fuente de 3840 × 2160."""
    T = TOMAS[n]
    f = d / f"fuente-{T['fuente']}.mp4"
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{T['desde'] + salta / FPS:.3f}", "-i", str(f), "-frames:v", str(cuantos), "-vf", a_4k(f) + f"fps={FPS},{filtro}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    im = None
    for _ in range(cuantos):
        crudo = p.stdout.read(ancho * alto * 3)
        if len(crudo) == ancho * alto * 3:
            im = np.frombuffer(crudo, np.uint8).reshape(alto, ancho, 3)
        elif im is None:
            raise SystemExit(f"{f.name} no da imagen en el segundo {T['desde']}")
        yield im
    p.stdout.close()
    p.wait()


def cabeza(n):
    """El centro de la cara, fotograma a fotograma y sin temblor, para que la cámara la siga despacio. Y su contorno en uno de ellos."""
    malla = mp.solutions.face_mesh.FaceMesh(max_num_faces=1, min_detection_confidence=.4, min_tracking_confidence=.4)
    x, contorno = [], None
    for i, f in enumerate(leer(n, CUADROS[n], "scale=1280:720", 1280, 720)):
        r = malla.process(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).multi_face_landmarks
        q = np.float32([(p.x * 3840, p.y * 2160) for p in r[0].landmark]) if r else None
        x.append((q[:, 0].min() + q[:, 0].max()) / 2 if r else np.nan)
        if r and (contorno is None or i <= CUADROS[n] // 2):
            contorno = [i, cv2.convexHull(q)[:, 0].round(1).tolist()]
    x = np.array(x)
    vistas = np.flatnonzero(~np.isnan(x))
    if len(vistas) < len(x) / 2:
        raise SystemExit(f"En la toma {n + 1} ({TOMAS[n]['camara']}) casi no se ve una cara: ¿es esa cámara y ese tramo?")
    x = np.interp(np.arange(len(x)), vistas, x[vistas])
    k = np.exp(-.5 * (np.arange(-27, 28) / 9) ** 2)
    return {"centro": np.convolve(np.pad(x, 27, mode="edge"), k / k.sum(), "valid").round(1).tolist(), "contorno": contorno}


def encuadre(n, i):
    """(x, y, alto) del recorte 9:16 en la fuente, en el fotograma I de la toma N."""
    T, s = TOMAS[n], TOMAS[n]["desde"] + i / FPS
    if T["camara"] == "papel":
        return tuple(puntos(T["cuadro"], s))
    h, cara = float(puntos(T["alto"], s)[0]), float(puntos(T["cara"], s)[0])
    # La frontal va pegada arriba, y deja aire para la palabra; la lateral, abajo, y deja sitio al subtítulo.
    return min(max(0, caras[n]["centro"][i] - cara * h / 1920), 3840 - h * 9 / 16), 0 if T["camara"] == "frontal" else 2160 - h, h


def matriz(q, reduce=1., ox=0, oy=0):
    """De los píxeles de un recorte de la fuente (que empieza en OX, OY y se redujo a REDUCE) a los del clip."""
    x, y, h = q
    z = 1920 / h
    return np.float32([[z / reduce, 0, (ox - x) * z], [0, z / reduce, (oy - y) * z]])


# ---------- La imagen ----------
def pared_calida(im):
    """La pared de la frontal, de gris verdoso a marrón. Es una corrección de color de toda la toma, sin recortar a nadie: toca lo que es
    oscuro y apenas cálido, como esa pared. Lo más saturado (piel, pelo, escalera) y lo más gris (ojos, camiseta) quedan como estaban."""
    b, g, r = cv2.split(cv2.GaussianBlur(im, (0, 0), 3))
    luz, s = .3 * r + .59 * g + .11 * b, (r - b) / np.maximum(r, 6)
    w = suave((s - .08) / .10) * (1 - suave((s - .32) / .12)) * suave((luz - 24) / 22) * (1 - suave((luz - 64) / 26))
    return im * (1 + (np.float32([.75, .83, .97]) - 1) * w[..., None])


def toma(n):
    """La toma N sin nada escrito: el encuadre que sigue a la cara, la luz de todo el plano y, en el papel, lo que se nombra iluminado."""
    T, C = TOMAS[n], CUADROS[n]
    if n in CON_CARA:
        caras[n] = cabeza(n)
    Q = [encuadre(n, i) for i in range(C)]
    x0, x1 = int(max(0, min(q[0] for q in Q) - 4)) // 2 * 2, int(min(3840, max(q[0] + q[2] * 9 / 16 for q in Q) + 4)) // 2 * 2
    ancho, v = x1 - x0, np.arange(256)
    # La luz baja en curva, igual en todo el plano, sin aplastar la cara. El negro no llega a cero: una camiseta negra no es una franja.
    tabla = (255 * (v / 255) ** 1.06 * T["luz"] + 5 * (1 - v / 255) ** 8).astype("f4")

    def encuadra(f, i):
        M = matriz(Q[i], 1, x0)
        f = cv2.GaussianBlur(f, (0, 0), .42 / M[0, 0]) if M[0, 0] < .9 else f
        return cv2.LUT(cv2.warpAffine(f, M, (1080, 1920), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), tabla)

    recorte, dice, pared = f"crop={ancho}:2160:{x0}:0", "", T["camara"] == "frontal" and T.get("pared", True)
    if pared:  # Solo si la piel no cambia: se mide en un fotograma, y si se mueve más de 2 niveles sobre 255 la pared se queda como vino.
        i, contorno = caras[n]["contorno"]
        im, piel = encuadra(next(leer(n, 1, recorte, ancho, 2160, salta=i)), i), np.zeros((1920, 1080), np.uint8)
        cv2.fillConvexPoly(piel, cv2.transform(np.float32([contorno]), matriz(Q[i]))[0].round().astype(np.int32), 255)
        cambia = max(abs(a - b) for a, b in zip(cv2.mean(pared_calida(im), piel)[:3], cv2.mean(im, piel)[:3]))
        pared = cambia <= 2
        dice = f", pared en marrón (la piel cambia {cambia:.1f} niveles)" if pared else f", PARED COMO VINO: corregirla cambiaba la piel {cambia:.1f} niveles"
    o = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "veryfast",
                          "-crf", "10", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(sal / f"toma{n}.mp4")], stdin=subprocess.PIPE)
    yy, xx = np.mgrid[0:1920:2, 0:1080:2].astype("f4")
    for i, f in enumerate(leer(n, C, recorte, ancho, 2160)):
        im, s = encuadra(f, i), T["desde"] + i / FPS
        if pared:
            im = pared_calida(im)
        m, fuerza = np.zeros_like(xx), 0.
        for a, b, (cx, cy), (rx, ry) in T.get("luces", []):
            p = float(suave((s - a + .10) / .30) * (1 - suave((s - b) / .30)))
            if p > 0:  # Un rectángulo de bordes blandos.
                M, fuerza = matriz(Q[i]), max(fuerza, p)
                lejos = (((xx - (cx * M[0, 0] + M[0, 2])) / (rx * M[0, 0])) ** 4 + ((yy - (cy * M[1, 1] + M[1, 2])) / (ry * M[1, 1])) ** 4) ** .25
                m = np.maximum(m, p * (1 - suave((lejos - .78) / .46)))
        if fuerza > 0:  # Lo que se nombra vuelve a su luz; lo demás baja al 54 % de la que tenía y se desenfoca apenas.
            m = cv2.resize(m.astype("f4"), (1080, 1920))[..., None]
            im = im * (1 + (.98 / T["luz"] - 1) * fuerza) * m + (im * (1 - fuerza) + cv2.GaussianBlur(im, (0, 0), 2.6) * fuerza) * (1 - .46 * fuerza) * (1 - m)
        o.stdin.write(np.clip(im + .5, 0, 255).astype(np.uint8).tobytes())
    o.stdin.close()
    if o.wait():
        raise SystemExit(f"falló la toma {n + 1}")
    print(f"toma {n + 1:2d}  {T['camara']:8s} del {EMPIEZA[n] / FPS:5.2f} al {(EMPIEZA[n] + C) / FPS:5.2f}{dice}", flush=True)


def silueta(n):
    x = int(min(max(0, np.mean(caras[n]["centro"]) - LADO / 2), 3840 - LADO))
    T = TOMAS[n]
    f = d / f"fuente-{T['fuente']}.mp4"
    ff("-ss", f"{T['desde']:.3f}", "-i", f, "-frames:v", CUADROS[n], "-vf", a_4k(f) + f"fps={FPS},crop={LADO}:{LADO}:{x}:0,scale={CHICO}:{CHICO}", "-an", "-c:v", "libx264", "-crf", "8", "-preset", "veryfast", sal / f"cabeza{n}.mp4")
    shutil.rmtree(sal / f"silueta{n}", ignore_errors=True)
    programa("recortar.py", f"cabeza{n}.mp4", f"silueta{n}", en=sal)
    caras[n]["silueta"] = x


# ---------- La voz ----------
def voz():
    """La voz sola, con los trozos seguidos y cada toma al mismo nivel."""
    hz = 48000
    x = np.zeros(round(TOTAL / FPS * hz) + hz, "f4")
    for n, T in enumerate(TOMAS):
        a, b = T.get("suena", (T["desde"], T["hasta"]))
        with wave.open(str(d / f"voz-{T['fuente']}.wav")) as w:
            w.setpos(round(a * hz))
            v = np.frombuffer(w.readframes(round((b - a) * hz)), np.int16).astype("f4")
        k = np.linspace(0, 1, 336)
        v[:336] *= k
        v[-336:] *= k[::-1]
        e = np.array([((v[j:j + 4800] / 32768) ** 2).mean() for j in range(0, len(v) - 4800, 2400)])
        if (e > 10 ** -3.4).any():
            v *= 10 ** (float(np.clip(-15.5 - 10 * np.log10(e[e > 10 ** -3.4].mean()), -2.5, 2.5)) / 20)
        i = round(en(n, a) * hz)
        x[i:i + len(v)] += v[:len(x) - i]
    with wave.open(str(sal / "voz.wav"), "wb") as o:
        o.setnchannels(1), o.setsampwidth(2), o.setframerate(hz)
        o.writeframes(np.clip(x[:round((TOTAL / FPS + .14) * hz)], -32767, 32767).astype(np.int16).tobytes())


# ---------- Los subtítulos ----------
def textos():
    cuerpo = 60
    O = TTFont(str(LETRAS / "InterMedium.ttf"))
    em, sube, baja = O["head"].unitsPerEm, O["OS/2"].usWinAscent, O["OS/2"].usWinDescent
    margen = lambda base: round(1920 - base - cuerpo * baja / em)
    reloj = lambda t: (lambda c: f"{c // 360000}:{c // 6000 % 60:02d}:{c // 100 % 60:02d}.{c % 100:02d}")(round(t * FPS) * 4)
    con = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "YCbCr Matrix: TV.709", "", "[V4+ Styles]",
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
           f"Style: Dicho,Inter Medium,{cuerpo * (sube + baja) / em:.1f},&H00FFFFFF,&H00FFFFFF,&HA0000000,&H00000000,0,0,0,0,100,100,0,0,1,3,0,2,80,80,{margen(1488)},1",
           "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    grupos = [(en(n, s), n, texto, bool(dorado)) for n, T in enumerate(TOMAS) for s, texto, *dorado in T["dicho"]]
    for k, (t, n, texto, dorado) in enumerate(grupos):
        # Cada grupo se queda hasta el siguiente, y con su toma se va.
        fin = min(grupos[k + 1][0] if k + 1 < len(grupos) else TOTAL / FPS, (EMPIEZA[n] + CUADROS[n]) / FPS)
        base = TOMAS[n].get("base", 1345 if TOMAS[n]["camara"] == "papel" else 1488)
        con.append(f"{'Comment' if dorado else 'Dialogue'}: 0,{reloj(t)},{reloj(fin)},Dicho,,0,0,{margen(base)},," + ("" if dorado else f"{{\\fsp{-.05 * cuerpo:.1f}\\blur5}}") + texto)
    (sal / "textos.ass").write_text("\n".join(con) + "\n", "utf-8")


# ---------- Lo dorado ----------
def guiado(I, p, r=14, e=6e-4):
    """Afina el borde de la silueta con la propia imagen."""
    b = lambda a: cv2.boxFilter(a, -1, (r * 2 + 1,) * 2)
    mi, mp_ = b(I), b(p)
    a = (b(I * p) - mi * mp_) / (b(I * I) - mi * mi + e)
    return b(a) * I + b(mp_ - a * mi)


def persona(n, i, gris):
    """Dónde está Pedro en el fotograma I de la toma N: la silueta se sacó de la fuente y se lleva al clip con el mismo encuadre."""
    p = cv2.imread(str(sal / f"silueta{n}" / f"{i:05d}.png"), 0)
    if p is None:
        raise SystemExit(f"falta la silueta {i} de la toma {n + 1}: monta otra vez sin --letras")
    M = matriz(encuadre(n, i), CHICO / LADO, caras[n]["silueta"])
    q = cv2.warpAffine(p, M, (1080, 1920), flags=cv2.INTER_CUBIC)[Y0:Y0 + ALTO].astype("f4") / 255
    return np.clip((guiado(gris / 255, q) - .12) / .62, 0, 1)


def dorados():
    recta, cursiva = np.zeros((ALTO, 1080), "f4"), np.zeros((ALTO, 1080), "f4")
    for texto, es_cursiva, cuerpo, base in GANCHO["lineas"] if GANCHO else []:
        destino = cursiva if es_cursiva else recta
        np.maximum(destino, letras(texto, GANCHO["x"], base, cuerpo, es_cursiva), out=destino)
    brillo = encendida(cursiva)
    palabras = {n: letras(T["dorada"]["texto"], T["dorada"].get("x", 540), T["dorada"]["base"], T["dorada"].get("cuerpo", 148), ancla="centro") for n, T in enumerate(TOMAS) if "dorada" in T}
    e = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", str(sal / "mudo.mp4"), "-vf", f"crop=1080:{ALTO}:0:{Y0}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    o = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-c:v", "qtrle", "-pix_fmt", "argb", str(sal / "dibujos.mov")], stdin=subprocess.PIPE)
    nada = np.zeros((1920, 1080, 4), np.uint8)
    for k in range(TOTAL):
        crudo = e.stdout.read(1080 * ALTO * 3)
        n = max(j for j in range(len(TOMAS)) if EMPIEZA[j] <= k)
        T, i = TOMAS[n], k - EMPIEZA[n]
        s, w = T["desde"] + i / FPS, T.get("dorada")
        gancho = GANCHO and n == 0 and s < GANCHO["sale"] + .24
        palabra = w and w["entra"] - .04 <= s < w["sale"] + .24
        if not (gancho or palabra or pinta and T.get("dibujo")):
            o.stdin.write(nada.tobytes())
            continue
        gris, capa = np.frombuffer(crudo, np.uint8).reshape(ALTO, 1080, 3).astype("f4").mean(axis=2), lienzo()
        luz = np.clip(cv2.resize(cv2.GaussianBlur(cv2.resize(gris, (270, ALTO // 4), interpolation=cv2.INTER_AREA), (0, 0), 3), (1080, ALTO)) / 50, .6, 1.5)[..., None]
        if gancho:  # Entero desde el primer fotograma: la luz lo recorre, no lo arma.
            t, se_va = i / FPS, (s - GANCHO["sale"]) / .24
            queda = float(1 - suave(se_va))
            pasa = .80 + .20 * np.exp(-((np.arange(1080) - (560 + 900 * (t - .1))) / 130) ** 2)[None, :].astype("f4")
            if recta.any():
                capa = encima(capa, dorada(recta, luz), recta * pasa * queda)
            capa = encima(capa, brillo[0], brillo[1] * (.88 + .12 * float(suave((t - .3) / .5))) * queda)
            if se_va >= 0:
                capa = capa[0], cv2.GaussianBlur(capa[1], (0, 0), .5 + 14 * se_va)
        if palabra:  # Sube desde detrás del pelo y se enciende de izquierda a derecha; se va desenfocada en el sitio.
            m, t, se_va = palabras[n], s - w["entra"] + .08, (s - w["sale"]) / .24
            x = np.flatnonzero(m.any(axis=0))
            llega = float(suave(t / .44))
            frente = x[0] - 160 + (x[-1] - x[0] + 320) * t / .5
            A = cv2.warpAffine(m, np.float32([[1, 0, 0], [0, 1, 54 * (1 - min(1, t / .38)) ** 3]]), (1080, ALTO)) * llega * np.maximum(.55, np.clip((frente - np.arange(1080)) / 160 + .5, 0, 1))[None, :].astype("f4")
            if llega < 1:
                A = cv2.GaussianBlur(A, (0, 0), .3 + 3 * (1 - llega))
            if se_va > 0:
                A = cv2.GaussianBlur(A, (0, 0), .5 + 20 * se_va ** 1.4) * float(1 - suave(se_va / .9))
            capa = encima(capa, dorada(m, luz), A)
        if (gancho or palabra) and capa[1].any():
            capa = capa[0], capa[1] * (1 - persona(n, i, gris))
        if pinta and T.get("dibujo"):
            capa = encima(capa, *pinta(s))
        f = nada.copy()
        f[Y0:Y0 + ALTO] = np.dstack([np.clip(capa[0], 0, 255), np.clip(capa[1] * 255, 0, 255)]).round().astype(np.uint8)
        f[..., :3][f[..., 3] == 0] = 0
        o.stdin.write(f.tobytes())
    o.stdin.close()
    if o.wait() or e.wait():
        raise SystemExit("falló lo dorado")


solo_letras = "--letras" in sys.argv and (sal / "mudo.mp4").is_file() and (sal / "caras.json").is_file()
sal.mkdir(exist_ok=True)
if solo_letras:
    caras = {int(n): c for n, c in lee(sal / "caras.json").items()}
else:
    voz()
    with ThreadPoolExecutor(max(2, min(4, (os.cpu_count() or 2) // 3))) as ex:  # Cada toma lee vídeo en 4K: más a la vez llenan la memoria.
        list(ex.map(toma, range(len(TOMAS))))
    with ThreadPoolExecutor(2) as ex:
        list(ex.map(silueta, CON_SILUETA))
    escribe(sal / "caras.json", caras)
    (sal / "tomas.txt").write_text("".join(f"file toma{n}.mp4\n" for n in range(len(TOMAS))), "utf-8")
    ff("-f", "concat", "-safe", "0", "-i", sal / "tomas.txt", "-c", "copy", sal / "mudo.mp4")
textos()
dorados()
programa("mezclar.py", "voz.wav", "mezcla.wav", f"{TOTAL / FPS:.2f}", 18, en=sal)
ff("-i", sal / "mudo.mp4", "-i", sal / "mezcla.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "fast", "-crf", "13", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
   "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", sal / "limpio.mp4")
for sobra in [*sal.glob("toma*.mp4"), *sal.glob("cabeza*.mp4"), sal / "tomas.txt", sal / "mezcla.wav"]:
    sobra.unlink(missing_ok=True)
papel = [[EMPIEZA[n] / FPS, (EMPIEZA[n] + CUADROS[n]) / FPS] for n, t in enumerate(TOMAS) if t["camara"] == "papel"]
montar(sal, {"gancho": True, "dibujos": True, "papel": papel}, dibujos=True)
