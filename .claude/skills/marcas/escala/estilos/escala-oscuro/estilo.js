// La cadena: el mapa que se completa de lámina en lámina. <div class="cadena" data-son="11" data-desde="4" data-hasta="5"></div>
// Lo ya visto queda en azul oscuro, lo de esta lámina se enciende con cadena(k) y lo que falta espera en gris. Con k = 1, todo lo de esta lámina.
const cadena=k=>$$('.cadena').forEach(e=>{const n=+e.dataset.son,a=+e.dataset.desde,b=+e.dataset.hasta,q=k*(b-a+1);
  if(!e.firstChild)e.innerHTML=Array.from({length:n},(_,i)=>`<i data-adorno style="left:${i*944/n}px;width:${944/n-8}px">${i+1}</i>`).join('');
  [...e.children].forEach((x,i)=>{const m=i+1;x.className=m<a?'ya':m<=b&&q>=m-a+.5?'es':''})});
