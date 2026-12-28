"""Prueba corta de los carruseles: dibuja una lámina con letras de la marca, una foto y punto de imprenta. No deja nada."""
import shutil, subprocess, sys, tempfile
from pathlib import Path
from comun import RAIZ

C, d = RAIZ / ".claude/skills/carruseles/motor/carrusel.py", Path(tempfile.mkdtemp(prefix="prueba-carrusel-")) / "uno"


def corre(*a):
    r = subprocess.run([sys.executable, str(C), *map(str, a)], capture_output=True, encoding="utf-8", errors="ignore")
    if r.returncode:
        raise SystemExit((r.stderr or r.stdout)[-900:])


try:
    corre("nuevo", d, "--cuenta", "secundaria", "--estilo", "imprenta")
    (d / "laminas/1.html").write_text('<body class="oscuro"><canvas data-trama="{{marcas}}/secundaria/fotos/camara-fijo.webp" data-tinta="#0C1A2C" data-papel="#A6CAD6" width="1080" height="608" style="left:0;bottom:0"></canvas>'
                                      '<h1 style="left:72px;top:96px;font-size:130px">¿Se lee <b>el niño?</b></h1></body>', "utf-8")
    corre("foto", d)
    if not (d / "pruebas/hoja.jpg").is_file():
        raise SystemExit("No salió la lámina")
    print("una lámina dibujada")
finally:
    shutil.rmtree(d.parent, ignore_errors=True)
