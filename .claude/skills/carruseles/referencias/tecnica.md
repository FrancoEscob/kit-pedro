# Cómo se dibuja

`C` es `node kit.mjs carrusel`, desde la carpeta del kit, y `mi-carrusel`, una carpeta de `proyectos/`.

```bash
C nuevo mi-carrusel --cuenta escala --estilo escala-oscuro
C foto mi-carrusel          # pruebas/1.jpg… en grande, y pruebas/hoja.jpg con todas a tamaño de teléfono
C foto mi-carrusel 3        # solo la 3, y rehace la hoja
C tira mi-carrusel 3        # una que se mueve, en nueve momentos
C fotogramas video.mp4 16:55 elegir.jpg    # doce cuadros alrededor de ese segundo, para sacar una foto
C saca mi-carrusel [--pdf]  # los archivos para publicar, en versiones/v1. El PDF es para LinkedIn
```

La carpeta tiene `pieza.json` (la cuenta, el estilo y `pie`, el texto que acompaña a la publicación), `laminas/1.html`, `2.html`… en orden, e `img/`. Lo que comparten varias láminas va en `estilo.css`, al lado de `pieza.json`. Una lámina ya terminada es su `.png` o su `.mp4` con el número. Instagram muestra 4:5, y Metricool, el programa con que se publica, sube hasta 10 láminas.

## La lámina

Es HTML y CSS normales sobre una hoja de 1080 × 1350. Se escribe desde `<body>`: las letras y los colores de la marca ya están puestos. Los hijos directos del `body` van en posición absoluta.

- Colores, por su papel: `var(--fondo)`, `--tinta`, `--suave`, `--acento`, `--linea`. Con `class="claro"`, `oscuro` o `color` en el `body` cambian todos a la vez.
- Letras: `var(--titular)`, `var(--texto)`, `var(--enfasis)`. `<h1>` lleva el titular de la marca.
- Archivos: `img/…` es del carrusel; `{{marcas}}/secundaria/fotos/…`, de una marca.
- `data-ancho="936"` agranda o achica una línea hasta que mide justo eso.
- `data-esquinas="120,300 610,340 590,900 100,850"` deforma una caja hasta esos cuatro puntos: arriba izquierda, arriba derecha, abajo derecha y abajo izquierda. Es como se escribe en un papel, un cartel o una pantalla de una foto. Los puntos se leen en la foto en grande.
- `class="grano"` en el `body` pone grano de foto.

Instagram tapa un poco la esquina de arriba a la derecha con el contador. Por debajo de unos 32 px cuesta leer en el teléfono.

**El titular por detrás de alguien** son tres capas del mismo tamaño: la foto, el titular, y la misma foto recortada encima.

## Imágenes

**Las fotos de Pedro** están en `marcas/secundaria/fotos/`. Míralas todas juntas en `hoja.jpg`; `fotos.json` dice de qué vídeo es cada una. Las que acaban en `-recorte` no tienen fondo. Con `C fotogramas` se sacan más de cualquier vídeo suyo.

Su cara y su cuerpo salen siempre de ahí: no se generan ni se retocan, y su foto no se le pasa al generador. Lo mismo con cualquier persona real. Sí se recorta, se encuadra, se le sube la luz a la foto entera y se pone sobre un color, una luz o un objeto. Meterlo en un lugar generado haría creer que estuvo allí.

**Recortar a una persona de otra foto:** `node kit.mjs recortar foto.png recorte.png`. El borde es suave: vale para meter letras por detrás.

**Generar** escenas, objetos y gente inventada, si hay una clave de Gemini (sin ella, la orden dice cómo ponerla y todo lo demás funciona igual):

```bash
node kit.mjs imagen --pedido "…" --salida proyectos/mi-carrusel/img/portada.png --formato 4:5 [--referencia otra.png …]
```

Se pide como a un fotógrafo, en frases: qué está pasando y a quién, dónde está la cámara y qué objetivo lleva, de dónde viene la luz, de qué color es el fondo, y **qué zona queda vacía y lisa para el titular**. Di también lo que no puede salir: letras, logos, marcas. El texto se escribe siempre en la lámina, con la letra de la marca.

- Una foto de campaña tiene una sola idea, el protagonista cerca y materiales que se tocan. «Realista, 8K, impresionante» no dice nada; «luz dura desde la izquierda, sombra larga, piel con poros, papel arrugado» sí.
- Si pides fondo transparente, sale recortada: sirve para poner la figura delante del titular. Mira su borde en grande, que puede traer un hilo del color que tenía detrás. Si va sobre un color liso, pídela ya sobre ese color y queda sin borde.
- Para que la misma persona o el mismo objeto sigan en otra lámina, pasa la imagen anterior como `--referencia` y di qué cambia.
- Ábrela en grande antes de usarla. Si falla un detalle, pide ese cambio con la imagen como referencia en vez de empezar otra vez.
- Cada una cuesta dinero: piensa el concepto antes de pedir la foto.

**Si no se pueden generar,** el concepto se resuelve con lo que hay: la letra, las fotos de verdad, las texturas de la marca y lo que se puede construir en HTML (una pantalla, un papel, un gráfico, una habitación hecha con luz y sombra). Tiene que poder publicarse así, sin huecos que esperen una foto. Si una foto lo haría mejor, deja su pedido escrito para que alguien la genere.

## Cuando algo se mueve

`<body data-dura="5">` convierte la lámina en un vídeo de cinco segundos. Sirven las animaciones de CSS, y también `anima(t => { … })`, que recibe los segundos. `tramo(t, 1, 0.8)` va de 0 a 1 entre el segundo 1 y el 1,8, y `mix(a, b, k)` da el valor entre dos. Nada de `setTimeout` ni transiciones: se filma cuadro por cuadro.

Se mueve el dibujo; el texto está quieto y se lee entero desde el principio. En la portada, el primer cuadro es lo que enseña Instagram, así que ya tiene que funcionar. El resultado se queda quieto el rato que se tarda en leerlo. Mira la tira con las letras tapadas: se entiende qué ha pasado.

**Un trozo con su voz:** `<img data-clip="img/trozo.mp4" style="…">` pone el vídeo con su sonido, y la lámina dura lo que él. Los subtítulos van en `<p data-subtitulo></p>` con `<script>subtitulos([[0, 1.4, "lo que se oye"], …])</script>`. Córtalo en un silencio, con la frase entera, y escribe lo que de verdad se oye. Sus vídeos cambian de cámara cada pocos segundos: mira la tira para que no se cuele medio plano en una punta.
