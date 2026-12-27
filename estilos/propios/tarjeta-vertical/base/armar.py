"""Monta un clip con el estilo «Tarjeta vertical sobre negro» a partir de un plan.

  node kit.mjs estilo tarjeta-vertical CARPETA

En CARPETA están `plan.json`, lo que deja `preparar` (fuente-1.mp4 y voz-1.wav) y los planos de apoyo que nombre el plan. Los tiempos
del plan son segundos de la fuente; el programa los pasa a los del clip con `cortes`, que van en múltiplos de 0,04 s (un fotograma).
Deja en CARPETA/salida: clip.mp4 y sus capas (limpio.mp4, dibujos.mov y textos.ass).
"""
import json, os, random, re, subprocess, sys, wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "herramientas" / "pedro"))
from comun import LETRAS, a_4k, con_sonido, montar, programa
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FPS, W, H = 25, 1080, 1920
MX0, MY0, MX1, MY1 = 88, 420, 992, 1500  # El marco: 904 x 1080, esquinas de 64.
MW, MH, RADIO = MX1 - MX0, MY1 - MY0, 64
SUBE, ENTRA = 60, 0.25  # La palabra que crece sube 60 px en un cuarto de segundo.

if len(sys.argv) < 2:
    raise SystemExit(__doc__)
aqui = os.path.abspath(sys.argv[1])
plan = json.load(open(os.path.join(aqui, "plan.json"), encoding="utf-8"))
sal, letras, solo = os.path.join(aqui, "salida"), str(LETRAS), sys.argv[2] if len(sys.argv) > 2 else None
archivo = lambda n: n if os.path.isabs(n) else os.path.join(aqui, n)
if falta := [x for x in [plan["fuente"], plan["voz"], *(i["archivo"] for i in plan["imagenes"] if "archivo" in i)] if not os.path.exists(archivo(x))]:
    raise SystemExit("Faltan en la carpeta: " + ", ".join(falta) + ". Los planos de apoyo se buscan como dice «Planos de apoyo», en la ficha del estilo")
os.makedirs(sal, exist_ok=True)

inicios, t = [], 0.0
for a, b in plan["cortes"]:
    assert all(abs(x * FPS - round(x * FPS)) < 1e-6 for x in (a, b)), f"el corte {a}-{b} no cae en un fotograma"
    inicios.append(t)
    t += b - a
DURA, N = t, round(t * FPS)


def clip(s):
    """De segundos de la fuente a segundos del clip. Lo que cae en un pedazo sacado va al comienzo del siguiente."""
    for (a, b), i in zip(plan["cortes"], inicios):
        if s < a:
            return i
        if s <= b:
            return i + s - a
    return DURA


# Textos y dibujos entran y salen en el mismo cuadro: con redondeos distintos se pisan uno.
cuadro_de = lambda s: round(clip(s) * FPS) / FPS
letra = lambda peso, cuerpo: ImageFont.truetype(f"{letras}/SchibstedGrotesk{peso}.ttf", cuerpo)
frena = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3


# --- La voz: cada corte, con 8 ms de rampa en las puntas.
with wave.open(archivo(plan["voz"])) as w:
    sr = w.getframerate()
    onda = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64)
PASO, VOZ, PAUSA, MIRA = 0.02, -40, 0.3, 0.4
trozo = round(sr * PASO)
niveles = 20 * np.log10(np.sqrt(((onda[: len(onda) // trozo * trozo].reshape(-1, trozo) / 32768) ** 2).mean(1)) + 1e-6)


def queda_voz(borde, va, tope):
    """Mira lo que se saca al lado de un corte: hacia adelante en una salida (va = 1), hacia atrás en una entrada (va = -1).
    Si vuelve a sonar voz antes de una pausa de verdad, dice a cuántos segundos. Una «f» o una sílaba final baja dejan un hueco que
    parece silencio y no lo es."""
    suena = lambda k: 0 <= k < len(niveles) and niveles[k] > VOZ
    corte = round(borde / PASO)
    callado, k = 0, corte - 1 if va > 0 else corte  # El silencio que ya hay del lado que se queda también es pausa.
    while 0 <= k < len(niveles) and not suena(k):
        callado, k = callado + 1, k - va
    k = corte if va > 0 else corte - 1
    for n in range(round(min(tope, MIRA) / PASO)):
        if callado * PASO >= PAUSA - 1e-6:
            return None
        if suena(k) and (suena(k + va) or suena(k - va)):  # Un solo trozo de 20 ms es un chasquido.
            return n * PASO
        callado, k = callado + 1, k + va
    return None


def cortar_la_voz():
    partes, avisos, r = [], [], round(sr * 0.008)
    for i, (a, b) in enumerate(plan["cortes"]):
        previo = plan["cortes"][i - 1][1] if i else 0
        sigue = plan["cortes"][i + 1][0] if i + 1 < len(plan["cortes"]) else len(onda) / sr
        for nombre, borde, va, tope in (("entrada", a, -1, a - previo), ("salida", b, 1, sigue - b)):
            q = onda[round((borde - 0.02) * sr):round((borde + 0.02) * sr)] / 32768
            nivel = 20 * np.log10(np.sqrt((q ** 2).mean()) + 1e-6)
            mal = [f"suena a {nivel:.0f} dB"] if nivel > VOZ else []
            if (s := queda_voz(borde, va, tope if tope > 0 else MIRA)) is not None:
                mal.append(f"queda voz fuera, a {s:.2f} s: ¿falta el {'final' if va > 0 else 'comienzo'} de una palabra?")
            print(f"{nombre} en {borde:.2f}: {nivel:.0f} dB" + "".join(f"  <-- {m}" for m in mal))
            avisos += [f"REVISAR la {nombre} en {borde:.2f}: {m}" for m in mal]
        p = onda[round(a * sr):round(b * sr)].copy()
        p[:r] *= np.linspace(0, 1, r)
        p[-r:] *= np.linspace(1, 0, r)
        partes.append(p)
    with wave.open(f"{sal}/voz.wav", "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(sr)
        w.writeframes(np.concatenate(partes).round().astype(np.int16).tobytes())
    return avisos


# --- El vídeo limpio: Pedro, planos de apoyo y tarjetas en blanco, dentro del marco.
def esquinas():
    m = Image.new("L", (MW * 4, MH * 4), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, MW * 4 - 1, MH * 4 - 1), RADIO * 4, fill=255)
    return np.asarray(m.resize((MW, MH), Image.LANCZOS), np.float32)[..., None] / 255


def leer(ruta, desde, cuantos, recorte, gris=False, escala=1, antes=""):
    x, y, w, h = recorte
    vf = antes + f"setpts=(PTS-STARTPTS)*{escala},fps={FPS},crop={w}:{h}:{x}:{y},scale={MW}:{MH}:flags=lanczos:in_color_matrix=bt709" + (",hue=s=0" if gris else "")
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{max(0, desde - 0.01):.3f}", "-i", ruta, "-vf", vf, "-frames:v", str(cuantos),
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, bufsize=MW * MH * 3)
    ultimo = None
    for _ in range(cuantos):
        crudo = p.stdout.read(MW * MH * 3)
        if len(crudo) == MW * MH * 3:
            ultimo = np.frombuffer(crudo, np.uint8).reshape(MH, MW, 3)
        elif ultimo is None:
            raise SystemExit(f"{ruta} no dio fotogramas")
        yield ultimo
    p.stdout.close()
    p.wait()


def tabla(luz, techo=255, contraste=1):
    """Luz pareja para todo el plano: `luz` aclara los medios, `contraste` los separa y `techo` baja los blancos."""
    x = (np.arange(256) / 255) ** (1 / luz)
    return (np.clip(0.45 + (x - 0.45) * contraste, 0, 1) * techo).round().astype(np.uint8)


def limpio():
    mascara = esquinas()
    codifica = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                 "-i", f"{sal}/voz.wav", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "fast", "-crf", "14",
                                 "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-c:a", "pcm_s16le", f"{sal}/limpio.mov"], stdin=subprocess.PIPE)
    desde = 0
    for im in plan["imagenes"]:
        hasta = round(clip(im["hasta"]) * FPS)
        cuantos = hasta - desde
        print(f"{im['tipo']:8} {desde / FPS:6.2f} a {hasta / FPS:6.2f} s  {im.get('archivo', '')}")
        if im["tipo"] == "tarjeta":
            fuente = (np.full((MH, MW, 3), 255, np.uint8) for _ in range(cuantos))
        elif im["tipo"] == "apoyo":
            tb = tabla(im.get("luz", 1), im.get("techo", 215), im.get("contraste", 1))
            fuente = (tb[c] for c in leer(archivo(im["archivo"]), im["desde"], cuantos, im["recorte"], gris=True, escala=im.get("escala", 1)))
        else:
            tb = tabla(plan.get("luz", 1))
            fuente = pedro(desde, cuantos, im.get("recorte", plan["recorte"]), tb)
        for c in fuente:
            cuadro = np.zeros((H, W, 3), np.uint8)
            cuadro[MY0:MY1, MX0:MX1] = (c * mascara).round()
            codifica.stdin.write(cuadro.tobytes())
        desde = hasta
    assert desde == N, f"las imágenes llegan a {desde / FPS} s y el clip dura {DURA}"
    codifica.stdin.close()
    if codifica.wait():
        raise SystemExit("no se pudo codificar el vídeo limpio")


def pedro(desde, cuantos, recorte, tb):
    """Los cuadros de Pedro que tocan entre dos momentos del clip, aunque haya un corte de voz en el medio."""
    while cuantos:
        k = max(i for i, x in enumerate(inicios) if round(x * FPS) <= desde)
        a, b = plan["cortes"][k]
        corre = desde - round(inicios[k] * FPS)
        van = min(cuantos, round((b - a) * FPS) - corre)
        for c in leer(archivo(plan["fuente"]), a + corre / FPS, van, recorte, antes=a_4k(archivo(plan["fuente"]))):
            yield tb[c]
        desde, cuantos = desde + van, cuantos - van


# --- Los dibujos: palabras que crecen sobre el pecho y tarjetas que se escriben solas.
def palabra(texto, peso, cuerpo, tinta=255):
    """Una palabra en su propia capa de transparencia, con aire alrededor para el desenfoque. Devuelve también dónde está su renglón."""
    f, aire = letra(peso, cuerpo), 30
    capa = Image.new("L", (round(f.getlength(texto)) + aire * 2, round(cuerpo * 1.5) + aire * 2), 0)
    ImageDraw.Draw(capa).text((aire, aire + cuerpo), texto, font=f, fill=tinta, anchor="ls")
    return capa, aire, aire + cuerpo


def pegar(alfa, capa, x, y, fuerza=1.0):
    """Suma una capa blanca, con posición a fracción de pixel en vertical para que la subida no tiemble."""
    entero, resto = int(np.floor(y)), y - np.floor(y)
    c = np.asarray(capa, np.float32)
    c = np.pad(c, ((0, 1), (0, 0)))
    c = (c * (1 - resto) + np.roll(c, 1, axis=0) * resto) * fuerza
    zona = alfa[entero:entero + c.shape[0], x:x + c.shape[1]]
    np.maximum(zona, c[:zona.shape[0], :zona.shape[1]], out=zona)


def bloque(b):
    """Coloca los renglones de un bloque que crece: los chicos arriba y corridos, los grandes centrados, apretados entre sí."""
    piezas, base, debajo = [], b.get("base", 1345), None
    for ren in reversed(b["renglones"]):
        letras_ = [letra("Bold" if p["cuerpo"] >= 60 else "Regular", p["cuerpo"]) for p in ren]
        pasos = [f.getlength(p["texto"]) + (24 if p["cuerpo"] >= 60 else f.getlength(" ")) for f, p in zip(letras_, ren)]
        grande = max(p["cuerpo"] for p in ren) >= 60
        if debajo:
            base -= round(debajo * (0.92 if grande else 0.84))
        x = 540 - (sum(pasos) - pasos[-1] + letras_[-1].getlength(ren[-1]["texto"])) / 2 if grande else izquierda + b.get("sangria", 0)
        if grande:
            izquierda = x
        for p, paso in zip(ren, pasos):
            piezas.append(dict(p, px=x, py=base))
            x += paso
        debajo = max(p["cuerpo"] for p in ren)
    return piezas


def trazos(cx, cy, ancho, alto, semilla):
    """El tachón: dos manojos de rayas a mano que se cruzan, con puntas desparejas. Cada semilla tiembla un poco distinto."""
    fijo, tiembla = random.Random(11), random.Random(semilla)
    salida = []
    for lado in (1, -1):
        for i in range(6):
            x0, x1 = cx - lado * (ancho / 2 - fijo.uniform(-14, 60)), cx + lado * (ancho / 2 - fijo.uniform(-10, 74))
            y0, y1 = cy - alto / 2 + fijo.uniform(-4, 42), cy + alto / 2 - fijo.uniform(-4, 42)
            panza, vuelta = fijo.uniform(-16, 20), fijo.uniform(-8, 8)
            j = lambda: tiembla.uniform(-2.2, 2.2)
            u = np.linspace(0, 1, 40)
            curva = np.stack([x0 + (x1 - x0) * u + j(), y0 + (y1 - y0) * u + j() + np.sin(u * 3.14) * panza + np.sin(u * 6.28) * vuelta], 1)
            salida.append((curva, fijo.choice((4, 5, 5, 6))))
    return salida


def tarjeta(t, n):
    """Un cuadro de la tarjeta blanca: renglones que se escriben, cada uno en su caja negra, y el tachón si lo lleva."""
    rgb, alfa = Image.new("RGB", (W, H), (0, 0, 0)), Image.new("L", (W, H), 0)
    sombra, cajas, textos = Image.new("L", (W, H), 0), ImageDraw.Draw(alfa), ImageDraw.Draw(rgb)
    ds, ahora, y = ImageDraw.Draw(sombra), n / FPS, t.get("y", 794)
    for ren in t["renglones"]:
        f, m = letra(ren["peso"], ren["cuerpo"]), ren["margen"]
        cuando = [clip(ren["desde"]) + i * ren["cada"] for i in range(len(ren["texto"]))]
        for i, s in ren.get("espera", {}).items():  # Desde esa letra, sigue en otro momento.
            corre = clip(s) - cuando[int(i)]
            cuando = [c + corre if k >= int(i) else c for k, c in enumerate(cuando)]
        van = sum(c <= ahora + 1e-6 for c in cuando)
        alto = ren["alto"]
        ancho = f.getlength(ren["texto"]) + 2 * m
        x = ren["x"] if "x" in ren else round(540 - ancho / 2 + ren.get("corrido", 0))
        if van:
            escrito = ren["texto"][:van]
            falta = van < len(ren["texto"])
            if falta and (ahora - cuando[0]) % 0.68 > 0.3:  # El asterisco hace de cursor y parpadea.
                escrito += "*"
            derecha = x + round(f.getlength(escrito.rstrip() if not falta else escrito)) + 2 * m
            ds.rectangle((x + 3, y + 5, derecha + 3, y + alto + 5), fill=95)
            cajas.rectangle((x, y, derecha, y + alto), fill=255)
            textos.text((x + m, y + ren["renglon"]), escrito, font=f, fill=(255, 255, 255), anchor="ls")
        if ren.get("tacha") and ahora >= clip(ren["tacha"]["desde"]):
            antes = f.getlength(ren["texto"][: ren["tacha"].get("letra", 0)])
            palabra_ancho = f.getlength(ren["texto"]) - antes
            cx, avance = x + m + antes + palabra_ancho / 2, (ahora - clip(ren["tacha"]["desde"])) / 0.45
            rayas = trazos(cx, y + alto / 2, palabra_ancho * 0.78, alto + 26, n // 4)
            for i, (r, grosor) in enumerate(rayas):
                van_ = frena((avance - i * 0.06) / 0.35)
                if van_ > 0:
                    pts = [tuple(p) for p in r[: max(2, round(len(r) * van_))]]
                    textos.line(pts, fill=(255, 255, 255), width=grosor, joint="curve")
                    cajas.line(pts, fill=255, width=grosor, joint="curve")
        y += alto + ren.get("aire", 26)
    sombra = np.asarray(sombra.filter(ImageFilter.GaussianBlur(6)), np.uint8)
    a = np.asarray(alfa, np.uint8)
    return np.dstack([np.asarray(rgb), np.maximum(a, np.where(a == 255, 0, sombra))])


def dibujos():
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "qtrle", "-pix_fmt", "argb", f"{sal}/dibujos.mov"], stdin=subprocess.PIPE)
    crecen = [(cuadro_de(b["desde"]), cuadro_de(b["hasta"]), bloque(b)) for b in plan["crecen"]]
    hechas = {}
    for n in range(N):
        s = n / FPS
        tar = next((t for t in plan["tarjetas"] if cuadro_de(t["desde"]) - 1e-6 <= s < cuadro_de(t["hasta"]) - 1e-6), None)
        if tar:
            p.stdin.write(tarjeta(tar, n).tobytes())
            continue
        alfa = np.zeros((H, W), np.float32)
        for a, b, piezas in crecen:
            if not a - 1e-6 <= s < b - 1e-6:
                continue
            for z in piezas:
                x = (s - clip(z["t"]) + 1 / FPS) / ENTRA
                if x <= 0:
                    continue
                clave = (z["texto"], z["cuerpo"])
                capa, aire, ren = hechas.setdefault(clave, palabra(z["texto"], "Bold" if z["cuerpo"] >= 60 else "Regular", z["cuerpo"]))
                e = frena(x)
                if e < 0.97:
                    capa = capa.filter(ImageFilter.GaussianBlur(7 * (1 - e)))
                pegar(alfa, capa, round(z["px"]) - aire, z["py"] - ren + SUBE * (1 - e), min(1, x * 1.35))
        cuadro = np.full((H, W, 4), 255, np.uint8)
        cuadro[..., 3] = alfa.round()
        cuadro[alfa == 0] = 0
        p.stdin.write(cuadro.tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit("no se pudieron codificar los dibujos")


# --- Los subtítulos.
def textos():
    ts = lambda s: f"{int(s // 3600)}:{int(s // 60 % 60):02d}:{s % 60:05.2f}"
    marca = plan.get("cuerpo_subtitulo", 72)
    out = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "YCbCr Matrix: TV.709", "", "[V4+ Styles]",
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
           f"Style: Dicho,Schibsted Grotesk SemiBold,{marca},&H00FFFFFF,&H00FFFFFF,&H96000000,&H00000000,0,0,0,0,100,100,0,0,1,5,0,2,100,100,{plan.get('margen_subtitulo', 550)},1",
           "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for d in plan["dicho"]:
        a, b = (cuadro_de(x) for x in d["entre"])
        tipo = "Comment" if d.get("dibujo") else "Dialogue"
        out.append(f"{tipo}: 0,{ts(a)},{ts(b)},Dicho,,0,0,0,,{'' if d.get('dibujo') else chr(123) + chr(92) + 'blur7' + chr(125)}{d['texto']}")
    open(f"{sal}/textos.ass", "w", encoding="utf-8").write("\n".join(out) + "\n")


if solo:
    {"limpio": limpio, "dibujos": dibujos}[solo]()
    sys.exit()
avisos = cortar_la_voz()
textos()
# La imagen y los dibujos no dependen uno del otro: van a la vez, cada uno en su proceso.
hijos = [subprocess.Popen([sys.executable, os.path.abspath(__file__), aqui, capa]) for capa in ("limpio", "dibujos")]
if any([h.wait() for h in hijos]):
    raise SystemExit("falló una de las capas")
programa("mezclar.py", "voz.wav", "mezcla.wav", f"{DURA:.2f}", plan.get("musica_debajo", 20), en=sal)
con_sonido(f"{sal}/limpio.mov", f"{sal}/mezcla.wav", f"{sal}/limpio.mp4")
for sobra in ("limpio.mov", "mezcla.wav"):
    os.remove(f"{sal}/{sobra}")
print(f"clip de {DURA:.2f} s, {N} fotogramas")
print("\n".join(avisos) or "cortes: ninguno deja voz fuera")
montar(sal, {"gancho": False, "dibujos": True, "marco": [MX0, MY0, MX1, MY1]}, dibujos=True)
