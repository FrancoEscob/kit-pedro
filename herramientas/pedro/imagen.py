"""Genera o edita una imagen con Nano Banana, de Google. Deja el archivo, o dice en una línea qué pasó.

  node kit.mjs imagen --pedido "…" --salida foto.png [--referencia a.jpg …] [--formato 4:5] [--tamano 1K|2K]

Hace falta una clave de Gemini propia, y cada imagen se paga a Google: unos 5 céntimos. La clave se lee de GEMINI_API_KEY o del archivo
`gemini.clave`, en la carpeta `.kit-pedro` de tu carpeta personal. Sin ella, todo lo demás del kit funciona igual.
"""
import argparse, base64, io, json, os, sys, urllib.error, urllib.request
from pathlib import Path

from PIL import Image, ImageOps

DIRECCION, MODELO = "https://generativelanguage.googleapis.com/v1beta/interactions", "gemini-nano-banana-3"
ARCHIVO = Path(os.environ.get("KIT_FUERA", Path.home() / ".kit-pedro")) / "gemini.clave"
SIN_CLAVE = f"""No hay clave de Gemini, así que no se pueden generar imágenes. Todo lo demás funciona.
Para tenerla: entra en https://aistudio.google.com/apikey, crea una clave, activa el pago ahí mismo y guárdala, sola, en el archivo
{ARCHIVO}"""
# Dólares por token (https://ai.google.dev/gemini-api/docs/pricing, visto el 28-dic-2026).
ENTRA, PIENSA, SALE = 1.5e-6, 7.5e-6, 30e-6
# De una foto más grande el modelo no ve más, y un cuadro 4K en PNG no entra en el pedido.
LADO = 2048


def referencia(ruta):
    imagen = ImageOps.exif_transpose(Image.open(ruta))
    imagen.thumbnail((LADO, LADO))
    transparente = imagen.has_transparency_data
    hoja = io.BytesIO()
    imagen.convert("RGBA" if transparente else "RGB").save(hoja, "PNG" if transparente else "JPEG", quality=92)
    return {"tipo": "image/png" if transparente else "image/jpeg", "datos": base64.b64encode(hoja.getvalue()).decode()}


def main():
    p = argparse.ArgumentParser(description="Genera o edita una imagen con Nano Banana, de Google.")
    p.add_argument("--pedido", required=True, help="qué se tiene que ver, o qué cambiar de las referencias. Si pides fondo transparente, sale transparente")
    p.add_argument("--salida", required=True, help="dónde dejarla: .png, .jpg o .webp")
    p.add_argument("--referencia", action="append", nargs="+", default=[], metavar="IMAGEN", help="una o más imágenes de las que partir; hasta 14")
    p.add_argument("--formato", help="1:1, 4:5, 9:16, 16:9, 3:4, 4:3, 2:3, 3:2, 5:4, 21:9… Sin esto, el de la referencia, o cuadrada")
    p.add_argument("--tamano", choices=["1K", "2K"], default="2K", help="en 4:5, 895x1120 o 1817x2272. Por defecto, 2K")
    o = p.parse_args()
    # Antes de pedirla: una imagen que después no se puede guardar ya se pagó.
    termina = os.path.splitext(o.salida)[1].lower()
    if termina not in (".png", ".jpg", ".jpeg", ".webp"):
        return f"No sé guardar {o.salida}: --salida termina en .png, .jpg o .webp."
    carpeta = os.path.dirname(o.salida) or "."
    try:
        os.makedirs(carpeta, exist_ok=True)
    except OSError:
        pass
    if not os.access(carpeta, os.W_OK):
        return f"No puedo escribir en {carpeta}."
    referencias = []
    for ruta in sum(o.referencia, []):
        try:
            referencias.append(referencia(ruta))
        except FileNotFoundError:
            return f"No encuentro {ruta}."
        except OSError:
            return f"No puedo abrir {ruta} como imagen."
    clave = os.environ.get("GEMINI_API_KEY", "").strip() or (ARCHIVO.read_text("utf-8-sig").strip() if ARCHIVO.is_file() else "")
    if not clave:
        return SIN_CLAVE
    cuerpo = {"model": MODELO, "store": False,  # Google no guarda el pedido.
              "input": [{"type": "text", "text": o.pedido}, *({"type": "image", "mime_type": r["tipo"], "data": r["datos"]} for r in referencias)],
              "response_format": {"type": "image", "mime_type": "image/png", "image_size": o.tamano, **({"aspect_ratio": o.formato} if o.formato else {})}}
    pide = urllib.request.Request(DIRECCION, json.dumps(cuerpo).encode(), {"x-goog-api-key": clave, "content-type": "application/json", "api-revision": "2026-05-20"})
    try:
        with urllib.request.urlopen(pide, timeout=110) as r:
            dice = json.load(r)
    except urllib.error.HTTPError as error:
        try:
            motivo = json.load(error)["error"]["message"].split("\n")[0]
        except (ValueError, KeyError, TypeError):
            motivo = "sin decir por qué"
        return f"Google contestó con un error ({error.code}): {motivo.replace(clave, '…')}"
    except OSError as error:
        return f"No se pudo hablar con Google ({error})."
    hechas = [c["data"] for paso in dice.get("steps", []) if paso.get("type") == "model_output" for c in paso.get("content") or [] if c.get("type") == "image" and c.get("data")]
    if not hechas:
        return "Google contestó sin ninguna imagen: no quiso hacer ese pedido o no lo entendió como una imagen."
    cuerpo, uso = base64.b64decode(hechas[-1]), dice.get("usage") or {}
    imagen = Image.open(io.BytesIO(cuerpo))
    if termina == ".png":
        Path(o.salida).write_bytes(cuerpo)
    else:
        (imagen if termina == ".webp" else imagen.convert("RGB")).save(o.salida, quality=95)
    usd = uso.get("total_input_tokens", 0) * ENTRA + uso.get("total_thought_tokens", 0) * PIENSA + uso.get("total_output_tokens", 0) * SALE
    print(f"{o.salida}: {imagen.width}x{imagen.height}. Costó unos {usd:.2f} USD.")


sys.exit(main())
