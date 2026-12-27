# Cómo estudiar las piezas

Detalle de los pasos 2 y 3 de la guía. Las herramientas están en `herramientas/carruseles/`.

## Cuánto puedes afirmar

| Piezas independientes del grupo | Qué puedes afirmar |
| --- | --- |
| 1 | Cómo es esa pieza. Entrega un borrador: firma como hipótesis y cada recurso como «visto una vez». Dilo y pide más. |
| 2 a 4 | Qué se repite. Dos de dos puede ser casualidad: clasifica igual y marca la ficha como provisional (`provisional: true`). |
| 5 a 10 | La clasificación completa. |

- **Muchas piezas y pocas recientes:** la secuencia se afirma con todas y el aspecto con las recientes. Con 7 piezas y 2 recientes, la gramática es firme y la firma es provisional.
- **Otros tipos de la misma época** confirman letra, color y márgenes: lo que comparten con tu grupo es de la marca. Anótalo aparte: `[visto en 2 de 2; también en 5 de 5 recientes de otro tipo]`.
- **Una campaña** (Navidad, un lanzamiento) deja rasgos que no son del estilo: colores de temporada, un personaje. Dilo.
- **Los números de la descarga** engañan: si muchas piezas seguidas traen los mismos me gusta, es un relleno y no se usa.
- **Una base escrita para video** trae reglas que aquí no aplican (subtítulos, zona segura de un reel). Déjalas fuera y dilo. Sus tamaños mínimos de letra valen como piso si son mayores que los de esta guía.

## Inventario de cada pieza

Abre a tamaño completo las láminas del grupo elegido y de la época reciente. Las demás bastan en la hoja de contacto. Anota en `inventario.md`, con las medidas en px de una lámina de 1080 de ancho (`medir.mjs` las da sobre fondo liso):

1. **Portada.** Qué promete y con qué: una cifra, una pregunta, una contradicción, una lista numerada, un lugar. Cuántas palabras. Dónde cae el titular y cuánto ocupa. Qué imagen lleva. Si hay logo, flecha o alguna señal de que sigue.
2. **Secuencia.** El papel de cada lámina según su sitio: contexto, un punto de la lista, la prueba, el giro, el cierre. Qué hace la segunda. Cómo se enlazan: numeración, un título que continúa, una imagen que sigue, un elemento fijo. Cuántas láminas.
3. **Grilla.** Márgenes a cada lado. Dónde se ancla el bloque de texto y cómo se alinea. Qué queda en el mismo sitio en todas. Cuánto ocupa la imagen y cuánto el texto.
4. **Letra.** Cuántas familias y cuál hace qué. Cuántos niveles (titular, bajada, cuerpo, pie) y el tamaño de cada uno: la altura de una mayúscula dividida entre 0,7. Mayúsculas o no, interlineado, ancho de línea. Palabras por lámina.
5. **Color.** Fondo, texto y acento, con `color.mjs`. Cuánto ocupa cada uno. Si alternan fondos, en qué orden.
6. **Imagen.** Foto, render, ilustración, captura o nada. A sangre o en una caja. Qué muestra, con qué luz y qué colores. Cómo se lee el texto encima: una zona tranquila, un degradado, una caja de color.
7. **Logo.** Qué versión, dónde, de qué tamaño y en qué láminas.
8. **Cierre.** Qué pide y cómo se ve. Si repite algo de la portada.

Anota también lo que falta (sin flechas, sin emojis, nunca más de dos niveles de letra) y lo que se lee mal en un teléfono. Lo que no puedas medir va como estimado. `medir.mjs` no sirve con texto sobre foto o sobre tiras de color: ahí pon tu texto encima de una lámina de prueba del mismo tamaño, compárala al lado de la real con `contacto.mjs … --lado` y ajusta hasta que coincidan.

## Cruce

Agrupa los recursos por función, no por aspecto: una cifra gigante, una pregunta y una foto partida en dos pueden ser «dar un motivo para deslizar». Después clasifica:

- **Misma función y misma forma en dos tercios de las piezas o más:** firma. Las ausencias también cuentan.
- **Misma función en dos tercios o más, con al menos dos formas:** gramática.
- **Una sola pieza:** anécdota, aunque dentro de ella se repita en todas las láminas.
- **Entre medias:** no lo subas a firma. Va como forma vista dentro de la regla a la que sirve.

Cuenta cada rasgo sobre las piezas donde había ocasión de usarlo. Con dos o tres piezas, «dos tercios» son todas y todo lo que coincide parece firma: pasa a gramática lo que tenga pinta de cambiar con el tema. Si te piden copiar un recurso concreto, pásalo a firma y anota el pedido.

## El porqué

Por cada rasgo de firma y cada regla, escribe por qué quien diseña lo hace: qué gana quien desliza y qué se perdería con lo contrario. Un porqué sirve si explica también cuándo no se usó el recurso. «El titular va abajo porque queda elegante» no explica nada. «El titular va arriba porque ahí la foto tiene cielo y se lee sin oscurecerla» te dice qué hacer cuando la foto no tiene cielo. Si no encuentras la razón, escribe que no la sabes.
