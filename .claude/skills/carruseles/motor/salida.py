"""Saca versiones, resuelve notas y arma la página para mirar."""
import base64, datetime, html, json, os, re, shutil, subprocess, tempfile
from pathlib import Path
from pieza import *
from ver import *

def filma(P, n, sal):
    """Un MP4. Pasa cada cuadro a ffmpeg según sale, para no juntarlos en memoria. Un clip lleva además su voz."""
    c = P.partes[n].get('clip'); FPS = P.fps(n); T = round(P.dura(n) * FPS)
    voz = ['-ss', str(c.get('de', 0)), '-t', str(c['dura']), '-i', str(P.dir / c['archivo'])] if c else []
    with Navegador() as nav:
        acaba = nav.abre(P, n); q = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', str(FPS), '-i', '-', *voz, '-map', '0:v', *(['-map', '1:a', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000', '-c:a', 'aac', '-b:a', '192k'] if c else []),
            '-vf', 'scale=in_range=pc:in_color_matrix=bt601,format=gbrp,scale=out_range=tv:out_color_matrix=bt709:flags=bicubic+accurate_rnd+full_chroma_int,format=yuv420p',
            '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', '-movflags', '+faststart', '-t', str(P.dura(n)), str(sal)], stdin=subprocess.PIPE)
        for i in range(T):
            if i / FPS <= acaba + .05 or i == 0: b = nav.foto(i / FPS, cal=97)
            q.stdin.write(b)
        q.stdin.close()
        if q.wait(): fin(f'lámina {n}: ffmpeg no pudo con el vídeo')
        ult = Path(sal).with_suffix('.fin.jpg'); ult.write_bytes(b)
    m = mide_video(sal)['streams']; v = next(x for x in m if x['codec_type'] == 'video')
    if len(m) != (2 if c else 1) or (v['codec_name'], v['pix_fmt'], v['width'], v['height'], v['r_frame_rate'], int(v['nb_read_packets'])) != ('h264', 'yuv420p', ANCHO, ALTO, f'{FPS}/1', T): fin(f'lámina {n}: el vídeo no salió como tenía que salir: {m}')
    r = corre('ffmpeg', '-v', 'info', '-sseof', '-0.2', '-i', sal, '-i', ult, '-lavfi', '[0:v][1:v]ssim', '-frames:v', 1, '-f', 'null', '-', check=False).stderr
    s = re.search(r'All:([\d.]+)', r); ult.unlink()
    if not s or float(s.group(1)) < (.9 if c else .96): fin(f'lámina {n}: el final del vídeo no es el de la lámina ({s and s.group(1)})')

def congela(P, n, sal, escala=1):
    with Navegador(escala) as nav: Path(sal).write_bytes(nav.foto(nav.abre(P, n), 'png' if str(sal).endswith('png') else 'jpeg', 93))

def une_pdf(fotos, sal):
    """Una página por lámina, para LinkedIn."""
    with Navegador() as nav, tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8') as t:
        t.write(f'<style>@page{{size:{ANCHO}px {ALTO}px;margin:0}}body{{margin:0}}img{{display:block;width:{ANCHO}px;height:{ALTO}px;break-after:page}}img:last-child{{break-after:auto}}</style>' + ''.join(f'<img src="{Path(f).as_uri()}">' for f in fotos)); t.flush()
        nav.p.goto(Path(t.name).as_uri()); nav.p.evaluate('()=>Promise.all([...document.images].map(i=>i.decode()))'); nav.p.pdf(path=str(sal), width=f'{ANCHO}px', height=f'{ALTO}px', print_background=True, prefer_css_page_size=True)
    os.unlink(t.name); k = len(re.findall(rb'/Type\s*/Page\b', Path(sal).read_bytes()))
    if k != len(fotos): fin(f'el PDF tiene {k} páginas y son {len(fotos)} láminas')

def _uno(a):
    carpeta, red, n, sal = a; P = Pieza(carpeta, red); h = P.partes[n].get('hecho')
    if h: shutil.copyfile(P.dir / h, sal)
    elif sal.endswith('mp4'): filma(P, n, sal)
    else: congela(P, n, sal, 2 if sal.endswith('jpg') else 1)
    return n

def nombre(P, n): h = P.partes[n].get('hecho'); return f'{n:02d}' + (Path(h).suffix if h else '.mp4' if P.sale(n) == 'video' else '.png')
def base_version(P, v): return P.dir / 'versiones' / f'v{v}' / P.red
def pendientes(P): f = P.dir / 'notas.json'; N = lee(f) if f.is_file() else []; return N, [x for x in N if x['estado'] == 'pendiente']
def anterior(P):
    """La última versión sacada en esta red antes de esta."""
    return next((v for v in range(P.version - 1, 0, -1) if (base_version(P, v) / 'sumas.json').is_file()), None)
def antigua(P, v): A = Pieza(base_version(P, v) / 'fuente', P.red); A._libre = True; return A
def de_donde(P):
    """Para cada lámina, cuál de la versión anterior es idéntica. Así una lámina quitada no obliga a rehacer las que vienen detrás."""
    v = anterior(P)
    if not v: return {}, {}
    S = lee(base_version(P, v) / 'sumas.json')['laminas']; A = antigua(P, v); F = {n: P.firma(n) for n in P.ns}
    def firma0(k):  # la fuente guardada, con la marca de hoy: si alguien tocó la marca, esta pieza no cambió y sus archivos se quedan como estaban
        try: return A.firma(int(k))
        except Alto: return S[k]['firma']
    F0 = {k: firma0(k) for k in S}; q = {n: n for n in P.ns if F0.get(str(n)) == F[n]}
    for n in P.ns:
        if n not in q: q.update({n: int(k) for k, x in F0.items() if x == F[n] and int(k) not in q.values()})
    return q, S

def construye(P, espera):
    """Arma la versión entera a un lado. Devuelve la carpeta; quien llama decide si se queda."""
    tmp = Path(tempfile.mkdtemp(prefix='.saca-', dir=P.dir)); sub = tmp / 'para-subir'; sub.mkdir(); v = anterior(P); igual, S0 = de_donde(P); hace = []
    try:
        for n in P.ns:
            f = sub / nombre(P, n)
            if n in igual:
                q = base_version(P, v) / 'para-subir' / S0[str(igual[n])]['archivo']; shutil.copyfile(q, f)
                if suma(f) != S0[str(igual[n])]['suma']: fin(f'el archivo de la lámina {igual[n]} en la v{v} se tocó a mano: no coincide con su suma')
            else: hace.append((str(P.dir), P.red, n, str(f)))
        for n in reparte(_uno, hace): print(f'  lámina {n} lista', flush=True)
        if P.red == 'linkedin':
            d = tmp / 'pdf'; d.mkdir(); F = {n: (P.dir / P.partes[n]['hecho'] if P.partes[n].get('hecho') else d / f'{n:02d}.jpg') for n in P.ns}
            for _ in reparte(_uno, [(str(P.dir), P.red, n, str(f)) for n, f in F.items() if d in f.parents]): pass
            une_pdf(F.values(), tmp / 'carrusel.pdf'); shutil.rmtree(d)
        escribe(tmp / 'sumas.json', {'version': P.version, 'red': P.red, 'en_espera': espera, 'laminas': {str(n): {'firma': P.firma(n), 'archivo': nombre(P, n), 'suma': suma(sub / nombre(P, n))} for n in P.ns}})
        if P.d.get('pie'): (tmp / 'pie.txt').write_text(P.d['pie'] + '\n', 'utf-8')
        if espera: (tmp / 'EN-ESPERA.txt').write_text('No se publica hasta resolver:\n' + '\n'.join('- ' + x for x in espera) + '\n', 'utf-8')
        fu = tmp / 'fuente'; shutil.copytree(P.dir / 'laminas', fu / 'laminas'); shutil.copyfile(P.dir / 'pieza.json', fu / 'pieza.json')
        if (P.dir / 'redes').is_dir(): shutil.copytree(P.dir / 'redes', fu / 'redes')
        for f in {f for n in P.ns for f in P.recursos(n) if P.dir in f.parents}: q = fu / f.relative_to(P.dir); q.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(f, q)
        hoja_de(P, P.ns, tmp / 'hoja.jpg', tmp / 'movil.jpg'); return tmp
    except BaseException: shutil.rmtree(tmp, ignore_errors=True); raise

def saca(P, borrador=False, rehace='', trans=None, importa=False):
    P.frena(); dst = base_version(P, P.version); N, pen = pendientes(P)
    if pen and (dst.parent.is_dir() or not dst.exists()) and P.version > 1 and not any((P.dir / 'versiones' / f'v{P.version}').glob('*')): fin(f'hay {len(pen)} notas sin resolver: node kit.mjs carrusel resuelve')
    if dst.exists():
        if any(x['version_vista'] == P.version for x in N): fin(f'la v{P.version} ya tiene notas: no se pisa. Para cambiar algo, node kit.mjs carrusel nota')
        if not rehace: fin(f'la v{P.version} ya está sacada. Si alguien la vio, los cambios van con node kit.mjs carrusel nota. Si no la vio nadie, --rehace "por qué"')
    e, s = ([], []) if importa else comprueba(P, None, True, trans)
    if e: fin('no se saca hasta arreglar lo de arriba')
    if s and not borrador: fin('esto lo tiene que confirmar una persona. Para enseñarlo mientras tanto, --borrador')
    tmp = construye(P, s)
    if dst.exists(): q = P.dir / 'versiones/.descartadas' / f'v{P.version}-{P.red}-{datetime.datetime.now():%m%d-%H%M%S}'; q.parent.mkdir(parents=True, exist_ok=True); dst.rename(q); (q / 'POR-QUE.txt').write_text(rehace + '\n', 'utf-8')
    dst.parent.mkdir(parents=True, exist_ok=True); tmp.rename(dst); print(f'{"EN ESPERA: " if s else ""}v{P.version} en {dst}'); return dst


# ---------- Notas ----------

DEL_TODO = {'pie': 'el texto que acompaña', 'cierre': 'el cierre', 'estilo': 'el estilo', 'formato': 'el formato', 'cuenta': 'la cuenta'}

def nota(P, donde, quien, dice, vista):
    P.frena(); D = [int(x) if x.isdigit() else x for x in donde]
    for x in D:
        if x not in P.partes and x not in DEL_TODO: fin(f'no hay lámina {x}. Una nota va a un número de lámina o a: ' + ', '.join(DEL_TODO))
    N, pen = pendientes(P); vista = vista or P.version - bool(pen)
    if not (P.dir / 'versiones' / f'v{vista}').is_dir(): fin(f'no hay ninguna v{vista} sacada: sin un antes no se puede saber qué cambió. Las que hay: ' + (', '.join(sorted(x.name for x in (P.dir / 'versiones').glob('v*'))) or 'ninguna'))
    if vista != P.version - bool(pen): print(f'OJO: quien lo dice miraba la v{vista} y ya vamos por la v{P.version - bool(pen)}. Antes de cambiar nada, comprueba que siga valiendo.')
    if not pen: d = lee(P.dir / 'pieza.json'); d['version'] = P.version + 1; escribe(P.dir / 'pieza.json', d)
    N.append({'id': len(N) + 1, 'donde': D, 'version_vista': vista, 'quien': quien, 'cuando': datetime.datetime.now().isoformat(timespec='minutes'), 'dice': dice, 'estado': 'pendiente'}); escribe(P.dir / 'notas.json', N)
    print(f'Nota {len(N)} de {quien} en {", ".join(map(str, D))}: «{dice}»\n'); L = [x for x in D if isinstance(x, int)]
    for k in P.ns:
        if any(abs(k - x) < 2 for x in L): print(('→ ' if k in L else '  ') + f'{k}. ' + ' | '.join(limpio(t) for t in P.claves(k).values()))
    print('\nSe cambia eso y nada más. Después: node kit.mjs carrusel resuelve')

def resuelve(P, resumen, tambien, quita, suma_, borrador, trans=None):
    N, pen = pendientes(P); dst = base_version(P, P.version)
    if not pen: fin('no hay notas pendientes')
    def cierra():
        for x in pen: x['estado'] = 'resuelta'; x['version_nueva'] = P.version
        escribe(P.dir / 'notas.json', N)
    if (dst / 'cambios.json').is_file() and {x['id'] for x in lee(dst / 'cambios.json')['notas']} >= {x['id'] for x in pen}: cierra(); print(f'La v{P.version} ya estaba sacada: notas cerradas'); return
    v0 = anterior(P)
    if not v0: fin(f'no hay ninguna versión anterior sacada en {P.red}')
    b0 = base_version(P, v0); P0 = antigua(P, v0); igual, S0 = de_donde(P)
    porque = {'tambien': dict(tambien), 'quita': dict(quita), 'suma': dict(suma_)}; pedidas = {str(d) for x in pen for d in x['donde']}
    distintas = [n for n in P.ns if n not in igual]; faltan = [n for n in P0.ns if n not in igual.values()]
    cambian = [n for n in distintas if n in faltan]; nuevas = [n for n in distintas if n not in faltan]; quitadas = [n for n in faltan if n not in distintas]; movidas = {n: m for n, m in igual.items() if n != m}
    vacio = lambda x: not (x if not isinstance(x, dict) else any(x.values()))  # completar la ficha de uno que llegó de fuera no es cambiarlo
    todo = [k for k in DEL_TODO if P.d.get(k) != P0.d.get(k) and not (P0.d.get('origen') and vacio(P0.d.get(k)))]; mal = []
    dice = lambda n, Q: ' | '.join(limpio(t) for t in Q.claves(n).values()) or '(sin texto escrito)'
    mal += [f'falta la lámina {n} de la v{v0}: «{dice(n, P0)[:90]}». Si se quitó a propósito: --quita {n} "por qué"' for n in quitadas if str(n) not in porque['quita']]
    mal += [f'la lámina {n} es nueva. Si va: --suma {n} "por qué"' for n in nuevas if str(n) not in porque['suma']]
    mal += [f'cambió la lámina {n} y nadie lo pidió. Se deja como estaba, o --tambien {n} "por qué"' for n in cambian if str(n) not in pedidas and str(n) not in porque['tambien']]
    mal += [f'cambió {DEL_TODO[k]} y nadie lo pidió. Se deja como estaba, o --tambien {k} "por qué"' for k in todo if k not in pedidas and k not in porque['tambien']]
    mal += [f'la nota pide cambiar {"la lámina " + x if x.isdigit() else DEL_TODO[x]} y sigue igual' for x in sorted(pedidas) if (int(x) not in cambian + quitadas if x.isdigit() else x not in todo)]
    if mal: fin('no se resuelve:\n  ' + '\n  '.join(mal))
    e, s = comprueba(P, None, True, trans)
    if e: fin('no se saca hasta arreglar lo de arriba')
    if s and not borrador: fin('esto lo tiene que confirmar una persona. Para enseñarlo mientras tanto, --borrador')
    tmp = construye(P, s)
    try:
        S = lee(tmp / 'sumas.json')['laminas']
        with Navegador() as nav:
            for n in cambian:
                a, b = ve(P0, n, nav, 6, 92), ve(P, n, nav, 6, 92)
                if a == b and P0.dura(n) == P.dura(n): fin(f'la lámina {n} se ve igual que antes')
                m = P.sale(n) == 'video' or P0.sale(n) == 'video'; hoja(nav, [[a[0], a[-1], b[0], b[-1]] if m else [a[-1], b[-1]]], tmp / f'antes-y-despues-{n:02d}.jpg', 540, rot=[[f'v{v0} · empieza', f'v{v0} · acaba', f'v{P.version} · empieza', f'v{P.version} · acaba'] if m else [f'v{v0}', f'v{P.version}']])
        ya_no = {n: [limpio(t) for t in P0.claves(n).values() if not dentro(t, dice(n, P))] for n in cambian}
        escribe(tmp / 'cambios.json', {'version': P.version, 'de': v0, 'resumen': resumen, 'notas': [{k: x[k] for k in ('id', 'donde', 'version_vista', 'quien', 'cuando', 'dice')} for x in pen],
            'cambiaron': [{'lamina': n, 'motivo': 'la nota' if str(n) in pedidas else porque['tambien'][str(n)], 'antes': P0.claves(n), 'despues': P.claves(n), 'ya_no_dice': ya_no[n], 'comparacion': f'antes-y-despues-{n:02d}.jpg'} for n in cambian],
            'del_todo': [{'que': k, 'antes': P0.d.get(k), 'despues': P.d.get(k)} for k in todo], 'quitadas': [{'lamina': n, 'motivo': porque['quita'][str(n)], 'decia': P0.claves(n)} for n in quitadas], 'nuevas': [{'lamina': n, 'motivo': porque['suma'][str(n)]} for n in nuevas],
            'identicas': [{'lamina': n, 'antes_era': m, 'suma': S[str(n)]['suma']} for n, m in igual.items()]})
        shutil.rmtree(b0 / 'fuente/.armado', ignore_errors=True); dst.parent.mkdir(parents=True, exist_ok=True); tmp.rename(dst)
    except BaseException: shutil.rmtree(tmp, ignore_errors=True); raise
    cierra(); print(f'\n{resumen}\nv{P.version} en {dst}')
    for n in cambian: print(f'  {n}: cambió' + (f'. Ya no dice: {" / ".join(ya_no[n])}' if ya_no[n] else ''))
    for n in quitadas: print(f'  la {n} de antes se quitó')
    for n in nuevas: print(f'  {n}: nueva')
    print('  Idénticas, byte por byte: ' + (', '.join(f'{n}' + (f' (era la {m})' if m != n else '') for n, m in sorted(igual.items())) or 'ninguna'))
    otras = [x.name for x in (P.dir / 'versiones' / f'v{v0}').iterdir() if x.is_dir() and x.name != P.red]
    if otras: print(f'  También había salido en {", ".join(otras)}: falta sacarla ahí con --red')

def vuelve(P, v):
    fu = base_version(P, int(v.lstrip('v'))) / 'fuente'
    if not fu.is_dir(): fin(f'no hay fuente de {v}')
    nueva = max(int(x.name[1:]) for x in (P.dir / 'versiones').glob('v*')) + 1
    for x in ('laminas', 'redes'): shutil.rmtree(P.dir / x, ignore_errors=True)
    shutil.copytree(fu, P.dir, dirs_exist_ok=True, ignore=shutil.ignore_patterns('.armado')); d = lee(fu / 'pieza.json'); d['version'] = nueva; escribe(P.dir / 'pieza.json', d); print(f'Recuperado lo de {v}. Va a salir como v{nueva}: las otras versiones siguen en su sitio.')


# ---------- Una página para mirar varios, en el móvil o en el ordenador ----------

def pagina(sal, piezas, titulo, intro=''):
    """Un solo archivo con todo dentro. Cada carrusel se desliza como en Instagram."""
    def dato(f, mp4):
        with tempfile.TemporaryDirectory() as t:
            q = Path(t) / ('x.mp4' if mp4 else 'x.jpg'); corre('ffmpeg', '-v', 'error', '-i', f, '-vf', 'scale=864:1080:flags=lanczos', *(['-c:v', 'libx264', '-preset', 'slow', '-crf', 25, '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '112k', '-movflags', '+faststart'] if mp4 else ['-q:v', 3]), q)
            return base64.b64encode(q.read_bytes()).decode()
    B = []; desliza = lambda L: f'<div class="c"><div class="t">{"".join(L)}</div><button class="f a" aria-label="Anterior">‹</button><button class="f b" aria-label="Siguiente">›</button></div><div class="o">{"<i></i>" * len(L)}<button class="s" hidden>Con sonido</button></div>'
    for carpeta, dice in piezas:
        if not (Path(carpeta) / 'pieza.json').is_file():  # una carpeta de imágenes: «título|texto»
            tit, _, dice = dice.partition('|'); q = sorted(f for f in Path(carpeta).iterdir() if f.suffix in ('.jpg', '.png'))
            B.append(f'<section><h2>{html.escape(tit)}</h2><p>{html.escape(dice)}</p>' + desliza([f'<div class="l"><img alt="" src="data:image/jpeg;base64,{dato(f, False)}"></div>' for f in q]) + '</section>'); continue
        P = Pieza(carpeta); d = base_version(P, P.version)
        if not (d / 'sumas.json').is_file(): fin(f'{carpeta} no está sacada')
        S = lee(d / 'sumas.json'); L = []
        for n in P.ns:
            f = d / 'para-subir' / S['laminas'][str(n)]['archivo']; b = dato(f, f.suffix == '.mp4'); voz = bool(P.partes[n].get('clip'))
            L.append(f'<div class="l">' + (f'<video muted loop playsinline preload="auto"{" data-voz" if voz else ""} data-v="{b}"></video>' if f.suffix == '.mp4' else f'<img alt="Lámina {n}" src="data:image/jpeg;base64,{b}">') + '</div>')
        esp = ''.join(f'<li>{html.escape(x)}</li>' for x in S['en_espera']); F = {'carrusel_quieto': 'Quieto', 'carrusel_animado': 'Animado', 'carrusel_mixto': 'Mezcla de foto y vídeo', 'carrusel_texto': 'Solo texto'}[P.d['formato']]
        B.append(f'<section><h2>{html.escape(P.d["idea"])}</h2><p class="m">{F}. {html.escape(P.marca.d["nombre"])}. {len(P.ns)} láminas.</p><p>{html.escape(dice)}</p>' + desliza(L)
                 + (f'<details><summary>El texto que lo acompaña</summary><p class="pie">{html.escape(P.d["pie"])}</p></details>' if P.d.get('pie') else '') + (f'<details><summary>Qué falta confirmar</summary><ul>{esp}</ul></details>' if esp else '') + '</section>')
    Path(sal).write_text(f'''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(titulo)}</title><style>
:root{{color-scheme:light}}*{{box-sizing:border-box}}body{{margin:0;background:#ECEDEF;color:#16181C;font:17px/1.5 system-ui,sans-serif}}main{{max-width:560px;margin:0 auto;padding:28px 0 60px}}header,section>*:not(.c):not(.o){{margin-left:18px;margin-right:18px}}
h1{{font-size:28px;line-height:1.15;letter-spacing:-.02em;margin:0 0 10px}}h2{{font-size:22px;line-height:1.2;letter-spacing:-.015em;margin:0 0 4px}}p{{margin:0 0 12px}}.m{{color:#565B63;font-size:15px}}section{{padding:34px 0 0;margin-top:34px;border-top:1px solid #D3D6DB}}
.c{{position:relative}}.t{{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none}}.t::-webkit-scrollbar{{display:none}}.l{{flex:0 0 100%;scroll-snap-align:start;scroll-snap-stop:always;position:relative;aspect-ratio:4/5;background:#C9CDD3}}.l img,.l video{{width:100%;height:100%;display:block;object-fit:cover}}
.f{{position:absolute;top:calc(50% - 22px);width:44px;height:44px;border:0;border-radius:50%;background:rgba(255,255,255,.92);font-size:26px;line-height:1;color:#16181C;cursor:pointer}}.a{{left:10px}}.b{{right:10px}}.f[hidden]{{display:none}}@media (hover:none){{.f{{display:none}}}}
.s{{position:absolute;right:12px;top:4px;border:0;border-radius:22px;min-height:44px;padding:0 18px;background:#16181C;font:600 15px system-ui;color:#FFFFFF;cursor:pointer}}.s[hidden]{{display:none}}.o{{position:relative;display:flex;gap:6px;justify-content:center;align-items:center;min-height:52px;padding:0 0 4px}}@media (min-width:720px){{.a{{left:-60px}}.b{{right:-60px}}}}.o i{{width:7px;height:7px;border-radius:50%;background:#B4B9C1}}.o i.y{{background:#16181C}}
details{{border-top:1px solid #D3D6DB;padding:12px 0}}summary{{cursor:pointer;font-weight:600}}.pie{{white-space:pre-line;margin-top:10px}}ul{{padding-left:20px}}</style></head><body><main><header><h1>{html.escape(titulo)}</h1>{intro}</header>{"".join(B)}</main><script>
document.querySelectorAll('video').forEach(v=>{{const b=Uint8Array.from(atob(v.dataset.v),c=>c.charCodeAt(0));v.removeAttribute('data-v');v.src=URL.createObjectURL(new Blob([b],{{type:'video/mp4'}}))}});
const mira=new IntersectionObserver(q=>q.forEach(e=>{{const v=e.target;if(e.intersectionRatio>.6){{v.currentTime=0;v.play().catch(()=>{{}})}}else{{v.pause();if(!v.muted){{v.muted=true;v.closest('section').querySelector('.s').textContent='Con sonido'}}}}}}),{{threshold:[0,.6,1]}});document.querySelectorAll('video').forEach(v=>mira.observe(v));
document.querySelectorAll('.s').forEach(b=>b.onclick=()=>{{const v=b.closest('section').querySelector('video[data-voz]');v.muted=!v.muted;if(!v.muted){{v.currentTime=0;v.play()}}b.textContent=v.muted?'Con sonido':'Sin sonido'}});
document.querySelectorAll('section').forEach(s=>{{const t=s.querySelector('.t'),o=[...s.querySelectorAll('.o i')],a=s.querySelector('.a'),b=s.querySelector('.b'),va=()=>{{const i=Math.round(t.scrollLeft/t.clientWidth);o.forEach((x,j)=>x.classList.toggle('y',i===j));a.hidden=!i;b.hidden=i===o.length-1;s.querySelector('.s').hidden=!t.children[i].querySelector('[data-voz]')}};t.addEventListener('scroll',va,{{passive:true}});a.onclick=()=>t.scrollBy({{left:-t.clientWidth,behavior:'smooth'}});b.onclick=()=>t.scrollBy({{left:t.clientWidth,behavior:'smooth'}});va()}});
</script></body></html>''', 'utf-8'); print(f'{sal}  {Path(sal).stat().st_size / 1e6:.1f} MB')
