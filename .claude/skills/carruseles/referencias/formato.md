# El formato de una pieza

```
mi-carrusel/
  pieza.json          el texto, las fuentes y el cierre. Lo único que hay que leer para saber qué dice
  laminas/1.html …    un dibujo por lámina
  img/                sus fotos, clips y secuencias
  redes/linkedin.json lo que cambia en otra red
  notas.json          las notas, con quién y cuándo
  versiones/v1/instagram/
    para-subir/       01.png, 02.mp4… en orden
    pie.txt           el texto que lo acompaña
    hoja.jpg movil.jpg sumas.json cambios.json fuente/
```

## `pieza.json`

| Campo | Qué lleva |
|---|---|
| `cuenta` | La carpeta de `marcas/` |
| `formato` | `carrusel_quieto`, `carrusel_texto`, `carrusel_animado` o `carrusel_mixto` |
| `estilo`, `portada` | El estilo, y el nombre del esqueleto o de la composición de la portada |
| `idea`, `para_que`, `se_parece_a` | Una línea cada uno |
| `publica` | El día en que sale, `2027-01-08`. Contra ese día se miran permisos y cierre. Sin él, hoy |
| `cierre` | `pide`; si entrega algo, `entrega`, `confirmado_por` y `vence` (una fecha o «no vence»). Si suena a promesa y no lo es, `no_promete` dice por qué |
| `fotos` | Las de `img/`: `archivo`, `quien`, `de`, `permiso`, `boca` y `cara`. Las de la marca ya tienen ficha |
| `material` | Otro material que se usó, con su permiso |
| `nombres_reservados` | Nombres que no pueden salir en esta pieza, si alguien los da |
| `pie` | El texto que acompaña a la publicación |
| `version` | La cambia el programa |

Cada una de `partes`:

| Campo | Qué lleva |
|---|---|
| `n`, `funcion` | Su número y para qué está |
| `se_lee` | El titular y el texto de apoyo, en orden. `*así*` se destaca, `\n` es un salto |
| `rotulos` | Lo escrito dentro del dibujo, cada cosa con su nombre |
| `vivo` | Las palabras de Pedro que se quedaron en la lámina, tal como se leen |
| `fuente` | Abajo |
| `composicion` | En dos palabras. Dos seguidas iguales no pasan. `tabla` admite más texto |
| `sale` | En un mixto, `imagen` o `video` |
| `se_ve`, `se_mueve` | Qué hay, y quién hace qué y en qué acaba. El segundo, solo en vídeo |
| `dura` | Segundos. Si no está, 5 |
| `clip` | Un trozo con su voz: `archivo`, `de`, `dura`, `fps` y `subtitulos` (`de`, `a`, `dice`) |
| `se_van`, `tarda` | Rótulos que desaparecen a propósito, y textos que no están en el segundo 0 |
| `hecho` | Una lámina que llegó terminada: su archivo. Sale tal cual |

### `fuente`

| Campo | Qué lleva |
|---|---|
| `que` | Quién, en qué vídeo, y lo que dijo entre « ». Cada trozo seguido, en sus comillas: juntar dos no es citar |
| `minuto` | `31:42 a 31:55`. En un audio, su fecha |
| `permiso` | `publico`, `autorizado`, `preguntar` o `nunca`. `autorizado` pide `autorizado_por`, `fecha`, `cuentas` y, si vence, `hasta` |
| `cuenta` | La operación entera: `200 × 75 % = 150` |
| `nuestro` | Lo que es ejemplo o redacción nuestra. Puede ir solo, o junto a `que` |

**Cada número que se lee, también en el pie, tiene que estar en alguna fuente o cuenta de la pieza.**

## El dibujo

Una hoja de 1080 × 1350 px con márgenes de 72. **El texto no se escribe en el dibujo: se pide.**

| En el dibujo | Qué pone |
|---|---|
| `{{1}}` `{{2}}` | El primer y el segundo texto de `se_lee` |
| `{{precio}}`, `{{svg:precio}}` | Ese rótulo; el segundo, dentro de un `<text>` de SVG |
| `{{marca}}` `{{estilo}}` `{{bib}}` | La carpeta de la marca, la del estilo y `biblioteca/` |

**Los colores y las letras se piden por su papel**, y así una composición sirve para cualquier marca: `var(--fondo)`, `--tinta`, `--suave`, `--acento`, `--linea`, `--titular`, `--texto`. El fondo se cambia con `class="claro"`, `oscuro` o `color` en el `body` o en una caja.

| Atributo o clase | Para qué |
|---|---|
| `<h1>` | El titular. Se encoge solo si no cabe en `data-w` (940) |
| `data-fit="936"` | Una línea que ocupa ese ancho exacto |
| `<img data-foto="camara-duda">` | Una foto de la marca. Se encuadra con `width`, `height` y `object-position` |
| `<img data-clip>`, `data-subtitulo` | El clip y el sitio donde sale lo que dice |
| `<i data-cara style="…">` | Dónde está la cara, en un clip o una foto sin ficha. Nada la pisa |
| `data-obj="llave"` | Un objeto de la biblioteca con su sombra. Lo de dentro se mueve con él |
| `data-sec="img/mano" data-n="36"` | Una secuencia `000.webp`, `001.webp`… que mueve `toma()` |
| `<canvas data-grabado>`, `<canvas data-trama>` | Una foto en líneas de grabado, o a dos tintas. `data-caja` elige el trozo |
| `.bo.yo` `.bo.otro` `.fila` `.num` `.velo` `.p` `.enf` | Un mensaje, una fila, una cifra, un oscurecido, un párrafo y la letra de énfasis |
| `class="pase"` | La frase con flecha. Solo en la portada |
| `data-encima`, `data-libre`, `data-adorno` | A propósito encima de otra cosa, fuera del margen, o repetido y sin nada que leer |

## Lo que comprueba el programa

**Antes de dibujar:** permisos de cada fuente, foto y material para esa cuenta y ese día. Que cada lámina diga de dónde sale. Cada cifra, con fuente. Una promesa en el final o en el pie, con quién la confirmó y hasta cuándo. Reservados. Que la mitad de las láminas de Pedro conserven palabras suyas. Con `--transcripciones`, que cada «cita», cada `vivo` y cada subtítulo estén así cerca de su minuto.

**Con la lámina abierta:** que se vea lo que dice `pieza.json`, línea por línea y entero. Que nada se pise, se corte ni tape una cara. Contraste, letra de 33 px o más, márgenes. Fotos agrandadas o con la boca a media palabra. En vídeo, nueve momentos: que nada desaparezca por el camino, que pase algo, que el resultado se quede quieto y que **la portada no empiece vacía**.

**Al sacar:** 1080 × 1350, y que lo que nadie tocó sea idéntico a la versión anterior.

**No ve:** si dos líneas se rozan, si el dibujo contradice el texto, si una foto queda mal o si la idea aburre. Eso es de `revisar.md`.
