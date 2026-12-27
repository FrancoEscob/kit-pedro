/* Figuras articuladas y tiempos para las escenas. Una escena mueve solo al protagonista:
   window.__escena = function(t){ ... }  con t en segundos. El motor la llama en cada fotograma. */
var F=(function(){
var NS='http://www.w3.org/2000/svg', PI=Math.PI;
function n(tag,at,p){var e=document.createElementNS(NS,tag);for(var k in at)e.setAttribute(k,at[k]);if(p)p.appendChild(e);return e}
function $(i){return document.getElementById(i)}
function cl(x){return x<0?0:(x>1?1:x)}
function mix(a,b,u){return a+(b-a)*u}
var ez={
  lin:function(x){return x},
  out:function(x){return 1-Math.pow(1-x,3)},
  fuerte:function(x){return 1-Math.pow(1-x,5)},
  ent:function(x){return x*x*x},
  inout:function(x){return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2},
  suave:function(x){return x*x*(3-2*x)},
  lanza:function(x){var q=x<.25?x/.25:1;return (1-Math.pow(1-x,3))*q*q*(3-2*q)},      // sale disparado y frena
  paso:function(x){return .55*x+.45*x*x*(3-2*x)},                       // anda a ritmo casi constante, sin arrancon
  back:function(x){var c=1.5;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)},
  bota:function(x){var a=7.5625,d=2.75;if(x<1/d)return a*x*x;if(x<2/d)return a*(x-=1.5/d)*x+.75;if(x<2.5/d)return a*(x-=2.25/d)*x+.9375;return a*(x-=2.625/d)*x+.984375}
};
/* tramo de tiempo: 0 antes de a, 1 despues de a+d */
function tr(t,a,d,e){return ez[e||'out'](cl((t-a)/d))}
/* oscilacion que se apaga */
function eco(t,a,f,k){return t<a?0:Math.sin((t-a)*2*PI*f)*Math.exp(-(t-a)*k)}
/* dos segmentos entre a y b; lado=1 dobla hacia delante */
function ik(ax,ay,bx,by,l1,l2,lado){var dx=bx-ax,dy=by-ay,D=Math.sqrt(dx*dx+dy*dy)||1e-6,m=l1+l2-.02;
  if(D>m){bx=ax+dx/D*m;by=ay+dy/D*m;dx=bx-ax;dy=by-ay;D=m}
  var a=(l1*l1-l2*l2+D*D)/(2*D),h=Math.sqrt(Math.max(0,l1*l1-a*a)),mx=ax+dx*a/D,my=ay+dy*a/D;
  return {kx:mx+lado*h*dy/D,ky:my-lado*h*dx/D,bx:bx,by:by}}
function r1(x){return Math.round(x*10)/10}
function linea(){for(var s='M',i=0;i<arguments.length;i+=2)s+=(i?'L':'')+r1(arguments[i])+' '+r1(arguments[i+1]);return s}

/* ---------- de perfil: anda, corre y sube escalones ---------- */
function perfil(g,o){o=o||{};var c=o.color||'#07090A',e=o.esc||1,G=n('g',{fill:'none',stroke:c,'stroke-linecap':'round','stroke-linejoin':'round'},g);
  var P={g:G,e:e,dir:o.dir||1};
  P.b2=n('path',{'stroke-width':7*e},G);P.p2=n('path',{'stroke-width':9*e},G);P.p1=n('path',{'stroke-width':9*e},G);
  P.t=n('path',{'stroke-width':16*e},G);P.c=n('circle',{r:r1(11.3*e),fill:c,stroke:'none'},G);
  if(o.carga)P.carga=n('g',{stroke:'none'},G);
  P.b1=n('path',{'stroke-width':7*e},G);return P}
/* f1,f2: pies {x,y,a} (a = giro de la punta); lean en grados; b1,b2: [angulo desde abajo, codo] en grados */
function pose(P,q){var e=P.e,D=P.dir,R=PI/180,hx=q.hx,hy=q.hy,l=(q.lean||0)*R*D;
  function pierna(el,f){var k=ik(hx,hy,f.x,f.y-4.5*e,22.1*e,22.1*e,D),an=(f.a||0)*R;
    el.setAttribute('d',linea(hx,hy,k.kx,k.ky,k.bx,k.by,k.bx+D*8.5*e*Math.cos(an),k.by+8.5*e*Math.sin(an)))}
  pierna(P.p1,q.f1);pierna(P.p2,q.f2);
  var nx=hx+Math.sin(l)*34*e,ny=hy-Math.cos(l)*34*e;P.t.setAttribute('d',linea(hx,hy-3*e,nx,ny));
  var cx=hx+Math.sin(l*1.1)*58*e+D*1.5*e,cy=hy-Math.cos(l*1.1)*58*e;P.c.setAttribute('cx',r1(cx));P.c.setAttribute('cy',r1(cy));
  var sx=hx+Math.sin(l)*35*e,sy=hy-Math.cos(l)*35*e,mano={};
  function brazo(el,b){var a=b[0]*R*D,c=(b[0]+b[1])*R*D,x1=sx+Math.sin(a)*19*e,y1=sy+Math.cos(a)*19*e,x2=x1+Math.sin(c)*18*e,y2=y1+Math.cos(c)*18*e;
    el.setAttribute('d',linea(sx,sy,x1,y1,x2,y2));mano.x=x2;mano.y=y2}
  brazo(P.b2,q.b2||[-8,10]);brazo(P.b1,q.b1||[8,10]);
  if(P.carga)P.carga.setAttribute('transform','translate('+r1(mano.x)+' '+r1(mano.y)+')');
  return {mano:mano,cabeza:{x:cx,y:cy}}}
/* anda pisando los puntos C=[[x,y],...]; empieza y acaba con los pies juntos. u de 0 a 1 */
function anda(P,C,u,o){o=o||{};var e=P.e,N=C.length-1,T=N+1,s=cl(u)*T,k=Math.min(Math.floor(s),T-1),v=s-k,L=48.3*e;k+=1;
  function c(i){return C[Math.max(0,Math.min(N,i))]}
  var A=c(k-2),S=c(k-1),Q=c(k),vs=ez.suave(v);
  function mitad(a,b){var h=Math.abs(a[0]-b[0])/2*.88,K=44*e;return Math.min(L,4.5*e+Math.sqrt(Math.max(K*K-h*h,K*K*.52)))}
  var y0=Math.max(A[1],S[1]),y1=Math.max(S[1],Q[1]),sube=Q[1]<A[1]-1,baja=Q[1]>A[1]+1;
  var h0=mitad(A,S),h1=mitad(S,Q),alt=mix(h0,h1,v)+(L-mix(h0,h1,v))*Math.sin(PI*v);
  var hx=mix((A[0]+S[0])/2,(S[0]+Q[0])/2,v),hy=mix(y0,y1,sube?ez.suave(cl(v*1.15)):vs)-4.5*e*0-alt;
  var alza=(o.alza||11)*e*(k===T?0.6:1),vy=sube?ez.out(cl(v*1.35)):(baja?v*v:v);
  var sw={x:mix(A[0],Q[0],vs),y:mix(A[1],Q[1],vy)-alza*Math.sin(PI*v),a:v<.35?42*Math.sin(PI*v/.7):-16*Math.sin(PI*(v-.35)/.65)};
  if(k===1)sw.a*=.5;
  var st={x:S[0],y:S[1],a:0},par=k%2===0;             // par: balancea la pierna 1
  var amp=(o.brazo||26)*(k===1?v:(k===T?1-v:1)),f=Math.cos(PI*v)*(par?1:-1),lean=(o.lean||4)*Math.sin(Math.min(1,cl(u)*T/1.2)*PI/2)*(k===T?1-v:1);
  var cd=mix(o.codo||16,10,k===T?v:0),b1=[amp*f,cd],b2=[-amp*f,cd];if(o.brazos){b1=o.brazos;b2=o.brazos}
  return pose(P,{hx:hx,hy:hy,lean:lean,f1:par?sw:st,f2:par?st:sw,b1:b1,b2:b2})}
function quieto(P,x,y,o){o=o||{};var e=P.e;return pose(P,{hx:x,hy:y-48.3*e,lean:o.lean||0,f1:{x:x+2*e,y:y},f2:{x:x-3*e,y:y},b1:o.b1||[5,9],b2:o.b2||[-5,9]})}

/* ---------- de frente: la persona de ruta-1, con brazos que se mueven ---------- */
function frente(g,o){o=o||{};var c=o.color||'#07090A',e=o.esc||1,G=n('g',{},g),P={g:G,e:e};
  P.in=n('g',{fill:c,stroke:'none'},G);
  P.c=n('circle',{cx:0,cy:-107,r:11},P.in);
  n('path',{d:'M-11-92H11L7.500-60 9 0H1L-2-40-7 0H-15L-11.500-60z'},P.in);
  P.b1=n('path',{fill:'none',stroke:c,'stroke-width':7,'stroke-linecap':'butt','stroke-linejoin':'round'},P.in);
  P.b2=n('path',{fill:'none',stroke:c,'stroke-width':7,'stroke-linecap':'butt','stroke-linejoin':'round'},P.in);
  P.pon=function(x,y,o2){o2=o2||{};P.in.setAttribute('transform','translate('+r1(x)+' '+r1(y)+') scale('+e+')'+(o2.giro?' rotate('+r1(o2.giro)+')':''));
    P.c.setAttribute('cy',-107+(o2.cab||0));P.c.setAttribute('cx',o2.cabx||0);
    function b(el,L,a){var R=PI/180,sx=L*8.2,sy=-88.5,x1=sx+L*Math.sin(a[0]*R)*20,y1=sy+Math.cos(a[0]*R)*20,x2=x1+L*Math.sin((a[0]+a[1])*R)*20,y2=y1+Math.cos((a[0]+a[1])*R)*20;el.setAttribute('d',linea(sx,sy,x1,y1,x2,y2))}
    b(P.b1,-1,o2.izq||[13,0]);b(P.b2,1,o2.der||[10,0])};
  return P}

/* ---------- remero: tronco, brazos y pala. rema(0) es la postura del dibujo aprobado ---------- */
function remero(g,x,y,c,e){e=e||1;var G=n('g',{},g),T=n('g',{},G),P={};
  n('path',{d:'M-15-60H15L12 0H-12z',fill:c,stroke:c,'stroke-width':7.5,'stroke-linejoin':'round'},T);n('circle',{cx:6,cy:-88.5,r:17.2,fill:c},T);
  var pal=n('g',{},G);n('path',{d:'M0-54V84',stroke:c,'stroke-width':8,'stroke-linecap':'round',fill:'none'},pal);
  n('path',{d:'M-7 74Q-14 112 0 126Q14 112 7 74z',fill:c,stroke:c,'stroke-width':4,'stroke-linejoin':'round'},pal);
  var b=n('path',{fill:'none',stroke:c,'stroke-width':10.5,'stroke-linecap':'round','stroke-linejoin':'round'},G);
  P.rema=function(f){f=(((f+.36)%1)+1)%1;var R=PI/180,q=f<.52?ez.suave(f/.52):1-ez.suave((f-.52)/.48),alza=f<.52?0:Math.sin(PI*(f-.52)/.48);
    var phi=mix(-26,30,q),lean=mix(13,-5,q),px=x+mix(46,36,q),py=y-2-22*alza;
    T.setAttribute('transform','translate('+x+' '+y+') rotate('+r1(lean)+')');pal.setAttribute('transform','translate('+r1(px)+' '+r1(py)+') rotate('+r1(phi)+')');
    var s=R*lean,sx=x+Math.cos(s)*9+Math.sin(s)*53,sy=y+Math.sin(s)*9-Math.cos(s)*53;
    var a1={x:px+Math.sin(R*phi)*50,y:py-Math.cos(R*phi)*50},a2={x:px+Math.sin(R*phi)*4,y:py-Math.cos(R*phi)*4};
    var k1=ik(sx,sy,a1.x,a1.y,27,27,1),k2=ik(sx,sy,a2.x,a2.y,31,31,1);
    b.setAttribute('d',linea(sx,sy,k1.kx,k1.ky,k1.bx,k1.by)+linea(sx,sy,k2.kx,k2.ky,k2.bx,k2.by))};
  P.rema(0);return P}
/* avance de una piragua a golpes de pala: g golpes entre 0 y 1 */
function golpes(u,g){u=cl(u)*g;var k=Math.min(Math.floor(u),g-1),v=u-k;var a=v<.52?.66*ez.suave(v/.52):.66+.34*ez.out((v-.52)/.48);return (k+a)/g}
function pon(e,a){for(var k in a)e.setAttribute(k,a[k])}
return {n:n,$:$,cl:cl,mix:mix,ez:ez,tr:tr,eco:eco,ik:ik,linea:linea,perfil:perfil,pose:pose,anda:anda,quieto:quieto,frente:frente,remero:remero,golpes:golpes,pon:pon,r1:r1,PI:PI};
})();
