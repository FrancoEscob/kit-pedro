"""sonido.py FUENTE MUSICA SALIDA.wav — la voz entera, la música sin graves debajo y, en la última frase, los graves."""
import os, re, subprocess, sys
sys.path.insert(0, os.environ["DATOS"])
from datos import *

fuente, musica, salida = sys.argv[1:]
COLCHON = 72.05   # Desde aquí, 25 s de notas largas sin graves ni golpes.
GRAVE = 64.10     # Aquí entra una nota grave: se hace coincidir con la primera palabra en rojo.
DEBAJO, SUBE = 18, 5  # dB por debajo de la voz mientras explica, y cuánto sube en la última frase.
cambio = ROJO_DESDE - DESDE


def ffmpeg(*args):
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-y", *args], capture_output=True, encoding="utf-8", errors="ignore")
    if r.returncode:
        raise SystemExit(r.stderr[-800:])
    return r.stderr


def medir(*entrada):
    e = ffmpeg(*entrada, "-af", "ebur128=peak=true", "-f", "null", "-")
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+)", e)[-1])


ffmpeg("-ss", str(DESDE), "-t", f"{HASTA - DESDE}", "-i", fuente, "-vn", "-ac", "1", "-ar", "48000",
       "-af", f"afade=t=in:d=0.02,afade=t=out:st={HASTA - DESDE - 0.06}:d=0.06", "-c:a", "pcm_s24le", "voz.wav")
voz = medir("-i", "voz.wav")[0]
baja = voz - DEBAJO - medir("-ss", str(COLCHON), "-t", str(cambio), "-i", musica)[0]
grafo = (f"[0]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={DURA}[v];"
         f"[1]aresample=48000,aformat=channel_layouts=stereo,volume={baja:.2f}dB,afade=t=in:d=0.05,afade=t=out:st={cambio - 0.1:.3f}:d=0.9,apad=whole_dur={DURA}[a];"
         f"[2]aresample=48000,aformat=channel_layouts=stereo,volume={baja + SUBE:.2f}dB,afade=t=in:d=0.04,adelay={round(cambio * 1000)}:all=1,afade=t=out:st={DURA - 0.6:.3f}:d=0.6,apad=whole_dur={DURA}[b];"
         f"[v][a][b]amix=3:normalize=0:duration=longest,atrim=0:{DURA}")
sube = -14 - voz
for _ in range(4):
    ffmpeg("-i", "voz.wav", "-ss", str(COLCHON), "-t", f"{cambio + 0.8}", "-i", musica, "-ss", str(GRAVE), "-t", f"{DURA - cambio}", "-i", musica, "-filter_complex",
           f"{grafo},volume={sube:.2f}dB,aresample=192000,alimiter=limit=0.82:level=false:attack=2:release=60,aresample=48000[s]", "-map", "[s]", "-c:a", "pcm_s24le", salida)
    lufs, pico = medir("-i", salida)
    if abs(lufs + 14) < 0.15:
        break
    sube += -14 - lufs
print(f"{salida}: {DURA} s, {lufs} LUFS, pico {pico} dBTP")
