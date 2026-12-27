"""La pieza, su marca y lo que se puede comprobar sin abrir el navegador: permisos, fuentes, cierre y texto."""
import datetime, hashlib, html, json, os, re, sys, unicodedata
from pathlib import Path

MOTOR = Path(__file__).resolve().parent
SKILL = MOTOR.parent
def al_lado(x): return next((c for c in (SKILL / x, SKILL.parent / x) if c.is_dir()), SKILL.parent / x)
MARCAS = al_lado('marcas')
BIB = SKILL / 'biblioteca'
ANCHO, ALTO, DURA = 1080, 1350, 5.0
FORMATOS = {'carrusel_quieto': 'imagen', 'carrusel_texto': 'imagen', 'carrusel_animado': 'video', 'carrusel_mixto': None}

class Alto(Exception): pass
def fin(m): raise Alto(m)
def lee(f): return json.loads(Path(f).read_text('utf-8'))
def escribe(f, d): Path(f).write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', 'utf-8')
def suma(f): return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def hoy(): return datetime.date.today().isoformat()

def plano(t): return html.escape(re.sub(r'\*', '', t).replace('\n', ' '), False)
def limpio(t): return re.sub(r'\s+', ' ', re.sub(r'\*', '', t).replace('\n', ' ').replace('\xa0', ' ')).strip()
def marcas(t):
    """*esto* va resaltado, y un salto de línea es un salto de línea."""
    o = re.sub(r'\*([^*]+)\*', r'<b>\1</b>', html.escape(t, False)).replace('\n', '<br>')
    return re.sub(r'(?<=\d) (?=[€$%])', '\xa0', o)
def palabras(t):
    """Para comparar: sin tildes, sin signos y en minúsculas."""
    t = ''.join(c for c in unicodedata.normalize('NFD', limpio(t).lower()) if not unicodedata.combining(c))
    return re.findall(r'[a-z0-9]+', re.sub(r'(?<=\d)[.,](?=\d{3})', '', t))
def dentro(corto, largo):
    a, b = palabras(corto), palabras(largo); return bool(a) and any(b[i:i + len(a)] == a for i in range(len(b) - len(a) + 1))


class Marca:
    def __init__(self, cuenta):
        self.dir = MARCAS / cuenta; f = self.dir / 'marca.md'
        if not f.is_file(): fin(f'la marca «{cuenta}» no tiene ficha en {MARCAS}. Hay: ' + ', '.join(sorted(x.parent.name for x in MARCAS.glob('*/marca.md'))) + '. Sin ficha no se arma nada: se pide')
        if not (self.dir / 'carruseles.md').is_file(): fin(f'a la marca «{cuenta}» le falta carruseles.md, que dice cómo se hacen los suyos. No se usa el de otra: se pide')
        self.d = json.loads(re.search(r'```json\n(.*?)\n```', f.read_text('utf-8'), re.S).group(1))
        self.fotos = {Path(x['archivo']).stem: {**x, 'ruta': (self.dir / 'fotos' / x['archivo']).resolve()} for x in (lee(self.dir / 'fotos/fotos.json') if (self.dir / 'fotos/fotos.json').is_file() else [])}
        self.letras = {}
        for d in (SKILL / 'letras', self.dir / 'letras'):
            if (d / 'letras.json').is_file(): self.letras.update({k: [{**a, 'ruta': d / a['archivo']} for a in v] for k, v in lee(d / 'letras.json').items()})
    def letra(self, k):
        """La letra, o la que la marca dice usar si falta."""
        if k in self.letras: return k
        otra = self.d.get('si_falta_la_letra', {}).get(k)
        if not otra: fin(f'falta la letra «{k}»: su archivo va en {self.dir / "letras"}, con su línea en letras.json')
        return otra
    def css(self, estilo):
        usa = [self.d['letras'][x] for x in ('titular', 'texto', 'enfasis')] + estilo.get('letras', [])
        caras = ''.join(f"@font-face{{font-family:'{k}';src:url({a['ruta'].as_uri()}) format('woff2');font-weight:{a['peso']};font-style:{a['estilo']};{'font-stretch:' + a['ancho'] + ';' if a.get('ancho') else ''}}}" for k in dict.fromkeys(usa) for a in self.letras.get(k, []))
        papel = lambda v: ''.join(f'--{k}:{c};' for k, c in v.items()); P = self.d['papeles']; base = estilo.get('papel', next(iter(P)))
        propio = ''.join(f'{k}{{{v}}}' for k, v in self.d.get('css', {}).items())  # lo que la marca le hace a su titular
        return caras + ':root{' + ''.join(f"--{x}:'{self.letra(self.d['letras'][x])}';" for x in ('titular', 'texto', 'enfasis')) + papel(P[base]) + '}' + ''.join(f'.{k}{{{papel(v)}}}' for k, v in P.items()), propio if estilo.get('titular_de_la_marca') else ''


class Pieza:
    def __init__(self, carpeta, red=None):
        self.dir = Path(carpeta).resolve()
        if not (self.dir / 'pieza.json').is_file(): fin(f'no hay pieza.json en {self.dir}. Si el carrusel se hizo fuera (Figma, Canva, una carpeta de imágenes), entra con: node kit.mjs carrusel trae')
        self.d = lee(self.dir / 'pieza.json')
        self.red = red or self.d.get('red', 'instagram'); f = self.dir / 'redes' / f'{red}.json'
        if red and red != self.d.get('red', 'instagram'):
            if not f.is_file(): fin(f'falta {f}, con lo que cambia en {red}')
            r = lee(f); partes = {p['n']: p for p in self.d['partes']}
            for p in r.pop('partes', []): partes[p['n']] = {**partes.get(p['n'], {}), **p}
            for n in r.pop('quita', []): partes.pop(n, None)
            self.d = {**self.d, **r, 'red': red, 'partes': [partes[n] for n in sorted(partes)]}
        self.partes = {p['n']: p for p in self.d['partes']}; self.ns = list(self.partes); self.version = int(self.d.get('version', 1))
        if self.d['formato'] not in FORMATOS: fin(f'el formato «{self.d["formato"]}» no existe. Hay: ' + ', '.join(FORMATOS))
        self.marca = Marca(self.d['cuenta']); e = self.d.get('estilo') or 'base'
        self.estilo_dir = next((x for x in ((MARCAS / e.split('/')[0] / 'estilos' / e.split('/')[1]) if '/' in e else self.marca.dir / 'estilos' / e, SKILL / 'estilos' / e) if (x / 'estilo.json').is_file()), None)
        if not self.estilo_dir: fin(f'el estilo «{e}» no existe. Los de {self.d["cuenta"]}: ' + ', '.join(self.marca.d['estilos_carrusel']))
        self.estilo = lee(self.estilo_dir / 'estilo.json')

    def sale(self, n):
        """imagen o video. En un mixto lo dice cada lámina."""
        p = self.partes[n]
        if p.get('hecho'): return 'video' if p['hecho'].endswith('.mp4') else 'imagen'
        if self.red == 'linkedin': return 'imagen'
        return 'video' if p.get('clip') else FORMATOS[self.d['formato']] or p.get('sale') or fin(f'lámina {n}: en un mixto cada una dice si sale en «imagen» o en «video»')
    def dura(self, n): p = self.partes[n]; return float(p['clip']['dura'] if p.get('clip') else p.get('dura', DURA))
    def fps(self, n): return (self.partes[n].get('clip') or {}).get('fps', 30)
    def archivo(self, n):
        f = self.dir / 'laminas' / f'{n}.{self.red}.html'; return f if f.is_file() else self.dir / 'laminas' / f'{n}.html'
    def dibujo(self, n): return self.archivo(n).read_text('utf-8') if self.archivo(n).is_file() else fin(f'falta el dibujo {self.archivo(n)}')
    def de_estilo(self): f = self.estilo_dir / 'estilo.js'; return f.read_text('utf-8') if f.is_file() else ''
    def claves(self, n):
        """Todo lo que se lee en la lámina, con su nombre: 1, 2… de se_lee y los de rotulos."""
        p = self.partes[n]; return {**{str(i): t for i, t in enumerate(p.get('se_lee', []), 1)}, **p.get('rotulos', {})}
    def fotos_de(self, n):
        """Las fotos con ficha que usa: de la marca, o de la pieza si están en «fotos»."""
        if self.partes[n].get('hecho'): return []
        cu = self.dibujo(n); q = [(k, self.marca.fotos.get(k)) for k in re.findall(r'data-foto="([\w-]+)"', cu)]
        propias = {x['archivo']: x for x in self.d.get('fotos', [])}
        for r in self.recursos(n):
            if r.parent.name == 'fotos' and MARCAS in r.parents: q.append((r.stem, self.marca.fotos.get(r.stem)))
            elif self.dir in r.parents:
                k = r.relative_to(self.dir).as_posix(); x = propias.get(k) or propias.get(r.relative_to(self.dir).parent.as_posix()); q.append((k if k in propias else Path(k).parent.as_posix() if x else k, x))
        if self.partes[n].get('clip'): k = self.partes[n]['clip']['archivo']; q.append((k, propias.get(k)))
        return list({k: (k, x) for k, x in q}.values())
    def recursos(self, n):
        if self.partes[n].get('hecho'): return [self.dir / self.partes[n]['hecho']]
        q = []; cu = self.dibujo(n)
        for u in re.findall(r'''(?:src=|url\(|data-sec=|data-grabado=|data-trama=|href=)["']?((?:\{\{(?:bib|marca|estilo)\}\}|img|laminas)/[^"')\s>]+)''', cu + (self.estilo_dir / 'estilo.css').read_text('utf-8')):
            f = Path(self._ruta(u)); f = f if f.is_absolute() else self.dir / f; q += sorted(f.glob('*.webp')) if f.is_dir() else [f]
        for o, solo in re.findall(r'data-obj="([\w-]+)"( data-sin-sombra)?', cu): q += [BIB / 'objetos' / f'{o}-{x}.webp' for x in (('obj',) if solo else ('obj', 'som'))]
        for k in re.findall(r'data-foto="([\w-]+)"', cu): q.append(self.marca.fotos[k]['ruta'] if k in self.marca.fotos else fin(f'lámina {n}: la foto «{k}» no está en {self.marca.dir / "fotos/fotos.json"}'))
        if self.partes[n].get('clip'): q.append(self.dir / self.partes[n]['clip']['archivo'])
        for f in q:
            if not f.is_file(): fin(f'lámina {n}: falta el archivo {f}')
        return sorted(set(q))
    def _ruta(self, u): return u.replace('{{bib}}', str(BIB)).replace('{{marca}}', str(self.marca.dir)).replace('{{estilo}}', str(self.estilo_dir))
    def firma(self, n):
        """Cambia si cambia el texto, el dibujo, el movimiento, el estilo, la marca o una imagen de esa lámina. No depende de las demás."""
        h = hashlib.sha256(); p = self.partes[n]
        if not p.get('hecho'):
            for x in (json.dumps({k: p.get(k) for k in ('se_lee', 'rotulos', 'dura', 'clip')}, ensure_ascii=False, sort_keys=True), self.sale(n), self.dibujo(n), self.de_estilo(), (self.estilo_dir / 'estilo.css').read_text('utf-8'), ''.join(self.marca.css(self.estilo)).replace(MARCAS.as_uri(), '').replace(SKILL.as_uri(), '')): h.update(x.encode())
        for f in self.recursos(n): h.update(f.read_bytes())
        return h.hexdigest()

    # El HTML de una lámina: la marca, el estilo, su dibujo y el texto de pieza.json, que solo vive ahí.
    def html(self, n):
        cl = self.claves(n); usadas = set(); cu = self.dibujo(n)
        uri = lambda t: t.replace('{{bib}}', BIB.as_uri()).replace('{{marca}}', self.marca.dir.as_uri()).replace('{{estilo}}', self.estilo_dir.as_uri())
        cu = re.sub(r'data-foto="([\w-]+)"', lambda m: f'{m.group(0)} src="{self.marca.fotos[m.group(1)]["ruta"].as_uri()}"' if m.group(1) in self.marca.fotos else fin(f'lámina {n}: la foto «{m.group(1)}» no está en fotos.json'), uri(cu))
        def mete(m):
            modo, _, k = m.group(1).strip().rpartition(':')
            if k not in cl: fin(f'lámina {n}: el dibujo pide «{k}» y pieza.json no lo tiene')
            usadas.add(k); return f'<tspan data-k="{k}">{plano(cl[k])}</tspan>' if modo == 'svg' else f'<span data-k="{k}">{marcas(cl[k])}</span>'
        cu = re.sub(r'\{\{([^{}]+)\}\}', mete, cu); sobran = set(cl) - usadas
        if sobran: fin(f'lámina {n}: pieza.json tiene texto que el dibujo no pone: ' + ', '.join(sorted(sobran)))
        c = self.partes[n].get('clip'); datos = {'BIB': BIB.as_uri(), 'CARAS': {k: x.get('cara') for k, x in self.marca.fotos.items()}, 'CLIP': c and {'cuadros': (self.dir / '.armado' / f'clip-{n}').as_uri(), 'fps': self.fps(n), 'subtitulos': c.get('subtitulos', [])}}
        lee_ = lambda f: uri(Path(f).read_text('utf-8'))
        marca, propio = self.marca.css(self.estilo); fig = f'<script>{lee_(MOTOR / "figuras.js")}</script>' if 'data-figuras' in cu else ''
        return (f'<!doctype html><html lang="es"><head><meta charset="utf-8"><base href="{self.dir.as_uri()}/"><style>{marca}{lee_(MOTOR / "base.css")}{propio}{lee_(self.estilo_dir / "estilo.css")}</style>'
                f'<script>const {",".join(f"{k}={json.dumps(v)}" for k, v in datos.items())};{lee_(MOTOR / "base.js")}{uri(self.de_estilo())}</script>{fig}</head><body>{cu}</body></html>')
    def arma(self, n):
        self.frena(); d = self.dir / '.armado'; d.mkdir(exist_ok=True); f = d / f'{n}.{self.red}.html'; q = f.with_suffix(f'.{os.getpid()}'); q.write_text(self.html(n), 'utf-8'); os.replace(q, f); return f

    # ---------- Antes de armar ----------
    def frena(self):
        """Los permisos. Se mira antes de dibujar nada, también al corregir."""
        if getattr(self, '_libre', False): return
        q = []; dia = self.d.get('publica') or hoy()
        for n, p in self.partes.items():
            f = p.get('fuente') or {}
            if not f.get('nuestro') or f.get('que'): q += [f'lámina {n}, la fuente: {x}' for x in [permiso(f, self.d['cuenta'], dia)] if x]
            q += [f'lámina {n}, {k}: {x}' for k, y in self.fotos_de(n) for x in [permiso(y, self.d['cuenta'], dia) if y else 'no tiene ficha: va en «fotos» con de dónde sale y su permiso'] if x]
        q += [f'material «{m.get("que", "")}»: {x}' for m in self.d.get('material', []) for x in [permiso(m, self.d['cuenta'], dia)] if x]
        if q: fin('no se arma nada hasta resolver esto:\n  ' + '\n  '.join(dict.fromkeys(q)))
        self._libre = True


def permiso(x, cuenta, dia):
    """Lo que falta para poder usar ese material en esa cuenta y ese día, o nada. Los cuatro valores están en comun/fuentes-y-permisos.md."""
    p = x.get('permiso')
    if p == 'publico': return ''
    if p == 'autorizado':
        falta = [k for k in ('autorizado_por', 'fecha', 'cuentas') if not x.get(k)]
        if falta: return 'dice «autorizado» y falta ' + ', '.join(falta)
        if cuenta not in x['cuentas']: return f'el permiso es para {", ".join(x["cuentas"])}, no para {cuenta}. Se pregunta a {x["autorizado_por"].split(",")[0]}'
        return f'el permiso venció el {x["hasta"]}' if x.get('hasta') and x['hasta'] < dia else ''
    return {'preguntar': 'hace falta el sí de Pedro antes de armar. Se le pregunta qué se puede contar y en qué cuenta', 'nunca': 'está marcado «nunca»: se quita'}.get(p, 'falta decir el permiso: publico, autorizado, preguntar o nunca')


# ---------- Lo que se mira sin navegador ----------

FEO = [('«no es X, es Y»', r'\bno (es|era|fue|se trata de) [^.?!]{1,50}[,.:] ?(es|era|fue|se trata de|sino) '), ('pregunta que se contesta al lado', r'¿[^?]{1,25}\? +[A-ZÁÉÍÓÚ]'),
       ('fórmula de máquina', r'la clave (está|es)|lo que nadie te cuenta|el secreto|spoiler|esto lo cambia todo|vamos al grano|en definitiva|a fin de cuentas|la realidad es que|en un mundo (donde|en el que)|aquí viene lo interesante|quédate hasta el final|potenci|impulsa tu|al siguiente nivel'),
       ('raya, punto medio o comillas raras', r'[—–·“”]'), ('emoji', '[\U0001F300-\U0001FAFF]'), ('hueco para rellenar', r'_{3,}')]
PROMESA = r'\bgratis|\benlace|\blink\b|\bformulario|\bte (llama|manda|envia|escrib|paso|mando|envio)|\bplazas?\b|\bgarantiza|\bwebinar|\bdirecto\b|\bbio\b|\bcomenta [«"\']?[A-Z0-9]{3,}|\breserva(r|s)?\b|\bdiagnostico'
sin_tilde = lambda t: ''.join(c for c in unicodedata.normalize('NFD', t) if not unicodedata.combining(c))
NUM = r'\d[\d.,]*'
num = lambda x: re.sub(r'[.,](?=\d{3}\b)', '', x).strip('.,')

def del_texto(P, trans=None):
    """Devuelve (errores, en espera, avisos)."""
    e, s, a = [], [], []; d = P.d; c = d.get('cierre') or {}; dia = d.get('publica') or hoy(); solo = P.d['formato'] == 'carrusel_texto'
    if (d.get('estilo') or 'base') not in P.marca.d['estilos_carrusel'] and not d.get('origen'): e.append(f'el estilo {d.get("estilo")} no es de {d["cuenta"]}')
    if not 2 <= len(P.ns) <= (20 if P.red == 'linkedin' else 10): e.append(f'{len(P.ns)} láminas: en {P.red} van de 2 a {20 if P.red == "linkedin" else 10}')
    if P.ns != list(range(1, len(P.ns) + 1)): e.append('las láminas no van numeradas seguidas')
    if d['formato'] == 'carrusel_mixto' and P.red != 'linkedin' and len({P.sale(n) for n in P.ns}) < 2: a.append('es mixto y todas salen igual')
    todo_n = {n: ' '.join(limpio(t) for t in P.claves(n).values()) + ' ' + ' '.join(x['dice'] for x in (P.partes[n].get('clip') or {}).get('subtitulos', [])) for n in P.ns}
    escrito = ' '.join(todo_n.values()) + ' ' + d.get('pie', '')
    e += [f'sale «{x}», que está en nombres_reservados' for x in d.get('nombres_reservados', []) if dentro(x, escrito)]

    # El cierre: lo que se ve y el pie tienen que decir lo mismo que lo confirmado
    fin_ = sin_tilde(todo_n[P.ns[-1]] + ' ' + d.get('pie', '')) if P.ns else ''; m = re.search(PROMESA, fin_, re.I)
    if not c.get('pide'): e.append('el cierre no dice qué se pide (cierre.pide). Si no pide nada, se escribe «Nada»')
    if m and not c.get('entrega') and not c.get('no_promete'): e.append(f'el final o el pie dicen «{m.group(0).strip()}» y cierre.entrega está vacío: se escribe qué se promete, o en cierre.no_promete por qué no es una promesa')
    if c.get('entrega'):
        if not c.get('confirmado_por'): s.append(f'el cierre promete «{c["entrega"]}» y nadie lo confirmó')
        if not c.get('vence'): s.append('falta hasta cuándo vale el cierre: una fecha en cierre.vence, o «no vence»')
        elif c['vence'] != 'no vence' and c['vence'] < dia: e.append(f'el cierre venció el {c["vence"]} y se publica el {dia}: hace falta otro')
    for k in (P.marca.d['letras'].values()):
        if k not in P.marca.letras: s.append(f'falta la letra «{k}»: sale con {P.marca.letra(k)} y solo vale como prueba')

    # Los números: cada uno, en una fuente o en una cuenta escrita
    fuentes = ' '.join(' '.join(str(v) for v in (p.get('fuente') or {}).values()) for p in P.partes.values()); hay = {num(x) for x in re.findall(NUM, fuentes)}
    for n in P.ns:  # una lista numerada del 1 al 27 no son 27 cifras: alcanza con que el 27 tenga fuente
        s_ = sorted({int(t) for t in P.partes[n].get('rotulos', {}).values() if re.fullmatch(r'\d{1,3}', t)})
        if len(s_) > 2 and s_ == list(range(1, len(s_) + 1)) and str(s_[-1]) in hay: hay |= set(map(str, s_))
    for sitio, t in [(f'lámina {n}', x) for n, x in todo_n.items()] + [('el pie', d.get('pie', ''))]:
        for x in dict.fromkeys(num(y) for y in re.findall(NUM, t)):
            if x and x not in hay and not (len(x) == 1 and not re.search(re.escape(x) + r'\s?[%€$]', t)): e.append(f'{sitio}: el {x} no está en ninguna fuente ni en ninguna cuenta (fuente.que, fuente.cuenta o fuente.nuestro)')

    antes = None; fotos = {}; vivas = 0
    for n, p in P.partes.items():
        L = f'lámina {n}: '; tx = P.claves(n); todo = todo_n[n]; f = p.get('fuente') or {}
        if p.get('hecho'): continue
        if P.sale(n) == 'video' and not p.get('clip') and not p.get('se_mueve'): e.append(L + 'falta escribir qué se mueve (quién hace qué y en qué acaba)')
        if not f.get('que') and not f.get('nuestro'): e.append(L + 'no dice de dónde sale: fuente.que con su minuto, o fuente.nuestro si es nuestro')
        elif f.get('que') and (len(palabras(f['que'])) < 4 or (re.search(r'youtube|instagram|vídeo|video|reel', f['que'], re.I) and not re.search(r'\d+:\d\d', str(f.get('minuto', ''))))): e.append(L + 'la fuente no basta: qué dijo, en qué vídeo y en qué minuto')
        w = len(re.findall(r'[^\W\d]\w*', ' '.join(limpio(t) for t in tx.values()))); tope = 85 if p.get('composicion') == 'tabla' else 70 if solo else 60
        if w > tope: e.append(L + f'{w} palabras: son dos láminas')
        elif w > tope - 15: a.append(L + f'{w} palabras: puede que sobre una idea')
        raros = {x for t in tx.values() for x in t if ord(x) > 255 and x not in '€…'}
        if raros: e.append(L + 'las letras no traen este signo, se dibuja: ' + ' '.join(sorted(raros)))
        for t in tx.values():
            a += [L + f'{nom}: {limpio(t)}' for nom, r in FEO if re.search(r, limpio(t), re.I)]
            a += [L + f'frase larga: {fr}' for fr in re.split(r'(?<=[.!?])\s+', limpio(t)) if len(re.findall(r'\w+', fr)) > 28]
        if not p.get('composicion'): e.append(L + 'falta decir la composición')
        elif antes == p['composicion']: e.append(L + f'repite la composición de la anterior ({antes})')
        antes = p.get('composicion')
        # Lo vivo: las palabras de su minuto que se quedaron en la lámina
        if p.get('vivo'):
            vivas += 1
            if not dentro(p['vivo'], todo): e.append(L + f'dice que conserva «{p["vivo"]}» y no se lee en la lámina')
        for k, x in P.fotos_de(n):
            if not x: continue
            if x.get('quien'): fotos.setdefault(k, set()).add(n)
            if x.get('boca') == 'hablando' and not p.get('clip') and P.sale(n) == 'imagen': e.append(L + f'en la foto «{k}» sale con la boca a media palabra')
            if x.get('quien') and not x.get('cara') and 'data-cara' not in P.dibujo(n): e.append(L + f'sale {x["quien"]} y no se sabe dónde está su cara: campo «cara» en su ficha')
        cu = P.dibujo(n)
        if n > 1 and 'class="pase' in cu: e.append(L + 'la frase con flecha va solo en la portada')
        fuera = {h.upper() for h in re.findall(r'#[0-9A-Fa-f]{6}\b', re.sub(r'<!--.*?-->', '', cu, flags=re.S))} - {h.upper() for h in P.marca.d['colores'] + P.estilo.get('colores', [])}
        if fuera: e.append(L + 'colores fuera de la marca: ' + ', '.join(sorted(fuera)) + '. Mejor var(--tinta), var(--acento)…')
    e += [f'la foto {q} sale en las láminas {sorted(ns)}: una foto, una lámina' for q, ns in fotos.items() if len(ns) > 1]
    if P.marca.d.get('habla', '').startswith('Pedro') and not d.get('origen') and vivas * 2 < len(P.ns): e.append(f'solo {vivas} de {len(P.ns)} láminas conservan palabras suyas (campo «vivo»): hace falta la mitad')
    if not d.get('origen') and not d.get('portada'): e.append('falta «portada»: el nombre de su esqueleto, para no repetirla en la tanda')
    if trans: x, y = citas(P, trans); e += x; a += y
    q = lambda l: list(dict.fromkeys(l)); return q(e), q(s), q(a)


def citas(P, carpeta):
    """Cada «cita» de una fuente, cada «vivo» y cada subtítulo, contra la transcripción y cerca de su minuto."""
    T = {}
    for f in Path(carpeta).rglob('*.json3'):
        k = f.name.split('.')[0]; W = T.setdefault(k, [])
        if W: continue
        for ev in lee(f)['events']:
            for g in ev.get('segs', []): W += [((ev.get('tStartMs', 0) + g.get('tOffsetMs', 0)) / 1000, x) for x in palabras(g.get('utf8', ''))]
    e, a = [], []; seg = lambda t: sum(int(x) * 60 ** i for i, x in enumerate(reversed(t.split(':'))))
    for f in Path(carpeta).rglob('*.txt'):  # «25:02  lo que dice», en un archivo que empieza por la fecha del vídeo: 20-dic-….txt
        for m, dice in re.findall(r'(?m)^(\d+(?::\d\d)+)\s+(.+)$', f.read_text('utf-8')): T.setdefault(f.stem, []).extend((seg(m), x) for x in palabras(dice))
    es = lambda k, que: re.sub(r'^Youtube-', '', k) in que or bool((d := re.match(r'(\d{1,2})-([a-z]{3})', k)) and re.search(rf'\b{d[1]} {d[2]}', que))
    for n, p in P.partes.items():
        f = p.get('fuente') or {}; k = next((k for k in T if es(k, str(f.get('que', '')) + str(f.get('video', '')))), None); c = p.get('clip') or {}
        q = re.findall(r'«([^»]{8,})»', str(f.get('que', ''))) + ([p['vivo']] if p.get('vivo') else []) + [' '.join(x['dice'] for x in c.get('subtitulos', []))] * bool(c)
        if not k:
            if q and not f.get('nuestro'): a.append(f'lámina {n}: no hay transcripción de su fuente, las citas quedan sin comparar')
            continue
        m = [seg(x) for x in re.findall(r'\d+(?::\d\d)+', str(f.get('minuto', '')))] or [0]; W = [x for x in T[k] if min(m) - 40 <= x[0] <= max(m) + 60]
        for t in q:
            b = palabras(t)
            if b and not any([x[1] for x in W[i:i + len(b)]] == b for i in range(len(W) - len(b) + 1)): e.append(f'lámina {n}: «{t[:80]}» no está así en la transcripción cerca de {f.get("minuto")}')
    return e, a
