"""Pone la música debajo de la voz y deja la mezcla lista para el clip.

  node kit.mjs mezclar VOZ.wav MEZCLA.wav SEGUNDOS [DEBAJO]

VOZ es la voz sola, ya cortada. La mezcla dura SEGUNDOS, lo mismo que la imagen: si la voz termina antes, sigue la música y se apaga
al final. DEBAJO es cuántos dB queda la música por debajo de la voz (20 si no se dice). Sale a -14 LUFS y -1,5 dBTP.
"""
import re, subprocess, sys
from pathlib import Path
from comun import MUSICA, escribe

if len(sys.argv) not in (4, 5):
    raise SystemExit(__doc__)
voz, mezcla, dura = sys.argv[1], sys.argv[2], float(sys.argv[3])
debajo = float(sys.argv[4]) if len(sys.argv) == 5 else 20.0
DESDE, SIRVE = 20, 80  # De 20 a 100 s el nivel es parejo. Ver LICENCIAS.md.


def ffmpeg(*args):
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-y", *args], capture_output=True, encoding="utf-8", errors="ignore")
    if r.returncode:
        raise SystemExit(r.stderr[-600:])
    return r.stderr


def medir(entrada):
    e = ffmpeg(*entrada, "-af", "ebur128=peak=true", "-f", "null", "-")
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+)", e)[-1])


# En un clip más largo que el pedazo parejo, la música vuelve a empezar con un cruce que no se nota.
musica = ["-ss", str(DESDE), "-t", str(SIRVE), "-i", str(MUSICA)]
vuelta = "[1]aresample=48000,aformat=channel_layouts=stereo,asplit[a][b];[a][b]acrossfade=d=4:c1=tri:c2=tri,"
if dura > SIRVE * 2 - 4:
    raise SystemExit("el clip es más largo que la música que hay")
nivel_voz, nivel_musica = medir(["-i", voz])[0], medir(musica)[0]
baja = nivel_voz - debajo - nivel_musica
base = (f"[0]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={dura}[v];{vuelta}volume={baja:.2f}dB,afade=t=in:d=0.05,"
        f"afade=t=out:st={max(0, dura - 0.8):.3f}:d=0.8,atrim=0:{dura}[m];[v][m]amix=2:normalize=0:duration=first")
sube = -14 - nivel_voz
for _ in range(3):  # El limitador se come un poco del nivel: se corrige midiendo.
    ffmpeg("-i", voz, *musica, "-filter_complex", f"{base},volume={sube:.2f}dB,aresample=192000,alimiter=limit=0.82:level=false:attack=2:release=60,aresample=48000[s]",
           "-map", "[s]", "-t", str(dura), "-c:a", "pcm_s24le", mezcla)
    lufs, pico = medir(["-i", mezcla])
    if abs(lufs + 14) < 0.3:
        break
    sube += -14 - lufs
escribe(Path(mezcla).with_name("mezcla.json"), {"debajo": debajo})  # Lo usa la tarjeta de cierre, para alargar la música.
print(f"{mezcla}: {dura} s, {lufs} LUFS, pico {pico} dBTP; música {debajo:.0f} dB por debajo de la voz")
