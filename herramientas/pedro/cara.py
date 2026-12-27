"""Pone el texto de un clip y comprueba, en todos los fotogramas, que no toque la cara.

  node kit.mjs cara VISTA                                 hasta dónde baja la barbilla en cada toma, y qué recorte le deja sitio al subtítulo
  node kit.mjs cara LIMPIO TEXTOS.ass CLIP EXIGE.json [DIBUJOS]   monta CLIP con el vídeo limpio, la capa de dibujos y los textos, y lo comprueba
  node kit.mjs cara --donde IMAGEN…                       en qué parte del ancho está la cara de cada imagen, de 0 a 1, o null

La comprobación escribe `control.json`, al lado del clip: los `problemas` y lo `dicho`, que sale del mismo archivo que se ve en
pantalla. Si algo toca la cara, deja el peor fotograma en `control-cara.jpg`. No usa internet y nunca tiene el vídeo entero en memoria.

EXIGE dice qué pide el estilo: el texto va abajo, cerca de y = 1500, o dentro del `marco` (x0, y0, x1, y1), que es lo único que se ve
sobre negro; y si admite `dibujos`. Sin dibujos ni marco, la imagen llena la pantalla. Es el `exige` de su estilo.json. Los
programas le añaden qué ratos son solo de `papel`, dónde está el `rotulo` y en qué segundo empieza la `tarjeta` de cierre: desde ahí el marco
no cuenta, y la cara sigue contando.
"""
import json, os, re, shutil, subprocess, sys, tempfile
from comun import LETRAS
import cv2
import mediapipe as mp
import numpy as np

ALTO = 960  # Se mide a la mitad del clip.
MARGEN = 24  # Entre el texto y la cara, en píxeles del clip.
ABAJO = (1430, 1520)  # Dónde termina el subtítulo. Más abajo lo tapa Instagram.
LIBRE = (72, 262, 1008, 1510)  # Lo que Instagram no tapa, para los dibujos.
SITIO = 1390  # Con la barbilla hasta aquí, entra un renglón debajo.
CEJAS = [70, 63, 105, 66, 107, 336, 296, 334, 293, 300]  # Puntos de la malla de MediaPipe.
OJOS_Y_BOCA = [33, 263, 17, 61, 291]  # Las puntas de los ojos, el labio de abajo y las de la boca.
TECHO = 160  # Con las cejas más arriba que esto, los ojos quedan casi afuera del cuadro. En los clips que se ven bien no pasan de 189.
PISA = 0.04  # Qué parte del lugar de un texto puede tener trazos de Pedro debajo: menos es rozar una raya.
TRAZO = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))
MEMORIA_S = 1.0  # Cuánto vale la última cara vista cuando la medición la pierde: una mano, la cabeza muy baja.

EN = None  # La carpeta del clip: ahí se ejecuta FFmpeg, con rutas cortas, porque dentro de un filtro una ruta de Windows no se entiende.

seg = lambda t: f"{t:.2f}".rstrip("0").rstrip(".")


def sondear(video):
    salida = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "json", video],
        capture_output=True, encoding="utf-8", check=True).stdout
    v = json.loads(salida)["streams"][0]
    return v["width"], v["height"], v["r_frame_rate"]


def cuadros(entrada, filtro, ancho, canales):
    formato = {1: "gray", 3: "rgb24"}[canales]
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", *entrada, "-vf", filtro, "-f", "rawvideo", "-pix_fmt", formato, "-"], stdout=subprocess.PIPE, cwd=EN)
    while len(crudo := p.stdout.read(ancho * ALTO * canales)) == ancho * ALTO * canales:
        yield np.frombuffer(crudo, np.uint8).reshape((ALTO, ancho, canales) if canales > 1 else (ALTO, ancho))
    if p.wait() != 0:
        raise SystemExit("ffmpeg no pudo leer el vídeo")


def mirar(video, marco=None, fondo=12):
    """Una pasada: el contorno de la cara en cada cuadro, las tomas, lo negro que sobra o falta y cuánto queda quieto el arranque."""
    w, h, fps_texto = sondear(video)
    ancho = round(w * ALTO / h / 2) * 2
    a, b = fps_texto.split("/")
    fps = int(a) / int(b)
    malla = mp.solutions.face_mesh.FaceMesh(max_num_faces=1, min_detection_confidence=0.4, min_tracking_confidence=0.4)
    caras, cejas, cortadas, tomas, negras, previo, quietos = [], [], [], [], [], None, 0
    for n, f in enumerate(cuadros(["-i", video], f"fps={fps_texto},scale={ancho}:{ALTO}", ancho, 3)):
        # Con marco, la toma cambia dentro del marco: en todo el cuadro ese cambio se diluye.
        x0, y0, x1, y1 = (round(v / 2) for v in marco) if marco else (0, 0, ancho, ALTO)
        chico = cv2.resize(f[y0:y1, x0:x1], (64, 36)).astype(np.int16)
        quietos += previo is not None and quietos == n - 1 and np.array_equal(chico, previo)
        if previo is None or np.abs(chico - previo).mean() > 18:
            tomas.append([n, n])
            malla.reset()
        previo = chico
        tomas[-1][1] = n + 1
        r = malla.process(f)
        puntos = r.multi_face_landmarks and np.array([(p.x * ancho, p.y * ALTO) for p in r.multi_face_landmarks[0].landmark], np.float32)
        caras.append(cv2.convexHull(puntos)[:, 0] if puntos is not None and len(puntos) else None)
        cejas.append(puntos[CEJAS, 1].min() if caras[-1] is not None else None)
        x, y = puntos[OJOS_Y_BOCA].T if caras[-1] is not None else (np.zeros(1), np.zeros(1))
        cortadas.append(caras[-1] is not None and bool(cejas[-1] < TECHO / 2 or x.min() < 0 or x.max() > ancho or y.max() > ALTO))
        if marco:
            negras.append(max(f[: y0 - 2].max(), f[y1 + 2 :].max(), f[:, : x0 - 2].max(), f[:, x1 + 2 :].max()) > fondo)
            continue
        # La camiseta negra de Pedro da 12; una franja, 0.
        filas, columnas = f.max(axis=(1, 2)) <= 3, f.max(axis=(0, 2)) <= 3
        # Un cuadro negro entero es un fundido, no una franja.
        bordes = [0 if x.all() else int(np.argmin(x)) for x in (filas, filas[::-1], columnas, columnas[::-1])]
        # A un lado solo puede haber una puerta oscura: ahí cuenta si está en los dos.
        negras.append(max(bordes[0], bordes[1], min(bordes[2:])) >= 20)
    if not caras:
        raise SystemExit("el vídeo no tiene fotogramas")
    return dict(caras=caras, cejas=cejas, cortadas=cortadas, tomas=tomas, negras=negras, quietos=quietos, fps=fps, fps_texto=fps_texto, ancho=ancho, escala=h / ALTO, alto=h)


def completar(m):
    """Donde se perdió la cara, vale la de antes y la de después dentro de la misma toma."""
    tope = round(MEMORIA_S * m["fps"])
    llenas = list(m["caras"])
    for desde, hasta in m["tomas"]:
        for i in range(desde, hasta):
            if m["caras"][i] is not None:
                continue
            antes = next((m["caras"][j] for j in range(i - 1, max(desde, i - tope) - 1, -1) if m["caras"][j] is not None), None)
            luego = next((m["caras"][j] for j in range(i + 1, min(hasta, i + tope + 1)) if m["caras"][j] is not None), None)
            cerca = [c for c in (antes, luego) if c is not None]
            if cerca:
                llenas[i] = cv2.convexHull(np.concatenate(cerca))[:, 0]
    return llenas


def medir(video):
    m = mirar(video)
    fuente = os.path.join(os.path.dirname(video), os.path.basename(video).replace("vista-", "fuente-"))
    h = sondear(fuente if os.path.exists(fuente) else video)[1]
    e, fps = h / ALTO, m["fps"]
    vistas = lambda desde, hasta: [i for i in range(desde, hasta) if m["caras"][i] is not None]

    def lugar(cuales):
        barbilla = max(m["caras"][i][:, 1].max() for i in cuales) * e
        cejas = min(m["cejas"][i] for i in cuales) * e
        x = min(m["caras"][i][:, 0].min() for i in cuales) * e, max(m["caras"][i][:, 0].max() for i in cuales) * e
        # Un recorte de alto R pegado abajo deja la barbilla en 1920 - (h - barbilla) * 1920 / R.
        recorte = min(h, int((h - barbilla) * 1920 / (1920 - SITIO)) // 2 * 2)
        return f"barbilla y={barbilla:.0f} ({100 * barbilla / h:.0f} %), cejas y={cejas:.0f}, cara de x={x[0]:.0f} a {x[1]:.0f}", recorte, recorte >= h / 2 and cejas >= h - recorte + TECHO * recorte / 1920

    print(f"{fuente}: {h} px de alto. El recorte va pegado abajo, y su alto es el máximo que deja entrar un renglón debajo de la barbilla.")
    for desde, hasta in m["tomas"]:
        nombre = f"Toma de {seg(desde / fps)} a {seg(hasta / fps)} s"
        if not (todas := vistas(desde, hasta)):
            print(f"{nombre}: sin cara")
            continue
        donde, recorte, entra = lugar(todas)
        if entra:
            print(f"{nombre}: {donde}. Entra con " + ("todo el alto" if recorte == h else f"un recorte de {recorte}"))
            continue
        print(f"{nombre}: {donde}. Un solo encuadre no basta. Por medio segundo:")
        medio = round(fps / 2)
        for i in range(desde, hasta, medio):
            if cuales := vistas(i, min(i + medio, hasta)):
                donde, recorte, entra = lugar(cuales)
                print(f"  {i / fps:5.1f} s  {donde}  " + (f"recorte {recorte}" if entra else "NO ENTRA: sin texto"))


def leer_dicho(ruta):
    """Lo que está en estilo `Dicho`, en orden y sin las marcas de ASS. Un `Comment` es lo que se dice mientras lo muestra un dibujo."""
    dicho, campos, eventos = [], None, False
    for linea in open(ruta, encoding="utf-8-sig"):
        linea = linea.strip()
        if linea.startswith("["):
            eventos = linea.lower() == "[events]"
        elif eventos and linea.startswith("Format:"):
            campos = [c.strip() for c in linea[7:].split(",")]
        elif eventos and campos and linea.startswith(("Dialogue:", "Comment:")):
            tipo, resto = linea.split(":", 1)
            d = dict(zip(campos, resto.split(",", len(campos) - 1)))
            texto = re.sub(r"\s+", " ", re.sub(r"\\[Nnh]", " ", re.sub(r"\{[^}]*\}", "", d["Text"]))).strip()
            ms = [round(sum(float(x) * k for x, k in zip(d[c].strip().split(":"), (3600, 60, 1))) * 1000) for c in ("Start", "End")]
            if d["Style"].strip().lstrip("*") == "Dicho" and texto:
                dicho.append(dict(texto=texto, inicioMs=ms[0], finMs=ms[1], enDibujo=tipo == "Comment"))
    return sorted(dicho, key=lambda x: x["inicioMs"])


def tramos(cuadros_malos, fps):
    """Cuadros sueltos, juntos en tramos: «3.2 a 4 s»."""
    grupos = []
    for i in cuadros_malos:
        if grupos and i - grupos[-1][1] <= fps / 2:
            grupos[-1][1] = i
        else:
            grupos.append([i, i])
    return [(seg(a / fps), seg((b + 1) / fps)) for a, b in grupos]


def pisa_lo_escrito(texto, imagen):
    """Si algún bloque de texto cae sobre trazos de rotulador. La mano y el rotulador son más anchos que un trazo y no cuentan."""
    filas = np.flatnonzero(texto.any(axis=1))
    trazos = cv2.morphologyEx(imagen, cv2.MORPH_BLACKHAT, TRAZO) > 40
    for bloque in np.split(filas, np.flatnonzero(np.diff(filas) > 12) + 1):
        franja = slice(bloque[0], bloque[-1] + 1)
        lugar = cv2.dilate(texto[franja].astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
        if (lugar & trazos[franja]).sum() > PISA * lugar.sum():
            return True
    return False


def controlar(limpio, textos, clip, estilo, dibujos=None):
    global EN
    problemas = []
    # Todo tiene que estar en la carpeta del clip. Las letras se dejan un rato ahí, para poder nombrarlas sin su ruta entera.
    EN = os.path.dirname(os.path.abspath(limpio))
    otros = [x for x in (textos, clip, dibujos) if x and os.path.dirname(os.path.abspath(x)) != EN]
    if otros:
        raise SystemExit("el vídeo limpio, los textos, los dibujos y el clip van en la misma carpeta: " + ", ".join(otros))
    estilo = json.load(open(estilo, encoding="utf-8"))
    estilo = estilo.get("exige", estilo)
    limpio, textos, clip, dibujos = (x and os.path.basename(x) for x in (limpio, textos, clip, dibujos))
    for nombre in filter(None, (textos, dibujos)):
        if re.search(r"[^\w.-]", nombre, re.A):
            raise SystemExit("los nombres de los archivos llevan solo letras sin tilde, números, puntos y guiones")
    letras = tempfile.mkdtemp(prefix="letras-", dir=EN)
    try:
        for f in LETRAS.glob("*.ttf"):
            shutil.copyfile(f, os.path.join(letras, f.name))
        _controlar(limpio, textos, clip, estilo, dibujos, os.path.basename(letras), problemas)
    finally:
        shutil.rmtree(letras, ignore_errors=True)


def _controlar(limpio, textos, clip, estilo, dibujos, letras, problemas):
    en = lambda x: os.path.join(EN, x)
    marco = estilo.get("marco")
    # Entre qué alturas puede terminar el texto. Un estilo puede traer las suyas.
    arriba, abajo = estilo.get("altura", ABAJO)
    cabeza = open(en(textos), encoding="utf-8-sig").read()
    if not all(re.search(rf"^PlayRes{eje}:\s*{n}\s*$", cabeza, re.M) for eje, n in (("X", 1080), ("Y", 1920))):
        problemas.append("los textos tienen que llevar PlayResX: 1080 y PlayResY: 1920")
    dicho = leer_dicho(en(textos))
    en_pantalla = [d for d in dicho if not d["enDibujo"]]
    for a, b in zip(en_pantalla, en_pantalla[1:]):
        if b["inicioMs"] < a["finMs"] - 20:
            problemas.append(f"los subtítulos «{a['texto']}» y «{b['texto']}» se pisan en el segundo {seg(b['inicioMs'] / 1000)}")
    ponerlos = f"ass={textos}:fontsdir={letras}"
    capas = ["-i", limpio, *(["-i", dibujos] if dibujos else [])]
    filtro = f"[0:v][1:v]overlay=eof_action=pass:format=auto,{ponerlos}[v]" if dibujos else f"[0:v]{ponerlos}[v]"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *capas, "-filter_complex", filtro, "-map", "[v]", "-map", "0:a:0", "-c:v", "libx264", "-preset", "fast",
                    "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", clip], check=True, cwd=EN)
    m = mirar(en(limpio), marco, estilo.get("fondo", 12))
    fps, ancho, total = m["fps"], m["ancho"], len(m["caras"])
    if m["quietos"] >= 4:
        problemas.append(f"la imagen está congelada los primeros {seg((m['quietos'] + 1) / fps)} s")
    cierre = round(estilo["tarjeta"] * fps) if "tarjeta" in estilo else total  # El fotograma donde empieza la tarjeta de cierre.
    for a, b in estilo.get("papel", []):  # Una mano iluminada a veces parece una cara. Si el estilo sabe que ahí solo hay papel, no lo es.
        for i in range(round(a * fps), min(total, round(b * fps))):
            m["caras"][i], m["cejas"][i], m["cortadas"][i] = None, None, False
    caras = completar(m)
    margen = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (MARGEN + 1, MARGEN + 1))  # De radio, la mitad del margen: se mide a la mitad.
    tocan, peor, muy_abajo, muy_arriba, afuera, dibujado, tapan, escrito = [], (0, None, None), [], [], [], [], [], []
    # El texto solo, sobre gris: todo lo que no es gris es texto, con su borde y su fondo.
    solo = ["-f", "lavfi", "-i", f"color=c=0x808080:s={ancho}x{ALTO}:r={m['fps_texto']}"]
    capa = cuadros(["-i", dibujos], f"fps={m['fps_texto']},format=rgba,alphaextract,scale={ancho}:{ALTO}", ancho, 1) if dibujos else iter(())
    nada = np.zeros((ALTO, ancho), bool)
    # Una toma sin ninguna cara es la pizarra: ahí el subtítulo puede ir más arriba, y lo que no puede es tapar lo escrito.
    pizarra = {i for a, b in m["tomas"] if not marco and all(c is None for c in m["caras"][a:b]) for i in range(a, b)}
    grises = cuadros(["-i", limpio], f"fps={m['fps_texto']},scale={ancho}:{ALTO}", ancho, 1) if pizarra else iter(())
    for i, t in enumerate(cuadros([*solo, "-frames:v", str(total)], ponerlos, ancho, 1)):
        fuerza = np.abs(t.astype(np.int16) - int(np.median(t)))
        texto = fuerza > 12
        imagen = next(grises, None)
        if i in pizarra and imagen is not None and texto.any() and pisa_lo_escrito(texto, imagen):
            escrito.append(i)
        dibujo = next(capa, None)
        dibujo = nada if dibujo is None else dibujo > 30
        ahora = [d for d in dicho if d["inicioMs"] <= i * 1000 / fps < d["finMs"] - 40]
        if dibujo.any():
            dibujado.append(i)
            filas, columnas = np.flatnonzero(dibujo.any(axis=1)), np.flatnonzero(dibujo.any(axis=0))
            if columnas[0] * 2 < LIBRE[0] or filas[0] * 2 < LIBRE[1] or columnas[-1] * 2 > LIBRE[2] or filas[-1] * 2 > LIBRE[3]:
                afuera.append(i)
            if (dibujo & texto).any():
                tapan.append(i)
        if texto.any():
            filas, columnas = np.flatnonzero(texto.any(axis=1)), np.flatnonzero(texto.any(axis=0))
            # Una palabra que entra subiendo cuenta para la altura cuando ya se lee: desde la mitad de su opacidad.
            legible = np.flatnonzero((fuerza > 64).any(axis=1)) if "altura" in estilo else filas
            ultima = (legible[-1] + 1) * 2 if len(legible) else None
            if marco:
                x0, y0, x1, y1 = LIBRE if estilo.get("textoFuera") or i >= cierre else marco
                resto = texto.copy()
                if "rotulo" in estilo:  # El rótulo de serie va fuera del marco a propósito.
                    rx0, ry0, rx1, ry1 = (round(v / 2) for v in estilo["rotulo"])
                    resto[ry0:ry1, rx0:rx1] = False
                filas, columnas = np.flatnonzero(resto.any(axis=1)), np.flatnonzero(resto.any(axis=0))
                if len(filas) and (columnas[0] * 2 < x0 or filas[0] * 2 < y0 or columnas[-1] * 2 > x1 or (filas[-1] + 1) * 2 > y1):
                    afuera.append(i)
            elif ultima is None:
                pass
            elif ultima > abajo:
                muy_abajo.append((i, ultima))
            elif ultima < arriba and i not in pizarra and any(not d["enDibujo"] for d in ahora):
                muy_arriba.append((i, ultima))
        if caras[i] is not None and (texto.any() or dibujo.any()):
            cara = np.zeros((ALTO, ancho), np.uint8)
            cv2.fillConvexPoly(cara, np.round(caras[i]).astype(np.int32), 1)
            pisa = int(((texto | dibujo) & (cv2.dilate(cara, margen) > 0)).sum())
            if pisa:
                tocan.append(i)
                if pisa > peor[0]:
                    peor = (pisa, i, caras[i])
    donde = lambda cuales: ", ".join(f"{a} a {b} s" for a, b in tramos(cuales, fps))
    if tocan:
        _, i, c = peor
        arreglo = "Cambia de lado el texto o el recorte" if marco else "Se arregla con el encuadre, no subiendo el texto"
        problemas.append(f"algo escrito o dibujado toca la cara, o queda a menos de {MARGEN} px, en {len(tocan)} fotogramas: {donde(tocan)}. El peor es el segundo "
                         f"{seg(i / fps)}, con la barbilla en y={c[:, 1].max() * 2:.0f} (control-cara.jpg). {arreglo}")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{i / fps:.3f}", "-i", clip, "-frames:v", "1", "-vf", "scale=540:-2", "control-cara.jpg"], check=True, cwd=EN)
    for lista, que in ((muy_abajo, "baja de"), (muy_arriba, "termina antes de")):
        if lista:
            i, y = (max if lista is muy_abajo else min)(lista, key=lambda x: x[1])
            problemas.append(f"el texto {que} y={abajo if lista is muy_abajo else arriba}: en el segundo {seg(i / fps)} su borde de abajo está en y={y}" + ("" if "altura" in estilo else ", y va cerca de 1500"))
    cortadas = [] if marco else [t for t in tramos([i for i, x in enumerate(m["cortadas"]) if x], fps) if round(float(t[1]) - float(t[0]), 2) >= 0.1]
    if cortadas:
        problemas.append(f"los ojos o la boca quedan fuera del cuadro, o casi: {', '.join(f'{a} a {b} s' for a, b in cortadas)}. Las cejas van de y={TECHO} para abajo. "
                         "Abre el encuadre, y si así el subtítulo no entra, esos fotogramas van sin texto")
    if afuera:
        problemas.append(f"algo se sale del {'marco' if marco else 'lugar que Instagram no tapa (x de 80 a 1000, y de 270 a 1500)'}: {donde(afuera)}")
    largos = [t for t in tramos(escrito, fps) if float(t[1]) - float(t[0]) >= 0.4]
    if largos:
        problemas.append(f"un texto tapa lo que Pedro escribió en el papel: {', '.join(f'{a} a {b} s' for a, b in largos)}. Pásalo a una franja libre del papel, o mueve el encuadre")
    if tapan:
        problemas.append(f"el dibujo y el texto se pisan: {donde(tapan)}")
    # Lo que se oye sin subtítulo tiene que estar en el dibujo.
    for d in dicho:
        if d["enDibujo"] and not any(d["inicioMs"] - 200 <= i * 1000 / fps <= d["finMs"] + 200 for i in dibujado):
            problemas.append(f"«{d['texto']}» está como dicho en un dibujo, pero en el segundo {seg(d['inicioMs'] / 1000)} no hay ninguno")
    if dibujos and not estilo["dibujos"] and dibujado and dibujado[0] < cierre:
        problemas.append("este estilo no lleva dibujos ni palabras grandes")
    negras = [t for t in tramos([i for i, x in enumerate(m["negras"]) if x and i < cierre], fps) if float(t[1]) - float(t[0]) >= 0.2]
    problemas += [f"hay imagen fuera del marco de {a} a {b} s" if marco else f"franja negra de {a} a {b} s" for a, b in negras]
    json.dump(dict(problemas=problemas, dicho=[{k: d[k] for k in ("texto", "inicioMs", "finMs")} for d in dicho]), open(en("control.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    vistas = sum(c is not None for c in m["caras"])
    print(f"{clip}: {total} fotogramas, cara medida en {vistas}, {len(en_pantalla)} subtítulos, dibujo en {len(dibujado)} fotogramas")
    for x in problemas:
        print(f"MAL  {x}")
    print("BIEN" if not problemas else f"{len(problemas)} problemas")
    if problemas:
        sys.exit(2)


def donde_esta(imagenes):
    """La más grande, si hay varias: es la de quien habla. En un plano abierto la malla no la encuentra, y ahí vale el detector de lejos."""
    malla = mp.solutions.face_mesh.FaceMesh(static_image_mode=True, max_num_faces=4, min_detection_confidence=0.4)
    lejos = mp.solutions.face_detection.FaceDetection(model_selection=1, min_detection_confidence=0.5)
    salen = []
    for ruta in imagenes:
        f = cv2.cvtColor(cv2.imread(ruta), cv2.COLOR_BGR2RGB)
        xs = [[p.x for p in cara.landmark] for cara in malla.process(f).multi_face_landmarks or []]
        lados = [(min(x), max(x)) for x in xs]
        if not lados:
            cajas = [d.location_data.relative_bounding_box for d in lejos.process(f).detections or []]
            lados = [(c.xmin, c.xmin + c.width) for c in cajas]
        a, b = max(lados, key=lambda l: l[1] - l[0], default=(None, None))
        salen.append(None if a is None else round(min(1.0, max(0.0, (a + b) / 2)), 3))
    print(json.dumps(salen))


if sys.argv[1:2] == ["--donde"] and len(sys.argv) > 2:
    donde_esta(sys.argv[2:])
elif len(sys.argv) == 2:
    medir(sys.argv[1])
elif len(sys.argv) in (5, 6):
    controlar(*sys.argv[1:])
else:
    raise SystemExit(__doc__)
