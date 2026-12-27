"""Monta un clip con el estilo «Palabra dorada detrás».

  node kit.mjs estilo palabra-dorada CARPETA [--letras]

En CARPETA están fuente-N.mp4 y voz-N.wav, que deja `preparar`, y `datos.py`, con todo lo que cambia de un clip a otro: se copia el de
`ejemplo/` y se cambia. Con `--letras` rehace solo los textos y las palabras doradas, si la imagen no cambió.
Deja en CARPETA/salida: clip.mp4 y sus capas (limpio.mp4, textos.ass y dibujos.mov). Tarda unos cuatro minutos.
"""
import shutil, subprocess, sys, wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent
if len(sys.argv) < 2 or not (Path(sys.argv[1]) / "datos.py").is_file():
    raise SystemExit(__doc__)
d = Path(sys.argv[1]).resolve()
sal = d / "salida"
sys.path[:0] = [str(d), str(AQUI.parents[3] / "herramientas" / "pedro")]
from comun import LETRAS, a_4k, ff, montar, programa
from datos import CAMARA, CONGELA, DORADAS, GRUPOS, PANEO, TOMAS
import cv2
import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

FPS = 25
CUADROS = [round((t["hasta"] - t["desde"]) * FPS) for t in TOMAS]
EMPIEZA = [sum(CUADROS[:i]) for i in range(len(TOMAS))]
TOTAL = sum(CUADROS) + CONGELA


# ---------- La cámara ----------
def escala(t):
    for (a, p), (b, q) in zip(CAMARA, CAMARA[1:]):
        if t <= b:
            u = max(0, (t - a) / (b - a))
            u = u * u * (3 - 2 * u) if b - a < .5 else u
            return p + (q - p) * u
    return CAMARA[-1][1]


def paneo(t, toma):
    """Cuánto se aparta el encuadre del centro de la cara, en píxeles de 3840. Cada paneo vale solo en su toma."""
    ini, fin = EMPIEZA[toma] / FPS, (EMPIEZA[toma] + CUADROS[toma]) / FPS
    for a, b, de, a_ in PANEO:
        if ini <= a < fin:
            u = min(1, max(0, (t - a) / (b - a)))
            return de + (a_ - de) * u * u * (3 - 2 * u)
    return 0


def toma(n):
    """La toma N sin nada encima: 9:16 a todo el alto, pegado arriba."""
    T, ini, N, ancho = TOMAS[n], EMPIEZA[n], CUADROS[n], 1400
    f, x0, cong = d / f"fuente-{T['fuente']}.mp4", int(min(max(T["cara"] - ancho / 2, 0), 3840 - ancho)), CONGELA if n == len(TOMAS) - 1 else 0
    e = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{T['desde']:.3f}", "-i", str(f), "-frames:v", str(N), "-vf", a_4k(f) + f"fps={FPS},crop={ancho}:2160:{x0}:0", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    s = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "veryfast",
                          "-crf", "10", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(sal / f"toma{n}.mp4")], stdin=subprocess.PIPE)

    def encuadra(im, k, t):
        z = k * 1920 / 2160
        return cv2.warpAffine(im, np.float32([[z, 0, 540 - z * (T["cara"] + paneo(t, n) - x0)], [0, z, 0]]), (1080, 1920), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    im = None
    for i in range(N + cong):
        if i < N:
            crudo = e.stdout.read(ancho * 2160 * 3)
            if len(crudo) == ancho * 2160 * 3:
                im = np.frombuffer(crudo, np.uint8).reshape(2160, ancho, 3)
            elif im is None:
                raise SystemExit(f"{f} no da imagen en el segundo {T['desde']}")
        t = (ini + i) / FPS
        v = escala(t + .5 / FPS) - escala(max(ini / FPS, t - .5 / FPS)) if i else 0
        if abs(v) > .004:  # Un movimiento rápido se ve borroso, como en una cámara.
            q = np.mean([encuadra(im, escala(t) + v * u, t).astype("f4") for u in np.linspace(-.5, .5, 9)], axis=0).round().astype(np.uint8)
        else:
            q = encuadra(im, escala(t), t)
        s.stdin.write(q.tobytes())
    s.stdin.close()
    if s.wait() or e.wait():
        raise SystemExit(f"falló la toma {n + 1}")


def voz():
    trozos = []
    for T in TOMAS:
        with wave.open(str(d / f"voz-{T['fuente']}.wav")) as r:
            x = np.frombuffer(r.readframes(r.getnframes()), np.int16).reshape(-1, r.getnchannels()).mean(axis=1).astype("f4")
            hz = r.getframerate()
        s = x[round(T["desde"] * hz):round(T["hasta"] * hz)].copy()
        k = np.linspace(0, 1, hz // 125)
        s[:len(k)] *= k
        s[-len(k):] *= k[::-1]
        trozos.append(s * 10 ** (T.get("sube", 0) / 20))
    x = np.concatenate([*trozos, np.zeros(CONGELA * hz // FPS, "f4")])
    with wave.open(str(sal / "voz.wav"), "wb") as o:
        o.setnchannels(1), o.setsampwidth(2), o.setframerate(hz)
        o.writeframes(np.clip(x, -32768, 32767).astype(np.int16).tobytes())


# ---------- Los subtítulos ----------
def textos():
    cuerpo, base = 62, 1488
    aire = f"{{\\fsp{-.05 * cuerpo:.1f}}}"  # El espaciado negativo solo funciona dentro de cada línea: en el estilo se ignora.
    O = TTFont(str(LETRAS / "InterMedium.ttf"))
    em, sube, baja = O["head"].unitsPerEm, O["OS/2"].usWinAscent, O["OS/2"].usWinDescent
    reloj = lambda t: (lambda c: f"{c // 360000}:{c // 6000 % 60:02d}:{c // 100 % 60:02d}.{c % 100:02d}")(round(t * FPS) * 4)
    con = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "YCbCr Matrix: TV.709", "", "[V4+ Styles]",
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
           f"Style: Dicho,Inter Medium,{cuerpo * (sube + baja) / em:.1f},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,2,80,80,{round(1920 - base - cuerpo * baja / em)},1",
           "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    ven = [g for g in GRUPOS if len(g) == 2]
    for g in GRUPOS:
        if len(g) == 3:
            con.append(f"Comment: 0,{reloj(g[0])},{reloj(g[1])},Dicho,,0,0,0,,{g[2]}")
        else:
            k = ven.index(g)
            con.append(f"Dialogue: 0,{reloj(g[0])},{reloj(ven[k + 1][0] if k + 1 < len(ven) else TOTAL / FPS)},Dicho,,0,0,0,,{aire}{g[1]}")
    (sal / "textos.ass").write_text("\n".join(con) + "\n", "utf-8")


# ---------- La palabra dorada: detrás de Pedro y con la luz de la pared ----------
CUERPO, ESP, BASE, ALTO = 148, -.055, 384, 620
Y0, LADO = 180, 1080  # El cuadrado alrededor de la cabeza donde se busca la silueta: da más detalle que el cuadro entero.
IZQ, DER = np.array([222, 170, 118.]), np.array([116, 94, 66.])  # De izquierda a derecha, medido en la referencia.
suave = lambda u: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, u)))
desde = lambda w: round((w["partes"][0][1] - .04) * FPS)


def silueta(k):
    w, fin = DORADAS[k], TOTAL - CONGELA
    a = desde(w)
    b = min(fin, int((w["sale"] + .28) * FPS) + 2)
    ff("-i", sal / "mudo.mp4", "-vf", f"trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,crop={LADO}:{LADO}:0:{Y0}", "-c:v", "libx264", "-crf", "8", "-preset", "veryfast", sal / f"cabeza{k}.mp4")
    programa("recortar.py", f"cabeza{k}.mp4", f"silueta{k}", en=sal)


def dibuja(partes):
    F, x, pos, sale, i = ImageFont.truetype(str(LETRAS / "InterBold.ttf"), CUERPO * 2), 0, [], [], 0
    for c in " ".join(p[0] for p in partes):
        pos.append(x)
        x += F.getlength(c) + ESP * CUERPO * 2
    x0 = 1080 - (x - ESP * CUERPO * 2) / 2
    for t, _, _ in partes:
        im = Image.new("L", (2160, ALTO * 2), 0)
        for k, c in enumerate(t):
            ImageDraw.Draw(im).text((x0 + pos[i + k], BASE * 2), c, font=F, fill=255, anchor="ls")
        sale.append(np.asarray(im).astype("f4") / 255)
        i += len(t) + 1
    return sale


def guiado(I, p, r=14, e=6e-4):
    """Afina el borde de la silueta con la propia imagen."""
    b = lambda a: cv2.boxFilter(a, -1, (r * 2 + 1,) * 2)
    mi, mp = b(I), b(p)
    a = (b(I * p) - mi * mp) / (b(I * I) - mi * mi + e)
    return b(a) * I + b(mp - a * mi)


def doradas():
    letras = [dibuja(w["partes"]) for w in DORADAS]
    e = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", str(sal / "mudo.mp4"), "-vf", f"crop=1080:{ALTO}:0:0", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    o = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-c:v", "qtrle", "-pix_fmt", "argb", str(sal / "dibujos.mov")], stdin=subprocess.PIPE)
    rampa = np.clip((np.arange(1080) - 265) / 540, 0, 1)[None, :, None]
    for i in range(TOTAL):
        f = np.frombuffer(e.stdout.read(1080 * ALTO * 3), np.uint8).reshape(ALTO, 1080, 3)
        t, c = i / FPS, np.zeros((1920, 1080, 4), np.uint8)
        for k, w in enumerate(DORADAS):
            if not w["partes"][0][1] - 1e-6 <= t < w["sale"] + .28:
                continue
            A, ref = np.zeros((ALTO, 1080), "f4"), escala(w["partes"][-1][1] + .4)
            for g, (_, entra, tarda) in zip(letras[k], w["partes"]):
                if t < entra - 1e-6:
                    continue
                u = min(1, (t - entra + .04) / (max(tarda, .16) * .8 if tarda < .3 else .36))
                y, luz = (40 if tarda < .3 else 56) * (1 - u) ** 3, suave((t - entra + .04) / tarda)
                z = escala(t) / ref / 2
                m = cv2.warpAffine(g, np.float32([[z, 0, 540 - 1080 * z], [0, z, y]]), (1080, ALTO), flags=cv2.INTER_AREA)
                if luz < 1:
                    m = cv2.GaussianBlur(m, (0, 0), .3 + 3 * (1 - luz))
                A = np.maximum(A, m * luz)
            v = (t - w["sale"]) / .24
            if v > 0:
                A = cv2.GaussianBlur(A, (0, 0), .5 + 20 * v ** 1.4) * (1 - suave(v / .9))
            n = min(i, TOTAL - CONGELA - 1)
            ruta, q = sal / f"silueta{k}" / f"{n - desde(w):05d}.png", np.zeros((ALTO, 1080), "f4")
            if not ruta.is_file():
                raise SystemExit(f"falta la silueta {ruta}")
            p = np.asarray(Image.open(ruta)).astype("f4") / 255
            if n != i:  # En los fotogramas quietos del final, la silueta sigue el movimiento de la cámara.
                z = escala(t) / escala(n / FPS)
                M = np.zeros((1920, 1080), "f4")
                M[Y0:Y0 + LADO] = p
                p = cv2.warpAffine(M, np.float32([[z, 0, 540 - 540 * z], [0, z, 0]]), (1080, 1920))[Y0:Y0 + LADO]
            gris = f.astype("f4").mean(axis=2)
            q[Y0:] = p[:ALTO - Y0]
            q = np.clip((guiado(gris / 255, q) - .12) / .62, 0, 1)
            luz = np.clip(cv2.GaussianBlur(gris, (0, 0), 6) / 60, .6, 1.5)[:, :, None]
            c[:ALTO, :, :3] = np.clip((IZQ * (1 - rampa) + DER * rampa) * (.80 + .20 * luz), 0, 255)
            c[:ALTO, :, 3] = (np.clip(A * (1 - q), 0, 1) * 255).round()
            c[c[:, :, 3] == 0] = 0
        o.stdin.write(c.tobytes())
    o.stdin.close()
    if o.wait() or e.wait():
        raise SystemExit("fallaron las palabras doradas")


solo_letras = "--letras" in sys.argv and (sal / "mudo.mp4").is_file()
sal.mkdir(exist_ok=True)
if not solo_letras:
    voz()
    with ThreadPoolExecutor(2) as ex:
        list(ex.map(toma, range(len(TOMAS))))
    (sal / "tomas.txt").write_text("".join(f"file toma{n}.mp4\n" for n in range(len(TOMAS))), "utf-8")
    ff("-f", "concat", "-safe", "0", "-i", sal / "tomas.txt", "-c", "copy", sal / "mudo.mp4")
    for k in range(len(DORADAS)):
        shutil.rmtree(sal / f"silueta{k}", ignore_errors=True)
        silueta(k)
textos()
doradas()
programa("mezclar.py", "voz.wav", "mezcla.wav", f"{TOTAL / FPS:.2f}", 18, en=sal)
ff("-i", sal / "mudo.mp4", "-i", sal / "mezcla.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
   "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", sal / "limpio.mp4")
for sobra in [*sal.glob("toma*.mp4"), *sal.glob("cabeza*.mp4"), sal / "tomas.txt", sal / "mezcla.wav"]:
    sobra.unlink(missing_ok=True)
montar(sal, {"gancho": False, "dibujos": True}, dibujos=True)
