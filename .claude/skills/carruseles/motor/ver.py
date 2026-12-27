"""Abre las láminas en un navegador invisible, las enseña en una hoja y mide lo que se puede medir."""
import base64, concurrent.futures, html, json, os, re, shutil, subprocess, tempfile
from pathlib import Path
from pieza import *

QUIETO_FINAL, LETRA_MINIMA = 1.5, 33
A_JPG = 'scale=in_color_matrix=bt709:out_color_matrix=bt601:out_range=pc,format=yuvj444p'   # un JPG usa otra tabla de color que el vídeo: sin esto la piel cambia de tono
A_LA_VEZ = int(os.environ.get('CARRUSELES_A_LA_VEZ', 2))   # cada navegador ocupa unos 400 MB
def corre(*a, **k): return subprocess.run([str(x) for x in a], stdin=subprocess.DEVNULL, capture_output=True, check=k.pop('check', True), text=k.pop('text', True), **k)
def mide_video(f): return json.loads(corre('ffprobe', '-v', 'error', '-count_packets', '-show_entries', 'stream=codec_type,codec_name,pix_fmt,width,height,r_frame_rate,nb_read_packets,duration:format=duration', '-of', 'json', f).stdout)

class Navegador:
    def __init__(self, escala=1):
        from playwright.sync_api import sync_playwright
        self.pw = sync_playwright().start(); base = ['--allow-file-access-from-files', '--force-color-profile=srgb', '--disable-lcd-text', '--font-render-hinting=none', '--host-resolver-rules=MAP * ~NOTFOUND']
        op = {'executable_path': os.environ['CARRUSELES_CHROMIUM']} if os.environ.get('CARRUSELES_CHROMIUM') else {}
        try: self.b = self.pw.chromium.launch(args=base, **op)
        except Exception: self.b = self.pw.chromium.launch(args=base + ['--no-sandbox'], **op)  # dentro de otro encierro no puede hacer el suyo
        self.p = self.b.new_page(viewport={'width': ANCHO, 'height': ALTO}, device_scale_factor=escala); self.fallos = []
        self.p.on('pageerror', lambda e: self.fallos.append(f'el dibujo da error: {e}'))
        self.p.on('requestfailed', lambda r: self.fallos.append('no se pudo cargar ' + r.url.split('/')[-1]))
    def abre(self, P, n):
        """Deja la lámina abierta y devuelve el segundo en que acaba la acción."""
        cuadros(P, n); f = P.arma(n); self.fallos.clear(); self.p.goto(f.as_uri()); self.p.evaluate('()=>window.__listo()')
        if self.fallos: fin(f'lámina {n}: ' + '; '.join(dict.fromkeys(self.fallos)))
        return float(P.dura(n) - 1 / P.fps(n) if P.partes[n].get('clip') else self.p.evaluate('window.__fin'))
    def va(self, t): self.p.evaluate('async t=>{await window.__va(t);await new Promise(r=>requestAnimationFrame(()=>r()))}', t)
    def foto(self, t=None, tipo='jpeg', cal=96):
        if t is not None: self.va(t)
        return self.p.screenshot(type=tipo, **({'quality': cal} if tipo == 'jpeg' else {}))
    def __enter__(self): return self
    def __exit__(self, *_): self.b.close(); self.pw.stop()

def cuadros(P, n):
    """Los fotogramas del clip de una lámina con su voz, para poner el texto encima."""
    c = P.partes[n].get('clip')
    if not c: return
    P.frena(); f = P.dir / c['archivo']; d = P.dir / '.armado' / f'clip-{n}'; k = f'{suma(f)} {c.get("de", 0)} {c["dura"]} {A_JPG}'; m = d / 'clave'
    if m.is_file() and m.read_text() == k: return
    v = next(x for x in mide_video(f)['streams'] if x['codec_type'] == 'video')['r_frame_rate']
    if v != f'{P.fps(n)}/1': fin(f'lámina {n}: el vídeo va a {v} fotogramas por segundo. Escribe ese número en clip.fps, y que sea entero')
    shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True); corre('ffmpeg', '-v', 'error', '-ss', c.get('de', 0), '-t', c['dura'], '-i', f, '-vf', A_JPG, '-q:v', 2, d / '%04d.jpg')
    hay, pide = len(list(d.glob('*.jpg'))), round(c['dura'] * P.fps(n))
    if hay < pide - 1: fin(f'lámina {n}: el clip pide {pide} fotogramas y el vídeo da {hay}')
    m.write_text(k)

def ve(P, n, nav, veces=2, cal=90):
    """La lámina en varios momentos, del principio al final. Las hechas fuera, tal como llegaron."""
    if P.partes[n].get('hecho'):
        P.frena(); f = P.dir / P.partes[n]['hecho']
        if f.suffix != '.mp4': return [f.read_bytes()] * veces
        d = float(mide_video(f)['format']['duration']); return [corre('ffmpeg', '-v', 'error', '-ss', max(0, d * i / max(1, veces - 1) - .08), '-i', f, '-frames:v', 1, '-vf', A_JPG, '-f', 'image2pipe', '-c:v', 'mjpeg', '-q:v', 2, '-', text=False).stdout for i in range(veces)]
    ac = nav.abre(P, n)
    if P.sale(n) == 'imagen': return [nav.foto(ac, cal=cal)] * veces
    return [nav.foto(ac * i / max(1, veces - 1), cal=cal) for i in range(veces)]

def hoja(nav, filas, sal, ancho, fondo='#17191d', rot=None):
    """Junta capturas en una sola imagen: la dibuja el propio navegador."""
    cel = lambda b, r: f'<figure><img src="data:image/jpeg;base64,{base64.b64encode(b).decode()}">' + (f'<figcaption>{html.escape(r)}</figcaption>' if r else '') + '</figure>'
    cu = ''.join('<div>' + ''.join(cel(b, (rot[i][j] if rot else '')) for j, b in enumerate(f)) + '</div>' for i, f in enumerate(filas))
    with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8') as t:
        t.write(f'<!doctype html><meta charset="utf-8"><style>body{{margin:0;padding:12px;background:{fondo};width:max-content}}div{{display:flex;gap:12px;margin-bottom:12px}}figure{{margin:0}}img{{width:{ancho}px;display:block}}figcaption{{font:600 15px/1.5 sans-serif;color:#cfd6dc;padding-top:4px;max-width:{ancho}px}}</style>{cu}')
    nav.p.goto(Path(t.name).as_uri()); nav.p.evaluate('()=>Promise.all([...document.images].map(i=>i.decode()))')
    q = nav.p.locator('body').bounding_box(); nav.p.set_viewport_size({'width': int(q['width']), 'height': int(q['height'])})
    Path(sal).parent.mkdir(parents=True, exist_ok=True); nav.p.screenshot(path=str(sal), type='jpeg', quality=90); nav.p.set_viewport_size({'width': ANCHO, 'height': ALTO}); os.unlink(t.name); print(sal)

def hoja_de(P, ns, sal, movil=None):
    with Navegador() as nav:
        q = [ve(P, n, nav) for n in ns]; mueve = any(P.sale(n) == 'video' for n in ns); f = [x[-1] for x in q]; r = [f'{n}{"" if P.sale(n) == "video" else " · quieta" if mueve else ""}' for n in ns]
        if mueve: hoja(nav, [[x[0] for x in q], f], sal, 420, rot=[[x if 'quieta' in x else x + ' · empieza' for x in r], [x if 'quieta' in x else x + ' · acaba' for x in r]])
        else: hoja(nav, [f[k:k + 5] for k in range(0, len(f), 5)], sal, 420, rot=[r[k:k + 5] for k in range(0, len(r), 5)])
        if movil: hoja(nav, [f[k:k + 5] for k in range(0, len(f), 5)], movil, 390)

def reparte(f, cosas):
    with concurrent.futures.ProcessPoolExecutor(max_workers=A_LA_VEZ) as ex: yield from ex.map(f, cosas)

def color(c): m = re.findall(r'[\d.]+', c); return [float(x) for x in m[:3]] if len(m) >= 3 else None

def del_dibujo(P, n, nav):
    """Lo que se mide con la lámina abierta."""
    e, a = [], []; L = f'lámina {n}: '; p = P.partes[n]
    if p.get('hecho'):
        m = next(s for s in mide_video(P.dir / p['hecho'])['streams'] if s['codec_type'] == 'video')
        if (m['width'], m['height']) != (ANCHO, ALTO): e.append(L + f'mide {m["width"]} × {m["height"]} y tiene que ser {ANCHO} × {ALTO}')
        return e, a + [L + 'se hizo fuera y sale tal cual: aquí no se mide su texto']
    video, clip = P.sale(n) == 'video', p.get('clip'); acaba = nav.abre(P, n); nav.p.add_script_tag(content=(MOTOR / 'mide.js').read_text('utf-8'))
    dura = P.dura(n); K = P.claves(n); u = lambda b: 'data:image/png;base64,' + base64.b64encode(b).decode(); corto = lambda q: q['texto'][:38]
    if video and not clip and acaba > dura - QUIETO_FINAL: e.append(L + f'la acción acaba en {acaba} s y el vídeo dura {dura:g}: el resultado se queda quieto {dura - acaba:.1f} s y hacen falta {QUIETO_FINAL}')
    if clip and dura > 60: e.append(L + f'el clip dura {dura:g} s: en un carrusel el tope son 60')
    mira = lambda t: (nav.va(t), nav.p.evaluate('window.__textos()'))[1]
    pisa, tapa, vistos, huye, cajas = {}, set(), set(), {}, []; van, tarda = set(map(str, p.get('se_van', []))), set(map(str, p.get('tarda', [])))
    if video:
        # 1. Principio: se lee entera
        ini = mira(0); cap0 = nav.foto(tipo='png'); claros = {q['k'] for q in ini if q['visto'] > .9 and q['opacidad'] > .5}; estaban = {q['cual'] for q in ini if q['visto'] > .9 and q['opacidad'] > .5}
        for k in map(str, range(1, len(p.get('se_lee', [])) + 1)):
            if k not in tarda and k not in claros: e.append(L + f'en el segundo 0 no se lee «{limpio(K[k])[:40]}»')
    # 2. Por el camino, nada pisa a nada ni se va del cuadro. Una quieta solo tiene final
    for i in range(9) if video else [8]:
        t = acaba * i / 8; todos = mira(t); tx = [q for q in todos if q['opacidad'] > .3 and q['visto'] > .3 and not q['adorno']]
        vistos |= {q['k'] for q in tx if q['visto'] > .9}; tx = [q for q in tx if not q['encima']]
        if video:
            cajas.append(nav.p.evaluate('window.__cajas()'))
            for q in todos:
                if q['k'] and q['cual'] in estaban and q['k'] not in van and q['k'] != 'subtítulo' and (q['visto'] < .6 or q['opacidad'] < .3): huye.setdefault(corto(q), t)
        for z in nav.p.evaluate('window.__caras()'):
            if .02 < z['vista'] < .8 and i == 8: a.append(L + f'la cara de «{z.get("foto")}» queda cortada ({z["vista"]:.0%} a la vista)')
            if z['agranda'] > 1.35 and i == 8: a.append(L + f'la foto «{z.get("foto")}» se agranda {z["agranda"]:.1f} veces: sale blanda')
            z = z['q']
            for q in tx:
                m = q['placa']
                if min(m['r'], z['r']) - max(m['l'], z['l']) > 4 and min(m['b'], z['b']) - max(m['t'], z['t']) > 4: tapa.add(corto(q))
        cj = [(q, dict(l=q['b']['l'], r=q['b']['r'], t=q['b']['t'] + .2 * (q['b']['b'] - q['b']['t']) / len(q['lineas']), b=q['b']['b'] - .2 * (q['b']['b'] - q['b']['t']) / len(q['lineas']))) for q in tx]
        for x in range(len(cj)):
            for y in range(x):
                (r, A), (q, B) = cj[x], cj[y]
                if r['k'] and r['k'] == q['k']: continue
                w, h = min(A['r'], B['r']) - max(A['l'], B['l']), min(A['b'], B['b']) - max(A['t'], B['t'])
                if w > 3 and h > 3 and w * h > .06 * min((A['r'] - A['l']) * (A['b'] - A['t']), (B['r'] - B['l']) * (B['b'] - B['t'])): pisa.setdefault((corto(q), corto(r)), t)
    e += [L + f'«{x}» pisa la cara' for x in sorted(tapa)] + [L + f'«{x}» y «{y}» se pisan' + (f' en el segundo {t:.1f}' if video else '') for (x, y), t in pisa.items()]
    # 3. Final: lo que dice pieza.json es lo que se ve
    fi = mira(acaba); cap = nav.foto(tipo='png'); real = nav.p.evaluate('window.__final()'); junto = lambda t: re.sub(r'\s', '', t)
    for k, t in K.items():
        corto_ = limpio(t)[:50]
        if junto(real.get(k, '')) != junto(limpio(t)): e.append(L + f'pieza.json dice «{corto_}» y se ve «{real.get(k, "nada")[:50]}»')
        if k in van:
            if k not in vistos: e.append(L + f'«{corto_}» no se ve en ningún momento')
        elif not (q := [x for x in fi if x['k'] == k]) or any(x['visto'] < .9 or x['opacidad'] < .3 for x in q): e.append(L + f'«{corto_}» no se ve entero al final' + (' (si tiene que irse, va en se_van)' if video else ''))
        elif corto_[:38] in huye or any(corto(x) in huye for x in q): e.append(L + f'«{corto_}» desaparece por el camino, en el segundo {next(huye[corto(x)] for x in q if corto(x) in huye):.1f}')
    nav.p.add_style_tag(content='*,*::before,*::after{color:transparent!important;-webkit-text-fill-color:transparent!important;text-shadow:none!important}text,tspan{fill:transparent!important}')
    sin = nav.foto(tipo='png'); leen = [q for q in fi if q['visto'] > .5 and q['opacidad'] > .3 and not q['adorno']]
    px = nav.p.evaluate('([a,b,c])=>window.__pixeles(a,b,c)', [u(cap), u(sin), [{'b': q['b'], 'lineas': q['lineas'], 'cuerpo': q['cuerpo'], 'rgb': color(q['color'])} for q in leen]])
    for q, m in zip(leen, px['cajas']):
        T = L + f'«{corto(q)}» '; b = q['todo']
        if not q['k']: e.append(T + 'está escrito en el dibujo y no en pieza.json')
        if m['nota'] < .02: e.append(T + 'no se nota: lo tapa algo o es del color del fondo')
        elif m['peor'] < .05: e.append(T + 'tiene un trozo tapado o que se pierde con el fondo')
        elif m['contraste'] and m['contraste'] < (1.9 if q['cuerpo'] >= 70 else 3): e.append(T + f'tiene poco contraste ({m["contraste"]:.1f}; mínimo 3, o 1,9 desde 70 px)')
        if q['cuerpo'] < LETRA_MINIMA - .4: e.append(T + f'va a {q["cuerpo"]:.0f} px; el mínimo es {LETRA_MINIMA}')
        if not q['libre'] and (b['l'] < 58 or b['r'] > ANCHO - 58 or b['t'] < 52 or b['b'] > ALTO - 48): e.append(T + f'se sale del margen ({b["l"]:.0f} a {b["r"]:.0f}, {b["t"]:.0f} a {b["b"]:.0f})')
        if b['r'] > 930 and b['t'] < 70: a.append(T + 'queda debajo del contador de Instagram')
        if len(q['anchos']) > 1 and not q['titular'] and q['anchos'][-1] < .16 * max(q['anchos']): a.append(T + 'deja una palabra sola en la última línea')
    ti = [q for q in fi if q['titular']]
    if ti and max(q['cuerpo'] for q in ti) < 54: a.append(L + f'el titular se quedó en {max(q["cuerpo"] for q in ti):.0f} px: conviene acortarlo')
    if (p.get('se_lee') or [''])[0].count('\n') > 3: e.append(L + 'el titular pasa de cuatro líneas')
    # 4. Movimiento
    if video:
        ca = nav.p.evaluate('([a,b])=>window.__pixeles(a,b,[])', [u(cap0), u(cap)])
        if n == P.ns[0] and ca['lleno'][0] < .6 * ca['lleno'][1]: e.append(L + f'la portada empieza casi vacía: en el primer fotograma hay un {ca["lleno"][0]:.0%} de dibujo y al final un {ca["lleno"][1]:.0%}. Instagram enseña ese primer cuadro')
        if not clip:
            pasa = any(any(abs(z[0] + z[2] / 2 - x[0][0] - x[0][2] / 2) > 24 or abs(z[1] + z[3] / 2 - x[0][1] - x[0][3] / 2) > 24 or abs(z[2] - x[0][2]) > 24 or abs(z[3] - x[0][3]) > 24 or z[4:] != x[0][4:] for z in x[1:]) for x in zip(*cajas))
            if ca['cambia'] < .006: e.append(L + 'acaba como empezó: el movimiento no cuenta nada. Mejor quieta')
            elif not pasa: e.append(L + 'solo se enciende o se apaga: tiene que pasar algo, o va quieta')
    return e, a

def mira_una(a):
    with Navegador() as nav: P = Pieza(a[0], a[1]); return del_dibujo(P, a[2], nav)

def comprueba(P, ns=None, calla=False, trans=None):
    """(errores, en espera). En espera es lo que falta que confirme una persona."""
    P.frena(); e, s, a = del_texto(P, trans)
    for x, y in reparte(mira_una, [(str(P.dir), P.red, n) for n in ns or P.ns]): e += x; a += y
    for t, l in (('ERROR    ', e), ('EN ESPERA', s), ('AVISO    ', a)): [print(t, x) for x in l]
    if not calla or e: print(f'{len(e)} errores, {len(s)} en espera y {len(a)} avisos')
    return e, s
