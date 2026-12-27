"""Lo que comparten los programas de reels: dónde está cada cosa, llamar a FFmpeg y montar las capas de un clip."""
import json, os, re, subprocess, sys, tempfile
from pathlib import Path

os.environ.update(GLOG_minloglevel="3", TF_CPP_MIN_LOG_LEVEL="3", MPLCONFIGDIR=tempfile.gettempdir())
AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
LETRAS = RAIZ / "recursos" / "letras"
MUSICA = RAIZ / "recursos" / "musica" / "contemplacion.mp3"
FPS = 25


def correr(*orden, **k):
    """Ejecuta y devuelve (salida, avisos). Si falla, para y enseña el motivo."""
    r = subprocess.run([str(x) for x in orden], stdin=subprocess.DEVNULL, capture_output=True, **k)
    if r.returncode:
        raise SystemExit(f"Falló {Path(str(orden[0])).name} (código {r.returncode}): {(r.stderr or r.stdout).decode(errors='ignore')[-1200:]}")
    return r.stdout, r.stderr.decode(errors="ignore")


def ff(*args):
    return correr("ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-v", "error", "-y", *args)[0]


def programa(nombre, *args, en=None):
    """Llama a otro programa del kit y deja ver lo que dice."""
    r = subprocess.run([sys.executable, str(AQUI / nombre), *map(str, args)], cwd=en)
    if r.returncode:
        raise SystemExit(r.returncode)


def sonoridad(*entrada):
    """LUFS y pico de una entrada de FFmpeg."""
    e = correr("ffmpeg", "-nostdin", "-hide_banner", "-nostats", *entrada, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-")[1]
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+)", e)[-1])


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


def montar(sal, exige, dibujos=False):
    """El último paso de todos los estilos: `clip.mp4` con las capas de la carpeta, y el control de la cara y del texto."""
    escribe(Path(sal) / "exige.json", exige)
    if (Path(sal).parent / "serie-y-cierre.json").is_file():
        return programa("serie-y-cierre.py", Path(sal).parent)
    programa("cara.py", "limpio.mp4", "textos.ass", "clip.mp4", "exige.json", *(["dibujos.mov"] if dibujos else []), en=sal)
