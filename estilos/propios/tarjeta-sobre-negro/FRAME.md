---
version: 1
name: "Pedro · Tarjeta sobre negro (a prueba)"
category: recorded
formats: ["9:16"]
description: Pedro dentro de un marco horizontal redondeado sobre negro, en una sola toma, con un texto pequeño en negrita redonda clavado a su lado. En la última frase la imagen se oscurece, el texto pasa a rojo y entran los graves de la música.
avoidFor: Explicaciones con pasos, cifras o pantallas, tramos que necesitan cortes y planos sin un lado libre.
colors: {ground: "#000000", ink: "#FFFFFF", accent: "#F0161F"}
typography:
  base: {fontFamily: Poppins, fallback: "Montserrat, Arial, sans-serif", weight: 700, cqw: 3, tracking: 0, color: ink}
  emphasis: {fontFamily: Poppins, fallback: "Montserrat, Arial, sans-serif", weight: 700, cqw: 3, tracking: 0, color: accent}
captions:
  grouping: {words: [1, 4], breakOnPauseMs: 350}
  emphasis: null
  entrance: {kind: none, ms: 0, ease: linear, by: group, alignTo: group-onset}
  exit: {kind: cut, ms: 0}
  position: {"9:16": {anchor: center, bottomPx: 948, maxWidthPx: 286, align: center}}
  case: sentence
rhythm: {"9:16": {avgShotSec: 30, jumpCuts: none, maxSilenceMs: 700}}
motion:
  transitions: [cut]
audio: {musicUnderVoiceDb: -18, lufs: -14, sfx: none}
banned: ["Barra de progreso, logo, marca de agua o emojis", "Caja o borde en el subtítulo", "Gráficos o planos de apoyo", "Título en la franja negra", "Pantalla final", "Cortes dentro de la toma", "Texto que cambia de sitio", "Rojo antes de la última frase"]
measured: [colors.accent, typography.base.fontFamily, typography.base.weight, captions.position, captions.grouping.words, rhythm.9:16.avgShotSec, audio.lufs]
estimated: [captions.grouping.breakOnPauseMs, rhythm.9:16.maxSilenceMs, audio.musicUnderVoiceDb, audio.sfx]
---

> **A prueba.** Sale de tres reels de @pedrobuerbaum. Esta versión copia de cerca uno solo, el del 10-dic (852K vistas), que es el que pidió Carlos. Lo que se vio en los tres lo dice cada línea.

## Intención

Que se sienta como un trozo de película: Pedro piensa en voz alta, el negro quita todo lo demás y la última frase se queda sola.

- **Usarlo:** una reflexión que se sostiene entera, dicha de un tirón, de 25 a 70 segundos.
- **Evitarlo:** pasos, cifras, pizarra, o un tramo que solo funciona recortado.
- **Cuenta:** solo la principal.

## Firma

Medidas sobre 1080 × 1920.

- **El marco:** 920 × 690, de x = 80 a 1000 y de y = 615 a 1305, centrado, esquinas de 29 px. Negro liso `#000000` alrededor y nada fuera. [medido; en los otros dos, 85 a 91 % del ancho]
- **Una sola toma:** ningún corte de principio a fin. [visto en 3 de 3]
- **Pedro a un lado, el texto al otro:** la cara entre dos tercios y tres cuartos del ancho del marco; el otro lado queda vacío. [3 de 3]
- **El texto no se mueve nunca:** todos los grupos van **centrados en el mismo punto**, x = 247, y = 960, a media altura y más o menos a la altura de la boca o el cuello. Los cortos y los largos crecen hacia los dos lados desde ahí. [medido en los 86 grupos del 10-dic, ±1 px] Si Pedro está a la izquierda, el punto es el espejo: x = 833, y = 960. [decisión]
- **Lo que comparten los tres reels** es el ancla fija, no el centrado: el 27-oct clava el borde izquierdo y el 4-nov, el derecho. [medido]
- **La letra:** Poppins Bold, blanca, minúsculas de frase, sin caja ni borde, con una sombra suave que apenas se ve. Cuerpo de 32 px; la referencia usa 28 y en un móvil cuesta leerla. [letra medida; 32 es decisión]
- **Sin puntos ni comas.** Con tildes, `¿ ?` y mayúscula al empezar la frase. [visto en 1]
- **Grupos de 1 a 4 palabras,** en un renglón, 0,7 s de media (de 0,2 a 1,8). Entran y salen en seco, enteros. Cada uno entra dos fotogramas antes que su primera palabra y se queda durante la pausa, hasta que entra el siguiente. [medido]
- **Se escribe todo lo que dice,** también «bueno» y «¿sabes?». [visto en 1]
- **El primer texto está desde el primer fotograma.** Sin gancho aparte: la primera frase es el gancho. [3 de 3]
- **Música sin graves ni golpes debajo de la voz:** notas largas, desde el primer fotograma. [medido en 1]
- **Sin gráficos, planos de apoyo ni palabras destacadas.** [visto en 2 de 3]

## Gramática

### La última frase se queda sola
- **Función:** avisar, sin decirlo, de que la explicación terminó y esto es lo que hay que llevarse.
- **Cuándo entra:** una vez, al final, si la última frase es una conclusión y Pedro hace una pausa antes. Si el clip termina de otra forma, no va y todo sigue en blanco.
- **Se mantiene:** tres cosas a la vez. La imagen baja de forma suave en 1,6 a 2,4 s, sin llegar a negro: se sigue viendo quién es. El texto pasa a rojo `#F0161F`, con la misma letra y en el mismo sitio, cuando la imagen va por la mitad. Con la primera palabra en rojo entran los graves de la música, que sube 5 dB.
- **Formas vistas:** una. En la referencia Pedro ya terminó de hablar y lo rojo es la letra de una canción, durante 12 s. Aquí, sin canción, lo rojo es su propia conclusión: «lo que dices tú lo toman como propio». [decisión]
- **Por qué:** durante todo el vídeo nada cambia, así que un solo cambio basta para que la frase pese.
- **En un tema nuevo:** busca la frase que alguien repetiría después. Si está al final y se entiende sola, es esa. Empieza a bajar la luz en la palabra que la presenta («Entonces», «Por eso»), que todavía va en blanco.

### El plano respira
- **Función:** que una toma larga no parezca una foto.
- **Cuándo entra:** si la cámara de origen está fija. Si ya se mueve, no se añade nada.
- **Se mantiene:** un solo movimiento, de punta a punta y tan lento que no se nota: empieza un 7 % más cerca de la cara y se abre.
- **Formas vistas:** en la referencia, cámara en mano que empieza cerca y se aleja; en el del 4-nov, un acercamiento muy lento; en el del 27-oct, cámara en mano casi quieta, que apenas se corre. Con cámara fija, abrir es decisión: copia el recorrido de la referencia y aleja las manos del texto.
- **Por qué:** en ninguno de los tres reels el plano está clavado, aunque nadie lo corte.
- **En un tema nuevo:** el mismo, siempre. No es un recurso para subrayar palabras.

## Anécdotas

No se copian: la canción y su letra, la playa, las gafas de sol, estar sin camiseta, el temblor de la cámara en mano, las muchas palabras en negrita del 27-oct, la pregunta en amarillo del 27-oct.

## Cómo decidir

1. **¿Se sostiene sin cortes?** Mira las pausas: ninguna de más de 0,7 s y ningún tropiezo largo. Una sílaba repetida se deja y se escribe («te… te escuchan»). Si hace falta cortar, elige otro tramo u otro estilo. Si la fuente cambia de cámara, esos cambios se quedan como cortes secos y no se añade ninguno.
2. **¿Dónde empieza?** En una frase que abra sola. Si va pegada a la palabra anterior, busca en la señal dónde nace la primera sílaba; no te fíes de los tiempos de las palabras ni de que el transcriptor la escriba: la completa aunque falte.
3. **Encuadra** a todo el alto de la fuente, 4:3, con la cara a tres cuartos del ancho (a un cuarto, si Pedro queda a la izquierda) y el lado más oscuro libre. Si Pedro mira hacia el lado vacío, mejor.
4. **Las manos.** Mira fotograma a fotograma los ratos en que llegan al lado del texto. Si lo tocan, corre el encuadre y parte ese grupo en dos más cortos. El texto no se mueve.
5. **La luz.** Si el plató es oscuro, aclara todo el plano por igual hasta que se vean las cuatro esquinas del marco. Al final, baja la luz al 45 %; con una imagen de día, al 22 %, como la referencia.
6. **El cierre:** 0,8 s desde la última sílaba, con la última frase puesta. Si vuelve a abrir la boca, sostén el último fotograma quieto. Termina en seco, con la música apagándose.

**La música.** `recursos/musica/contemplacion.mp3` ya trae las dos partes: del segundo 72 al 97 son notas largas sin graves (debajo de la voz, −18 dB) y en el 64,1 entra una nota grave (para la última frase, −13 dB). Se cruzan en menos de un segundo. Lo hace el programa del estilo; `mezclar` a secas no sabe cambiar de parte.

**Cómo se monta.** Con `preparar` se saca el tramo, se copia `base/ejemplo/datos.py` a la carpeta del clip y se cambian el tramo, los grupos, el encuadre y el punto del texto: cada dato lleva su explicación al lado. Después:

```bash
node kit.mjs estilo tarjeta-sobre-negro proyectos/MI-CLIP
```

Hace las letras, el marco, la luz y la música, monta el clip y comprueba que nada toque la cara.

**En ASS.** Estilo `Dicho`, `Poppins Bold`, `Fontsize` 56,4 (en Poppins es 1,762 veces el cuerpo), `Alignment` 5 y `\pos(247,964)`, o `\pos(833,964)` con Pedro a la izquierda: así las mayúsculas quedan centradas en 960. Sombra: borde 2, casi transparente, con `\blur3`. Para que el rojo se vea `#F0161F`, `\c&H2100DD&`: FFmpeg pinta los textos con otra matriz de color.

## Evidencia

Piezas estudiadas: 3
La del 10-dic se midió entera y fotograma a fotograma: 1730 fotogramas, 73 grupos en blanco y 13 en rojo. De las del 27-oct y el 4-nov se miró dónde se clava el texto, los graves y la cámara. **Visto en una sola pieza:** el final a oscuras, Poppins, la falta de comas y la música sin graves. **Nadie lo escuchó:** la música se dedujo del espectro. El tamaño no se probó en un móvil. En la cabecera, `avgShotSec` dice 30 porque el formato no admite más: es una sola toma.
