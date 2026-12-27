# Reglas de todos los reels de Pedro

Valen para las dos cuentas y para cualquier estilo. Si la ficha de un estilo dice que en algo se aparta, manda la ficha en eso.

## Lo que no se toca

- La cara, la voz y lo que dice Pedro. Nada de voz falsa, palabras pegadas para montar una frase que no dijo, cambios de velocidad ni retoques. Aclarar u oscurecer el plano entero por igual, sí. Corregir el color de la pared también, si la piel no cambia.
- Sin efectos de sonido. Sin imágenes, vídeos ni iconos de otros, salvo los planos de apoyo de «Tarjeta vertical sobre negro».
- Música, solo la de `recursos/musica/`. Letras, solo las de `recursos/letras/`.

## Formato

- 1080 × 1920, 25 fotogramas por segundo. Se recorta siempre del original, que suele ser 4K, y se amplía lo menos posible.
- El primer fotograma es una imagen buena: Pedro con los ojos abiertos o la mano ya escribiendo, sin negro, sin fundido y sin medio movimiento. No se congela el arranque para conseguirlo: la boca quieta mientras suena la voz delata la edición.
- −14 LUFS, con el pico en −1 dBTP o menos.

## Dónde puede ir el texto

Instagram tapa partes de la pantalla. La zona libre va de x = 80 a x = 940 (hasta 1000 en la mitad de arriba) y de y = 270 a y = 1500. La imagen sí la ocupa toda. No se tapa lo que Pedro acaba de escribir en la pizarra, ni su boca, ni sus manos.

**El subtítulo va debajo de la barbilla,** con su borde de abajo cerca de y = 1500. Si no cabe, se cambia el encuadre, no el texto. Ese límite no es oficial: falta comprobarlo en un móvil.

## El dibujo es la idea

Un dibujo solo entra si enseña algo que no se ve de otra forma. Hay dos ejemplos en `dibujos/`.

- **No es un dibujo:** etiquetas con las palabras que Pedro ya dice, una lista de lo que acaba de enumerar, o repetir lo que escribe en la pizarra. Si lo que él escribe basta, no hay dibujo.
- **Sí lo es:** una forma que cambia y al cambiar explica (algo se parte, se llena, se vacía, pasa de un lado al otro, se atasca). Di la idea con un verbo y dibuja ese verbo.
- **En vertical:** pocas piezas y grandes. Trazo blanco fino, formas llenas para lo que importa y huecas para lo que no. Etiquetas cortas, de 44 px o más. Cada pieza entra cuando Pedro la nombra.
- **El hueco hay que fabricarlo.** Lleva el encuadre a un lado, con la cara siempre entera, y usa la otra columna, la más oscura. Si hace falta, oscurece todo el plano por igual: nunca una caja ni un panel.
- **No pelea con el subtítulo.** Mientras el dibujo o una palabra grande lleva las palabras, el subtítulo descansa.

## Música

La que dice `recursos/musica/LICENCIAS.md`, sin que se note: de 18 a 22 dB por debajo de la voz, según la ficha. Entra desde el primer fotograma y se apaga en el cierre. La mezcla la hacen los programas o `node kit.mjs mezclar`.

## El final cierra

La última frase es un remate que se entiende solo. Después de la última palabra quedan de 0,5 a 0,8 s de plano quieto mientras la música se apaga, sin que Pedro empiece otra frase: si no hizo pausa, se congela el último fotograma limpio, nunca la boca moviéndose sin voz. En la pizarra, el plano sigue sin voz. El último subtítulo se queda hasta el final. Sin logo, sin pantalla de cierre y sin fundido a negro, salvo que la ficha lo pida.

La excepción es la tarjeta de «Clase a tres cámaras», que sirve también con otros estilos. Va cuando el clip lleva a un vídeo largo, con su título, su miniatura y su palabra reales. Entra después de la última palabra, sustituye al último subtítulo y la música se apaga con ella. Antes se pregunta qué palabra se comenta y qué vídeo se manda; sin eso, no va.

## Subtítulos

- Todo lo que dice Pedro se lee en pantalla, en español de España: tildes, ¿ ¡, comas y comillas «».
- No se corrige a Pedro: si dice una palabra por otra, se corta ese trozo o se escribe lo que dijo.
- Cada grupo entra con su primera palabra, con un margen de dos fotogramas, y no se va antes de que termine la última.
- Ninguna letra de lectura mide menos de 44 px de cuerpo, salvo en «Tarjeta sobre negro».
