#!/usr/bin/env python3
"""La imagen sin textos: cortes, zoom que respira y encuadre que sigue a la cara. Lo llama armar.py, que le pasa los datos y la cara de
cada fotograma. Los tiempos de `cortes` son de la fuente; los de `zoom`, del clip."""
import subprocess,numpy as np,cv2
from comun import a_4k
FPS=25;AN,AL=3840,2160
def suave(x): return 1-(1-x)**3
def curva(t,ZOOM):
    """Puntos [segundo, zoom, forma]: 'corte' salta, 'empuje' llega frenando, 'lento' va parejo."""
    ant=ZOOM[0]
    for p in ZOOM[1:]:
        if t<p[0]-1e-6:
            if p[2]=='corte': return ant[1]
            x=(t-ant[0])/(p[0]-ant[0]);x=suave(x) if p[2]=='empuje' else x*x*(3-2*x)
            return ant[1]+(p[1]-ant[1])*x
        ant=p
    return ant[1]
def limpio(fuente,D,caras,salida):
    """`caras`: por fotograma de la fuente, barbilla, izquierda y derecha de la cara en píxeles de 3840 × 2160, o None."""
    CORTES,ZOOM,FIJO,NEGRO=D['cortes'],D['zoom'],D.get('fijo',0),D.get('negro',0)
    TOPE=D.get('barbilla',1195)   # lo más abajo que puede quedar la barbilla en el clip: la línea de base del texto menos 75
    zoom=lambda t: curva(t,ZOOM)
    C={n:(i+d)/2 for n,(b,i,d) in caras.items()};B={n:b for n,(b,i,d) in caras.items()}
    # centro de la cara, tramo por tramo, muy suavizado para que siga sin que se note
    ruta=[]
    for a,b in CORTES:
        n0,n1=round(a*FPS),round(b*FPS);x=np.array([C.get(n) or np.nan for n in range(n0,n1)],float)
        ok=~np.isnan(x)
        if not ok.any(): raise SystemExit(f'entre {a} y {b} s no se ve ninguna cara: este estilo es de una sola cámara, la de frente')
        x=np.interp(np.arange(len(x)),np.flatnonzero(ok),x[ok]);s=FPS*.9
        k=np.exp(-.5*(np.arange(-90,91)/s)**2);k/=k.sum();ruta.append(np.convolve(np.pad(x,90,mode='edge'),k,'valid'))
    # De qué altura cuelga el zoom: del medio, y de abajo cuando Pedro agacha la cabeza, para que la barbilla no llegue al texto
    ancla=[];n=0
    for a,b in CORTES:
        q=[]
        for m in range(round(a*FPS),round(b*FPS)):
            R=AL/zoom(n/FPS);n+=1;q.append(np.clip(((B.get(m) or 0)-TOPE/1920*R)/max(AL-R,1),.5,1))
        q=np.array(q);q=np.array([q[max(0,i-8):i+9].max() for i in range(len(q))]);k=np.exp(-.5*(np.arange(-12,13)/4)**2);k/=k.sum();ancla.append(np.convolve(np.pad(q,12,mode='edge'),k,'valid'))
    # La ventana que se lee de la fuente: con la cara en medio y sitio para el zoom y para seguirla.
    medio=np.median(np.concatenate(ruta));x0=int(np.clip(D.get('desde_x',medio-1020),0,AN-2040))//2*2;x1=x0+2040
    sale=subprocess.Popen(["ffmpeg","-nostdin","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1080x1920","-r",str(FPS),"-i","-","-c:v","libx264","-preset","medium","-crf","14","-pix_fmt","yuv420p","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709","-vf","scale=out_color_matrix=bt709",str(salida)],stdin=subprocess.PIPE)
    n=0;todo=sum(round((b-a)*FPS) for a,b in CORTES)+FIJO
    def poner(f):
        nonlocal n
        q=todo-n
        if q<=NEGRO: f=(f.astype(np.float32)*max(0,(q-1)/NEGRO)).astype(np.uint8)
        sale.stdin.write(f.tobytes());n+=1
    for (a,b),r,h in zip(CORTES,ruta,ancla):
        p=subprocess.Popen(["ffmpeg","-nostdin","-v","error","-ss",f"{a:.3f}","-i",str(fuente),"-frames:v",str(round((b-a)*FPS)),"-vf",a_4k(fuente)+f"fps={FPS},crop={x1-x0}:{AL}:{x0}:0,scale=in_color_matrix=bt709","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
        for cx,al in zip(r,h):
            f=np.frombuffer(p.stdout.read((x1-x0)*AL*3),np.uint8).reshape(AL,x1-x0,3)
            z=zoom(n/FPS);R=AL/z;e=1920/R;an=1080/e
            iz=min(max(cx-an/2,x0),x1-an)-x0;ar=(AL-R)*al
            f=cv2.warpAffine(f,np.array([[e,0,-iz*e],[0,e,-ar*e]]),(1080,1920),flags=cv2.INTER_CUBIC if e>1 else cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
            ult=f;poner(f)
        p.wait()
    for _ in range(FIJO): poner(ult)
    sale.stdin.close()
    if sale.wait(): raise SystemExit('FFmpeg no pudo con la imagen')
    print(n,'fotogramas',n/FPS,'s')
