"""Junta las capas de un clip y dice dónde está la cara.

  node kit.mjs cara VISTA                             en cada toma y cada medio segundo, dónde están la barbilla, las cejas y los lados de la cara
  node kit.mjs cara LIMPIO TEXTOS.ass CLIP [DIBUJOS]  arma CLIP con el video limpio, la capa de dibujos y los textos, y lleva el sonido a −14 LUFS
  node kit.mjs cara --donde IMAGEN…                   en qué parte del ancho está la cara de cada imagen, de 0 a 1, o null

Al juntar deja en `dicho.json` lo que está en estilo `Dicho`, que sale del mismo archivo que se ve en pantalla. Para
juntar se corre en la carpeta donde están las capas.
"""
import json, os, re, shutil, subprocess, sys, tempfile

os.environ.update(GLOG_minloglevel="3", TF_CPP_MIN_LOG_LEVEL="3", MPLCONFIGDIR=tempfile.gettempdir())
from comun import LETRAS
import cv2
import mediapipe as mp
import numpy as np

ALTO = 960  # Se mide a la mitad del clip.
CEJAS = [70, 63, 105, 66, 107, 336, 296, 334, 293, 300]  # Puntos de la malla de MediaPipe.

seg = lambda t: f"{t:.2f}".rstrip("0").rstrip(".")


def sondear(video):
    salida = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "json", video],
        capture_output=True, encoding="utf-8", errors="ignore", check=True).stdout
    v = json.loads(salida)["streams"][0]
    return v["width"], v["height"], v["r_frame_rate"]


def cuadros(video, fps, ancho):
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", video, "-vf", f"fps={fps},scale={ancho}:{ALTO}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while len(crudo := p.stdout.read(ancho * ALTO * 3)) == ancho * ALTO * 3:
        yield np.frombuffer(crudo, np.uint8).reshape((ALTO, ancho, 3))
    if p.wait() != 0:
        raise SystemExit("ffmpeg no pudo leer el video")


def medir(video):
    """Las medidas van en píxeles de la fuente, la grande: de ahí se recorta."""
    w, h, fps_texto = sondear(video)
    ancho = round(w * ALTO / h / 2) * 2
    a, b = fps_texto.split("/")
    fps = int(a) / int(b)
    malla = mp.solutions.face_mesh.FaceMesh(max_num_faces=1, min_detection_confidence=0.4, min_tracking_confidence=0.4)
    caras, tomas, previo = [], [], None
    for n, f in enumerate(cuadros(video, fps_texto, ancho)):
        chico = cv2.resize(f, (64, 36)).astype(np.int16)
        if previo is None or np.abs(chico - previo).mean() > 18:
            tomas.append([n, n])
            malla.reset()
        previo = chico
        tomas[-1][1] = n + 1
        r = malla.process(f)
        puntos = np.array([(p.x * ancho, p.y * ALTO) for p in r.multi_face_landmarks[0].landmark], np.float32) if r.multi_face_landmarks else None
        caras.append((puntos[:, 1].max(), puntos[CEJAS, 1].min(), puntos[:, 0].min(), puntos[:, 0].max()) if puntos is not None else None)
    if not caras:
        raise SystemExit("el video no tiene cuadros")
    fuente = os.path.join(os.path.dirname(video), os.path.basename(video).replace("vista-", "fuente-"))
    fuente = fuente if os.path.exists(fuente) else video
    ancho_real, alto = sondear(fuente)[:2]
    e = alto / ALTO

    def lugar(desde, hasta):
        vistas = [c for c in caras[desde:hasta] if c]
        if not vistas:
            return "sin cara"
        barbilla, cejas, izquierda, derecha = (junta(c[i] for c in vistas) * e for i, junta in enumerate((max, min, min, max)))
        return f"barbilla y={barbilla:.0f} ({100 * barbilla / alto:.0f} %), cejas y={cejas:.0f}, cara de x={izquierda:.0f} a {derecha:.0f}"

    print(f"{fuente}: {ancho_real} x {alto} px.")
    medio = round(fps / 2)
    for desde, hasta in tomas:
        print(f"Toma de {seg(desde / fps)} a {seg(hasta / fps)} s: {lugar(desde, hasta)}")
        for i in range(desde, hasta, medio):
            print(f"  {i / fps:5.1f} s  {lugar(i, min(i + medio, hasta))}")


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
            d = dict(zip(campos, linea.split(":", 1)[1].split(",", len(campos) - 1)))
            texto = re.sub(r"\s+", " ", re.sub(r"\\[Nnh]", " ", re.sub(r"\{[^}]*\}", "", d["Text"]))).strip()
            ms = [round(sum(float(x) * k for x, k in zip(d[c].strip().split(":"), (3600, 60, 1))) * 1000) for c in ("Start", "End")]
            if d["Style"].strip().lstrip("*") == "Dicho" and texto:
                dicho.append(dict(texto=texto, inicioMs=ms[0], finMs=ms[1]))
    return sorted(dicho, key=lambda x: x["inicioMs"])


def sonido(limpio):
    """El sonido va a −14 LUFS, que es a lo que lo llevan las redes. Si ya está ahí, o no se oye nada, queda como vino."""
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-i", limpio, "-map", "0:a:0", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, encoding="utf-8", errors="ignore")
    if r.returncode:
        raise SystemExit(r.stderr[-600:])
    m = json.loads(r.stderr[r.stderr.rindex("{") : r.stderr.rindex("}") + 1])
    if m["input_i"] == "-inf" or abs(float(m["input_i"]) + 14) < 0.5:
        return ["-c:a", "copy"]
    # Al ajustarlo agrega un silencio al final: sin cortarlo, el clip terminaría con la imagen quieta.
    dura = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=duration", "-of", "csv=p=0", limpio], capture_output=True, encoding="utf-8", errors="ignore", check=True).stdout.strip()
    medido = f"measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}"
    return ["-af", f"loudnorm=I=-14:TP=-1.5:LRA=11:{medido}:linear=true,aresample=48000,atrim=end={dura}", "-c:a", "aac", "-b:a", "256k"]


def juntar(limpio, textos, clip, dibujos=None):
    for nombre in filter(None, (textos, dibujos)):
        if re.search(r"[^\w.-]", nombre):
            raise SystemExit(f"«{nombre}»: los nombres de los archivos llevan solo letras, números, puntos y guiones, sin carpeta")
    # Dentro de un filtro, una ruta de Windows no se entiende: las letras se dejan un rato al lado.
    letras = tempfile.mkdtemp(prefix="letras-", dir=".")
    try:
        for f in LETRAS.glob("*.ttf"):
            shutil.copyfile(f, os.path.join(letras, f.name))
        _juntar(limpio, textos, clip, dibujos, f"ass={textos}:fontsdir={os.path.basename(letras)}")
    finally:
        shutil.rmtree(letras, ignore_errors=True)


def _juntar(limpio, textos, clip, dibujos, ponerlos):
    capas = ["-i", limpio, *(["-i", dibujos] if dibujos else [])]
    # Con `format=auto` FFmpeg pasa el vídeo entero a RGB y lo trae de vuelta: pierde tres niveles en las sombras. Así se convierte solo la capa.
    capa = "[1:v]scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuva420p[d]"
    filtro = f"{capa};[0:v][d]overlay=eof_action=pass:format=yuv420,{ponerlos}[v]" if dibujos else f"[0:v]{ponerlos}[v]"
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *capas, "-filter_complex", filtro, "-map", "[v]", "-map", "0:a:0", "-c:v", "libx264", "-preset", "fast",
                        "-crf", "17", "-pix_fmt", "yuv420p", *sonido(limpio), "-movflags", "+faststart", clip], capture_output=True, encoding="utf-8", errors="ignore")
    if r.returncode:
        raise SystemExit(r.stderr[-600:])
    json.dump(leer_dicho(textos), open("dicho.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(clip)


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
elif len(sys.argv) in (4, 5):
    juntar(*sys.argv[1:])
else:
    raise SystemExit(__doc__)
