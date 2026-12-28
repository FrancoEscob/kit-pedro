"""Saca de un vídeo los trozos con los que se monta un clip y escucha lo que se dice en cada uno.

  node kit.mjs preparar VIDEO 16:57-17:32 [27:10-27:18 …] --en proyectos/mi-clip [--sin-escuchar]

Deja en la carpeta, por cada trozo y en el orden en que se piden:
  fuente-N.mp4     a tamaño original, con dos segundos de más en cada punta para poder elegir dónde cortar
  vista-N.mp4      lo mismo en pequeño (720 de alto): para mirar y para medir la cara
  voz-N.wav        su sonido
  palabras-N.json  cada palabra con su `inicioMs` y su `finMs`, contados desde el principio de fuente-N
  oido-N.json      lo mismo en segundos, como lo piden `voz` y el estilo «Título fijo»
  fuentes.json     de qué vídeo y de qué segundo sale cada uno
Los tiempos se escriben 16:57, 1:02:10 o en segundos. No toca el vídeo original.
"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from comun import correr, escribe, ff
from escuchar import escucha, fino

DE_MAS = 2.0
seg = lambda t: sum(float(x) * 60 ** i for i, x in enumerate(reversed(t.split(":"))))
reloj = lambda s: f"{int(s // 3600)}:{int(s // 60 % 60):02d}:{s % 60:05.2f}" if s >= 3600 else f"{int(s // 60)}:{s % 60:05.2f}"


def uno(n, video, desde, hasta, total, d):
    a, b = max(0, desde - DE_MAS), min(total, hasta + DE_MAS)
    f = d / f"fuente-{n}.mp4"
    # Se vuelve a codificar: un trozo copiado tal cual puede traer la imagen corrida respecto de la voz.
    ff("-ss", f"{a:.3f}", "-i", video, "-t", f"{b - a:.3f}", "-map", "0:v:0", "-map", "0:a:0", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", f)
    ff("-i", f, "-vf", "scale=-2:720", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "copy", d / f"vista-{n}.mp4")
    ff("-i", f, "-vn", "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", d / f"voz-{n}.wav")
    return {"n": n, "video": str(video), "empieza": round(a, 3), "pedido": [round(desde - a, 3), round(hasta - a, 3)]}


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--sin-escuchar"]
    if "--en" not in a or len(a) < 4:
        raise SystemExit(__doc__)
    i = a.index("--en")
    d, resto = Path(a[i + 1]), a[:i] + a[i + 2:]
    video, tramos = Path(resto[0]).resolve(), [tuple(map(seg, t.split("-"))) for t in resto[1:]]
    if not video.is_file():
        raise SystemExit(f"No está el vídeo {video}")
    total = float(correr("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video)[0])
    for x, y in tramos:
        if not 0 <= x < y <= total + 0.5:
            raise SystemExit(f"El trozo {reloj(x)}-{reloj(y)} no cabe en el vídeo, que dura {reloj(total)}")
    d.mkdir(parents=True, exist_ok=True)
    if list(d.glob("fuente-*.mp4")):
        raise SystemExit(f"{d} ya tiene trozos preparados: usa otra carpeta")
    with ThreadPoolExecutor(2) as ex:  # De dos en dos: con vídeo en 4K, más llenan la memoria.
        hechos = list(ex.map(lambda k: uno(k[0], video, *k[1], total, d), enumerate(tramos, 1)))
    escribe(d / "fuentes.json", hechos)
    for f in hechos:
        print(f"fuente-{f['n']}.mp4: lo pedido va del segundo {f['pedido'][0]:.2f} al {f['pedido'][1]:.2f}; el segundo 0 es el {reloj(f['empieza'])} del vídeo")
        if "--sin-escuchar" not in sys.argv:
            dice = escucha(d / f"voz-{f['n']}.wav", fino)
            escribe(d / f"oido-{f['n']}.json", dice)
            escribe(d / f"palabras-{f['n']}.json", [{"texto": p["text"], "inicioMs": round(p["start"] * 1000), "finMs": round(p["end"] * 1000)} for p in dice])
            print("  " + " ".join(p["text"] for p in dice), flush=True)
