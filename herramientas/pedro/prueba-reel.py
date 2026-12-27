"""Prueba corta de lo que usa un reel: escribe un subtítulo sobre una foto de Pedro que se mueve y comprueba que el control ve la cara, da por
bueno el texto que está en su sitio y rechaza el que la pisa. No deja nada."""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path
from comun import AQUI, RAIZ, ff

d = Path(tempfile.mkdtemp(prefix="prueba-reel-"))
foto = RAIZ / ".claude/skills/marcas/secundaria/fotos/camara-fijo.webp"
ff("-loop", "1", "-framerate", "25", "-t", "1.2", "-i", foto, "-f", "lavfi", "-t", "1.2", "-i", "sine=f=220:r=48000", "-vf", "scale=-2:2100,crop=1080:1920:(iw-1080)/2-10*t:20*t,eq=brightness='0.02*t':eval=frame", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", d / "limpio.mp4")
CABEZA = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Dicho,Inter Medium,80,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,2,80,80,%d,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:01.20,Dicho,,0,0,0,,¿Se lee el niño?
"""
(d / "exige.json").write_text(json.dumps({"gancho": False, "dibujos": False}), "utf-8")
try:
    for margen, bien in ((410, True), (1150, False)):
        (d / "textos.ass").write_text(CABEZA % margen, "utf-8")
        r = subprocess.run([sys.executable, str(AQUI / "cara.py"), "limpio.mp4", "textos.ass", "clip.mp4", "exige.json"], cwd=d, capture_output=True, encoding="utf-8", errors="ignore")
        dice = json.loads((d / "control.json").read_text("utf-8"))["problemas"] if (d / "control.json").is_file() else [r.stderr[-900:]]
        toca = any("toca la cara" in x for x in dice)
        if toca == bien or (bien and r.returncode):
            raise SystemExit(f"El control de la cara no contesta lo que debe con el texto en {margen}: {dice}\n{r.stdout[-400:]}")
    print("ve la cara, admite el texto en su sitio y rechaza el que la pisa")
finally:
    shutil.rmtree(d, ignore_errors=True)
