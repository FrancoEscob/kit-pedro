// Lo que una lámina puede pedir y CSS no da solo. Todo sale de `t`, en segundos: así se puede filmar cuadro por cuadro.
const $=q=>document.querySelector(q),$$=q=>[...document.querySelectorAll(q)];
const entre=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mix=(a,b,k)=>a+(b-a)*k;
/** De 0 a 1 en ese tramo: empieza en el segundo `a` y tarda `d`. */
const tramo=(t,a,d,curva=x=>.5-Math.cos(Math.PI*x)/2)=>curva(entre((t-a)/d));
let mueve=()=>{},subs=[];
const anima=f=>{mueve=f},subtitulos=x=>{subs=x};

const pixeles=async(url,caja,w,h)=>{const i=new Image();i.src=url;await i.decode();const [a,b,m,n]=(caja||`0 0 ${i.naturalWidth} ${i.naturalHeight}`).split(' ').map(Number),x=new OffscreenCanvas(w,h).getContext('2d',{willReadFrequently:true});x.imageSmoothingQuality='high';x.drawImage(i,a,b,m,n,0,0,w,h);return x.getImageData(0,0,w,h)};
const luz=(d,i)=>(.299*d[i]+.587*d[i+1]+.114*d[i+2])/255;
/** <canvas data-trama="foto" width height data-tinta="#…" data-papel="#…">: la foto a dos tintas, con punto de imprenta. Respeta lo transparente. */
const trama=async v=>{const W=v.width,H=v.height,P=+(v.dataset.paso||9),m=await pixeles(v.dataset.trama,v.dataset.caja,W,H),d=m.data,rgb=q=>[1,3,5].map(i=>parseInt(q.slice(i,i+2),16)),T=rgb(v.dataset.tinta),B=rgb(v.dataset.papel),r=Math.SQRT1_2/P*2*Math.PI;
  for(let y=0,i=0;y<H;y++)for(let x=0;x<W;x++,i+=4){const s=1-entre((luz(d,i)-.035)/.765)**.72,q=entre((.02+.95*s-((Math.cos((x+y)*r)+Math.cos((y-x)*r))/4+.5))*6+.5);for(let k=0;k<3;k++)d[i+k]=B[k]*(1-q)+T[k]*q}
  v.getContext('2d').putImageData(m,0,0)};
/** <canvas data-grabado="foto" width height style="color:#…">: la foto en líneas que engordan donde hay luz. */
const grabado=async v=>{const W=v.width,H=v.height,P=+(v.dataset.paso||9),h=Math.floor(H/P),w=Math.round(W/4),d=(await pixeles(v.dataset.grabado,v.dataset.caja,w,h)).data,Q=[];for(let i=0;i<d.length;i+=4)Q.push(luz(d,i));
  const o=[...Q].sort((a,b)=>a-b),lo=o[o.length*.03|0],hi=o[o.length*.97|0],x=v.getContext('2d');x.fillStyle=getComputedStyle(v).color;
  for(let j=0;j<h;j++){const y0=P/2+j*P,y=q=>y0+2.6*Math.sin(2*Math.PI*(1.55*q/W+.1)+y0/H*.9),g=i=>P/2*Math.max(.1,entre((Q[j*w+i]-lo)/(hi-lo))**.9),X=i=>i/(w-1)*W;x.beginPath();for(let i=0;i<w;i++)x.lineTo(X(i),y(X(i))-g(i));for(let i=w-1;i>=0;i--)x.lineTo(X(i),y(X(i))+g(i));x.fill()}};
/** <canvas data-trazos="foto" width height style="color:#…">: lo escrito a rotulador en una foto de papel, solo y sin el papel. */
const trazos=async v=>{const W=v.width,H=v.height,N=Math.ceil(W/40),c=Math.ceil(W/N),f=Math.ceil(H/N),m=await pixeles(v.dataset.trazos,v.dataset.caja,W,H),d=m.data,color=getComputedStyle(v).color.match(/\d+/g).map(Number),Z=[];
  // El papel de cada zona es lo claro que hay en ella y en las de al lado. Se mira el verde, donde la tinta negra y la roja se ven igual.
  for(let j=0;j<f;j++)for(let i=0;i<c;i++){const q=[];for(let y=j*N;y<Math.min(H,j*N+N);y+=2)for(let x=i*N;x<Math.min(W,i*N+N);x+=2)q.push(d[(y*W+x)*4+1]);Z.push(q.sort((a,b)=>a-b)[q.length*.8|0])}
  const zona=(q,i,j)=>q[entre(j,0,f-1)*c+entre(i,0,c-1)],L=Z.map((_,k)=>Math.max(...[-1,0,1].flatMap(y=>[-1,0,1].map(x=>zona(Z,k%c+x,(k/c|0)+y)))));
  for(let y=0,k=0;y<H;y++)for(let x=0;x<W;x++,k+=4){const u=x/N-.5,w=y/N-.5,i=Math.floor(u),j=Math.floor(w),papel=mix(mix(zona(L,i,j),zona(L,i+1,j),u-i),mix(zona(L,i,j+1),zona(L,i+1,j+1),u-i),w-j),s=entre((1-d[k+1]/papel-.3)/.25);for(let n=0;n<3;n++)d[k+n]=color[n];d[k+3]=255*s*s*(3-2*s)}
  v.getContext('2d').putImageData(m,0,0)};
/** data-esquinas="x,y x,y x,y x,y" (arriba izquierda, arriba derecha, abajo derecha, abajo izquierda): la caja se deforma hasta esos cuatro puntos de la lámina. */
const esquinas=e=>{const w=e.offsetWidth,h=e.offsetHeight,D=e.dataset.esquinas.trim().split(/\s+/).map(p=>p.split(',').map(Number)),S=[[0,0],[w,0],[w,h],[0,h]],A=[];
  S.forEach(([x,y],i)=>{const [u,v]=D[i];A.push([x,y,1,0,0,0,-u*x,-u*y,u],[0,0,0,x,y,1,-v*x,-v*y,v])});
  for(let c=0;c<8;c++){let p=c;for(let r=c;r<8;r++)if(Math.abs(A[r][c])>Math.abs(A[p][c]))p=r;[A[c],A[p]]=[A[p],A[c]];for(let r=0;r<8;r++)if(r!==c){const k=A[r][c]/A[c][c];for(let j=c;j<9;j++)A[r][j]-=k*A[c][j]}}
  const [a,b,c,d,f,g,i,j]=A.map((fila,k)=>fila[8]/fila[k]);Object.assign(e.style,{left:0,top:0,transformOrigin:'0 0',transform:`matrix3d(${a},${d},0,${i},${b},${f},0,${j},0,0,1,0,${c},${g},0,1)`})};

window.__listo=async cuadros=>{
  window.__cuadros=cuadros;await document.fonts.ready;
  for(const v of $$('[data-trama]'))await trama(v);for(const v of $$('[data-grabado]'))await grabado(v);for(const v of $$('[data-trazos]'))await trazos(v);
  $$('[data-ancho]').forEach(e=>{e.style.whiteSpace='nowrap';e.style.width='max-content';for(let i=0;i<4;i++)e.style.fontSize=parseFloat(getComputedStyle(e).fontSize)*e.dataset.ancho/e.offsetWidth+'px'});
  $$('[data-esquinas]').forEach(esquinas);
  await Promise.all([...document.images].map(i=>i.decode().catch(()=>{})))};
window.__va=async t=>{
  document.getAnimations().forEach(a=>{a.pause();a.currentTime=t*1000});
  const v=$('[data-clip]'),s=$('[data-subtitulo]');
  if(v&&window.__cuadros){v.src=`${window.__cuadros}/${String(Math.floor(t*30+.001)+1).padStart(5,'0')}.jpg`;await v.decode().catch(()=>{})}
  if(s){const q=subs.find(([a,b])=>t>=a&&t<b);s.innerHTML=q?q[2]:''}
  await mueve(t)};
