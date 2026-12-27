"""Monta un clip con el estilo «Estudio con cursiva».

  node kit.mjs estilo estudio-cursiva CARPETA

En CARPETA están fuente-1.mp4, vista-1.mp4 y voz-1.wav, que deja `preparar`, y dos archivos que se copian de `ejemplo/` y se cambian:
  cortes.json   `cortes`: los trozos de la fuente que quedan, en segundos. `zoom`: puntos [segundo del clip, zoom, forma], con forma `corte`,
                `empuje` o `lento`. `fijo`, fotogramas quietos al final. `negro`, los del fundido final. `barbilla`, hasta dónde puede bajar:
                la línea de base del texto menos 75
  grupos.json   los subtítulos: qué dice cada grupo, cuándo (en segundos del clip), a qué altura y cómo entra
Deja en CARPETA/salida: clip.mp4 y sus capas (limpio.mp4 y textos.ass).
"""
import subprocess, sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[3] / "herramientas" / "pedro")]
from comun import con_sonido, ff, lee, montar, programa
import numpy as np
from limpio import FPS, limpio


def caras(vista, cortes):
    """Por fotograma: barbilla, izquierda y derecha de la cara, en píxeles de 3840 × 2160."""
    import mediapipe as mp
    w, h, sale = 1280, 720, {}
    for a, b in cortes:
        n = round(a * FPS)
        malla = mp.solutions.face_mesh.FaceMesh(max_num_faces=1, min_detection_confidence=0.4, min_tracking_confidence=0.4)
        p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{a:.3f}", "-i", str(vista), "-t", f"{b - a:.3f}", "-vf", f"fps={FPS},scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        while len(c := p.stdout.read(w * h * 3)) == w * h * 3:
            r = malla.process(np.frombuffer(c, np.uint8).reshape(h, w, 3))
            if r.multi_face_landmarks:
                q = np.array([(l.x * w, l.y * h) for l in r.multi_face_landmarks[0].landmark]) * 3
                sale[n] = (float(q[:, 1].max()), float(q[:, 0].min()), float(q[:, 0].max()))
            n += 1
        p.wait()
    return sale


if len(sys.argv) != 2 or not (Path(sys.argv[1]) / "cortes.json").is_file():
    raise SystemExit(__doc__)
d = Path(sys.argv[1]).resolve()
D, sal = lee(d / "cortes.json"), d / "salida"
sal.mkdir(exist_ok=True)
# La voz, con los mismos cortes que la imagen y 8 ms de entrada y de salida en cada uno.
C = D["cortes"]
ff("-i", d / "voz-1.wav", "-filter_complex", "".join(f"[0]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={b - a - .008:.3f}:d=0.008[a{i}];" for i, (a, b) in enumerate(C))
   + "".join(f"[a{i}]" for i in range(len(C))) + f"concat=n={len(C)}:v=0:a=1[o]", "-map", "[o]", "-ar", "48000", "-c:a", "pcm_s16le", sal / "voz.wav")
dura = round(sum(b - a for a, b in C) + D.get("fijo", 0) / FPS, 2)
programa("mezclar.py", "voz.wav", "mezcla.wav", dura, 18, en=sal)
limpio(d / "fuente-1.mp4", D, caras(d / "vista-1.mp4", C), sal / "imagen.mp4")
if subprocess.run([sys.executable, str(AQUI / "textos.py"), str(d / "grupos.json"), str(sal / "textos.ass")]).returncode:
    raise SystemExit(1)
con_sonido(sal / "imagen.mp4", sal / "mezcla.wav", sal / "limpio.mp4")
for sobra in ("imagen.mp4", "mezcla.wav"):
    (sal / sobra).unlink()
montar(sal, {"gancho": False, "dibujos": False, "altura": [1170, 1520]})
