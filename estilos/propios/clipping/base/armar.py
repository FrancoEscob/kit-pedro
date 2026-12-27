"""Monta un clip del estilo «Título fijo y vídeo en medio» a partir de un plan, sin decidir nada a mano.

  node kit.mjs estilo clipping CARPETA [--seco]

En CARPETA están `plan.json` y lo que deja `preparar`: fuente-N.mp4, vista-N.mp4 y palabras-N.json. El plan:

  {"titulo": ["Pagas *400 €* al cerrajero", "y no es por la puerta"],          dos líneas; lo que va entre asteriscos, en amarillo
   "tramos": [{"fuente": 1, "desdeMs": 1900, "hastaMs": 33350, "texto": "…"}],  lo que se dice, literal y con su puntuación
   "llamada": {"texto": "Comenta *“GUÍA”* y te envío…", "muestra": false}}      o null si el clip no ofrece nada

Los tiempos del tramo son aproximados: el programa busca en el sonido dónde empieza y termina la voz y saca los silencios largos.
Deja en CARPETA/salida: clip.mp4, sus capas (limpio.mp4 y textos.ass) y cortes.json. `--seco` enseña cortes, subtítulos y avisos sin montar nada.
"""
import difflib, json, math, os, re, struct, subprocess, sys, unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "herramientas" / "pedro"))
from comun import LETRAS, montar
import numpy as np
from PIL import Image, ImageFont

# ---- El formato, medido en la referencia (1080 × 1920) ----
FPS, SR = 25, 48000
X, Y, W, H = 72, 700, 936, 526  # El video: siempre en el mismo lugar.
TITULO = dict(px=56, aire=-1.0, bases=(602, 672), ancho=936)
SUB = dict(px=52, aire=-0.9, base=1364, ancho=936, palabras=3, letras=22)
LLAMADA = dict(px=43, aire=-0.8, primera=64, linea=56, ancho=850, dura=5.0)  # `primera`: del borde del recuadro a la primera línea.
AMARILLO, ROJO = "&H00DEFD&", "&H1514E0&"
# ---- Decisiones propias ----
PAUSA, DEJA = 0.40, 0.13  # Un silencio más largo se corta y queda DEJA de cada lado.
COLA = 0.5  # Después de la última palabra.
CARA = 0.33  # Alto de la cara respecto del marco, como en la referencia.
ZOOM = 1.6  # Lo más que se cierra un plano medio.
MARGEN = 30  # Entre la llamada y la cara.

LETRA = str(LETRAS / "InterBold.ttf")
ENLACE = set("de la el los las que y a en un una por tu su con no se lo te si es al del mi muy para o me le ese esa este esta cuando como ni sin solo has ha he han cada tus sus mis tan muy mas esta estas esta estoy hay o pero entre sobre desde hasta".split())
avisos = []


def correr(*orden, **k):
    r = subprocess.run(orden, capture_output=True, **k)
    if r.returncode:
        raise SystemExit(f"Falló {orden[0]}: {r.stderr.decode(errors='ignore')[-900:]}")
    return r


def letras(palabra):
    p = unicodedata.normalize("NFD", palabra.lower())
    return "".join(c for c in p if c.isalnum())


# ---------- Lo que se dice y dónde se corta ----------

def palabras_del_tramo(t, oidas):
    """Las palabras del texto del plan, con el tiempo de las que oyó el motor. Una que no oyó se reparte el hueco."""
    dentro = [p for p in oidas if p["end"] * 1000 > t["desdeMs"] and p["start"] * 1000 < t["hastaMs"]]
    texto = t.get("texto", " ".join(p["text"] for p in dentro)).split()
    a, b = [letras(x) for x in texto], [letras(p["text"]) for p in dentro]
    sale = [dict(w=w, a=None, b=None) for w in texto]
    for op, i, j, k, l in difflib.SequenceMatcher(None, a, b, False).get_opcodes():
        if op == "equal":
            for n in range(j - i):
                sale[i + n].update(a=dentro[k + n]["start"], b=dentro[k + n]["end"])
        elif j > i:
            avisos.append(f"el plan dice «{' '.join(texto[i:j])}» y el motor oyó «{' '.join(p['text'] for p in dentro[k:l]) or 'nada'}»")
            ini = dentro[k]["start"] if l > k else (dentro[k - 1]["end"] if k else t["desdeMs"] / 1000)
            fin = dentro[l - 1]["end"] if l > k else (dentro[k]["start"] if k < len(dentro) else t["hastaMs"] / 1000)
            for n in range(j - i):
                sale[i + n].update(a=ini + (fin - ini) * n / (j - i), b=ini + (fin - ini) * (n + 1) / (j - i))
        else:
            avisos.append(f"el motor oyó «{' '.join(p['text'] for p in dentro[k:l])}» y no está en el plan")
    return sale


def niveles(archivo):
    crudo = correr("ffmpeg", "-nostdin", "-v", "error", "-i", archivo, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-").stdout
    x = np.frombuffer(crudo, np.float32).copy()
    n = len(x) // (SR // 100)
    nivel = lambda y: 20 * np.log10(np.sqrt((y[: n * (SR // 100)].reshape(n, -1) ** 2).mean(1)) + 1e-7)
    # `cierre` realza los agudos: ahí una «s» o una «c» suena fuerte y no se confunde con un silencio.
    return x, nivel(x), nivel(np.diff(x, prepend=0.0))


def cortar(t, ws, db, cierre):
    """Los pedazos con voz del tramo, en segundos de la fuente: entra y sale en silencio, y sin pausas largas."""
    umbral = float(np.percentile(db[t["desdeMs"] // 10 : t["hastaMs"] // 10], 95)) - 32
    voz = db > umbral
    c = lambda s: int(round(s * 100))
    lo, hi = max(0, c(ws[0]["a"]) - 25), min(len(db) - 1, c(ws[-1]["b"]) + 30)
    # La entrada: el principio de la voz más cercano a la primera palabra. Si venía hablando, el punto más bajo.
    sube = [i for i in range(lo, c(ws[0]["a"]) + 25) if voz[i] and not voz[max(0, i - 6) : i].any()]
    ini = min(sube, key=lambda i: abs(i - c(ws[0]["a"]))) - 4 if sube else (z := c(ws[0]["a"]) - 12) + int(np.argmin(cierre[z : z + 20]))
    baja = [i for i in range(c(ws[-1]["b"]) - 25, hi) if voz[i - 1] and not voz[i : i + 6].any()]
    fin = min(baja, key=lambda i: abs(i - c(ws[-1]["b"]))) + 6 if baja else (z := c(ws[-1]["b"]) - 6) + int(np.argmin(cierre[z : z + 18])) + 1
    for punta, pegada, w in (("entrada", not sube, ws[0]), ("salida", not baja, ws[-1])):
        if pegada:
            avisos.append(f"en la {punta} por «{w['w']}» Pedro no hace pausa: se cortó en el cierre entre las dos palabras ({(ini if punta == 'entrada' else fin) / 100:.2f} s de la fuente). Que la escuche alguien")
    trozos, desde, i = [], ini, ini
    while i < fin:
        if voz[i]:
            i += 1
            continue
        j = i
        while j < fin and not voz[j]:
            j += 1
        if j - i >= PAUSA * 100 and i > ini + 8 and j < fin:
            trozos.append((desde, i + c(DEJA)))
            desde = j - c(DEJA)
        i = j
    trozos.append((desde, fin))
    return [(a / 100, b / 100) for a, b in trozos], umbral


# ---------- La imagen ----------

def tomas_y_caras(vista, desde, hasta):
    """Una pasada por la vista: dónde cambia de cámara y la cara (x0, y0, x1, y1, en partes del cuadro) en cada fotograma."""
    import mediapipe as mp
    import cv2
    w, h = 1280, 720
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", vista, "-vf", f"fps={FPS},trim=start_frame={desde}:end_frame={hasta},setpts=PTS-STARTPTS,scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    malla = mp.solutions.face_mesh.FaceMesh(max_num_faces=1, min_detection_confidence=0.4, min_tracking_confidence=0.4)
    cambios, caras, mueve, previo, n = [], {}, {}, None, desde
    while len(b := p.stdout.read(w * h * 3)) == w * h * 3:
        f = np.frombuffer(b, np.uint8).reshape(h, w, 3)
        chico = cv2.resize(f, (64, 36)).astype(np.int16)
        mueve[n] = 0.0 if previo is None else float(np.abs(chico - previo).mean())
        if mueve[n] > 18:
            cambios.append(n)
            malla.reset()
        previo = chico
        r = malla.process(f)
        if r.multi_face_landmarks:
            q = np.array([(z.x, z.y) for z in r.multi_face_landmarks[0].landmark])
            caras[n] = (*q.min(0), *q.max(0))
        n += 1
    p.wait()
    return cambios, caras, mueve


def encuadres(piezas):
    """El plano medio se cierra hasta que la cara mide lo de la referencia, con el mismo recorte para toda esa cámara. El primer plano
    y la pizarra van enteros. Deja en cada pieza `recorte`: x, y, ancho y alto, en partes del cuadro."""
    for q in piezas:
        c = np.array([q["caras"][n] for n in range(q["f0"], q["f1"]) if n in q["caras"]])
        q["cara"] = c if len(c) >= 0.4 * (q["f1"] - q["f0"]) else None
        q["recorte"] = (0.0, 0.0, 1.0, 1.0)
        q["medio"] = q["cara"] is not None and np.median(c[:, 3] - c[:, 1]) < 0.28
    medio = [q["cara"] for q in piezas if q["medio"]]
    if not medio:
        return
    c = np.concatenate(medio)
    alto = float(np.median(c[:, 3] - c[:, 1]))
    z = min(ZOOM, max(1.0, CARA / alto))
    lado = 1 / z
    # El pelo sube medio alto de cara por encima de lo que se mide: la cabeza entera, siempre.
    arriba = min(float((c[:, 1] - 0.55 * alto).min()), float(np.median(c[:, 1])) - 0.17 * lado)
    x = float(np.clip(np.median((c[:, 0] + c[:, 2]) / 2) - lado / 2, 0, 1 - lado))
    y = float(np.clip(arriba, 0, 1 - lado))
    if c[:, 0].min() < x or c[:, 2].max() > x + lado:
        avisos.append("en el plano medio la cara se sale del recorte por un lado: mira esos fotogramas")
    for q in piezas:
        if q["medio"]:
            q["recorte"] = (x, y, lado, lado)


def bajar_imagen(q, tapa):
    """Con la llamada puesta queda libre una franja abajo: se elige qué parte del encuadre se ve ahí, con la cara entera y, si entra, el pelo.
    Devuelve 0 si alcanza un encuadre fijo, 1 si la imagen tiene que seguir la cara y 9 si no entra."""
    x, y, a, h = q["recorte"]
    alto = h * (H - tapa) / H
    if q["cara"] is None:
        q["recorte"] = (x, y + (h - alto) / 2, a, alto)
        return 0
    ve = MARGEN * h / H
    pelo = 0.45 * float(np.median(q["cara"][:, 3] - q["cara"][:, 1]))
    lo, hi = q["cara"][:, 3].max() + ve / 3 - alto, q["cara"][:, 1].min() - ve
    q["recorte"] = (x, float(np.clip(max(lo, hi - pelo), 0, 1 - alto)), a, alto)
    if lo <= hi:
        return 0
    # Pedro sube y baja la cabeza y un encuadre fijo no alcanza: la imagen lo sigue despacio, como una cámara en mano.
    ns = np.arange(q["f0"], q["f1"])
    con = [n for n in ns if n in q["caras"]]
    arriba, abajo = (np.interp(ns, con, [q["caras"][n][k] for n in con]) for k in (1, 3))
    lo, hi = np.clip(abajo + ve / 3 - alto, 0, 1 - alto), np.clip(arriba - ve * 1.2, 0, 1 - alto)
    if (lo > hi).any():
        return 9
    # El recorrido más quieto que nunca se sale de ese pasillo: suavizar y volver a meterlo, muchas veces.
    sigue = (lo + hi) / 2
    for _ in range(600):
        orilla = np.pad(sigue, 1, mode="edge")
        sigue = np.clip((orilla[:-2] + 2 * sigue + orilla[2:]) / 4, lo, hi)
    q["sigue"] = [(int(n - q["f0"]), float(sigue[n - q["f0"]])) for n in [*ns[:-1:2], ns[-1]]]
    return 1


def con_llamada(piezas, corte, tapa):
    """Las piezas con la llamada puesta desde el cuadro `corte`, y cuánto le cuesta a la imagen."""
    sale, cuesta = [], 0
    for q in piezas:
        k = corte - q["en"]
        sale += [dict(q)] if not 0 < k < q["f1"] - q["f0"] else [dict(q, f1=q["f0"] + k), dict(q, f0=q["f0"] + k, en=corte)]
    for q in sale:
        if q["en"] >= corte:
            suyas = [q["caras"][n] for n in range(q["f0"], q["f1"]) if n in q["caras"]]
            if q["cara"] is not None and suyas:
                q["cara"] = np.array(suyas)
            cuesta = max(cuesta, bajar_imagen(q, tapa))
    return sale, cuesta


def fondo(ruta):
    """Casi negro con un granate apenas, más claro detrás del borde de abajo del video. Con grano fino para que no se vean escalones."""
    y, x = np.mgrid[0:1920, 0:1080].astype(np.float32)
    luz = np.exp(-(((x - 540) / 900) ** 2 + ((y - 1190) / 545) ** 2))
    im = np.array([7.0, 4.5, 6.0]) + luz[..., None] * np.array([26.5, 6.5, 10.0])
    im += np.random.default_rng(7).uniform(-0.5, 0.5, im.shape[:2])[..., None]
    Image.fromarray(np.clip(np.round(im), 0, 255).astype(np.uint8)).save(ruta)


# ---------- Los textos ----------

def ancho(texto, e):
    return ImageFont.truetype(LETRA, e["px"]).getlength(texto.replace("*", "")) + e["aire"] * len(texto.replace("*", ""))


def grupos(ws, dura):
    """De una a tres palabras, sin cruzar una pausa ni un signo, y sin dejar una palabra de enlace colgando."""
    signo = lambda w: bool(re.search(r"[.?!:;,…]»?$", w["w"]))
    largo = lambda g: len(" ".join(x["w"] for x in g).rstrip(".,"))
    frases, act = [], []
    for i, w in enumerate(ws):
        act.append(w)
        if i + 1 == len(ws) or signo(w) or ws[i + 1]["a"] - w["b"] > 0.35:
            frases.append(act)
            act = []
    sale = []
    for f in frases:
        # El reparto con menos palabras sueltas y menos enlaces al final, de todos los que caben.
        mejor = {len(f): (0, [])}
        for i in range(len(f) - 1, -1, -1):
            ops = []
            for n in range(1, SUB["palabras"] + 1):
                g = f[i : i + n]
                if len(g) < n or (n > 1 and largo(g) > SUB["letras"]):
                    break
                dice = g[-1]["b"] - g[0]["a"]
                cuelga = i + n < len(f) and (letras(g[-1]["w"]) in ENLACE or letras(g[-1]["w"]).isdigit())
                parte = any(letras(x["w"]) in ("y", "o", "pero") for x in g[1:])  # Mejor que empiecen el grupo.
                pena = 1 + (n == 1) * 1.2 + cuelga * 1.5 + parte * 0.8 + max(0, 0.35 - dice) * 6 + abs(largo(g) - 12) * 0.02
                ops.append((pena + mejor[i + n][0], [g] + mejor[i + n][1]))
            mejor[i] = min(ops, key=lambda o: o[0])
        sale += mejor[0][1]
    lineas = []
    for i, g in enumerate(sale):
        sigue = sale[i + 1][0]["a"] if i + 1 < len(sale) else dura
        fin = sigue if sigue - g[-1]["b"] < 0.6 or i + 1 == len(sale) else g[-1]["b"] + 0.25
        lineas.append((g[0]["a"] if i else 0.0, fin, " ".join(x["w"] for x in g)))
    return lineas


def reloj(s):
    c = int(round(s * 100))
    return f"{c // 360000}:{c // 6000 % 60:02d}:{c // 100 % 60:02d}.{c % 100:02d}"


def medidas_de_libass():
    """Cuánto sube y baja la letra según la tabla que usa libass (OS/2, winAscent y winDescent), en milésimas del cuerpo."""
    b = open(LETRA, "rb").read()
    tablas = {b[12 + 16 * i : 16 + 16 * i]: struct.unpack(">I", b[20 + 16 * i : 24 + 16 * i])[0] for i in range(struct.unpack(">H", b[4:6])[0])}
    cuerpo = struct.unpack(">H", b[tablas[b"head"] + 18 :][:2])[0]
    return [1000 * v / cuerpo for v in struct.unpack(">HH", b[tablas[b"OS/2"] + 74 :][:4])]


def escribir_textos(ruta, plan, lineas, dura, entra, tapa, renglones):
    sube, baja = medidas_de_libass()
    cuerpo = lambda e: e["px"] * (sube + baja) / 1000  # libass mide la letra con su interlineado.
    pos = lambda e, x, base: f"{{\\an2\\pos({x:g},{base + e['px'] * baja / 1000:.1f})}}"
    estilo = lambda n, e, color, sombra: f"Style: {n},Inter Bold,{cuerpo(e):.1f},{color},{color},&H00000000,&H70000000,0,0,0,0,100,100,{e['aire']},0,1,0,{sombra},2,0,0,0,1"
    marcar = lambda t, tinta, base: re.sub(r"\*([^*]+)\*", rf"{{\\c{tinta}}}\1{{\\c{base}}}", t)
    todo = f"{reloj(0)},{reloj(dura)}"
    s = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
         "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
         estilo("Titulo", TITULO, "&H00FFFFFF", 0), estilo("Dicho", SUB, "&H00FFFFFF", 2), estilo("Llamada", LLAMADA, "&H00000000", 0), "",
         "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    for t, base in zip(plan["titulo"], TITULO["bases"]):
        s.append(f"Dialogue: 0,{todo},Titulo,,0,0,0,,{pos(TITULO, 540, base)}{marcar(t, AMARILLO, '&HFFFFFF&')}")
    if entra is not None:
        rato = f"{reloj(entra)},{reloj(dura)}"
        s.append(f"Dialogue: 1,{rato},Llamada,,0,0,0,,{{\\an7\\pos({X},{Y})\\c&HFFFFFF&\\p1}}m 0 0 l {W} 0 {W} {tapa} 0 {tapa}{{\\p0}}")
        for i, t in enumerate(renglones):
            tono = "\\c&H808080&" if plan["llamada"].get("muestra") and i == len(renglones) - 1 else ""
            s.append(f"Dialogue: 2,{rato},Llamada,,0,0,0,,{pos(LLAMADA, 540, Y + LLAMADA['primera'] + i * LLAMADA['linea'])[:-1]}{tono}}}{marcar(t, ROJO, '&H000000&')}")
    for a, b, t in lineas:
        # La coma y el punto del final no se ven, como en la referencia, pero quedan escritos: de aquí sale «Lo que se dice».
        m = re.match(r"(.*?)([.,;:]+)$", t)
        corre = ancho(m[2], SUB) / 2 if m else 0
        s.append(f"Dialogue: 0,{reloj(a)},{reloj(b)},Dicho,,0,0,0,,{pos(SUB, 540 + corre, SUB['base'])}" + (f"{m[1]}{{\\alpha&HFF&}}{m[2]}" if m else t))
    open(ruta, "w", encoding="utf-8").write("\n".join(s) + "\n")


def partir_llamada(ll):
    """En los renglones que hagan falta, tres como mucho, parejos."""
    ws, e = ll["texto"].split(), LLAMADA
    for n in (1, 2, 3):
        def repartir(i, k):
            if k == 1:
                return [[" ".join(ws[i:])]] if ancho(" ".join(ws[i:]), e) <= e["ancho"] else []
            return [[" ".join(ws[i:j])] + r for j in range(i + 1, len(ws)) if ancho(" ".join(ws[i:j]), e) <= e["ancho"] for r in repartir(j, k - 1)]
        if ops := repartir(0, n):
            return min(ops, key=lambda r: max(ancho(x, e) for x in r)) + (["(texto de muestra)"] if ll.get("muestra") else [])
    raise SystemExit("La llamada no entra en tres renglones: acórtala.")


# ---------- El montaje ----------

def armar(ruta_plan, salida, seco):
    plan, base = json.load(open(ruta_plan, encoding="utf-8")), os.path.dirname(os.path.abspath(ruta_plan))
    en = lambda nombre, n: os.path.join(base, f"{nombre}-{n}.{'json' if nombre == 'palabras' else 'mp4'}")
    if len(plan["titulo"]) != 2:
        raise SystemExit("El título va en dos líneas.")
    for t in plan["titulo"]:
        if ancho(t, TITULO) > TITULO["ancho"]:
            raise SystemExit(f"La línea «{t}» es más ancha que el vídeo: acórtala (unas 30 letras como mucho).")
    if "".join(plan["titulo"]).count("*") != 2:
        avisos.append("el título lleva una sola cosa en amarillo, entre asteriscos")
    sonido = {n: niveles(en("fuente", n)) for n in sorted({t["fuente"] for t in plan["tramos"]})}
    camara = {}
    for n in sonido:
        puntas = [v for t in plan["tramos"] if t["fuente"] == n for v in (t["desdeMs"], t["hastaMs"])]
        camara[n] = tomas_y_caras(en("vista", n), max(0, min(puntas) // 40 - 15), max(puntas) // 40 + 25)
    trozos, ws = [], []
    for t in plan["tramos"]:
        n = t["fuente"]
        suyas = palabras_del_tramo(t, json.load(open(en("palabras", n), encoding="utf-8")))
        _, db, cierre = sonido[n]
        cortes, umbral = cortar(t, suyas, db, cierre)
        nuevos = []
        for a, b in cortes:
            f0, f1 = math.floor(a * FPS), math.ceil(b * FPS)
            # Si la cámara cambia a menos de cuatro cuadros, se corta ahí: una toma de dos cuadros se ve como un error. Es silencio.
            f0 = next((c for c in camara[n][0] if abs(c - f0) <= 3 and (not nuevos or c >= f0)), f0)
            f1 = next((c for c in camara[n][0] if f1 - 3 <= c < f1), f1)
            a, b = f0 / FPS if f0 in camara[n][0] else a, min(b, f1 / FPS)
            previo = sum(q["f1"] - q["f0"] for q in trozos + nuevos)
            nuevos.append(dict(fuente=n, a=a, b=b, f0=f0, f1=f1, en=previo, db=(db[int(a * 100)], db[min(len(db) - 1, int(b * 100))]), umbral=umbral))
        trozos += nuevos
        for w in suyas:
            q = min(nuevos, key=lambda q: max(q["a"] - w["b"], w["a"] - q["b"], 0))
            aqui = lambda s: q["en"] / FPS + min(max(s, q["a"]), q["b"]) - q["f0"] / FPS
            ws.append(dict(w=w["w"], a=aqui(w["a"]), b=max(aqui(w["b"]), aqui(w["a"]) + 0.05)))
    cola = round(COLA * FPS)
    total = sum(q["f1"] - q["f0"] for q in trozos) + cola
    dura = total / FPS
    lineas = grupos(ws, dura)
    print(f"{dura:.2f} s, {len(trozos)} pedazos, {len(lineas)} subtítulos")
    for q in trozos:
        print(f"  fuente {q['fuente']} de {q['a']:.2f} a {q['b']:.2f} s, en el clip desde {q['en'] / FPS:.2f}; bordes {q['db'][0]:.0f} y {q['db'][1]:.0f} dB (voz desde {q['umbral']:.0f})")
    print("  " + " | ".join(t for *_, t in lineas))
    if not 15 <= dura <= 60:
        avisos.append(f"dura {dura:.1f} s: este estilo va de 20 a 45")

    os.makedirs(salida, exist_ok=True)
    sal = lambda n: os.path.join(salida, n)
    piezas = []  # Un pedazo por cada toma: se parte donde cambia la cámara.
    for n in sonido:
        cambios, caras, mueve = camara[n]
        for q in [q for q in trozos if q["fuente"] == n]:
            bordes = [q["f0"], *[c for c in cambios if q["f0"] < c < q["f1"]], q["f1"]]
            piezas += [dict(fuente=n, f0=a, f1=b, en=q["en"] + a - q["f0"], caras=caras) for a, b in zip(bordes, bordes[1:])]
    piezas.sort(key=lambda q: q["en"])
    for q in piezas:
        if q["f1"] - q["f0"] < 5:
            avisos.append(f"queda una toma de {q['f1'] - q['f0']} fotogramas en el segundo {q['en'] / FPS:.2f}")
    encuadres(piezas)
    # Se queda quieto en el cuadro menos movido de los últimos cuatro: la mano o la boca a medio camino se ven congeladas.
    ultima, mueve = piezas[-1], camara[piezas[-1]["fuente"]][2]
    quieto = min(range(max(ultima["f0"], ultima["f1"] - 4), ultima["f1"]), key=lambda n: (mueve[n] + mueve.get(n + 1, 0), -n))
    ultima["f1"], congela = quieto + 1, cola + ultima["f1"] - quieto - 1
    corte, tapa, renglones = None, 0, []
    if plan.get("llamada"):
        renglones = partir_llamada(plan["llamada"])
        tapa = 42 + LLAMADA["linea"] * len(renglones)
        # Entra cerca de los cinco segundos del final, con un subtítulo o con un cambio de cámara, que lo disimula. De todas las entradas
        # posibles, la que deja ver mejor la cara.
        camaras = {q["en"] for q in piezas}
        puede = [n for n in camaras | {math.floor(a * FPS) for a, *_ in lineas} if 4 * FPS <= total - n <= 7 * FPS] or [total - round(LLAMADA["dura"] * FPS)]
        cuenta = lambda n: abs((total - n) / FPS - LLAMADA["dura"]) - 0.8 * (n in camaras) + con_llamada(piezas, n, tapa)[1]
        corte = min(sorted(puede), key=cuenta)
        piezas, cuesta = con_llamada(piezas, corte, tapa)
        if cuesta == 9:
            avisos.append("la cara no entra entera debajo de la llamada: acórtala")
        print(f"  la llamada entra en {corte / FPS:.2f} s y se queda {(total - corte) / FPS:.2f}" + (" (con un cambio de cámara)" if corte in camaras else ""))
    for q in piezas:
        print(f"  toma {q['en'] / FPS:6.2f} s  {'sin cara' if q['cara'] is None else 'plano medio' if q['medio'] else 'primer plano'}  recorte " + " ".join(f"{v:.3f}" for v in q["recorte"]) + (" (sigue la cara)" if q.get("sigue") else ""))
    for a in avisos:
        print("  AVISO:", a)
    if seco:
        return

    escribir_textos(sal("textos.ass"), plan, lineas, dura, None if corte is None else corte / FPS, tapa, renglones)
    json.dump(dict(cortes=[dict(fuente=q["fuente"], desdeMs=q["f0"] * 40, hastaMs=q["f1"] * 40) for q in trozos], llamadaMs=None if corte is None else corte * 40, avisos=avisos), open(sal("cortes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    fondo(sal("fondo.png"))

    # La voz: la imagen se corta por cuadro y el sonido en el punto exacto, con 6 ms de rampa. Lo que falta del cuadro es silencio.
    pista = []
    for q in trozos:
        x = sonido[q["fuente"]][0][q["f0"] * SR // FPS : q["f1"] * SR // FPS].copy()
        r = np.linspace(0, 1, SR * 6 // 1000, dtype=np.float32)
        ini, fin = max(0, int(q["a"] * SR) - q["f0"] * SR // FPS), min(len(x), int(q["b"] * SR) - q["f0"] * SR // FPS)
        x[:ini] = 0
        x[fin:] = 0
        x[ini : ini + len(r)] *= r
        x[fin - len(r) : fin] *= r[::-1]
        pista.append(x)
    np.concatenate([*pista, np.zeros(cola * SR // FPS, np.float32)]).tofile(sal("voz.f32"))
    crudo = ["-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", sal("voz.f32")]
    lufs = lambda *e: float(re.findall(r"I:\s+(-?[\d.]+) LUFS", correr("ffmpeg", "-nostdin", "-hide_banner", "-nostats", *e, "-af", "ebur128", "-f", "null", "-").stderr.decode())[-1])
    sube = -14 - lufs(*crudo)
    for _ in range(4):  # El limitador se come un poco del nivel: se corrige midiendo.
        correr("ffmpeg", "-nostdin", "-v", "error", "-y", *crudo, "-af", f"volume={sube:.2f}dB,aresample=192000,alimiter=limit=0.82:level=false:attack=2:release=60,aresample={SR},aformat=channel_layouts=stereo", "-c:a", "pcm_s24le", sal("voz.wav"))
        if abs((falta := -14 - lufs("-i", sal("voz.wav")))) < 0.2:
            break
        sube += falta

    # La imagen: cada toma se recorta del original una sola vez y va a su lugar sobre el fondo.
    ent, fc, antes, despues = [], [], [], []
    for i, q in enumerate(piezas):
        x, y, a, h = q["recorte"]
        abajo = corte is not None and q["en"] >= corte
        alto = H - tapa if abajo else H
        n = q["f1"] - q["f0"]
        ye = f"{y:.5f}"
        if q.get("sigue"):  # Una recta entre cada dos puntos.
            ye = f"{q['sigue'][-1][1]:.5f}"
            for (n0, y0), (n1, y1) in reversed(list(zip(q["sigue"], q["sigue"][1:]))):
                ye = f"if(lt(n,{n1}),{y0:.5f}+({y1 - y0:.6f})*(n-{n0})/{n1 - n0},{ye})"
        ent += ["-ss", f"{max(0, (q['f0'] - 0.5) / FPS):.3f}", "-t", f"{(n + 3) / FPS:.3f}", "-i", en("fuente", q["fuente"])]
        final = f",tpad=stop_mode=clone:stop={congela}" if i == len(piezas) - 1 else ""
        fc.append(f"[{i}:v]fps={FPS},trim=end_frame={n},setpts=PTS-STARTPTS,crop=w=iw*{a:.5f}:h=ih*{h:.5f}:x=iw*{x:.5f}:y='ih*({ye})',scale={W}:{alto}:flags=lanczos,setsar=1,format=yuv444p{final}[p{i}]")
        (despues if abajo else antes).append(f"[p{i}]")
    k = len(piezas)
    ent += ["-loop", "1", "-framerate", str(FPS), "-t", f"{dura + 1:.3f}", "-i", sal("fondo.png"), "-i", sal("voz.wav")]
    previo = f"[{k}:v]format=yuv444p[f0]"
    fc.append(previo)
    n = 0
    for lista, y, desde in ((antes, Y, 0), (despues, Y + tapa, corte or 0)):
        if lista:
            fc.append("".join(lista) + f"concat=n={len(lista)}:v=1:a=0,setpts=(N+{desde})/{FPS}/TB[v{n}]")
            fc.append(f"[f{n}][v{n}]overlay={X}:{y}:eof_action=pass:format=yuv444[f{n + 1}]")
            n += 1
    correr("ffmpeg", "-nostdin", "-v", "error", "-y", *ent, "-filter_complex", ";".join(fc) + f";[f{n}]format=yuv420p[v]", "-map", "[v]", "-map", f"{k + 1}:a", "-frames:v", str(total), "-t", f"{dura:.3f}",
           "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", sal("limpio.mp4"))
    for basura in ("voz.f32", "voz.wav", "fondo.png"):
        os.remove(sal(basura))
    montar(salida, dict(gancho=False, dibujos=False, marco=[X, Y, X + W, Y + H], fondo=40, textoFuera=True))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--seco"]
    if len(args) != 1:
        raise SystemExit(__doc__)
    armar(os.path.join(args[0], "plan.json"), os.path.join(args[0], "salida"), "--seco" in sys.argv)
