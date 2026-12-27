#!/usr/bin/env python3
"""node kit.mjs estilos/propios/estudio-cursiva/base/de_frente.py VIDEO SEGUNDO [MÍNIMO]
Dónde vuelve a salir la misma cámara que en SEGUNDO, en tramos de MÍNIMO segundos o más. Sirve para buscar el próximo clip.
Mira solo los fotogramas clave y compara el fondo (arriba a la izquierda y a la derecha), no a la persona. Da los bordes con un error de unos 5 s.
Cuarenta y cinco minutos en 4K tardan menos de un minuto."""
import subprocess,sys
video,seg=sys.argv[1],float(sys.argv[2]);minimo=float(sys.argv[3]) if len(sys.argv)>3 else 10;N=32*18*3
T=[float(l.split(',')[0]) for l in subprocess.run(["ffprobe","-v","error","-select_streams","v","-show_entries","packet=pts_time,flags","-of","csv=p=0",video],capture_output=True,encoding="utf-8").stdout.splitlines() if ',K' in l]
d=subprocess.run(["ffmpeg","-nostdin","-v","error","-skip_frame","nokey","-i",video,"-an","-vf","scale=32:18:flags=area","-fps_mode","passthrough","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE).stdout
fondo=lambda b:[b[(y*32+x)*3+c] for xs,ys in ((range(11),range(12)),(range(23,32),range(16))) for y in ys for x in xs for c in range(3)]
F=[(t,fondo(d[i*N:(i+1)*N])) for i,t in enumerate(T) if (i+1)*N<=len(d)];R=min(F,key=lambda k:abs(k[0]-seg))[1]
si=[(t,sum(abs(p-q) for p,q in zip(z,R))/len(R)<16) for t,z in F];i=0;total=0
while i<len(si):
    if si[i][1]:
        j=i
        while j+1<len(si) and si[j+1][1]: j+=1
        a,b=si[i][0],si[min(j+1,len(si)-1)][0];total+=b-a;i=j+1
        if b-a>=minimo: print(f"{int(a)//60}:{int(a)%60:02d} a {int(b)//60}:{int(b)%60:02d}  ({b-a:.0f} s)")
    else: i+=1
print(f"en total, {total:.0f} s de esa cámara")
