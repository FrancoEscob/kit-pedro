# El dibujo

Colores, letras, fondos y cuánta cara: en la carpeta de la marca. Aquí, lo que vale para todas.

## Lo que se cuida

- **El fondo cuenta algo.** Su papel, su mano, su cara o el recurso de la marca. Un fondo liso, para una conversación, una cuenta o los pasos.
- **La pantalla se usa hasta abajo.** El límite de 1500 es para las letras, no para la imagen: el vídeo y la foto siguen hasta el borde.
- Una idea por pantalla. Si dudas entre añadir o quitar, se quita.
- **El dibujo enseña lo que nombra el texto y no lo contradice.** Si no hay foto de alguien, no se dice «con su foto». Nada de siluetas, monigotes nuestros ni iconos de relleno.
- Una foto fija, con la boca cerrada o sonriendo. La misma foto, una vez por semana.
- Una conversación dibujada no lleva nombre, foto ni hora. No se falsifica una captura.
- Nunca se pinta una encuesta en la imagen: se deja el sitio.
- Dos días seguidos no abren con la misma composición.
- Se mueve una sola cosa, y solo si al moverse explica algo. El texto está desde el fotograma 0. Un dibujo mudo no da la respuesta antes que la persona.

## Fondos y foto

`diseno.fondo` es `claro`, `oscuro` o `color`, que tienen todas las marcas, o uno propio de `historias.md` (`papel` en la secundaria, `cristal` en Escala).

| Campo | Qué hace |
|---|---|
| `foto` | `../material/x.jpg` o `marca:fotos/x.webp`. Va encima del fondo |
| `recorte` | `[izquierda, arriba, ancho]` de la foto, de 0 a 1. Una horizontal a pantalla completa usa un ancho de 0,316 |
| `franja` | Qué parte de la pantalla ocupa: `y`, `alto`, y cuántos píxeles se deshace en el fondo por abajo (`funde`) o por arriba (`funde_arriba`). `velo`, un degradado encima |

Si la foto y el fondo son el mismo papel, con `funde` no se nota dónde acaba una y empieza el otro.

## Plantillas

`y` es dónde empieza el bloque (300 si no se dice). `cuerpo`: nada, `grande`, `medio` o `chico`.

| `plantilla` | `se_lee`, en orden | Otros campos |
|---|---|---|
| `frase` | titular, apoyo, apoyo | |
| `charla` | titular, mensajes… y la pregunta al final si lleva | `quien`: de quién es cada mensaje, `suyo`, `mio` o `gastado` (el que no funciona). `con_pregunta` |
| `dos` | titular, número, qué, número, qué, pie | Para una encuesta con dos caminos |
| `pasos` | titular, pasos… y el pie al final si lleva | `con_pie` |
| `formula` | titular, arriba, abajo, apoyo | |

**Un dibujo propio** es un archivo HTML en la carpeta del día: `"dibujo": "sistema.html"` en vez de `plantilla`. El texto lo toma de `pieza.json` con `data-lee="0"`, `data-lee="1"`… y no se escribe dentro. Los colores, con las variables de la marca: `var(--tinta)`, `var(--acento)`. Para que algo se mueva, las clases `crece` y `aparece`, con `--entra` y `--dura`. Dos ejemplos en `ejemplo-escala/1-martes/`.

## Un corte de vídeo

`diseno.tomas` es una lista. Cada toma es un plano:

| Campo | Qué es |
|---|---|
| `archivo`, `desde`, `hasta` | En segundos del archivo. Los bordes caen en un silencio: `voz.mjs` dice dónde |
| `x` o `recorte` | El centro del encuadre, de 0 a 1, o `[izquierda, arriba, ancho]` para acercarse |
| `dice` | `[segundo, línea]`. Líneas cortas, que empiecen cuando se oyen |
| `cara` | `[x, y, ancho, alto]` en la pantalla final, contando lo que se mueve. `null` si no se ve. **El programa se fía: si está mal, no avisa** |
| `y`, `tinta: "caja"` | Dónde va el subtítulo, y con caja negra detrás cuando hay papel escrito o una pared de color claro |
| `marco` | `x`, `y`, `ancho`, `alto`, `radio`, `funde`, `funde_arriba`. Mete el vídeo en una parte de la pantalla. Si no llega a un borde, se deshace en el fondo: una franja con el filo a la vista vale solo en la pizarra, sobre negro. Un primer plano de lado cabe con el subtítulo si `alto` es 1560 y `funde`, 300 |
| `rotulo` | Un texto pequeño que se queda. `titular: true` en `diseno` lo pone grande |

- **La pizarra llena la pantalla,** recortada vertical sobre lo que se está escribiendo, y el subtítulo va encima, con caja, donde no tape nada. Si lo que se lee es más ancho, son dos tomas que se tocan, una para cada lado.
- **Si lo que se lee está en el borde de abajo del original,** a pantalla completa lo taparía Instagram. Se sube con `marco` desde arriba del todo (`y: 0`, `alto` de 900 a 1300) y **la franja que queda, en `oscuro`, es para el texto:** el subtítulo, hasta cerca de 1500, y si hay titular, entre los dos y sin pasar de 1248. El papel de la marca ahí no: al lado del papel del vídeo parece un error. Con el titular encima del vídeo y nada debajo, la pantalla queda a medias, y el programa la frena.
- **Si el vídeo cambia de cámara, son dos tomas que se tocan:** la segunda empieza en el mismo segundo en que acaba la primera. El sonido sigue entero.
- Dos momentos distintos del mismo vídeo van en el orden en que se dijeron, y juntos no dicen nada que él no dijera.
- Entre 3 y 20 segundos. Si pasa de 15, que se lo gane.
- Los vídeos de YouTube llevan un cartel de Escala abajo a la izquierda algunos segundos: se deja fuera del recorte.

## Qué mide el programa

Permisos, cuenta y vencimientos. Nombres reservados, con o sin tilde. Cada subtítulo contra lo que se oye y su momento. Los bordes del corte: si se cuela el final de otra frase, si una palabra del subtítulo quedó fuera y si entre dos cámaras se pierde voz. Citas contra la transcripción y números sin fuente. Zona segura, que un corte no deje vacía la parte de abajo, letra de 40 px o más, textos que se pisan, contraste contra el fondo real, texto sobre la cara. Formato, duración y volumen. En una corrección, qué cambió y qué falta. En la semana: una secuencia por día, su función, las ventas, los ejemplos, las tomas y las fotos que se repiten, y lo que ya salió.

**No sabe** si una idea es floja, si algo da vergüenza, si Pedro sale mal ni si el transcriptor entendió bien.
