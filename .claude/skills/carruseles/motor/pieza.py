"""La marca de una cuenta y la carpeta de un carrusel, y cómo se vuelven una página que se puede dibujar."""
import json, re
from pathlib import Path

MOTOR = Path(__file__).resolve().parent
SKILL = MOTOR.parent
# `marcas/` va al lado de la skill, o adentro si alguien la instaló sola.
MARCAS = next((c for c in (SKILL / "marcas", SKILL.parent / "marcas") if c.is_dir()), SKILL.parent / "marcas")
ANCHO, ALTO, FPS = 1080, 1350, 30


class Alto(Exception):
    """Algo que impide seguir, dicho para quien está trabajando."""


def fin(motivo):
    raise Alto(motivo)


def lee(f):
    try:
        return json.loads(Path(f).read_text("utf-8"))
    except json.JSONDecodeError as x:
        fin(f"{f} no es un JSON válido: {x}")


def escribe(f, d):
    Path(f).write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", "utf-8")


class Marca:
    def __init__(self, cuenta):
        self.dir = MARCAS / cuenta
        if not (self.dir / "marca.md").is_file():
            fin(f"No hay marca «{cuenta}». Están: " + ", ".join(sorted(x.parent.name for x in MARCAS.glob("*/marca.md"))))
        self.d = json.loads(re.search(r"```json\n(.*?)\n```", (self.dir / "marca.md").read_text("utf-8"), re.S).group(1))
        self.letras = {}
        for d in (SKILL / "letras", self.dir / "letras"):
            if (d / "letras.json").is_file():
                self.letras.update({k: [{**a, "ruta": d / a["archivo"]} for a in v] for k, v in lee(d / "letras.json").items()})

    def css(self):
        """Sus letras, sus colores por papel (--fondo, --tinta, --suave, --acento, --linea) y cómo es su titular."""
        caras = "".join(
            f"@font-face{{font-family:'{k}';src:url({a['ruta'].as_uri()});font-weight:{a['peso']};font-style:{a['estilo']};{'font-stretch:' + a['ancho'] + ';' if a.get('ancho') else ''}}}"
            for k, v in self.letras.items() for a in v)
        papel = lambda v: "".join(f"--{k}:{c};" for k, c in v.items())
        letra = lambda k: self.d["letras"][k] if self.d["letras"][k] in self.letras else self.d.get("si_falta_la_letra", {}).get(self.d["letras"][k], "sans-serif")
        P = self.d["papeles"]
        return (caras + ":root{" + "".join(f"--{x}:'{letra(x)}';" for x in ("titular", "texto", "enfasis")) + papel(next(iter(P.values()))) + "}"
                + "".join(f".{k}{{{papel(v)}}}" for k, v in P.items()) + "".join(f"{k}{{{v}}}" for k, v in self.d.get("css", {}).items()))


def en_orden(f):
    return [(0, int(x), "") if x.isdigit() else (1, 0, x) for x in re.split(r"(\d+)", f.stem) if x]


class Pieza:
    """`laminas/` en orden: 1.html, 2.html… Una que ya está terminada es su .png, .jpg o .mp4."""

    def __init__(self, carpeta):
        self.dir = Path(carpeta).resolve()
        if not (self.dir / "pieza.json").is_file():
            fin(f"No encuentro {self.dir / 'pieza.json'}")
        self.d = lee(self.dir / "pieza.json")
        self.marca = Marca(self.d["cuenta"])
        self.laminas = sorted((f for f in (self.dir / "laminas").glob("*") if f.suffix in (".html", ".png", ".jpg", ".jpeg", ".mp4")), key=en_orden)
        if not self.laminas:
            fin(f"No hay láminas en {self.dir / 'laminas'}")

    def de_estilo(self):
        e = self.d.get("estilo")
        if not e:
            return ""
        f = self.marca.dir / "estilos" / e / "estilo.md"
        if not f.is_file():
            fin(f"No hay estilo «{e}» en {self.d['cuenta']}. Están: " + ", ".join(sorted(x.parent.name for x in self.marca.dir.glob("estilos/*/estilo.md"))))
        return "\n".join(re.findall(r"```css\n(.*?)\n```", f.read_text("utf-8"), re.S))

    def html(self, f):
        propio = self.dir / "estilo.css"
        css = "\n".join([(MOTOR / "base.css").read_text("utf-8"), self.marca.css(), self.de_estilo(), propio.read_text("utf-8") if propio.is_file() else ""])
        pagina = (f'<!doctype html><html lang="es"><head><meta charset="utf-8"><base href="{self.dir.as_uri()}/"><style>{css}</style>'
                  f'<script>{(MOTOR / "base.js").read_text("utf-8")}</script></head>{f.read_text("utf-8")}</html>')
        return pagina.replace("{{marcas}}", MARCAS.as_uri()).replace("{{motor}}", MOTOR.as_uri())

    def suyos(self, f):
        """Lo que hace que esta lámina se vea como se ve, y es del carrusel: su archivo, el estilo.css común y las imágenes que nombra."""
        nombra = [f, self.dir / "estilo.css"]
        if f.suffix == ".html":
            nombra += [self.dir / x for x in re.findall(r"""["'(=\s](img/[^"')\s>]+)""", f.read_text("utf-8"))]
        return [x for x in nombra if x.is_file()]
