# El movimiento

Solo para las láminas que salen en vídeo. En cada una pasa una cosa, la hace el dibujo y con eso se entiende la idea. **Si quieta cuenta lo mismo, va quieta.**

## Las cinco pruebas

Se hacen mirando la tira (`C tira mi-carrusel 3`). Si falla una, se cambia el dibujo o se deja quieta.

1. **Texto tapado.** Alguien que no lo ha leído dice en una frase qué ha pasado, y es lo mismo que dice el titular.
2. **La consecuencia.** El primer fotograma y el último cuentan cosas distintas: había 27 clientes y ahora 9 están tachados. Si solo cambió de sitio un adorno, no vale.
3. **El protagonista es la idea.** Se mueve lo que nombra el titular: el dinero, la llave, los clientes. Una etiqueta que se balancea acompaña, no cuenta.
4. **Si se quita, se pierde algo:** el orden, la causa o la proporción.
5. **No es la de al lado.** Dos láminas del mismo carrusel no hacen el mismo gesto.

| No cuenta nada | Cuenta la idea |
|---|---|
| Una bombilla encendida con una etiqueta de Philips que se balancea | La bombilla se funde, sube y baja otra encendida: la han cambiado ellos |
| La palabra «descuento» que entra desde un lado | El descuento sale, no hay nada enfrente y se vuelve. Él pone su firma y entonces cruzan los dos |

## La frase

Es la primera línea del dibujo y el campo `se_mueve`: **quién hace qué y en qué acaba.** Si no sale la frase, se cambia el dibujo. No se animan las letras para disimular.

```html
<!-- La luz pasa por cinco columnas y en la sexta se viene abajo todo lo que va detrás -->
```

## Los tiempos

| Momento | Qué se ve |
|---|---|
| Segundo 0 | El titular y los textos se leen enteros, y **el dibujo ya está**. El resultado, no |
| Antes de 0,5 s | Ya se mueve |
| De 2 a 3,5 s | Ha pasado |
| Hasta el final, 1,5 s como mínimo | El resultado, quieto |

**La portada, más:** su primer fotograma es lo que enseña Instagram. Las once columnas están llenas y desde ahí se caen; el tique asoma ya con los 600 $.

Cinco segundos por lámina; seis si hay una cuenta que seguir (`dura`). Suave: arranca y frena despacio. Solo rebota lo que cae y pesa. Lo que se compara va a escala.

## Mecánicas para copiar

Se copia cómo se mueve, no el dibujo. `E` es `ejemplos/`; `S` y `L`, los estilos de `../marcas/secundaria/` y `../marcas/escala/`.

| Qué hay que contar | Mecánica | Dónde |
|---|---|---|
| Algo se cae a partir de un punto | Todo está en pie y se viene abajo desde ahí | `E/3-animado…/laminas/1.html` |
| Un mapa que se completa | La cadena se enciende de lámina en lámina | `E/3-animado…`, de la 2 a la 7 |
| Dos cosas tienen que decir lo mismo | Una cruza, empuja lo que sobra y se queda | `E/3-animado…/laminas/3.html` |
| Cuánto se tarda | El tiempo baja y cada parada trae su veredicto | `E/3-animado…/laminas/4.html` |
| De cuántos a cuántos, dos veces | Las fichas bajan de estante en estante | `E/3-animado…/laminas/7.html` |
| Un intercambio | Una sale sola y se vuelve. Con las dos, cruzan | `E/2-mixto…/laminas/5.html` |
| Una cuenta con su reparto | Cada gasto se lleva su trozo de la columna | `S/rotulador/modelo/laminas/2.html` |
| Se multiplica | La barra baja tres veces y forma la siguiente | `S/rotulador/modelo/laminas/3.html` |
| Hay un límite | Se traza la raya y lo que queda fuera se tacha | `S/rotulador/modelo/laminas/4.html` |
| Alguien lo arregla por ti | Se rompe, se va y llega otro nuevo | `S/casquillo/modelo/laminas/2.html` |
| Pagas por el resultado | El objeto actúa y abre lo que querías | `S/casquillo/modelo/laminas/3.html` |
| Qué incluye un precio | Las partes salen de debajo de la cifra | `S/casquillo/modelo/laminas/4.html` |
| Se repite cada día | La frase baja y deja una copia en cada línea | `S/eco/modelo/laminas/1.html` y `2.html` |
| Está a la vista de todos | Las piezas salen de detrás de él y lo rodean | `S/retrato/modelo/laminas/1.html` |
| Mírate | De las líneas sale su mirada | `S/mirada/modelo/laminas/1.html` |
| Se va perdiendo gente | El suelo se rompe en escalones | `L/escala-claro/modelo/laminas/1.html` |
| Arreglar un paso mejora el resto | Sube un escalón y, detrás de él, el último | `L/escala-claro/modelo/laminas/3.html` |

## Un trozo con la voz de Pedro

Una lámina de vídeo con su cara, su sonido y el subtítulo. Ejemplo: `ejemplos/2-mixto-tres-plazas/laminas/2.html`.

1. Se elige el trozo por lo que dice, de 6 a 20 segundos, con una frase entera.
2. **Se corta en el silencio.** Se mide en el sonido, no en la transcripción, que se adelanta o se atrasa unas décimas. Hasta 0,4 s de aire a cada lado si los hay. Si la frase va pegada a otra, se corta en el punto más bajo.
3. Se recorta el encuadre en un solo paso y sin cambiarle la velocidad:

```bash
node kit.mjs ffmpeg -ss 646.72 -t 12.93 -i video.mp4 -vf "crop=2222:2160:1097:0,scale=1080:1050" -c:v libx264 -crf 17 -c:a aac -b:a 192k img/plazas.mp4
```

4. El subtítulo pone **lo que se oye**, entero y en trozos cortos, comparado con dos transcripciones.
5. En `clip` van el archivo, lo que dura, sus fotogramas por segundo y los subtítulos. En `fotos`, su ficha. Encima del vídeo se marca la cara con `data-cara`.

El titular se lee sin sonido: mucha gente lo ve así.

## Cómo se escribe

`anima(t => { … }, 2.4)`: `t` son los segundos y 2.4, cuándo acaba la acción. **Todo se calcula desde `t`.** Sin temporizadores ni transiciones de CSS: el motor salta de un fotograma a otro y no las ve.

| Función | Qué da |
|---|---|
| `tr(t, empieza, dura, curva)` | De 0 a 1 en ese tramo, ya suavizado |
| `mix(a, b, k)` | El valor entre `a` y `b` |
| `pon(e, {x, y, g, k, o})` | Mueve, gira, escala y da opacidad |
| `E.io`, `E.out`, `E.in3`, `E.back`, `E.bota`, `E.lin` | Curvas: marcada en los dos lados, frena al llegar, acelera, se pasa un poco, bota, constante |
| `cuenta(e, k, desde)` | Un número que corre hasta el que dice `pieza.json` |
| `teclea(e, k)`, `escribe(e, k)` | Un texto letra a letra, o a mano de izquierda a derecha |
| `traza(e, k)` | Un trazo de SVG que se dibuja |
| `toma(e, k)` | Una secuencia de imágenes |
| `bal(t, empieza, grados)` | Lo que cuelga: se balancea y se para |
| `graba(lienzo, k)` | Una foto en líneas de grabado que engordan |
| `cadena(k)` | En `escala-oscuro`, enciende los eslabones de esa lámina |
| `$` `$$` `azar()` `mil(n)` | Buscar, azar que siempre sale igual, puntos de millar |

Con `data-figuras` se carga `F`, las personas de línea de Miguel (`motor/figuras.js`). En las cuentas de Pedro va antes su foto.

## Fallos que ya han pasado

- La portada empieza vacía y su dibujo llega después.
- El dibujo cuenta lo contrario: barras que suben cuando se pierde, un reloj que no corre.
- Algo cruza por encima de una cifra a mitad de camino. Se ve en la tira, no al final.
- Todo entra en fila, texto incluido: se hace lento.
- El protagonista es tan pequeño que no se ve en el móvil.
- Un texto que cambia por otro se ve doble un instante. El que se va se oculta antes del todo.
- Un número cuenta hacia arriba sin que nada lo empuje.
- El final se corta antes de poder leerlo.
