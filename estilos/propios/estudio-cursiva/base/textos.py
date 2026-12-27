#!/usr/bin/env python3
"""textos.py GRUPOS.json TEXTOS.ass — escribe los subtítulos del estilo, con sus entradas fotograma a fotograma. Lo llama armar.py.
Cada grupo: ini, fin, y (línea de base), clase (sube | seco | negrita | cursiva | cursiva-arriba), palabras [[texto, segundo]…], cursiva [texto, segundo], sale (funde | corta)."""
import json,sys
F=.04
SUBE=[(142,.15),(96,.35),(64,.52),(40,.66),(22,.82),(10,.94),(2,1)]           # cuánto falta para llegar (px) y opacidad, por fotograma
CURSIVA=[(66,.22,9),(44,.36,6),(28,.5,4),(18,.62,2.4),(10,.7,1.2),(6,.77,.5),(3,.82,0),(1,.87,0),(0,.91,0),(0,.95,0),(0,.98,0)]
NEGRITA=[(.85,10),(.88,8),(.91,6.2),(.94,4.2),(.97,2.6),(1,1.2),(1,.4)]
BAJO=95                                                                       # de la base del subtítulo a la base de la cursiva
SALE=[.97,.87,.72,.55,.35,.18]
CUERPO=dict(base=90,negrita=130,cursiva=238)
JUNTAS=dict(Dicho=-2,Entra=-2,Negrita=-3,Cursiva=-11)                         # espacio entre letras: negativo solo anda dentro de la línea (\\fsp); en el estilo se ignora
PIE=dict(base=.2262,negrita=.2213,cursiva=.1983)                              # con Alignment 2, \pos es el pie de la caja: cuánto hay que bajar para que `y` sea la línea de base
base=lambda y,q='base',t=None:round(y+PIE[q]*(t or CUERPO[q]))
r=lambda t:round(t/F)*F
def T(t): c=round(t*100);return f"{c//360000}:{c//6000%60:02d}:{c//100%60:02d}.{c%100:02d}"
a=lambda o:f"\\alpha&H{round(255*(1-o)):02X}&"
ev=[]
def pon(t0,t1,estilo,txt,capa=0):
    j=JUNTAS[estilo];txt=f"{{\\fsp{j}}}"+(txt.replace(' ',f"{{\\fsp14}} {{\\fsp{j}}}") if estilo=='Cursiva' else txt)
    if t1>t0+1e-6: ev.append((t0,f"Dialogue: {capa},{T(t0)},{T(t1)},{estilo},0,0,0,{txt}"))
def linea(ws,k,o):
    """La línea entera, con solo la palabra k a la vista: así cada palabra cae justo en su lugar."""
    return ' '.join((f"{{{a(o)}}}{w}{{\\alpha&HFF&}}" if i==k else w) for i,w in enumerate(ws))
for g in json.load(open(sys.argv[1],encoding='utf-8')):
    ini,fin,y,cl=r(g['ini']),r(g['fin']),g['y'],g['clase'];ws=[w for w,_ in g['palabras']];cur=g.get('cursiva');junto=' '.join(ws)
    funde=g.get('sale')=='funde';quieto=fin-F*len(SALE) if funde else fin
    dicho=junto if not cur else (cur[0]+'\\N'+junto if cl=='cursiva-arriba' else junto+'\\N'+cur[0])
    # El renglón 'Dicho' lleva el grupo entero y sus tiempos; cuando hay entrada, lo que se ve son las capas de 'Entra' y 'Cursiva'.
    if cl=='seco' and not funde and not cur:
        pon(ini,fin,'Dicho',f"{{\\pos(540,{base(y)})}}{dicho}");continue
    if cl!='seco' or cur or funde: pon(ini,fin,'Dicho',f"{{\\pos(540,{base(y)}){a(0)}}}{dicho}")
    if cl=='negrita':
        tam=g.get('tam');tg=f"\\fs{tam}" if tam else ''
        for i,(o,b) in enumerate(NEGRITA): pon(ini+i*F,min(ini+(i+1)*F,quieto),'Negrita',f"{{\\pos(540,{base(y,'negrita',tam)}){tg}{a(o)}\\blur{b}}}{junto}")
        pon(ini+len(NEGRITA)*F,quieto,'Negrita',f"{{\\pos(540,{base(y,'negrita',tam)}){tg}}}{junto}");est,yb='Negrita',y
    else:
        yb=base(y+(112 if cl=='cursiva-arriba' else 0))
        for k,(w,t) in enumerate(g['palabras']):
            t=max(ini,r(t)-F)
            if cl=='seco': pon(ini,quieto,'Entra',f"{{\\pos(540,{yb})}}{junto}");break
            for i,(d,o) in enumerate(SUBE): pon(t+i*F,min(t+(i+1)*F,quieto),'Entra',f"{{\\pos(540,{yb+d})\\alpha&HFF&}}"+linea(ws,k,o))
            pon(t+len(SUBE)*F,quieto,'Entra',f"{{\\pos(540,{yb})\\alpha&HFF&}}"+linea(ws,k,1))
        est=tg=''
    if cur:
        yc=base(y+32 if cl=='cursiva-arriba' else y+BAJO,'cursiva');t=r(cur[1])-F
        ent=[(0,o,0) for o in (.35,.55,.72,.88)] if cl=='cursiva-arriba' else CURSIVA
        for i,(d,o,b) in enumerate(ent): pon(t+i*F,min(t+(i+1)*F,quieto),'Cursiva',f"{{\\pos(540,{yc+d}){a(o)}\\blur{b}}}{cur[0]}",1)
        pon(t+len(ent)*F,quieto,'Cursiva',f"{{\\pos(540,{yc})}}{cur[0]}",1)
    if funde:
        for i,o in enumerate(SALE):
            x=quieto+i*F
            if cl=='negrita': pon(x,x+F,'Negrita',f"{{\\pos(540,{base(y,'negrita',tam)}){tg}{a(o)}}}{junto}")
            else: pon(x,x+F,'Entra',f"{{\\pos(540,{yb}){a(o)}}}{junto}")
            if cur: pon(x,x+F,'Cursiva',f"{{\\pos(540,{yc}){a(o)}}}{cur[0]}",1)
est=lambda n,f,t,sx=100:f"Style: {n},{f},{t},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,{sx},100,0,0,1,0,0,2,0,0,0,1"
open(sys.argv[2],'w',encoding='utf-8').write("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\nScaledBorderAndShadow: yes\nYCbCr Matrix: TV.709\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
 +'\n'.join([est('Dicho','Inter Medium',CUERPO['base']),est('Entra','Inter Medium',CUERPO['base']),est('Negrita','Inter Bold',CUERPO['negrita']),est('Cursiva','Fraunces Cursiva',CUERPO['cursiva'],112)])
 +"\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"+'\n'.join(e.replace(',0,0,0,',',,0,0,0,,',1) for _,e in sorted(ev,key=lambda e:e[0]))+'\n')
print(len(ev),'renglones')
