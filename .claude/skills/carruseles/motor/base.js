// Funciones para mover un dibujo. Las de arriba son las de Miguel (base.py y comun.py), sin tocar.
// Todo sale de `t`, en segundos: sin temporizadores ni transiciones de CSS, que el motor no filma.
const c=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),s=(t,a,d)=>c((t-a)/d),mix=(a,b,k)=>a+(b-a)*k,
E={lin:x=>x,out:x=>1-(1-x)**3,out5:x=>1-(1-x)**5,in3:x=>x**3,io:x=>x<.5?4*x*x*x:1-(-2*x+2)**3/2,ios:x=>.5-Math.cos(Math.PI*x)/2,
back:(x,k=1.5)=>1+(k+1)*(x-1)**3+k*(x-1)**2,bota:x=>{const n=7.5625,d=2.75;return x<1/d?n*x*x:x<2/d?n*(x-=1.5/d)*x+.75:x<2.5/d?n*(x-=2.25/d)*x+.9375:n*(x-=2.625/d)*x+.984375}},
$=q=>document.querySelector(q),$$=q=>[...document.querySelectorAll(q)];
const azar=(n=>()=>((n=(n*16807)%2147483647)-1)/2147483646)(20261225);
const escribe=(e,k)=>{e.style.clipPath=`inset(-25% ${103*(1-k)-3}% -25% -4%)`};                    // un texto a mano que se va escribiendo
const traza=(e,k)=>{const L=e._l||(e._l=e.getTotalLength());e.style.strokeDasharray=`${k*L} ${L*2}`;e.style.opacity=k>0?1:0}; // un trazo que se dibuja
const mil=n=>String(Math.round(n)).replace(/\B(?=(\d{3})+$)/g,'.');                                   // 5400 -> 5.400
const bal=(t,a,A,T=1.75,q=1.05)=>t<=a?0:A*Math.sin(2*Math.PI*(t-a)/T)*Math.exp(-(t-a)/q)*(1-Math.exp(-(t-a)/.12)); // lo que cuelga: se balancea y se para

// Lo nuevo.
const tr=(t,a,d,f=E.ios)=>f(s(t,a,d));                                    // de 0 a 1 en ese tramo, ya suavizado
const pon=(e,{x=0,y=0,g=0,k=1,o}={})=>{e.style.transform=`translate(${x}px,${y}px) rotate(${g}deg) scale(${k})`;if(o!==undefined)e.style.opacity=o};
const cuenta=(e,k,desde=0)=>{                                             // un número que corre hasta el que dice pieza.json
  const n=e._n||(e._n=(d=>{while(d.nextNode())if(/\d/.test(d.currentNode.data))return d.currentNode})(document.createTreeWalker(e,4)));
  const o=n._o||(n._o=n.data),m=o.match(/\d[\d.]*/)[0],f=+m.replace(/\./g,'');n.data=k>=1?o:o.replace(m,mil(mix(desde,f,k)))};
const teclea=(e,k)=>{const n=e._n||(e._n=document.createTreeWalker(e,4).nextNode()),o=n._o||(n._o=n.data);n.data=k>=1?o:o.slice(0,Math.round(k*o.length))}; // letra a letra
const toma=(e,k)=>{const q=e._q||(e._q=[...e.querySelectorAll('img')]),n=Math.round(c(k)*(q.length-1));q.forEach((i,j)=>i.style.visibility=j===n?'visible':'hidden')}; // una toma de vídeo
// Una foto en líneas de grabado que engordan. <canvas data-grabado="img/x.webp" width="1080" height="438" data-paso="9" data-caja="izq arriba ancho alto" style="color:#fff">. La caja es el trozo de foto.
const graba=(v,k)=>{const x=v.getContext('2d'),W=v.width,H=v.height,P=+(v.dataset.paso||9),L=v._l;x.clearRect(0,0,W,H);x.fillStyle=getComputedStyle(v).color;
  L.forEach((f,j)=>{const y0=P/2+j*P,y=q=>y0+2.6*Math.sin(2*Math.PI*(1.55*q/W+.1)+y0/H*.9)+1.1*Math.sin(2*Math.PI*(3.3*q/W+.4)-y0/H*1.3),n=f.length-1,g=f.map((q,i)=>{const a=c(k*1.45-.45*Math.abs(2*i/n-1)**1.2);return P/2*(.1+(Math.max(.1,q)-.1)*(.5-Math.cos(Math.PI*a)/2))});
    x.beginPath();for(let i=0;i<=n;i++)x.lineTo(i/n*W,y(i/n*W)-g[i]);for(let i=n;i>=0;i--)x.lineTo(i/n*W,y(i/n*W)+g[i]);x.fill()})};
// Una foto a dos tintas, con el punto de imprenta. <canvas data-trama="img/x.webp" width height data-tinta="#0C1A2C" data-papel="#F4F8FA" data-paso="9">. Respeta lo transparente.
const pixeles=async(v,u,w,h)=>{const i=new Image();i.src=u;await i.decode();const [a,b,m,n]=(v.dataset.caja||`0 0 ${i.naturalWidth} ${i.naturalHeight}`).split(' ').map(Number),o=new OffscreenCanvas(w,h),x=o.getContext('2d',{willReadFrequently:true});x.imageSmoothingQuality='high';x.drawImage(i,a,b,m,n,0,0,w,h);return x.getImageData(0,0,w,h)};
const luz=(d,i)=>(.299*d[i]+.587*d[i+1]+.114*d[i+2])/255;
const prepara=async()=>{
  for(const v of $$('[data-grabado]')){const P=+(v.dataset.paso||9),h=Math.floor(v.height/P),w=Math.round(v.width/4),d=(await pixeles(v,v.dataset.grabado,w,h)).data,Q=[];for(let i=0;i<d.length;i+=4)Q.push(luz(d,i));const o=[...Q].sort((a,b)=>a-b),lo=o[o.length*.03|0],hi=o[o.length*.97|0];
    v._l=Array.from({length:h},(_,j)=>Array.from({length:w},(_,i)=>c((Q[j*w+i]-lo)/(hi-lo))**.9));graba(v,1)}
  for(const v of $$('[data-trama]')){const W=v.width,H=v.height,P=+(v.dataset.paso||9),m=await pixeles(v,v.dataset.trama,W,H),d=m.data,z=q=>[1,3,5].map(i=>parseInt(q.slice(i,i+2),16)),T=z(v.dataset.tinta),B=z(v.dataset.papel),r=Math.SQRT1_2/P*2*Math.PI;
    for(let y=0,i=0;y<H;y++)for(let x=0;x<W;x++,i+=4){const s=1-c((luz(d,i)-.035)/.765)**.72,q=c((.02+.95*s-((Math.cos((x+y)*r)+Math.cos((y-x)*r))/4+.5))*6+.5);for(let k=0;k<3;k++)d[i+k]=B[k]*(1-q)+T[k]*q}
    v.getContext('2d').putImageData(m,0,0)}};
window.__fin=1.8;window.__t=()=>{};
const anima=(f,fin=1.8)=>{window.__fin=fin;window.__t=f};                 // anima(t=>{...}, segundo en que acaba la acción)
// El clip de una lámina con la voz de Pedro: <img data-clip> enseña el fotograma y [data-subtitulo], lo que dice en ese segundo.
const clip=async t=>{if(!CLIP)return;const e=$('img[data-clip]'),s=$('[data-subtitulo]');
  e.src=`${CLIP.cuadros}/${String(Math.max(1,Math.round(t*CLIP.fps)+1)).padStart(4,'0')}.jpg`;await e.decode().catch(()=>{});
  if(s){const q=CLIP.subtitulos.find(q=>t>=q.de&&t<q.a);s.textContent=q?q.dice:''}};
window.__va=async t=>{await clip(t);await window.__t(t)};
window.__listo=async()=>{
  $$('[data-sec]').forEach(e=>{for(let i=0;i<+e.dataset.n;i++){const m=new Image();m.src=`${e.dataset.sec}/${String(i).padStart(3,'0')}.webp`;e.append(m)}});
  if(CLIP&&!$('img[data-clip]'))throw Error('la lámina tiene un clip y el dibujo no lo pone: falta <img data-clip>');
  $$('[data-obj]').forEach(e=>{const n=e.dataset.obj,m=(q,k)=>{const i=new Image();i.className=k;i.src=`${BIB}/objetos/${n}-${q}.webp`;return i};e.prepend(...('sinSombra' in e.dataset?[]:[m('som','so')]),m('obj','ob'))});
  await prepara();await document.fonts.ready;
  await Promise.all([...document.images].map(i=>i.decode().catch(()=>{})));
  $$('[data-fit]').forEach(e=>{const w=+e.dataset.fit;let f=parseFloat(getComputedStyle(e).fontSize);for(let i=0;i<4;i++){f*=w/e.getBoundingClientRect().width;e.style.fontSize=f+'px'}});
  $$('h1,[data-w]').forEach(h=>{const m=+(h.dataset.w||940),w=h.getBoundingClientRect().width;if(w>m)h.style.fontSize=parseFloat(getComputedStyle(h).fontSize)*m/w+'px'});
  if(window.__pon)window.__pon();
  await window.__va(0)};
