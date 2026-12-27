"""La voz cortada y la música. Lo llama armar.py. Escribe el archivo que diga `sonido` en pieza.json.
La música está sintetizada aquí, sin muestras de nadie: se puede usar y repartir."""
import json,sys,os,subprocess,numpy as np
from scipy.signal import fftconvolve,butter,sosfilt
from scipy.io import wavfile
P=os.path.abspath(sys.argv[1]);D=os.path.dirname(P);z=json.load(open(P,encoding='utf-8'));SR=48000;N=int(z['dura']*SR);rng=np.random.default_rng(7)
def leer(f,desde,hasta):
    b=subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(b,np.float32)[int(desde*SR):int(hasta*SR)].copy()
voz=np.zeros(N);t=0;f=int(.012*SR)
for a,b in z['tramos']:
    x=leer(os.path.join(D,z['fuente']),a,b);x[:f]*=np.linspace(0,1,f);x[-f:]*=np.linspace(1,0,f)
    i=int(round(t*SR));voz[i:i+len(x)]+=x;t+=b-a
hz=lambda m:440*2**((m-69)/12)
def nota(m,d,fuerza=1,brillo=.62):   # piano de fieltro: parciales algo estirados, los agudos mueren antes
    n=int(d*SR);u=np.arange(n)/SR;y=np.zeros(n);f0=hz(m)
    for k in range(1,16):
        fk=f0*k*np.sqrt(1+.00035*k*k)
        if fk>7000:break
        y+=brillo**(k-1)*np.sin(2*np.pi*fk*u+rng.random()*6)*(.7*np.exp(-u*(1.1+.5*k)*(f0/220)**.4)+.3*np.exp(-u*.45*(1+.2*k)))
    y*=1-np.exp(-u/.006);y[-2400:]*=np.linspace(1,0,2400);return y*fuerza*.25
def colchon(ms,d,sube,baja):
    n=int(d*SR);u=np.arange(n)/SR;o=np.zeros((n,2))
    for m in ms:
        for c in (0,1):
            for det in (-.06,.05):
                f0=hz(m+det*(1+.3*c));ph=rng.random()*6
                for k in range(1,7):o[:,c]+=np.sin(2*np.pi*f0*k*u+ph*k)/k**2.1*(1+.25*np.sin(2*np.pi*.13*u+c+k))
    e=np.minimum(1,u/sube)*np.minimum(1,(d-u)/baja);return o*e[:,None]*.05
largo=N+SR*3;seco=np.zeros((largo,2));humedo=np.zeros((largo,2))
def pon(x,t,pan=0,rev=.5):
    if x.ndim==1:x=np.stack([x*(1-pan*.4),x*(1+pan*.4)],1)
    i=int(t*SR);x=x[:largo-i];seco[i:i+len(x)]+=x;humedo[i:i+len(x)]+=x*rev
C=z['musica'];calla,golpe=C['calla'],C['golpe']
pon(colchon([38,45,53,57],calla/2+.6,.5,.8),0,rev=.6);pon(colchon([34,46,53,60],calla/2+.3,.8,.2),calla/2-.3,rev=.6)
for t,m,g,p in C['notas']:pon(nota(m,3.5,g),t,p,.9)
u=np.arange(int(2.4*SR))/SR;ir=np.stack([rng.standard_normal(len(u))*np.exp(-u*2.9) for _ in 'ab'],1);ir=sosfilt(butter(2,[180,3800],'band',fs=SR,output='sos'),ir,axis=0);ir/=np.sqrt((ir**2).sum(0))
def reverb(x):return np.stack([fftconvolve(x[:,c],ir[:,c])[:largo] for c in (0,1)],1)
m=seco+.55*reverb(humedo);i=int(calla*SR);q=int(.06*SR);m[i:i+q]*=np.linspace(1,0,q)[:,None];m[i+q:]=0      # se corta de golpe, con cola y todo
seco[:]=0;humedo[:]=0                                                                                      # el golpe sobre negro
u=np.arange(int(1.6*SR))/SR;pon(.55*np.sin(2*np.pi*(41*u+9*(1-np.exp(-u*18))/18*4))*np.exp(-u*2.6)*(1-np.exp(-u/.003)),golpe,rev=.1)
for k,g in ((26,.9),(38,1.1),(45,.8),(57,.7),(65,.75),(69,.6)):pon(nota(k,4,g,.7),golpe,(k-48)/40,.8)
pon(colchon([38,50,57,62,65,69],largo/SR-golpe,.03,1)*1.9,golpe,rev=.6);pon(nota(76,3,.7),golpe+C.get('eco',1.12),.3,1)
m2=seco+.55*reverb(humedo);m2[:int(golpe*SR)]=0
def rms(x):return np.sqrt(np.mean(x**2)+1e-12)
act=voz[np.abs(voz)>.01];v=voz*(10**(-18/20)/rms(act))
m*=10**((-18-C['debajo_db'])/20)/rms(m[int(.3*SR):i]);m2*=10**(-15/20)/rms(m2[int(golpe*SR):int(golpe*SR)+SR])
mus=(m+m2)[:N];for_=int(.45*SR);mus[-for_:]*=np.linspace(1,0,for_)[:,None]**1.5
clic=sosfilt(butter(2,[1500,7000],'band',fs=SR,output='sos'),rng.standard_normal(int(.05*SR)))*np.exp(-np.arange(int(.05*SR))/SR*110)*.10
for t0,_ in z['negativos']:
    j=int(t0*SR);mus[j:j+len(clic)]+=clic[:,None]
wavfile.write(os.path.join(D,'t-suma.wav'),SR,(mus+v[:,None]).astype(np.float32))
subprocess.run(['ffmpeg','-v','error','-y','-i',os.path.join(D,'t-suma.wav'),'-af','alimiter=limit=0.80:attack=2:release=60:level=disabled','-ar','48000','-c:a','pcm_s16le',os.path.join(D,z['sonido'])],check=True);os.remove(os.path.join(D,'t-suma.wav'))
