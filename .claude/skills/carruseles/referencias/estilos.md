# Componer

Qué estilos tiene una marca, cuál va con qué idea y cómo son su portada y su cierre lo dice `../../marcas/<marca>/carruseles.md`. Aquí está lo que vale para todas.

## De dónde se parte

| Qué hay | Cuándo |
|---|---|
| **Un esqueleto** de `esqueletos/` | Casi siempre en quietos, mixtos y solo texto. Toma los colores y las letras de la marca |
| **La muestra de un estilo**, en `marcas/<marca>/estilos/<estilo>/modelo/` | La idea pide ese recurso: la pizarra, un objeto, la cadena |
| **Un ejemplo** de `ejemplos/` | Para ver uno entero, con su texto y sus fuentes |

`C esqueletos` los nombra. `C esqueletos --cuenta escala --a hoja.jpg` los dibuja en los colores de esa marca. Los textos de las muestras no se reutilizan.

**Para que diez no se parezcan** cambia el esqueleto de la portada antes que el color: hay ocho, y los estilos propios suman los suyos. Dentro del carrusel se alternan foto, lista, mensaje, cuenta y aire.

## Una lámina

- **Una cosa grande y lo demás a su servicio.** Quien pasa rápido se lleva esa.
- **El dibujo enseña lo que nombra el titular**, y no lo contradice. Lo bueno sube o se enciende; lo que se pierde, cae o se apaga. Si el texto dice «con su foto», hay foto; si no la hay, el texto no lo dice.
- **Lo que se compara es la misma cosa en dos versiones**, con la misma forma y a escala.
- **Todo lo escrito en un papel, una pantalla o una etiqueta se lee.** Nada de renglones falsos.
- **Un acento por lámina.** El resto, en los tonos del papel.
- **Los saltos de línea se deciden a mano** con `\n`. Ni una palabra sola al final, ni dos líneas que se tocan: una *p* encima de una *É* se junta aunque el interlineado sea el del estilo.
- **Si queda un hueco grande,** falta algo o la letra es pequeña. En solo texto, la frase llena la lámina.
- **Nada de adorno:** ni usuario, ni numeración, ni barra de avance, ni fuente. El logo, donde diga la marca.
- **Los logos ajenos**, con su archivo oficial, o el nombre escrito.

## Quieto y solo texto

- **Se diseñan quietos.** No son el último fotograma de uno animado.
- Lo que en uno animado haría el movimiento, aquí lo hace el tamaño, el orden y pasar de lámina.
- Solo texto quiere decir letra: sin iconos ni recuadros de relleno. Cambian la escala, el papel y quién habla.
- Al menos una lámina se guarda: una tabla, una lista con sus porqués o unos mensajes para copiar.

## Lo que delata a la máquina

Brillos porque sí, degradados de tres colores, cajitas con flechas, objetos dorados en una peana, iconos dentro de un círculo, **muñecos o siluetas en lugar de personas**. Si hay que enseñar 27 clientes, son 27 fichas numeradas.

Lo que ha funcionado: papel, tinta, su letra de verdad, mensajes que se leen, objetos sencillos con luz de flash y pantallas que existen.

## Fotos

- Salen de `marcas/<marca>/fotos/`. Se ponen con `data-foto="camara-duda"`: el programa sabe dónde está la cara, qué permiso tiene y si la boca está a media palabra.
- **La expresión dice lo mismo que el texto.** Si la lámina pregunta, sale preguntando.
- **Boca cerrada o sonriendo.** Hablando, solo en vídeo.
- Una foto, una lámina. En una tanda, una foto por pieza.
- Recortar, encuadrar y oscurecer el fondo, sí. Retocarle la cara, el cuerpo o la ropa, nunca. Tampoco generar su imagen ni darle la vuelta.

**Sacar una nueva de un vídeo público:**

```bash
C fotogramas video.mp4 16:55 candidatas.jpg          # doce, con su segundo, para elegir
node kit.mjs ffmpeg -ss 1015.55 -i video.mp4 -frames:v 1 foto.webp
```

Si solo es para esa pieza, va a su `img/`, con su ficha en `fotos`. Si va a servir para más, a `marcas/<marca>/fotos/`, con su fila en `fotos.json`.

**Una secuencia**, como su mano escribiendo, a su velocidad:

```bash
node kit.mjs ffmpeg -ss 288 -to 291 -i video.mp4 -vf "fps=12,crop=…,scale=1080:-2" -c:v libwebp -f image2 -start_number 0 img/mano/%03d.webp
```

## Sumar un estilo

Hace falta que un carrusel de verdad lo pida y que lo apruebe quien manda en oficio.

1. Una carpeta en `marcas/<marca>/estilos/` con `estilo.json` (`nombre`, `letras`, `colores`, `sirve_para`, `gesto`, `maximo_de_cada_diez`) y `estilo.css`. Si una mecánica se repite en varias láminas, `estilo.js`.
2. Su nombre, en `estilos_carrusel` de `marca.md`. Otra marca lo usa como `escala/escala-oscuro`.
3. `modelo/`, con cuatro o cinco láminas, portada y cierre incluidos, que pasen `comprueba` sin errores.
4. Con las letras tapadas se distingue de los otros de un vistazo.

Los que quedaron fuera y por qué, en `../../comun/notas-y-reglas.md`.
