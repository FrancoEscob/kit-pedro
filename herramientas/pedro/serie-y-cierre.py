"""Pone el rótulo de una serie («Paso 3/11») y la tarjeta de cierre, que lleva a un vídeo largo. Con cualquier estilo que deje sus capas.

  node kit.mjs serie-y-cierre CARPETA [ESTILO.json]

En CARPETA está `serie-y-cierre.json`, con las dos cosas o con una sola:

  {
   "rotulo":  {"texto": "Paso 3/11", "desde": 5.4, "calla": [[20.4, 26.1]]},
   "tarjeta": {"palabra": "VENTA", "video": "Título y enlace del vídeo que se manda", "confirma": "Carlos, 27-dic", "miniatura": "miniatura.jpg"}
  }

Los programas de los estilos lo leen solos al montar. Esta orden sirve para cambiar solo esto en un clip ya montado, o en uno hecho a mano:
ahí hace falta el estilo.json de su estilo. Parte de las capas de CARPETA/salida (limpio.mp4, textos.ass y, si hay, dibujos.mov) sin
tocarlas, deja las suyas al lado, terminadas en «-final», y vuelve a hacer clip.mp4 con su comprobación.

El rótulo va arriba a la izquierda, en segundos del clip. Además admite `hasta` (si no, se queda hasta el final), `x`, `y` y `cuerpo`.
`calla` son los ratos en que no se ve, porque caería sobre algo escrito.

La tarjeta se añade al final: el último fotograma se desenfoca y encima van un título, la miniatura del vídeo y qué comentar.
Sin `palabra`, `video`, `miniatura` y `confirma` (quién ha dicho la palabra y el vídeo) no se pone, y lo dice. Para una maqueta,
`"muestra": true` en lugar de `confirma`: sale con «(texto de muestra)» para que nadie la publique. Además admite `titulo`, `pie` (la «|»
parte la línea), `dura` y `espera`, los segundos que tarda en aparecer: 0,3, o 1,4 si el clip acaba en la cara.
"""
import re, subprocess, sys
from pathlib import Path
from comun import LETRAS, correr, escribe, ff, lee, medidas, programa
import cv2
import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

ANCHO = 900  # Lo que cabe entre los bordes que Instagram no tapa.
BT709 = ["-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
suave = lambda u: (lambda u: u * u * (3 - 2 * u))(float(np.clip(u, 0, 1)))


class Letra:
    """Un texto en ASS se mide por las medidas «win» de su letra, no por el cuerpo."""
    def __init__(self, archivo, nombre, cuerpo):
        t = TTFont(str(LETRAS / f"{archivo}.ttf"))
        em, o = t["head"].unitsPerEm, t["OS/2"]
        self.nombre, self.cuerpo, self.ruta = nombre, cuerpo, str(LETRAS / f"{archivo}.ttf")
        self.tamano, self.baja = cuerpo * (o.usWinAscent + o.usWinDescent) / em, cuerpo * o.usWinDescent / em
        self.mayuscula, self.aire = cuerpo * o.sCapHeight / em, cuerpo * (o.usWinAscent - o.sCapHeight) / em

    def ancho(self, texto, esp):
        return ImageFont.truetype(self.ruta, self.cuerpo).getlength(texto) + esp * self.cuerpo * len(texto)

    def cabe(self, texto, esp):
        if self.ancho(texto, esp) > ANCHO:
            raise SystemExit(f"«{texto}» no cabe en una línea: acórtalo")


def tarjeta_completa(t, d):
    """La tarjeta promete algo que alguien tiene que cumplir: sin esos datos, no va."""
    falta = [que for clave, que in (("palabra", "qué palabra se comenta"), ("video", "qué vídeo se manda"), ("miniatura", "la miniatura de ese vídeo")) if not t.get(clave)]
    if t.get("miniatura") and not (d / t["miniatura"]).is_file():
        falta.append(f"el archivo {t['miniatura']}")
    if not t.get("confirma") and not t.get("muestra"):
        falta.append("quién lo ha confirmado")
    if falta:
        print(f"SIN TARJETA: falta {', '.join(falta)}. Pregúntalo; no se inventa.")
    return not falta


def final(video, segundos, ancho, alto, formato):
    """Los últimos fotogramas del vídeo, al tamaño que se pida."""
    crudo = correr("ffmpeg", "-nostdin", "-v", "error", "-sseof", f"-{segundos}", "-i", video, "-vf", f"scale={ancho}:{alto}", "-f", "rawvideo", "-pix_fmt", formato, "-")[0]
    return np.frombuffer(crudo, np.uint8).reshape(-1, alto, ancho, 3)


def fondo(sal, u, fps, K):
    """El último fotograma, que se desenfoca y se apaga mientras la cámara sigue entrando: quieto y nítido, delataría el corte."""
    o = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", f"{fps:g}", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "10", *BT709, str(sal / "fondo.mp4")], stdin=subprocess.PIPE)
    for i in range(K):
        e, z = suave(i / fps / .4), 1 + .05 * i / K
        im = cv2.warpAffine(u, np.float32([[z, 0, 540 * (1 - z)], [0, z, 960 * (1 - z)]]), (1080, 1920), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype("f4")
        r = .4 + 27 * e
        if 0 < e and r < 8:
            im = cv2.GaussianBlur(im, (0, 0), r, borderType=cv2.BORDER_REPLICATE)
        elif e:  # Muy borroso, se puede hacer en pequeño sin que se note.
            im = cv2.resize(cv2.GaussianBlur(cv2.resize(im, (270, 480), interpolation=cv2.INTER_AREA), (0, 0), r / 4, borderType=cv2.BORDER_REPLICATE), (1080, 1920), interpolation=cv2.INTER_CUBIC)
        o.stdin.write(np.clip(im * (1 - .62 * e) + np.array([9, 11, 14]) * e, 0, 255).astype(np.uint8).tobytes())
    o.stdin.close()
    if o.wait():
        raise SystemExit("falló el fondo de la tarjeta")


def acaba_en_cara(video):
    """Con el criterio de la comprobación, que sigue la cara de un fotograma a otro y la recuerda un segundo."""
    import mediapipe as mp
    malla = mp.solutions.face_mesh.FaceMesh(max_num_faces=1, min_detection_confidence=.4, min_tracking_confidence=.4)
    vistas = [bool(malla.process(f).multi_face_landmarks) for f in final(video, 3, 540, 960, "rgb24")]
    return any(vistas[-len(vistas) // 3:])


def miniatura(sal, archivo, fps, K, espera):
    """La capa con la miniatura: esquinas redondas y el botón de reproducir."""
    X, Y, W, H, R = 107, 706, 866, 488, 30
    m = Image.open(archivo).convert("RGB")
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
    borde = Image.new("L", (W * 2, H * 2), 0)
    ImageDraw.Draw(borde).rounded_rectangle([0, 0, W * 2 - 1, H * 2 - 1], R * 2, fill=255)
    F = np.zeros((1920, 1080, 4), "f4")
    F[Y:Y + H, X:X + W, :3] = np.asarray(m)
    F[Y:Y + H, X:X + W, 3] = np.asarray(borde.resize((W, H), Image.LANCZOS))
    o = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "1080x1920", "-r", f"{fps:g}", "-i", "-", "-c:v", "qtrle", "-pix_fmt", "argb", str(sal / "miniatura.mov")], stdin=subprocess.PIPE)
    for i in range(K):
        e = suave((i / fps - espera - .08) / .32)
        g = cv2.warpAffine(F, np.float32([[1, 0, 0], [0, 1, 26 * (1 - e)]]), (1080, 1920)) if e < 1 else F.copy()
        g[..., 3] *= e
        g[g[..., 3] < .5] = 0
        o.stdin.write(np.clip(g + .5, 0, 255).astype(np.uint8).tobytes())
    o.stdin.close()
    if o.wait():
        raise SystemExit("falló la miniatura de la tarjeta")


if len(sys.argv) not in (2, 3) or not (Path(sys.argv[1]) / "serie-y-cierre.json").is_file():
    raise SystemExit(__doc__)
d = Path(sys.argv[1]).resolve()
sal = d / "salida"
suelto = Path(sys.argv[2]).resolve() if len(sys.argv) == 3 else sal / "exige.json"
if not all(x.is_file() for x in (sal / "limpio.mp4", sal / "textos.ass", suelto)):
    raise SystemExit(f"En {sal} faltan las capas del clip (limpio.mp4 y textos.ass) o lo que exige su estilo. «Remate en negro» no las deja: ahí no va ni rótulo ni tarjeta.")
datos, exige = lee(d / "serie-y-cierre.json"), lee(suelto)
exige = dict(exige.get("exige", exige))
rotulo, tarjeta = datos.get("rotulo"), datos.get("tarjeta")
if tarjeta and not tarjeta_completa(tarjeta, d):
    tarjeta = None
for f in sal.glob("*-final.*"):
    f.unlink()

fps = (lambda a, b: int(a) / int(b))(*medidas(sal / "limpio.mp4")[2].split("/"))
N = int(correr("ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", sal / "limpio.mp4")[0].decode().strip().strip(","))
imagen, capa, K = "limpio.mp4", "dibujos.mov" if (sal / "dibujos.mov").is_file() else None, 0
reloj = lambda t: (lambda c: f"{c // 360000}:{c // 6000 % 60:02d}:{c // 100 % 60:02d}.{c % 100:02d}")(round(round(t * fps) / fps * 100))
segundos = lambda s: sum(float(x) * k for x, k in zip(s.split(":"), (3600, 60, 1)))
renglones = (sal / "textos.ass").read_text("utf-8-sig").rstrip().split("\n")
estilos, lineas = [], []

if tarjeta:
    dura, titulo, pie = tarjeta.get("dura", 4.1), tarjeta.get("titulo", "Míralo completo aquí"), tarjeta.get("pie", "Comenta {palabra} y te paso|el vídeo por privado")
    # Con una cara, el control la sigue viendo un rato debajo del desenfoque, y nada puede tocarla.
    espera = tarjeta.get("espera", 1.4 if acaba_en_cara(sal / "limpio.mp4") else .3)
    K = round((dura + espera) * fps)
    fondo(sal, final(sal / "limpio.mp4", .5, 1080, 1920, "bgr24")[-1], fps, K)
    miniatura(sal, d / tarjeta["miniatura"], fps, K, espera)
    # El sonido: si la mezcla es del kit, se hace otra vez hasta el final de la tarjeta, para que la música siga. Si no, silencio.
    total, mezcla = (N + K) / fps, sal / "mezcla.json"
    if mezcla.is_file() and (sal / "voz.wav").is_file():
        programa("mezclar.py", "voz.wav", "mezcla-final.wav", f"{total:.2f}", lee(mezcla)["debajo"], en=sal)
    else:
        ff("-i", sal / "limpio.mp4", "-vn", "-af", f"apad=whole_dur={total:.3f}", "-t", f"{total:.3f}", "-ar", "48000", "-c:a", "pcm_s24le", sal / "mezcla-final.wav")
    ff("-i", sal / "limpio.mp4", "-i", sal / "fondo.mp4", "-i", sal / "mezcla-final.wav", "-filter_complex", "[0:v]format=yuv420p,setsar=1[a];[1:v]format=yuv420p,setsar=1[b];[a][b]concat=n=2:v=1[v]", "-map", "[v]", "-map", "2:a",
       "-c:v", "libx264", "-preset", "fast", "-crf", "13", *BT709, "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", sal / "limpio-final.mp4")
    base = ["-i", sal / capa] if capa else ["-f", "lavfi", "-i", f"color=black@0:s=1080x1920:r={fps:g},format=rgba"]
    ff(*base, "-i", sal / "miniatura.mov", "-filter_complex", f"[0:v]format=argb,tpad=stop={N}:color=black@0,trim=end_frame={N},setpts=PTS-STARTPTS[a];[1:v]format=argb[b];[a][b]concat=n=2:v=1[v]", "-map", "[v]", "-c:v", "qtrle", "-pix_fmt", "argb", sal / "dibujos-final.mov")
    for f in ("fondo.mp4", "miniatura.mov", "mezcla-final.wav"):
        (sal / f).unlink()
    imagen, capa = "limpio-final.mp4", "dibujos-final.mov"
    exige["tarjeta"] = N / fps
    exige["papel"] = [[a, b if b < N / fps - .05 else total] for a, b in exige.get("papel", [])]
    # El último subtítulo se va cuando la imagen se desenfoca. Lo que ya se quedaba hasta el final, igual.
    for i, l in enumerate(renglones):
        if l.startswith(("Dialogue:", "Comment:")):
            c = l.split(",", 3)
            if segundos(c[2]) >= N / fps - .05:
                renglones[i] = ",".join([c[0], c[1], reloj(N / fps + .16), c[3]])
    grande, normal = Letra("InterBold", "Inter Bold", 80), Letra("InterMedium", "Inter Medium", 46)
    partes = pie.split("|") + (["(texto de muestra)"] if tarjeta.get("muestra") else [])
    for estilo, letra in (("TarjetaTitulo", grande), ("TarjetaPie", normal)):
        estilos.append(f"Style: {estilo},{letra.nombre},{letra.tamano:.1f},&H00FFFFFF,&H00FFFFFF,&HA0000000,&H00000000,0,0,0,0,100,100,0,0,1,2,0,2,60,60,0,1")
    for k, (estilo, letra, texto, y, esp, entra) in enumerate([("TarjetaTitulo", grande, titulo, 628, -.05, 0), *(("TarjetaPie", normal, x, 1296 + 62 * q, -.03, .2) for q, x in enumerate(partes))]):
        letra.cabe(texto.replace("{palabra}", tarjeta["palabra"]), esp)
        texto = texto.replace("{palabra}", f"{{\\fnInter Bold}}{tarjeta['palabra']}{{\\fn{letra.nombre}}}")
        # Cada línea va en su capa: juntas, se reordenan solas.
        lineas.append(f"Dialogue: {2 + k},{reloj(N / fps + espera + entra)},{reloj((N + K) / fps)},{estilo},,0,0,{round(1920 - y - letra.baja)},,{{\\fsp{esp * letra.cuerpo:.1f}\\blur4\\fad(280,0)}}{texto}")
    print(f"Tarjeta desde el segundo {N / fps:.2f}: «{pie.replace('|', ' ').replace('{palabra}', tarjeta['palabra'])}». Vídeo que se manda: {tarjeta['video']}. " + (f"Confirmado por {tarjeta['confirma']}." if not tarjeta.get("muestra") else "ES DE MUESTRA: no se publica."))

if rotulo:
    letra = Letra("InterBold", "Inter Bold", rotulo.get("cuerpo", 44))
    x, y, fin = rotulo.get("x", 80), rotulo.get("y", 270), min(rotulo.get("hasta", 9999), (N + K) / fps)
    letra.cabe(rotulo["texto"], -.03)
    estilos.append(f"Style: Rotulo,Inter Bold,{letra.tamano:.1f},&H00FFFFFF,&H00FFFFFF,&H90000000,&H00000000,0,0,0,0,100,100,0,0,1,3,0,7,{x},0,{round(y - letra.aire)},1")
    t = rotulo["desde"]
    for a, b in [*sorted(rotulo.get("calla", [])), (fin, fin)]:
        if min(a, fin) > t:
            lineas.append(f"Dialogue: 1,{reloj(t)},{reloj(min(a, fin))},Rotulo,,0,0,0,,{{\\fsp{-.03 * letra.cuerpo:.1f}\\blur6\\fad(200,0)}}{rotulo['texto']}")
        t = max(t, b)
    exige["rotulo"] = [x - 16, y - 16, round(x + letra.ancho(rotulo["texto"], -.03)) + 16, round(y + letra.mayuscula * 1.35) + 16]
    print(f"Rótulo «{rotulo['texto']}» desde el segundo {rotulo['desde']}. Solo va si la serie existe.")

ultima = max(i for i, l in enumerate(renglones) if l.startswith("Style:"))
renglones[ultima + 1:ultima + 1] = estilos
(sal / "textos-final.ass").write_text("\n".join(renglones + lineas) + "\n", "utf-8")
escribe(sal / "exige-final.json", exige)
programa("cara.py", imagen, "textos-final.ass", "clip.mp4", "exige-final.json", *([capa] if capa else []), en=sal)
