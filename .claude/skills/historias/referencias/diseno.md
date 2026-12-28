# El dibujo

Colores, letras, fondos y cuánta cara: en la carpeta de la marca. Aquí, lo que vale para todas.

## Lo que hace que se vea bien

- **El fondo cuenta algo:** su papel, su mano, su cara, el recurso de la marca. Uno liso, cuando lo que importa es leer una conversación o una cuenta.
- **La imagen llega hasta abajo.** Lo que tiene límite son las letras.
- **El dibujo enseña lo que nombra el texto.** Si se mueve algo, es porque al moverse lo explica, y sin dar la respuesta antes que la persona.
- **Una foto con la cara que toca.** Quieta se nota mucho una boca a media palabra.
- **Una conversación dibujada parece una conversación,** no la captura de alguien real.
- La encuesta, la caja o el enlace los pone una persona en Instagram: en la imagen se les deja el sitio.

## Qué tapa Instagram

| Zona | x | y |
|---|---|---|
| Lo que se tiene que leer | 65 a 1015 | 269 a 1248 |
| Subtítulos, notas y etiquetas | 65 a 1015 | 269 a 1500 |

La primera sale de la guía de Meta para anuncios en historias; la segunda es la que usan los reels. No hay una oficial para historias normales y nadie las ha probado en un teléfono: son una orientación.

| Etiqueta | Sitio que suele ocupar |
|---|---|
| Encuesta de dos opciones | 800 × 280 |
| Encuesta o cuestionario de tres | 800 × 400 |
| Caja de preguntas | 800 × 350 |
| Enlace | 600 × 115 |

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
| `charla` | titular, mensajes… y la pregunta al final si lleva | `quien`: una lista, con de quién es cada mensaje: `suyo`, `mio` o `gastado` (el que no funciona). `con_pregunta: true`, si el último texto es la pregunta |
| `dos` | titular, número, qué, número, qué, pie | Para una encuesta con dos caminos |
| `pasos` | titular, pasos… y el pie al final si lleva | `con_pie` |
| `formula` | titular, arriba, abajo, apoyo | |

**Un dibujo propio** es un archivo HTML en la carpeta del día: `"dibujo": "sistema.html"` en vez de `plantilla`. El texto lo toma de `pieza.json` con `data-lee="0"`, `data-lee="1"`…, para que una corrección cambie las palabras sin tocar el dibujo. Los colores, con las variables de la marca: `var(--tinta)`, `var(--acento)`. Para que algo se mueva, las clases `crece` y `aparece`, con `--entra` y `--dura`.

## Un corte de vídeo

`diseno.tomas` es una lista. Cada toma es un plano:

| Campo | Qué es |
|---|---|
| `archivo`, `desde`, `hasta` | En segundos del archivo. Los bordes caen en un silencio: `historias voz` dice dónde. Las palabras se corren hasta medio segundo, y una f, una s o una t parecen silencio |
| `x` o `recorte` | El centro del encuadre, de 0 a 1, o `[izquierda, arriba, ancho]` para acercarse |
| `dice` | `[segundo, línea]`. Líneas cortas, que empiecen cuando se oyen |
| `y`, `tinta: "caja"` | Dónde va el subtítulo, y con caja negra detrás cuando hay papel escrito o una pared clara |
| `marco` | `x`, `y`, `ancho`, `alto`, `radio`, `funde`, `funde_arriba`. Mete el vídeo en una parte de la pantalla. Si no llega a un borde, se deshace en el fondo: una franja con el filo a la vista vale solo en la pizarra, sobre negro. Un primer plano de costado cabe con el subtítulo si `alto` es 1560 y `funde`, 300 |
| `rotulo` | Un texto pequeño que se queda. `titular: true` en `diseno` lo pone grande |

- **La pizarra llena la pantalla,** recortada vertical sobre lo que se está escribiendo, y el subtítulo va encima, con caja, donde no tape nada. Si lo que se lee es más ancho, son dos tomas que se tocan, una para cada lado.
- **Si lo que se lee está en el borde de abajo del original,** a pantalla completa lo taparía Instagram. Súbelo con `marco` desde arriba del todo (`y: 0`, `alto` de 900 a 1300) y usa la franja que queda, en `oscuro`, para el titular y el subtítulo. El papel de la marca ahí parece un error al lado del papel del vídeo.
- **Si el vídeo cambia de cámara, son dos tomas que se tocan:** la segunda empieza en el mismo segundo en que acaba la primera. El sonido sigue entero.
- Dos momentos distintos pueden ir en el orden que mejor lo cuente, siempre que juntos no le hagan decir otra cosa.
- Un trozo dura lo que dura la frase o la escena. Instagram admite hasta 60 segundos por pantalla.
- Los vídeos de YouTube llevan un cartel de Escala abajo a la izquierda algunos segundos: se deja fuera del recorte.
