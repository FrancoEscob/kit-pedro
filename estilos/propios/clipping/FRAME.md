---
version: 2
name: "Pedro · Título fijo y vídeo en medio (a prueba)"
category: recorded
formats: ["9:16"]
description: A PRUEBA, una sola pieza de referencia. Título fijo de dos líneas arriba, vídeo horizontal en medio, subtítulo corto debajo y, si hay algo que ofrecer, un recuadro blanco al final. Fondo casi negro con un granate apenas. Lo monta un programa.
colors: {ground: "#070506", ink: "#FFFFFF", accent: "#FDDE00", glow: "#200A0F", cta: "#E01415"}
typography:
  title: {fontFamily: Inter, fallback: "Helvetica Neue, Arial, sans-serif", weight: 700, cqw: 5.2, tracking: -0.018, color: ink}
  base: {fontFamily: Inter, fallback: "Helvetica Neue, Arial, sans-serif", weight: 700, cqw: 4.8, tracking: -0.017, color: ink}
  emphasis: {fontFamily: Inter, fallback: "Helvetica Neue, Arial, sans-serif", weight: 700, cqw: 5.2, tracking: -0.018, color: accent}
captions:
  grouping: {words: [1, 3], breakOnPauseMs: 350}
  emphasis: null
  entrance: {kind: none, ms: 0, ease: linear, by: group, alignTo: group-onset}
  exit: {kind: cut, ms: 0}
  position: {"9:16": {anchor: center, bottomPx: 556, maxWidthPx: 936, align: center}}
  case: sentence
rhythm: {"9:16": {avgShotSec: 3.5, jumpCuts: tight, maxSilenceMs: 400}}
motion:
  transitions: [cut]
audio: {musicUnderVoiceDb: null, lufs: -14, sfx: none}
measured: [colors, typography.title.cqw, typography.base.cqw, captions.position, captions.grouping.words, captions.entrance, audio.lufs]
estimated: [typography.title.tracking, typography.base.tracking, captions.grouping.breakOnPauseMs, rhythm.9:16.avgShotSec, rhythm.9:16.maxSilenceMs, audio.sfx]
---

> **A prueba: sale de un solo reel,** y falta que Carlos lo valide. Lo medido es exacto; que sea costumbre de la cuenta es una suposición.

## Esta versión: qué cambia y manda

La referencia es un reel de @mpelaezecom de 32 s. Se copia el formato, no su marca. **Es el estilo de volumen: lo monta un programa a partir de un plan, y quien edita solo escribe el plan.** No se coloca nada a mano. Donde esta ficha contradiga las reglas generales, en este estilo manda la ficha, y solo en tres cosas: el texto va fuera del vídeo, no hay música y las comas y los puntos no se ven.

**El plan.** Cuatro cosas: el título, los tramos (de qué momento a qué momento), lo que se dice en cada uno, literal y con su puntuación, y la llamada del final o `null`. De ahí salen el vídeo y los textos.

```json
{"titulo": ["Pagas *400 €* al cerrajero", "y no es por la puerta"],
 "tramos": [{"fuente": 1, "desdeMs": 1900, "hastaMs": 30400, "texto": "Tú cuando pagas a un cerrajero…"}],
 "llamada": {"texto": "Comenta *“GUÍA”* y te envío…", "muestra": false}}
```

El plan se guarda como `plan.json` en la carpeta del clip, junto a lo que deja `preparar`. En `base/ejemplo/` hay dos: con recuadro final y sin él. Los `desdeMs` y `hastaMs` son milisegundos de esa `fuente-N`.

```bash
node kit.mjs estilo clipping proyectos/MI-CLIP --seco   # muestra los cortes, los subtítulos y los avisos, sin montar nada
node kit.mjs estilo clipping proyectos/MI-CLIP          # monta el clip; tarda unos minutos
```

Con `--seco` ves los cortes antes de montar. Los avisos son para que mires ese sitio.

**Diferencia con la referencia, a propósito:** allí el recuadro final tapa la cara. Aquí no: mientras está el recuadro, la imagen baja dentro del marco para que la cara quede entera debajo. Lo hace el programa.

## Intención

Que en medio segundo, sin sonido, se sepa de qué va: el título lo dice y se queda. El resto no compite.

- **Donde más luce:** una idea completa de 20 a 45 s que cabe en un título de dos líneas. Entrevistas, clases, vídeos de YouTube, reuniones.

## Firma

Medido sobre 1080 × 1920. [visto en 1 de 1] en todo, salvo lo marcado.

- **El fondo:** casi negro, `#070506`, con un resplandor granate `#200A0F` muy suave, ovalado y centrado, más claro justo debajo del vídeo y apagado en las puntas. Quieto. Si se nota que es rojo, es demasiado.
- **El vídeo:** 936 × 526 px, de x = 72 a 1008 y de y = 700 a 1226. Horizontal, esquinas rectas, sin borde ni sombra. Nunca cambia de sitio ni de tamaño.
- **El título:** dos líneas centradas, Inter Bold de 56 px, con la base en y = 602 y 672. Blanco, y **una sola cosa** en amarillo `#FDDE00`. Está desde el primer fotograma hasta el último, sin animación.
- **El subtítulo:** debajo del vídeo, centrado, con la base en y = 1364. Inter Bold de 52 px, blanco, con una sombra mínima. De una a tres palabras, 22 letras como mucho. Entra y sale en seco: 39 grupos en 32 s, 0,8 s cada uno. Sin comas ni puntos; las preguntas llevan ¿ ?.
- **El recuadro final:** blanco liso, pegado al borde de arriba del vídeo, del mismo ancho y de 56 px por línea más 42 (210 con tres). Letra negra de 43 px, con la palabra clave entre comillas y en rojo `#E01415`. Aparece en seco 5 s antes del final y se queda. El subtítulo sigue.
- **Sin música ni efectos** [deducido del espectro, nadie lo escuchó]. Voz a −14 LUFS.
- **Los cortes no se disimulan:** cuando se saca una pausa en la misma toma, la imagen salta y punto. Al menos ocho cortes en 32 s, uno cada 3,5 s: un cambio de cámara y el resto saltos en la misma toma. Hay cuatro más dudosos, que se confunden con el movimiento de la cámara en mano.

## Gramática

### El título promete y el clip cumple
- **Función:** decidir si alguien se queda. Es lo único que se escribe de cero, y lo que más pesa.
- **Cuándo entra:** siempre, entero, desde el fotograma cero.
- **Se mantiene:** dos líneas de hasta 27 letras cada una, que es lo que entra en el ancho. Se lee como una sola frase partida donde se respira. Con las palabras de quien mira, sin tecnicismos.
- **Qué va en amarillo:** una sola cosa, la que hace frenar el dedo: el número si hay (`400 €`, `80.000 €`), y si no, las dos o tres palabras que chocan con lo que uno espera (`sin WhatsApp`). Nunca un verbo suelto, una palabra de enlace ni una línea entera.
- **Que el clip lo cumpla:** el dato en amarillo se tiene que oír en el clip, con esas palabras o ese número. Si Pedro habla de un ejemplo, el título no lo cuenta como un resultado real.
- **Que no lo cuente todo:** la primera línea pone la escena y la segunda abre la pregunta.
- **Formas vistas:** «Con un YouTube de 100 views / *80.000€* en su mejor mes» (poco contra mucho). Propuestas: «Pagas *400 €* al cerrajero / y no es por la puerta» (¿entonces por qué?) y «Un sábado *sin WhatsApp* / y todo funciona» (¿cómo?).
- **Por qué:** la mayoría lo ve sin sonido y decide antes del primer subtítulo.
- **En un tema nuevo:** escribe la frase más rara o más concreta del clip en seis palabras, y debajo lo que hace preguntar «¿cómo?» o «¿por qué?».

### El recuadro final solo va si hay algo que dar
- **Función:** convertir al que llegó al final en un comentario.
- **Cuándo entra:** cuando te dan **las dos cosas**: la palabra clave y lo que se envía. Sin eso, `"llamada": null` y el clip cierra con su frase.
- **Se mantiene:** una sola frase, «Comenta “X” y te envío…», de tres renglones como mucho. Dice qué recibe, concreto. La misma palabra va en el texto de la publicación. Para una maqueta se escribe `"muestra": true`, y el recuadro sale con «(texto de muestra)» para que nadie lo publique.
- **Formas vistas:** una, «Comenta “355” y te envío el caso de Antonio paso a paso para que veas cómo lo aplicamos en su negocio». Otra es no ponerlo: «Un sábado sin WhatsApp» termina en su frase.
- **Por qué:** entra cuando la idea ya se entendió, y deja cinco segundos para leerlo.
- **En un tema nuevo:** completa «Comenta “X” y te envío…» con lo que te hayan dicho que se envía.

### La imagen se acomoda sola
- **Función:** que la cara se lea en un marco pequeño.
- **Cuándo entra:** en cada toma, sin que nadie lo decida.
- **Se mantiene:** [decisión] el plano medio se cierra hasta que la cara ocupa un tercio del alto del marco, igual que en la referencia, con el mismo recorte toda la pieza. El primer plano y la pizarra van enteros. Con el recuadro puesto, la imagen baja, y si Pedro mueve mucho la cabeza lo sigue despacio.
- **Formas vistas:** en la referencia, planos de mesa con la persona a la derecha y plano medio de frente. Con Pedro, primer plano entero, plano medio cerrado y pizarra entera.
- **Por qué:** el original es horizontal y ya viene bien encuadrado: tocarlo menos es más rápido y más parejo.
- **En un tema nuevo:** no toques el recorte.

### Se saca el aire, no las palabras
- **Función:** ritmo. Es lo que más se echa en falta en este tipo de clip.
- **Cuándo entra:** en cada pausa larga y en cada frase que Pedro empieza y deja.
- **Se mantiene:** [decisión] toda pausa de más de 0,4 s se corta y quedan 0,13 s de cada lado. Un corte a menos de cuatro fotogramas de un cambio de cámara se mueve hasta él.
- **Cada cuánto:** se corta donde hay una pausa, un tropiezo o un cambio de cámara, nunca por reloj. **Diferencia con la referencia:** corta cada 3,5 s o menos; nuestros clips, cada 4,7 s (el del cerrajero) y cada 3,6 s (el del sábado). El promedio se parece, pero quedan ratos de 7 a 9 s sin ningún corte.
- **Si una toma pasa de 6 s sin ningún corte,** busca ahí un tropiezo.
- **Tropiezos:** si Pedro empieza una frase y la deja, se saca partiendo el tramo en dos. Nunca una palabra que cambie el sentido.
- **Formas vistas:** un salto en la misma toma, sin disimular (referencia, segundo 4,3); un tropiezo entero fuera, partiendo el tramo en dos («…400 euros por… por…»).
- **Por qué:** en un marco pequeño, un silencio de medio segundo parece que el vídeo se ha atascado.
- **En un tema nuevo:** lee los cortes de `--seco` y busca en el texto las palabras repetidas o a medias: esas las quitas tú; las pausas, el programa.

## Anécdotas

De ese vídeo, no se copian: la mesa con zumos, los alumnos, las gafas de sol, el sol de la tarde, el número 355 y el caso de Antonio. Tampoco sus errores de subtítulo («porque eres tan específico» por «¿por qué eres…?»).

## Cómo decidir

1. Escribe el título: la idea en dos líneas, y que el clip lo cumpla.
2. Elige el tramo: que abra con una frase que se entiende sola y cierre en frase entera.
3. Copia en `texto` lo que se dice, con las dudas ya resueltas. Sin comillas: en grupos de tres palabras quedan colgadas.
4. Si no hay palabra clave ni regalo, la llamada es `null`.
5. Ejecuta `--seco`. Si avisa que en una punta Pedro no hace pausa, prueba terminar en otra frase; si no hay, déjalo y anota el segundo para que alguien lo escuche.
6. Monta y mira el clip entero en una hoja de fotogramas: el primero con los ojos abiertos, la cara entera bajo el recuadro.
7. **Si dos reglas chocan,** gana no tapar la cara, después que se entienda sin sonido y después el ritmo.

El programa trabaja con imagen horizontal.

## Evidencia

Piezas estudiadas: 1
Reel de @mpelaezecom del 5-dic-2026 (32,1 s, 1080 × 1920, 30 fotogramas por segundo).

- **Medido:** posiciones, tamaños, colores, tiempo de cada texto, cortes, −14,1 LUFS.
- **Estimado:** la familia de letra (Inter Bold es la que mejor encaja al superponerla) y que no hay música.
- **Sin concluir:** si el fondo granate, el rojo de la palabra clave o las dos líneas de título son costumbre de la cuenta. Hacen falta cuatro reels más de este formato.
- **Probado con Pedro:** dos clips con el mismo programa, uno con recuadro y otro sin él, y una prueba con un recuadro de tres renglones. No se hizo la prueba a ciegas.
