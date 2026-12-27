---
name: carruseles
description: Hace carruseles de cualquier tipo (quietos, animados, mezcla de imagen y vídeo, o solo texto) para las marcas que tienen carpeta en `marcas/`, y los corrige lámina a lámina. Elige la idea, escribe, dibuja, comprueba y deja un archivo por lámina, y PDF para LinkedIn. Úsala con «hazme un carrusel de este vídeo», «diez para esta semana», «ideas para carruseles», «cambia la lámina 3», «uno como este», un carrusel hecho en Figma que hay que retocar, o una nota de Carlos, Miguel o Pedro. No es para copiar el diseño de otra cuenta (`diseno-carruseles`), ni para reels, historias o miniaturas.
---

# Carruseles

Un carrusel es una carpeta: `pieza.json` (el texto, las fuentes, el cierre), un dibujo por lámina y sus imágenes. El programa lo comprueba y lo saca. **Esta guía vale para todas las marcas. Lo propio de cada una está en `../marcas/<marca>/`: `marca.md` y `carruseles.md`. Si no coinciden, manda la marca.**

## Lo que manda

1. **El permiso va primero.** Cada fuente y cada foto dicen si se pueden usar, en qué cuenta y hasta cuándo. Sin eso el programa no dibuja nada.
2. **Nada inventado.** Ni en boca de Pedro, ni una cifra, ni una oferta. Lo nuestro se escribe como nuestro en `fuente`.
3. **Cada lámina deja algo que se puede usar:** un paso, una cuenta, un ejemplo o una frase para copiar. Si se tapa y no se pierde nada, sobra.
4. **Tiene que ser de esa marca.** En las cuentas de Pedro, al menos la mitad de las láminas conservan palabras suyas de ese minuto. No se le suaviza.
5. **La portada funciona quieta**, en su primer fotograma.
6. **Ninguna lámina repite la composición de la anterior.**
7. **Una nota cambia lo que dice la nota.** Lo demás queda idéntico, byte por byte.
8. **Nada se publica desde aquí.**

## Primero, qué te han pedido

Abre `referencias/pedidos.md` y busca el pedido: una pieza suelta, varias juntas, corregir, algo ya publicado, lo que manda Pedro por el móvil, un lanzamiento, un Figma, una reunión, «uno como el de este», otra marca, o una semana sin material nuevo. Cada uno dice qué preguntar y dónde parar.

Hacen falta tres datos: **la cuenta**, **el material** (un vídeo con su transcripción por minutos, o el texto ya escrito) y **el cierre** (qué se pide, qué se entrega, quién lo confirmó y hasta cuándo). Si falta uno que cambia el resultado, se pregunta todo junto y una sola vez. Sin cierre confirmado se hace uno que no promete nada, y se dice.

## Qué tipo de carrusel

Lo deciden la cuenta, la red y la idea, por este orden.

| Tipo | Cuándo |
|---|---|
| **Quieto** | Una lista, una tabla, mensajes para copiar, una opinión con su foto. En LinkedIn, siempre |
| **Solo texto** | Una escena o un argumento que se sostiene leyéndolo |
| **Animado** | Hay que ver cómo pasa algo: una cuenta que se reparte, un recorrido que se corta |
| **Mixto** | De una a tres láminas lo necesitan, o hay un trozo de Pedro que vale más con su voz |

**La prueba:** si la imagen quieta del final cuenta lo mismo, va quieta.

## Los pasos

`C` es `node kit.mjs carrusel`, desde la carpeta del kit. La pieza va en `proyectos/`, nunca dentro de la guía. **Se crea con `C nuevo proyectos/mi-carrusel …`** y las demás órdenes llevan esa misma ruta.

**1. Leer** `../comun/voz-de-pedro.md` si habla él, `../comun/fuentes-y-permisos.md`, la carpeta de la marca, las reglas vivas de `../comun/notas-y-reglas.md` y el material entero.

**2. Elegir la idea** con `referencias/guion.md`. Si piden ideas, se entregan diez y se para. Se descarta lo publicado o en marcha.

**3. Escribir todo el texto antes de dibujar.**

```bash
C esqueletos                  # las composiciones para partir
C nuevo proyectos/mi-carrusel --cuenta secundaria --formato quieto --laminas 7 --portada foto-con-chat
C textos proyectos/mi-carrusel --transcripciones CARPETA    # titulares seguidos, permisos, cifras y citas
```

Si los titulares solos no cuentan la idea, no se dibuja nada.

**4. Dibujar.** Con el estilo que diga la marca, `referencias/estilos.md` para componer, `referencias/formato.md` para los nombres y, si algo se mueve, `referencias/movimiento.md`. Se parte de un esqueleto, de la muestra de un estilo o de un ejemplo. Primero la portada y la lámina más difícil.

**5. Comprobar y mirar.**

```bash
C comprueba proyectos/mi-carrusel       # ERROR se arregla, EN ESPERA lo confirma alguien, AVISO se decide
C foto proyectos/mi-carrusel            # todas, en grande y a tamaño de móvil
C tira proyectos/mi-carrusel 2 4        # la acción en nueve fotogramas
```

**Se abren todas**, con la lista de `referencias/revisar.md`. El programa no ve si una idea es floja, si Pedro sale mal o si algo da vergüenza.

**6. Sacar y entregar.**

```bash
C saca proyectos/mi-carrusel                    # versiones/v1/instagram/para-subir/01.png, 02.mp4…
C saca proyectos/mi-carrusel --red linkedin     # imágenes y PDF, con lo que cambie en redes/linkedin.json
C pagina proyectos/ver.html proyectos/mi-carrusel         # una sola página para mirarlo en el móvil
```

Lo que tiene que confirmar una persona frena la salida. Con `--borrador` sale para enseñarlo, con `EN-ESPERA.txt` al lado. Un permiso que falta no tiene borrador.

Se entrega la carpeta de la versión y tres líneas: de qué va, qué falta confirmar y qué duda queda.

## Una nota

```bash
C nota proyectos/mi-carrusel --lamina 3 --quien Carlos --dice "esto no se entiende"
# se cambia esa parte de pieza.json y su dibujo
C resuelve proyectos/mi-carrusel --resumen "La 3 dice ahora cuánto cuesta traer un cliente."
```

- La nota va con sus palabras. **Primero se entiende qué falla:** el texto, el dibujo o un dato que falta. Si no dice qué lámina, se pregunta.
- Si cambió, falta o sobra una lámina que nadie pidió, `resuelve` para y lo dice. A propósito, se escribe el motivo: `--tambien 4 "…"`, `--quita 5 "…"`, `--suma 6 "…"`.
- Sale una versión nueva con el antes y el después. `C vuelve proyectos/mi-carrusel v1` recupera una anterior.
- Un fallo propio en algo que nadie vio todavía: `C saca proyectos/mi-carrusel --rehace "por qué"`.

## Qué hay en esta carpeta

| Dónde | Qué |
|---|---|
| `referencias/` | `pedidos`, `guion`, `estilos`, `formato`, `movimiento`, `revisar`, `instalar` |
| `esqueletos/` | 15 composiciones neutras: toman los colores y las letras de cada marca |
| `estilos/base/` | El estilo general. Los propios de una marca están en `../marcas/<marca>/estilos/` |
| `biblioteca/INDICE.md` | Objetos en 3D, imprenta y texturas |
| `ejemplos/` | Un quieto, un mixto, un animado y uno de solo texto. Se miran en `ver.html` |
