"""Lo que se dice en un audio o un vídeo en español, con el segundo en que empieza y acaba cada palabra.

  node kit.mjs escuchar ARCHIVO [SALIDA] [--fino] [--contraste]

Si SALIDA acaba en .json, o no se dice (queda al lado, como ARCHIVO.palabras.json), deja [{"text", "start", "end"}] en segundos: para
cortar y poner subtítulos. Si acaba en .txt, una línea cada quince segundos, «25:02  lo que dice»: para leer un vídeo entero y comprobar
citas. ARCHIVO puede ser también el .json3 con los subtítulos de YouTube.

Son dos programas, los dos en este ordenador y sin internet. Hasta cinco minutos escucha el fino (Whisper), que es el que sirve para
subtítulos y tarda más o menos lo que dura. De ahí para arriba, el rápido (FastConformer), que se equivoca en palabras sueltas y sirve
para buscar; con `--fino` se usa el otro. Con `--contraste` escuchan los dos y se dice en qué no coinciden: esas palabras las tiene que
oír una persona. Los tiempos se corren hasta medio segundo: un corte se decide mirando el sonido.
"""
import difflib, os, re, sys, unicodedata
from pathlib import Path
import numpy as np
from comun import correr, escribe, lee

MODELOS = Path(os.environ.get("KIT_FUERA", Path.home() / ".kit-pedro")) / "oido"
RITMO, HILOS = 16000, max(2, min(8, (os.cpu_count() or 4) - 1))
llana = lambda t: "".join(c for c in unicodedata.normalize("NFD", t.lower()) if c.isalnum())
_motores = {}


def sonido(archivo):
    crudo = correr("ffmpeg", "-nostdin", "-v", "error", "-i", archivo, "-vn", "-ac", "1", "-ar", str(RITMO), "-f", "s16le", "-")[0]
    return np.frombuffer(crudo, np.int16).astype(np.float32) / 32768


def fino(x):
    """Whisper large-v3-turbo, fijo en español. El filtro de silencios va siempre: sin él, escribe cosas que nadie dijo."""
    if "fino" not in _motores:
        from faster_whisper import BatchedInferencePipeline, WhisperModel
        _motores["fino"] = BatchedInferencePipeline(WhisperModel(str(MODELOS / "whisper-turbo"), device="cpu", compute_type="int8", cpu_threads=HILOS))
    frases, _ = _motores["fino"].transcribe(x, language="es", task="transcribe", vad_filter=True, word_timestamps=True, beam_size=5, batch_size=4)
    return [{"text": p.word.strip(), "start": round(p.start, 2), "end": round(p.end, 2)} for f in frases for p in f.words or [] if p.word.strip()]


def rapido(x):
    """FastConformer en español, en pedazos de hasta 20 s cortados donde hay más silencio."""
    if "rapido" not in _motores:
        import sherpa_onnx
        m = MODELOS / "fastconformer-es"
        _motores["rapido"] = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=str(m / "encoder.onnx"), decoder=str(m / "decoder.onnx"), joiner=str(m / "joiner.onnx"), tokens=str(m / "tokens.txt"), num_threads=HILOS, model_type="nemo_transducer")
    c, largo, sale, desde = RITMO // 50, 1000, [], 0
    total = -(-len(x) // c)
    while desde < total:
        hasta = desde + largo
        if hasta < total:
            medio = desde + largo // 2
            fuerza = np.sqrt((x[medio * c:hasta * c].reshape(-1, c) ** 2).mean(1))
            hasta = medio + int(np.convolve(fuerza, np.ones(11) / 11, "same").argmin())
        s = _motores["rapido"].create_stream()
        s.accept_waveform(RITMO, x[desde * c:hasta * c])
        _motores["rapido"].decode_stream(s)
        duran, nueva = getattr(s.result, "durations", None) or [], True
        for i, (trozo, en) in enumerate(zip(s.result.tokens, s.result.timestamps)):
            t, texto = desde / 50 + en, trozo.lstrip(" \u2581")
            fin = round(t + (duran[i] if i < len(duran) else 0.08), 2)
            if nueva or texto != trozo:
                sale.append({"text": texto, "start": round(t, 2), "end": fin})
            else:
                sale[-1].update(text=sale[-1]["text"] + texto, end=fin)
            nueva = False
        desde = hasta
    return [p for p in sale if p["text"]]


def escucha(archivo, cual=None):
    if not (MODELOS / "listo.txt").is_file():
        raise SystemExit("Faltan los programas que escuchan: node kit.mjs instalar")
    x = sonido(archivo)
    return (cual or (fino if len(x) < 300 * RITMO else rapido))(x)


def de_youtube(archivo):
    """Los subtítulos de YouTube (.json3), que ya traen sus tiempos."""
    return [{"text": g["utf8"].strip(), "start": round((e.get("tStartMs", 0) + g.get("tOffsetMs", 0)) / 1000, 2), "end": round((e.get("tStartMs", 0) + e.get("dDurationMs", 0)) / 1000, 2)}
            for e in lee(archivo)["events"] for g in e.get("segs", []) if g.get("utf8", "").strip()]


def por_minutos(dice):
    lineas, desde = [], None
    for p in dice:
        if desde is None or p["start"] - desde >= 15:
            desde = p["start"]
            s = int(desde)
            lineas.append((f"{s // 3600}:{s // 60 % 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}") + " ")
        lineas[-1] += " " + p["text"]
    return "\n".join(lineas) + "\n"


def diferencias(a, b):
    """Dónde no coinciden dos escuchas: (segundo, lo de la primera, lo de la segunda)."""
    q = difflib.SequenceMatcher(None, [llana(p["text"]) for p in a], [llana(p["text"]) for p in b], autojunk=False)
    junta = lambda l: " ".join(p["text"] for p in l) or "nada"
    return [((a[i]["start"] if i < len(a) else a[-1]["end"]), junta(a[i:j]), junta(b[k:l])) for op, i, j, k, l in q.get_opcodes() if op != "equal" and a]


if __name__ == "__main__":
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    if len(args) not in (1, 2):
        raise SystemExit(__doc__)
    if not Path(args[0]).is_file():
        raise SystemExit(f"No está {args[0]}")
    sal = Path(args[1]) if len(args) == 2 else Path(re.sub(r"\.\w+$", "", args[0]) + ".palabras.json")
    sal.parent.mkdir(parents=True, exist_ok=True)
    contraste = "--contraste" in sys.argv
    dice = de_youtube(args[0]) if args[0].endswith(".json3") else escucha(args[0], fino if contraste or "--fino" in sys.argv else None)
    if sal.suffix == ".txt":
        sal.write_text(por_minutos(dice), encoding="utf-8")
    else:
        escribe(sal, dice)
        print(" ".join(p["text"] for p in dice) or "No se oye a nadie.")
    print(f"\n{len(dice)} palabras en {sal}")
    if contraste:
        for s, a, b in diferencias(dice, escucha(args[0], rapido)):
            print(f"  segundo {s:.2f}: «{a}» o «{b}»")
