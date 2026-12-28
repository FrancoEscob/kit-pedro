"""Lo que comparten estos programas: dónde está cada cosa, llamar a FFmpeg y juntar las capas de un clip."""
import json, os, re, subprocess, sys, tempfile
from pathlib import Path

os.environ.update(GLOG_minloglevel="3", TF_CPP_MIN_LOG_LEVEL="3", MPLCONFIGDIR=tempfile.gettempdir())
AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
LETRAS = RAIZ / "recursos" / "letras"
MUSICA = RAIZ / "recursos" / "musica" / "contemplacion.mp3"
FPS = 25
# Para leer un vídeo como RGB. Sin esto FFmpeg trunca, y cada vez que se vuelve a escribir la imagen pierde dos niveles y las sombras se van al verde.
FIEL = ["-sws_flags", "accurate_rnd+full_chroma_int+full_chroma_inp+bicubic"]
CABECERA = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "YCbCr Matrix: TV.709", "", "[V4+ Styles]",
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding"]


def correr(*orden, **k):
    """Ejecuta y devuelve (salida, avisos). Si falla, para y enseña el motivo."""
    r = subprocess.run([str(x) for x in orden], stdin=subprocess.DEVNULL, capture_output=True, **k)
    if r.returncode:
        raise SystemExit(f"Falló {Path(str(orden[0])).name} (código {r.returncode}): {(r.stderr or r.stdout).decode(errors='ignore')[-1200:]}")
    return r.stdout, r.stderr.decode(errors="ignore")


def ff(*args):
    return correr("ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-v", "error", "-y", *args)[0]


def programa(nombre, *args, en=None):
    """Llama a otro programa de esta carpeta y deja ver lo que dice."""
    r = subprocess.run([sys.executable, str(AQUI / nombre), *map(str, args)], cwd=en)
    if r.returncode:
        raise SystemExit(r.returncode)


def sonoridad(*entrada):
    """LUFS y pico de una entrada de FFmpeg."""
    e = correr("ffmpeg", "-nostdin", "-hide_banner", "-nostats", *entrada, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-")[1]
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+)", e)[-1])


def donde_suena(x):
    """De un sonido a 48.000 por segundo, de -1 a 1: si se oye algo, cada 10 ms."""
    import numpy as np
    fuerza = np.array([np.sqrt((x[j:j + 480] ** 2).mean()) for j in range(0, len(x) - 480, 480)])
    return fuerza > .08 * np.percentile(fuerza, 95)


def medidas(video):
    """Ancho, alto y fotogramas por segundo (como texto) de un vídeo."""
    v = json.loads(correr("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "json", video)[0])["streams"][0]
    return v["width"], v["height"], v["r_frame_rate"]


def a_4k(video):
    """El principio del filtro para que los recortes, que están en píxeles de 3840 × 2160, valgan con cualquier vídeo horizontal."""
    return "" if medidas(video)[:2] == (3840, 2160) else "scale=3840:2160:force_original_aspect_ratio=increase:flags=lanczos,crop=3840:2160,"


def lee(ruta):
    return json.loads(Path(ruta).read_text("utf-8"))


def escribe(ruta, dato):
    Path(ruta).write_text(json.dumps(dato, ensure_ascii=False, indent=1) + "\n", "utf-8")


def con_sonido(imagen, sonido, salida):
    """Junta la imagen, sin volver a codificarla, con su sonido."""
    ff("-i", imagen, "-i", sonido, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", salida)


def montar(sal, dibujos=False):
    """El último paso de un estilo con programa: junta las capas en `clip.mp4`."""
    programa("cara.py", "limpio.mp4", "textos.ass", "clip.mp4", *(["dibujos.mov"] if dibujos else []), en=sal)
