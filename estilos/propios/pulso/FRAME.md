---
version: 1
name: "Pedro · Pulso"
category: recorded
formats: ["9:16"]
description: "Clip vertical a pantalla completa con el ritmo de Pulso y, cuando la idea lo pide, un esquema blanco que se arma con la voz en la zona libre del plano. Para @pedrobuerbaum.business."
avoidFor: "Tramos grabados solo en plano cerrado cuando la idea necesita un esquema, y anécdotas que no tienen estructura que mostrar."
colors:
  ground: "#000000"
  ink: "#F6F3EC"
  accent: "#F6F3EC"
  card: "#F6F3EC"
  cardInk: "#141210"
  muted: "#CFC9BD"
  shade: "#000000"
typography:
  base:
    fontFamily: "Inter Tight"
    fallback: "Inter, Helvetica Neue, Arial, sans-serif"
    weight: 600
    cqw: 5.8
    lineHeight: 1.14
    tracking: -0.01
    color: ink
  emphasis:
    fontFamily: "Inter Tight"
    fallback: "Inter, Helvetica Neue, Arial, sans-serif"
    weight: 600
    cqw: 5.8
    lineHeight: 1.14
    tracking: -0.01
    color: ink
  title:
    fontFamily: "Inter Tight"
    fallback: "Inter, Helvetica Neue, Arial, sans-serif"
    weight: 600
    cqw: 6.6
    lineHeight: 1.08
    tracking: -0.02
    color: ink
  kicker:
    fontFamily: "JetBrains Mono"
    fallback: "Inter Tight, monospace"
    weight: 500
    cqw: 4.1
    tracking: 0.14
    upper: true
    color: ink
  note:
    fontFamily: "Inter Tight"
    fallback: "Inter, Helvetica Neue, Arial, sans-serif"
    weight: 400
    cqw: 4.3
    lineHeight: 1.25
    color: muted
  cardText:
    fontFamily: "Inter Tight"
    fallback: "Inter, Helvetica Neue, Arial, sans-serif"
    weight: 600
    cqw: 4.6
    color: cardInk
captions:
  grouping: {words: [2, 5], breakOnPauseMs: 220}
  emphasis: null
  entrance: {kind: none, ms: 0, ease: linear, by: group, alignTo: group-onset}
  exit: {kind: cut, ms: 0}
  position:
    "9:16": {anchor: lower-third, bottomPx: 420, maxWidthPx: 860, align: center}
  case: sentence
rhythm:
  "9:16": {avgShotSec: 4, punchInEverySec: 5, punchInScale: 1.12, jumpCuts: tight, maxSilenceMs: 300}
motion:
  transitions: [cut]
audio:
  musicUnderVoiceDb: -20
  lufs: -14
  sfx: none
banned:
  - "Franjas, paneles o bloques de color liso que tapen parte del cuadro"
  - "Pantalla partida, vídeo dentro de una tarjeta o imagen encogida sobre negro"
  - "Color de acento, dorados, degradados, brillos, sombras duras o contornos en texto y esquemas"
  - "Subtítulo y esquema diciendo lo mismo a la vez"
  - "Esquema sobre la cara, las manos o lo que Pedro acaba de escribir"
  - "Emojis, iconos de banco y flechas de adorno"
  - "Rebotes, giros, letras que se escriben solas y efectos de sonido"
  - "Subtítulo o esquema que toque la cara"
  - "Un esquema que repite lo que Pedro dice o lo que escribe en la pizarra"
  - "Un esquema para ilustrar una palabra suelta: solo entra si la idea tiene partes"
  - "Zoom rápido o temblor: el único movimiento es un acercamiento lento"
measured: []
estimated: [typography, rhythm]
---
## Esta versión: qué cambia y manda

Se probó en dos clips, comparados a ciegas con reels reales. **Donde esta sección y el resto se contradigan, manda esta sección.**

**El texto nunca toca la cara.** Ni el subtítulo ni un dibujo, en ningún fotograma, tampoco cuando Pedro baja la cabeza. Margen mínimo, 24 px. Se comprueba en el fotograma en que la barbilla está más baja de cada toma, con `node kit.mjs cara`. Está explicado en las reglas.

**El subtítulo va abajo.** Siempre debajo de la barbilla y lo más abajo que deja Instagram: borde de abajo del texto en y = 1500. Si en una toma no basta, se sube o se aleja el encuadre; el texto no sube. En la pizarra, donde no hay cara, va en el mismo sitio salvo que tape lo que Pedro escribe: ahí se mueve a la parte del papel que quede libre.

**El texto mira el plano.** En la prueba se notaba un texto que caía igual sobre cualquier cosa. La altura es la misma en todo el clip, pero antes de fijarla se mira cada toma: nada de texto sobre la boca, las manos que escriben o un trazo que se acaba de hacer.

**El esquema, solo si es la idea.** Nada de pastillas con las palabras que Pedro ya dice o escribe. Un esquema entra cuando muestra algo que no se ve de otra forma (en las reglas, «El dibujo es la idea»). Si Pedro lo está escribiendo en la pizarra, lo que él escribe es el recurso: se encuadra para que se lea grande y en el momento en que lo dice, y no se añade nada.

**Nada se queda quieto seis segundos.** Un texto o una pieza que no cambia en más de 3–4 s se siente pegada. O sale, o el plano cambia.

**Música.** La de `recursos/musica/`, 20 dB debajo de la voz. Sin efectos.

**Arranque y cierre.** El primer fotograma tiene a Pedro con los ojos abiertos o, si es pizarra, la mano ya escribiendo. El final cierra, como dicen las reglas: remate, 0,5–0,8 s de plano quieto y la música que se apaga.

## Intención

Que el clip se entienda sin sonido y no suelte a quien lo mira, sin gritar. Pedro ocupa toda la pantalla. Lo que dice se lee en una línea sobria, y cuando la idea tiene forma (una lista, dos cosas que se oponen, un camino) esa forma se arma en blanco con su voz en la parte libre del plano. Tiene que parecer que la idea se ordena sola a su lado, no que alguien pegó gráficos encima.

Es para la cuenta secundaria, y es el estilo en uso.

- **Usar en:** reglas, listas cortas, comparaciones y procesos explicados a cámara o en la pizarra.
- **Evitar en:** anécdotas sin estructura y tramos donde solo hay plano cerrado y la idea pide esquema.

## De dónde sale

Mezcla tres fuentes y dice qué toma de cada una:

- **De cómo edita Pedro hoy en esta cuenta** (11 reels estudiados): subtítulo blanco corto, sin caja, sin colores ni emojis; cierre en seco, sin logo ni barra de progreso; sonoridad de −14 LUFS; y la costumbre de dejar ver la relación entre ideas con un esquema, que usa en 9 de 11. **Mejora:** el texto dentro de la zona que Instagram no tapa (hoy lo pone al 79 % del alto en el único clip sacado de un vídeo largo), contraste asegurado, una sola zona de lectura a la vez y muchos menos momentos destacados (hoy hay algo añadido entre el 40 y el 48 % del tiempo en cuatro de seis). **Deja fuera:** pantallas partidas negras, tarjetas blancas, dorados, resplandores, golpes graves y música.
- **De Daniel Dalén en horizontal** (ficha «Transparencias», 6 vídeos): solo blanco; cada pieza entra en la palabra que la nombra; todo el bloque se va junto; lo sólido es lo que hay que llevarse; hay tramos sin nada; y las tres funciones del esquema (dibujo, lista, prueba).
- **De Daniel Dalén en vertical** (15 piezas): una cosa a la vez (mientras hay esquema no hay subtítulo, 1 pieza); el texto crece palabra por palabra (6 de 7); y cuando el cuadro es vertical completo, lo añadido sube al aire que hay sobre la cabeza (1 pieza). En vertical él no hace dibujos ni listas (0 de 15) y casi siempre deja el vídeo apaisado sobre negro: eso aquí no se copia.

Colocar esquemas en un vertical a pantalla completa es **decisión de esta ficha**: ninguna referencia lo muestra.

## Firma

Medidas sobre un cuadro de 1080 × 1920 pensado para móvil.

**La composición**

1. **La imagen ocupa toda la pantalla, siempre.** Nada la encoge ni la tapa con un fondo.
2. **Dos zonas de lectura que no hablan a la vez.** La línea de subtítulos va debajo de la barbilla, con su borde de abajo cerca de y = 1500, centrada, con 860 px de ancho como máximo. El esquema va en **el aire del plano**: la zona más tranquila de la imagen que quede dentro de x = 80–940 e y = 270–1150. Mientras el esquema contiene las palabras que Pedro está diciendo, la línea de subtítulos no aparece.
3. **El aire depende del plano.**
   - *Pizarra:* el papel en blanco junto a lo que escribe. Recorta para que su mano y lo escrito queden en la mitad baja y el papel libre arriba o a un lado.
   - *Plano medio* (torso y manos): la franja sobre la cabeza, de y = 270 a donde empieza el pelo, y solo para una etiqueta o un titular corto.
   - *Plano cerrado* (la cara llena el cuadro): no hay aire. Queda limpio, solo con subtítulos.
4. **El esquema ocupa como mucho un tercio del cuadro** y de lejos pesa menos que Pedro o que su mano escribiendo. Alineado a la izquierda de su zona, con márgenes parejos.
5. **El plano se oscurece entero antes que el esquema reciba un fondo.** Sobre una imagen luminosa (el papel de la pizarra), baja la exposición de todo el plano de forma pareja hasta que el blanco se lea, y mantén ese ajuste durante todo el plano, haya o no esquema. Si aún hace falta, una caída suave y ancha bajo el bloque, sin borde visible. Nunca una caja.
6. **Cada plano respira:** un acercamiento muy lento y parejo, del 2 al 4 % en total. Solo corte seco.
7. **Primer fotograma:** Pedro en plano, con texto ya visible. La voz arranca antes de 0,25 s. **Último fotograma:** la idea completa en pantalla; el clip termina entre 0,3 y 0,6 s después de la última palabra, en seco.

**Las piezas**

8. **La línea que se enciende.** `base`, mayúscula inicial y puntuación. El grupo (2 a 5 palabras, una línea si cabe, nunca más de dos) aparece entero al arrancar su primera palabra, con lo no dicho al 38 % de opacidad; cada palabra pasa al 100 % cuando se dice, en 2 fotogramas, sin moverse. Blanco con sombra suave, sin borde.
9. **Solo blanco.** Texto, líneas de 3 px y pastillas en `ink`. La única pieza rellena con texto es la pastilla `card` con texto `cardText`: esquinas del todo redondas, 84 px de alto, todas las de un bloque con el mismo ancho. Llena para lo que hay que llevarse; hueca, con contorno de 3 px, para lo que se descarta.
10. **Cada pieza entra en la palabra que la nombra,** con un fundido de 200 ms y un desenfoque que se aclara, sin moverse de sitio. Lo ya dicho se queda. Al acabar la idea, todo el bloque se va junto en 200 ms.
11. **Etiqueta, titular y matiz.** Sobre el bloque puede ir una etiqueta `kicker` que dice qué es. El titular va en `title`. Una aclaración corta, en `note`.
12. **Ninguna letra mide menos de 44 px.**
13. **Sonido.** La voz y la música de `recursos/musica/` muy por debajo, −14 LUFS. Cruce de 10 a 20 ms en cada corte. Imagen y sonido se cortan en el mismo punto y la sincronía es la del original.
14. **La idea manda sobre la forma.** La frase que resume el clip entra siempre. Si una regla de esta ficha obliga a dejarla fuera, se incumple la regla y se anota.

## Gramática

### El arranque en frío

- **Función:** que los dos primeros segundos ya tengan lo mejor del clip.
- **Cuándo entra:** siempre. Abre con la frase más fuerte del tramo, tal como Pedro la dijo. Si está más adelante se puede traer al principio; si la primera ya es la más fuerte, se deja.
- **Se mantiene:** una frase completa, de 4 s como mucho, sin cortar palabras.
- **Formas vistas:** la regla dicha como sentencia y después su explicación; la pregunta al público y después la respuesta.
- **Por qué:** la mayoría decide en dos segundos, y la mejor razón para quedarse ya está grabada.
- **En un tema nuevo:** busca la frase que alguien citaría. Si necesita contexto, usa la que abre el tema.

### El reencuadre

- **Función:** llevar el compás y tapar los cortes de silencio.
- **Cuándo entra:** en cada corte de contenido y al empezar una frase que cambia de intensidad. Más cerca al afirmar, más lejos al explicar.
- **Se mantiene:** corte seco justo antes de la primera sílaba; como mucho tres tamaños; diferencia de al menos un 12 %; ningún plano dura menos de 1,5 s ni más de 8 s. Un plano con esquema no cambia de encuadre mientras el esquema está.
- **Formas vistas:** escalera hacia el remate; cerrado en la sentencia y abierto al explicar.
- **Por qué:** da un cambio cada pocos segundos sin poner nada nuevo en pantalla.
- **En un tema nuevo:** lee el tramo en voz alta y marca dónde subirías la voz.

### El esquema de la idea

- **Función:** que la forma de la idea se vea: cuántas cosas son, cuál se opone a cuál, qué lleva a qué.
- **Cuándo entra:** cuando la frase tiene partes y el plano tiene aire. Una vez por idea, dos como mucho por clip. No entra para adornar un sustantivo ni cuando el plano es cerrado.
- **Se mantiene:** las piezas de la firma; lo más grande es la lista o el dibujo y lo más pequeño la etiqueta; dentro de la zona de aire; contiene las palabras que se dicen, para que la línea de subtítulos pueda callar; se arma con la voz y se va entero.
- **Formas vistas:** pastillas apiladas, una por opción, bajo un titular que las abre (una regla con varias salidas válidas); dos columnas, la que se descarta hueca y la que vale llena (no es esto, es esto otro); puntos unidos por una línea (pasos en orden).
- **Por qué:** es lo único que el gráfico dice mejor que la voz. En vertical no cabe al lado de la cara, así que va donde el plano está vacío.
- **En un tema nuevo:** escribe la idea como «de A salen B, C y D», «A frente a B» o «de A a B» y dibuja eso con las piezas de la firma. Si no sale una relación, la idea no pide esquema.

### La pizarra

- **Función:** enseñar a Pedro escribiendo, que es la prueba, y dejar al lado la versión limpia.
- **Cuándo entra:** cuando el original corta a la pizarra.
- **Se mantiene:** no se dibuja encima de lo que escribe ni se copian sus garabatos: el esquema compone lo que dice. La mano y lo que acaba de escribir, siempre a la vista.
- **Formas vistas:** lo que escribe coincide con las partes de la frase y cada pastilla entra cuando la dice; lo que escribe es un dibujo suelto y no hay esquema.
- **Por qué:** su letra demuestra que lo piensa ahí; el esquema lo hace legible para quien no conoce sus abreviaturas.
- **En un tema nuevo:** sincroniza con la voz, no con el trazo.

### La palabra sobre la cabeza

- **Función:** nombrar el concepto del que se habla, como hace Pedro hoy con la palabra dorada detrás de la cabeza.
- **Cuándo entra:** en plano medio, una o dos veces por clip como mucho, al nombrar por primera vez el concepto. Sin probar todavía: es decisión de esta ficha.
- **Se mantiene:** `title`, blanco, de 1 a 3 palabras, en la franja sobre el pelo. Mientras está, la línea de subtítulos no repite esa palabra. Solo pasa por detrás de la cabeza si el recorte del pelo queda limpio a tamaño completo; si no, va por encima sin tocarla.
- **Formas vistas:** en los reels de Pedro, palabra dorada entre el 5 y el 21 % del alto (6 de 6 en estudio). Aquí cambia a blanco y baja a la zona que Instagram no tapa.
- **Por qué:** es lo más reconocible de su edición actual y usa el único hueco libre del plano.
- **En un tema nuevo:** si dudas de cuál es el concepto, no la pongas.

## Anécdotas

No se copian, ni iguales ni con otro objeto: de Dalén, la espiral, los iconos de aplicaciones, la barra que se llena, el chat con el móvil, las tres franjas y su luz rosa; de Pedro hoy, el embudo con resplandor, la balanza, los círculos alrededor de la cabeza, el logo de terceros, la tarjeta final con miniatura y la etiqueta fija «Paso 1/11».

## Cómo decidir

1. Escribe la idea en una frase y elige la frase fuerte.
2. Mira qué planos trae el tramo y dónde hay aire. Decide si la idea pide esquema y en qué plano cabe. Si la idea pide esquema y solo hay plano cerrado, no lo fuerces: clip limpio y anótalo.
3. Limpia el tramo: fuera falsos arranques, muletillas sueltas y pausas de más de 0,3 s, salvo la que va antes de la frase fuerte. Cada corte en un silencio medido, imagen y sonido juntos.
4. Compón el esquema en papel: qué palabra enciende cada pieza y qué queda al final. Léelo solo: tiene que entenderse.
5. Recorta el plano del esquema para abrirle sitio y oscurece como dice la firma 5.
6. Parte el resto del texto en grupos y repártelo en la línea.
7. Mira el clip entero sin sonido: si se nota el esquema antes que la idea, quítale piezas.

## Cómo se monta

**Es el único que no tiene programa:** cada clip se monta a mano, por capas. La ficha pide `JetBrains Mono` para las etiquetas; el kit no la trae, así que van en `Inter Tight SemiBold`.

1. `preparar` saca los trozos y escucha las palabras. `node kit.mjs cara vista-1.mp4` dice, toma por toma, qué recorte le deja sitio al subtítulo.
2. `limpio.mp4`: los cortes, el encuadre y la luz, con FFmpeg. La música se pone con `node kit.mjs mezclar`.
3. `textos.ass`: los subtítulos, en el estilo `Dicho`, con `\k` para que cada palabra se encienda y lo no dicho en `SecondaryColour`.
4. `dibujos.mov`, solo si hay esquema: una capa transparente.
5. `node kit.mjs cara limpio.mp4 textos.ass clip.mp4 estilos/propios/pulso/estilo.json dibujos.mov` monta el clip y lo comprueba. Se arregla hasta que diga `BIEN`.

El paso a paso está en la guía `reels-de-pedro`.

## Evidencia

Piezas estudiadas: 0 con este estilo. Se apoya en tres estudios ajenos a él: 11 reels de @pedrobuerbaum.business (cómo edita hoy), 6 vídeos horizontales de Daniel Dalén (ficha «Transparencias») y 15 piezas verticales de Daniel Dalén. Lo que toma de cada uno está en «De dónde sale». La colocación del esquema en vertical a pantalla completa, la palabra sobre la cabeza en blanco y el subtítulo que calla durante el esquema son decisiones de esta ficha, sin precedente completo en las referencias. Falta verlo en un móvil.
