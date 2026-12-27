#!/usr/bin/env python3
"""El mando de los carruseles. PIEZA es la carpeta de un carrusel, con su pieza.json y sus laminas/.

Empezar
  prepara                                     dice si falta algo instalado
  esqueletos [--cuenta escala --a DÓNDE]      las portadas y láminas para partir. Con --a, las dibuja en los colores de esa marca, en una hoja .jpg o en una carpeta
  nuevo PIEZA --cuenta C --formato F --laminas N [--estilo E] [--portada P]     F: quieto, animado, mixto o texto
  trae PIEZA --cuenta C --de "quién y dónde" --permiso P ARCHIVOS...            un carrusel hecho fuera (Figma, Canva, una carpeta)
  fotogramas VIDEO 16:55 [SALIDA.jpg]         doce fotogramas alrededor de ese momento, para elegir una foto

Hacer
  textos PIEZA [--transcripciones CARPETA]    los titulares seguidos y lo que no cuadra, sin dibujar
  foto PIEZA [1 4]                            las láminas, en grande y a tamaño de móvil
  tira PIEZA 1 4                              la acción de esas láminas en nueve fotogramas
  comprueba PIEZA [3]                         todo lo que se puede medir

Entregar
  saca PIEZA [--borrador] [--rehace "por qué"]                  la versión, en versiones/vN/RED/
  nota PIEZA --lamina 3 --quien Carlos --dice "..."             abre una nota. En vez de un número: pie, cierre o estilo
  resuelve PIEZA --resumen "..." [--tambien 4 "por qué"] [--quita 5 "por qué"] [--suma 6 "por qué"]
  vuelve PIEZA v1                             recupera el texto y los dibujos de una versión
  tanda CARPETA [--publicado publicado.json]  varios a la vez: qué se repite entre ellos y con lo ya publicado
  pagina SALIDA.html PIEZA="qué es" [...] [--titulo "..."]      una sola página para mirarlos. También una carpeta de imágenes: CARPETA="título|texto"

  --red linkedin   usa lo que diga redes/linkedin.json encima de pieza.json
"""
import argparse, shutil, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.dont_write_bytecode = True
from pieza import *
from ver import *
from salida import *

ESQ = SKILL / 'esqueletos'
def esqueletos(): return lee(ESQ / 'esqueletos.json')

def nuevo(a):
    d = Path(a.pieza); f = 'carrusel_' + a.formato; E = esqueletos()
    if (d / 'pieza.json').exists(): fin(f'{d} ya tiene una pieza')
    if f not in FORMATOS: fin('el formato es quieto, animado, mixto o texto')
    M = Marca(a.cuenta)
    if a.estilo not in M.d['estilos_carrusel']: fin(f'el estilo {a.estilo} no es de {a.cuenta}. Los suyos: ' + ', '.join(M.d['estilos_carrusel']))
    if a.portada and a.portada not in E: fin(f'no hay esqueleto «{a.portada}». Míralos con: node kit.mjs carrusel esqueletos')
    (d / 'laminas').mkdir(parents=True); (d / 'img').mkdir(exist_ok=True); mueve = f in ('carrusel_animado', 'carrusel_mixto'); q = E.get(a.portada, {})
    parte = lambda n: {'n': n, 'funcion': 'gancho' if n == 1 else 'cierre' if n == a.laminas else '', **({'sale': 'imagen'} if f == 'carrusel_mixto' else {}), 'se_lee': q.get('se_lee', ['']) if n == 1 else [''], 'rotulos': q.get('rotulos', {}) if n == 1 else {}, **({'se_mueve': ''} if mueve else {}), 'vivo': '', 'composicion': a.portada if n == 1 and a.portada else '', 'fuente': {'que': '', 'minuto': '', 'permiso': ''}}
    escribe(d / 'pieza.json', {'cuenta': a.cuenta, 'red': 'instagram', 'formato': f, 'estilo': a.estilo, 'portada': a.portada or '', 'idea': '', 'para_que': '', 'se_parece_a': '', 'publica': None, 'cierre': {'pide': '', 'entrega': '', 'confirmado_por': '', 'vence': ''}, 'fotos': [], 'pie': '', 'partes': [parte(n) for n in range(1, a.laminas + 1)], 'version': 1})
    for n in range(1, a.laminas + 1): (d / 'laminas' / f'{n}.html').write_text((ESQ / f'{a.portada}.html').read_text('utf-8') if n == 1 and a.portada else '<!-- Qué se ve -->\n<h1>{{1}}</h1>\n' + ('<script>anima(t=>{},1.8)</script>\n' if f == 'carrusel_animado' else ''), 'utf-8')
    print(f'{d}: primero el texto en pieza.json, después las láminas. Para partir de algo: {ESQ}, {MARCAS}/*/estilos/*/modelo y {SKILL}/ejemplos')

def muestra_esqueletos(cuenta, a):
    E = esqueletos()
    if not a: [print(f'{k:22} {"portada" if x["portada"] else "interior":9} {x["para"]}') for k, x in E.items()]; return
    d = Path(tempfile.mkdtemp()); (d / 'laminas').mkdir(); M = Marca(cuenta); foto = next(iter(M.fotos), None); P = []
    for k, x in E.items():
        h = (ESQ / f'{k}.html').read_text('utf-8')
        if 'data-foto' in h and not foto: continue
        n = len(P) + 1; (d / 'laminas' / f'{n}.html').write_text(h if (set(re.findall(r'data-foto="([\w-]+)"', h)) <= set(M.fotos)) else re.sub(r'data-foto="[\w-]+"', f'data-foto="{foto}"', h), 'utf-8'); P.append({'n': n, 'se_lee': x['se_lee'], 'rotulos': x.get('rotulos', {}), 'fuente': {'nuestro': 'muestra'}, 'composicion': k})
    escribe(d / 'pieza.json', {'cuenta': cuenta, 'formato': 'carrusel_quieto', 'estilo': 'base', 'idea': 'esqueletos', 'partes': P}); Q = Pieza(d); a = Path(a)
    if a.suffix: hoja_de(Q, Q.ns, a)
    else:
        a.mkdir(parents=True, exist_ok=True)
        with Navegador() as nav: [(a / f'{n:02d}-{Q.partes[n]["composicion"]}.jpg').write_bytes(ve(Q, n, nav)[-1]) for n in Q.ns]
    for x, y in reparte(mira_una, [(str(d), 'instagram', n) for n in Q.ns]): [print('ERROR ', P[int(re.search(r'\d+', z).group()) - 1]['composicion'], z) for z in x]
    shutil.rmtree(d)

def trae(a):
    """Entra tal cual, queda como v1 y desde ahí se corrige lámina a lámina."""
    d = Path(a.pieza); F = [Path(x).resolve() for x in a.archivos]
    if (d / 'pieza.json').exists(): fin(f'{d} ya tiene una pieza')
    if mal := [f.name for f in F if f.suffix.lower() not in ('.png', '.jpg', '.jpeg', '.mp4') or not f.is_file()]: fin('solo entran PNG, JPG o MP4, uno por lámina y en orden: ' + ', '.join(mal))
    Marca(a.cuenta); (d / 'laminas').mkdir(parents=True); mueve = {f.suffix.lower() == '.mp4' for f in F}; P = []
    for n, f in enumerate(F, 1): q = f'laminas/{n}{f.suffix.lower()}'; shutil.copyfile(f, d / q); P.append({'n': n, 'hecho': q, 'se_lee': [], 'composicion': '', 'fuente': {'que': a.de, 'permiso': a.permiso}})
    escribe(d / 'pieza.json', {'cuenta': a.cuenta, 'red': 'instagram', 'formato': 'carrusel_mixto' if len(mueve) > 1 else 'carrusel_animado' if True in mueve else 'carrusel_quieto', 'estilo': 'base', 'origen': a.de, 'idea': '', 'cierre': {'pide': '', 'entrega': '', 'confirmado_por': '', 'vence': ''}, 'fotos': [], 'pie': '', 'partes': P, 'version': 1})
    X = Pieza(d); saca(X, importa=True); [print('  ' + x) for x in sum((del_dibujo(X, n, None)[0] for n in X.ns), [])]
    print('Para cambiar una lámina: node kit.mjs carrusel nota, y en su parte se quita «hecho» y se dibuja laminas/N.html. Las demás salen idénticas.')

def fotogramas(video, cuando, sal):
    s = sum(float(x) * 60 ** i for i, x in enumerate(reversed(cuando.split(':')))); T = [max(0, s - 3 + i * .55) for i in range(12)]
    with Navegador() as nav:
        q = [corre('ffmpeg', '-v', 'error', '-threads', 2, '-ss', t, '-i', video, '-frames:v', 1, '-vf', 'scale=960:-2,' + A_JPG, '-f', 'image2pipe', '-c:v', 'mjpeg', '-q:v', 3, '-', text=False).stdout for t in T]; r = [f'{int(t // 60)}:{t % 60:05.2f}' for t in T]
        hoja(nav, [q[i:i + 3] for i in range(0, 12, 3)], sal, 620, rot=[r[i:i + 3] for i in range(0, 12, 3)])
    print(f'La elegida: node kit.mjs ffmpeg -ss SEGUNDOS -i VIDEO -frames:v 1 foto.webp, y su fila en fotos.json. Boca cerrada o sonriendo, nunca a media palabra.')

def tanda(carpeta, publicado):
    """Lo que se repite entre varios. No mira si son buenos."""
    Q = [Pieza(f.parent) for f in sorted(Path(carpeta).glob('*/pieza.json'))]; pub = lee(publicado) if publicado else []; mal = []; n_ = lambda P: P.dir.name
    if len(Q) < 2: fin(f'en {carpeta} hay {len(Q)} carruseles')
    for P in Q: print(f'{n_(P):34} {P.d["formato"][9:]:8} {P.d.get("estilo", "base"):22} portada: {P.d.get("portada") or "?":20} {P.d.get("idea", "")[:60]}')
    fam = lambda t: {x for x in palabras(t) if len(x) > 4}; par = lambda a, b: len(fam(a) & fam(b)) / max(1, min(len(fam(a)), len(fam(b))))
    for i, P in enumerate(Q):
        for O in Q[:i]:
            if P.d['cuenta'] != O.d['cuenta']: continue
            if par(P.d['idea'], O.d['idea']) > .5: mal.append(f'{n_(O)} y {n_(P)} parecen la misma idea')
            if P.d.get('portada') and (P.d['portada'], P.d.get('estilo')) == (O.d.get('portada'), O.d.get('estilo')): mal.append(f'{n_(O)} y {n_(P)} tienen la misma portada: {P.d["portada"]} en {P.d["estilo"]}')
            if (f := {k for n in P.ns for k, x in P.fotos_de(n) if x and x.get('quien')} & {k for n in O.ns for k, x in O.fotos_de(n) if x and x.get('quien')}): mal.append(f'{n_(O)} y {n_(P)} usan la misma foto: {", ".join(sorted(f))}')
            if palabras(P.d['cierre'].get('pide', '')) == palabras(O.d['cierre'].get('pide', '')) and P.d['cierre'].get('pide'): mal.append(f'{n_(O)} y {n_(P)} cierran igual: {P.d["cierre"]["pide"]}')
        for x in pub:
            if par(P.d['idea'] + ' ' + limpio(' '.join(P.claves(P.ns[0]).values())), x['idea']) > .5: mal.append(f'{n_(P)} se parece a algo ya publicado el {x.get("fecha", "?")}: {x["idea"]}')
    for P0 in {P.d.get('estilo', 'base'): P for P in Q}.values():
        k = sum(P.d.get('estilo', 'base') == P0.d.get('estilo', 'base') for P in Q); t = P0.estilo.get('maximo_de_cada_diez', 4)
        if len(Q) > 4 and k > max(1, round(t * len(Q) / 10)): mal.append(f'{k} de {len(Q)} van en {P0.estilo["nombre"]}: el tope es {t} de cada diez')
    [print('REPITE ', x) for x in mal]; print(f'{len(Q)} carruseles, {len(mal)} repeticiones' + ('' if publicado else '. No se comparó con lo publicado: falta --publicado')); return mal

def prepara():
    mal = [x for x in ('ffmpeg', 'ffprobe') if not shutil.which(x)] + (['Python 3.10 o más nuevo'] if sys.version_info < (3, 10) else []); v = ''
    try:
        with Navegador() as n: v = n.b.version
    except Exception as x: mal.append(f'playwright con su Chromium ({str(x).splitlines()[0][:120]})')
    M = [Marca(f.parent.name) for f in sorted(MARCAS.glob('*/marca.md')) if (f.parent / 'carruseles.md').is_file()]
    if not M: mal.append(f'la carpeta de marcas, en {MARCAS}')
    mal += [f'{m.d["cuenta"]}: {a["archivo"]}' for m in M for q in m.letras.values() for a in q if not a['ruta'].is_file()] + [f'{m.d["cuenta"]}: {k}' for m in M for k, x in m.fotos.items() if not x['ruta'].is_file()]
    if mal: fin('falta: ' + '; '.join(mal))
    print(f'Está todo. Python {sys.version.split()[0]}, Chromium {v}. Marcas: ' + ', '.join(m.d['cuenta'] for m in M))

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q = p.add_subparsers(dest='modo', required=True, metavar='ORDEN')
    def orden(n, *a, pieza=True):
        x = q.add_parser(n)
        if pieza: x.add_argument('pieza'); x.add_argument('--red')
        for f, k in a: x.add_argument(f, **k)
    si, par, tr_ = {'required': True}, {'nargs': 2, 'action': 'append', 'default': [], 'metavar': ('N', 'POR_QUÉ')}, ('--transcripciones', {}); L = ('laminas', {'nargs': '*', 'type': int}); B = ('--borrador', {'action': 'store_true'})
    orden('prepara', pieza=False); orden('esqueletos', ('--cuenta', {'default': 'secundaria'}), ('--a', {}), pieza=False)
    orden('nuevo', ('--cuenta', si), ('--formato', si), ('--laminas', {'type': int, 'default': 6}), ('--estilo', {'default': 'base'}), ('--portada', {})); orden('trae', ('archivos', {'nargs': '+'}), ('--cuenta', si), ('--de', si), ('--permiso', si))
    orden('fotogramas', ('video', {}), ('cuando', {}), ('salida', {'nargs': '?', 'default': 'fotogramas.jpg'}), pieza=False)
    orden('textos', tr_); orden('comprueba', L, tr_); orden('foto', L); orden('tira', L); orden('saca', B, ('--rehace', {'default': ''}), tr_)
    orden('nota', ('--lamina', {'nargs': '+', **si}), ('--quien', si), ('--dice', si), ('--version', {'type': int})); orden('resuelve', ('--resumen', si), ('--tambien', par), ('--quita', par), ('--suma', par), B, tr_); orden('vuelve', ('version', {}))
    orden('tanda', ('carpeta', {}), ('--publicado', {}), pieza=False); orden('pagina', ('salida', {}), ('piezas', {'nargs': '+'}), ('--titulo', {'default': 'Carruseles'}), ('--intro', {'default': ''}), pieza=False); a = p.parse_args()
    if a.modo == 'prepara': return prepara()
    if a.modo == 'esqueletos': return muestra_esqueletos(a.cuenta, a.a)
    if a.modo == 'nuevo': return nuevo(a)
    if a.modo == 'trae': return trae(a)
    if a.modo == 'fotogramas': return fotogramas(a.video, a.cuando, a.salida)
    if a.modo == 'tanda': sys.exit(bool(tanda(a.carpeta, a.publicado)))
    if a.modo == 'pagina': return pagina(a.salida, [(x.partition('=')[0], x.partition('=')[2]) for x in a.piezas], a.titulo, a.intro)
    P = Pieza(a.pieza, a.red); ns = getattr(a, 'laminas', None) or P.ns; r = '' if P.red == 'instagram' else '-' + P.red
    if a.modo == 'textos':
        for n in P.ns: t = [limpio(x) for x in P.claves(n).values()] or ['(hecha fuera)']; print(f'{n}. {t[0]}'); [print(f'     {x}') for x in t[1:]]
        P.frena(); q = del_texto(P, a.transcripciones); [print(k, x) for k, l in zip(('ERROR    ', 'EN ESPERA', 'AVISO    '), q) for x in l]; sys.exit(bool(q[0]))
    if a.modo == 'comprueba': sys.exit(bool(comprueba(P, ns, trans=a.transcripciones)[0]))
    if a.modo == 'foto': hoja_de(P, ns, P.dir / f'pruebas/hoja{r}.jpg', P.dir / f'pruebas/movil{r}.jpg')
    if a.modo == 'tira':
        with Navegador() as nav: hoja(nav, [ve(P, n, nav, 9, 88) for n in ns], P.dir / 'pruebas/tira.jpg', 260, rot=[[f'{n} · {i + 1} de 9' for i in range(9)] for n in ns])
    if a.modo == 'saca': saca(P, a.borrador, a.rehace, a.transcripciones)
    if a.modo == 'nota': nota(P, a.lamina, a.quien, a.dice, a.version)
    if a.modo == 'resuelve': resuelve(P, a.resumen, a.tambien, a.quita, a.suma, a.borrador, a.transcripciones)
    if a.modo == 'vuelve': vuelve(P, a.version)

if __name__ == '__main__':
    try: main()
    except Alto as x: sys.exit(f'PARA: {x}')
