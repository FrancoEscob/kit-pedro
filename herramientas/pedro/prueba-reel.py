"""Prueba corta de lo que usa un reel: con una foto de Pedro que se mueve hace un clip de segundo y pico, con la cámara siguiéndole la cara, una
palabra por detrás de la cabeza, subtítulos y música. No deja nada."""
import shutil, subprocess, sys, tempfile
from pathlib import Path
from comun import AQUI, RAIZ, escribe, ff, medidas

d = Path(tempfile.mkdtemp(prefix="prueba-reel-"))
foto = RAIZ / ".claude/skills/marcas/secundaria/fotos/camara-fijo.webp"


def corre(nombre, *a, en=d):
    r = subprocess.run([sys.executable, str(AQUI / f"{nombre}.py"), *map(str, a)], cwd=en, capture_output=True, encoding="utf-8", errors="ignore")
    if r.returncode:
        raise SystemExit(f"{nombre}: {(r.stderr or r.stdout)[-900:]}")


try:
    ff("-loop", "1", "-framerate", "25", "-t", "1.4", "-i", foto, "-f", "lavfi", "-t", "1.4", "-i", "sine=f=220:r=48000", "-vf", "scale=1960:-2,crop=1920:1080:10*t:8*t",
       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", d / "fuente-1.mp4")
    escribe(d / "palabras-1.json", [{"texto": "¿Se", "inicioMs": 100, "finMs": 300}, {"texto": "lee?", "inicioMs": 300, "finMs": 700}])
    escribe(d / "tomas.json", [{"fuente": 1, "desde": 0, "hasta": 1.2, "cara": 540, "alto": 2160, "luz": .8}])
    escribe(d / "grandes.json", [{"sale": .5, "lineas": [{"palabras": [["niño", .1]], "cuerpo": 148, "base": 330}]}])
    escribe(d / "subtitulos.json", {"letra": "Inter Medium", "cuerpo": 57, "base": 1515, "espaciado": -.05, "hasta": 1.2, "grupos": [{"desde": .1, "texto": "¿Se lee el niño?"}]})
    corre("tomas", "tomas.json", "salida")
    corre("palabra", "salida/imagen.mp4", "grandes.json", "salida/dibujos.mov")
    corre("mezclar", "salida/voz.wav", "salida/mezcla.wav", 1.2, 18)
    ff("-i", d / "salida/imagen.mp4", "-i", d / "salida/mezcla.wav", "-c:v", "copy", "-c:a", "aac", "-ar", "48000", d / "salida/limpio.mp4")
    corre("subtitulos", "subtitulos.json", "salida/textos.ass")
    corre("cara", "limpio.mp4", "textos.ass", "clip.mp4", "dibujos.mov", en=d / "salida")
    if medidas(d / "salida/clip.mp4")[:2] != (1080, 1920):
        raise SystemExit("El clip no salió a 1080 × 1920")
    print("un clip con la cara encuadrada, una palabra por detrás, subtítulo y música")
finally:
    shutil.rmtree(d, ignore_errors=True)
