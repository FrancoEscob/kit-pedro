// Lo que mira la comprobación dentro de la página. Lo inyecta ver.py; una lámina no lo usa.
const corta=(b,q)=>({l:Math.max(b.l,q.l),t:Math.max(b.t,q.t),r:Math.min(b.r,q.r),b:Math.min(b.b,q.b)}),area=q=>Math.max(0,q.r-q.l)*Math.max(0,q.b-q.t),
rect=e=>{const c=e.getBoundingClientRect();return {l:c.left,t:c.top,r:c.right,b:c.bottom}},LIENZO={l:0,t:0,r:1080,b:1350},
junta=Q=>({l:Math.min(...Q.map(q=>q.l)),t:Math.min(...Q.map(q=>q.t)),r:Math.max(...Q.map(q=>q.r)),b:Math.max(...Q.map(q=>q.b))});
// Las ventanas que recortan a un elemento: overflow oculto, inset() y el borde de la lámina.
const ventanas=e=>{const V=[LIENZO];for(let p=e;p&&p!==document.documentElement;p=p.parentElement){const q=getComputedStyle(p),c=p.getBoundingClientRect();
  if(p!==document.body&&(q.overflowX==='hidden'||q.overflowX==='clip'))V.push(rect(p));
  const i=q.clipPath.match(/^inset\(([^)]*)\)/);if(i){const v=i[1].split(' round')[0].trim().split(/\s+/);while(v.length<4)v.push(v[v.length-2]);const u=(z,L)=>z.endsWith('%')?parseFloat(z)/100*L:parseFloat(z);
    V.push({l:c.left+u(v[3],c.width),t:c.top+u(v[0],c.height),r:c.right-u(v[1],c.width),b:c.bottom-u(v[2],c.height)})}}return V};
window.__textos=()=>{const r=[],w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
  while(w.nextNode()){const n=w.currentNode,e=n.parentElement;if(!n.data.trim()||e.closest('script,style'))continue;
    const g=document.createRange();g.selectNodeContents(n);const cs=getComputedStyle(e),F={};
    for(const q of g.getClientRects())if(q.width>0){const k=Math.round(q.top/8);(F[k]||(F[k]=[])).push({l:q.left,t:q.top,r:q.right,b:q.bottom})}
    const todas=Object.values(F).map(junta);if(!todas.length)continue;
    let o=1,esc=1;for(let p=e;p&&p!==document.documentElement;p=p.parentElement){const q=getComputedStyle(p);o*=+q.opacity;if(q.visibility==='hidden'||q.display==='none')o=0;const m=q.transform==='none'?null:new DOMMatrix(q.transform);if(m)esc*=Math.hypot(m.a,m.b)}
    const V=ventanas(e),L=todas.map(q=>V.reduce(corta,q)),k=e.closest('[data-k]'),sub=e.closest('[data-subtitulo]');
    let placa=e;while(placa!==document.body&&getComputedStyle(placa).backgroundColor==='rgba(0, 0, 0, 0)')placa=placa.parentElement;
    r.push({k:sub?'subtítulo':k?k.dataset.k:null,cual:k?$$('[data-k]').indexOf(k):-1,texto:n.data.trim(),todo:junta(todas),b:junta(L),lineas:L,anchos:todas.map(q=>q.r-q.l),placa:placa===document.body?junta(todas):rect(placa),
      visto:o<.05?0:Math.min(...L.map((q,i)=>area(q)/Math.max(1,area(todas[i])))),opacidad:o,cuerpo:parseFloat(cs.fontSize)*esc,color:e.closest('svg')&&cs.fill!=='none'?cs.fill:cs.color,
      titular:!!e.closest('h1'),libre:!!e.closest('[data-libre]'),adorno:!!e.closest('[data-adorno]'),encima:!!e.closest('[data-encima]')})}
  return r};
// Dónde queda la cara de cada foto con ficha, ya encajada y recortada, y cuánto se agranda la foto.
window.__caras=()=>[...$$('[data-cara]').map(e=>({q:rect(e),vista:1,agranda:0})),...$$('img[data-foto]').map(i=>{const c=i.getBoundingClientRect(),s=getComputedStyle(i),W=i.naturalWidth,H=i.naturalHeight,f=s.objectFit,z=CARAS[i.dataset.foto];let [x,y,w,h]=[c.left,c.top,c.width,c.height];
  if(f==='cover'||f==='contain'){const k=(f==='cover'?Math.max:Math.min)(w/W,h/H),[a,b]=s.objectPosition.split(' ').map(v=>parseFloat(v)/100);x+=(w-W*k)*a;y+=(h-H*k)*b;w=W*k;h=H*k}
  if(!z||+s.opacity<.1||s.visibility==='hidden')return {q:{l:0,t:0,r:0,b:0},vista:0,agranda:w/W,foto:i.dataset.foto};
  const q={l:x+z[0]*w,t:y+z[1]*h,r:x+(z[0]+z[2])*w,b:y+(z[1]+z[3])*h},v=[...ventanas(i),rect(i)].reduce(corta,q);return {q:area(v)?v:{l:0,t:0,r:0,b:0},vista:area(v)/area(q),agranda:w/W,foto:i.dataset.foto}})];
window.__final=()=>{const o={};$$('[data-k]').forEach(e=>{o[e.dataset.k]=e.textContent.replace(/\s+/g,' ').trim()});return o};
window.__cajas=()=>[...document.body.querySelectorAll('*')].filter(e=>!e.closest('script,style')).map(e=>{const q=e.getBoundingClientRect(),z=getComputedStyle(e);return [q.left,q.top,q.width,q.height,z.clipPath,z.strokeDasharray,e.childElementCount?'':e.tagName==='CANVAS'?e.toDataURL('image/webp',.2).length:e.textContent,z.visibility]});
// Las capturas: cuánto cambia de una a otra, cuánto dibujo hay en cada una y cómo se ve cada texto, trozo a trozo.
window.__pixeles=async(A,B,cajas)=>{
  const lee=async u=>{const i=new Image();i.src=u;await i.decode();const v=new OffscreenCanvas(i.width,i.height),x=v.getContext('2d',{willReadFrequently:true});x.drawImage(i,0,0);return x.getImageData(0,0,i.width,i.height)};
  const a=await lee(A),b=await lee(B),W=a.width,H=a.height,lu=(r,g,z)=>{const f=q=>(q/=255)<=.03928?q/12.92:((q+.055)/1.055)**2.4;return .2126*f(r)+.7152*f(g)+.0722*f(z)},
  dif=(p,i,r,g,z)=>Math.abs(p[i]-r)+Math.abs(p[i+1]-g)+Math.abs(p[i+2]-z);
  let cambia=0;for(let i=0;i<a.data.length;i+=4)if(dif(a.data,i,b.data[i],b.data[i+1],b.data[i+2])>36)cambia++;
  const lleno=p=>{const h={};for(let i=0;i<p.length;i+=64){const k=(p[i]>>4)<<8|(p[i+1]>>4)<<4|p[i+2]>>4;h[k]=(h[k]||0)+1}const k=+Object.entries(h).sort((x,y)=>y[1]-x[1])[0][0],f=[k>>8,k>>4&15,k&15].map(x=>x*16+8);let n=0,m=0;for(let i=0;i<p.length;i+=16){m++;if(dif(p,i,...f)>48)n++}return n/m};
  const nota=(l,t,r,d,rgb)=>{l=Math.max(0,l|0);t=Math.max(0,t|0);r=Math.min(W,Math.ceil(r));d=Math.min(H,Math.ceil(d));let n=0,m=0;const c=[],L=rgb?lu(...rgb):0;
    for(let y=t;y<d;y+=2)for(let x=l;x<r;x+=2){const i=(y*W+x)*4;n++;if(dif(a.data,i,b.data[i],b.data[i+1],b.data[i+2])>30)m++;if(rgb&&n%7===0){const z=lu(b.data[i],b.data[i+1],b.data[i+2]);c.push((Math.max(L,z)+.05)/(Math.min(L,z)+.05))}}
    c.sort((x,y)=>x-y);return {nota:n?m/n:0,contraste:c.length?c[Math.floor(c.length*.15)]:null}};
  return {cambia:cambia/(W*H),lleno:[lleno(a.data),lleno(b.data)],cajas:cajas.map(q=>{const z=nota(q.b.l,q.b.t,q.b.r,q.b.b,q.rgb);let peor=1;
    for(const f of q.lineas){const w=f.r-f.l,k=Math.max(1,Math.round(w/(1.7*q.cuerpo))),e=nota(f.l,f.t,f.r,f.b).nota;if(e>.03)for(let i=0;i<k;i++)peor=Math.min(peor,nota(f.l+w*i/k,f.t,f.l+w*(i+1)/k,f.b).nota/e)}
    return {...z,peor}})}};
