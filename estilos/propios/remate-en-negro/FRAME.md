---
version: 1
name: "Pedro · Remate en negro (a prueba)"
category: recorded
formats: ["9:16"]
description: Una frase dicha a cámara, en una tarjeta en blanco y negro sobre negro, con una palabra cada vez y el remate en silencio.
colors: {ground: "#000000", ink: "#F6F2F6", accent: "#F6F2F6"}
typography:
  base: {fontFamily: Arimo, weight: 400, cqw: 14.6, color: ink, tracking: -0.0745}
  emphasis: {fontFamily: Arimo, weight: 400, cqw: 14.6, color: ink, tracking: -0.0745}
captions:
  grouping: {words: [1, 2], breakOnPauseMs: 400}
  emphasis: null
  entrance: {kind: none, ms: 0, ease: linear, by: word, alignTo: word-onset}
  exit: {kind: cut, ms: 0}
  position: {"9:16": {anchor: center, maxWidthPx: 960, align: center}}
rhythm: {"9:16": {avgShotSec: 3.5, jumpCuts: tight, maxSilenceMs: 660}}
motion: {transitions: [cut]}
audio: {musicUnderVoiceDb: -13, lufs: -16, sfx: subtle}
banned: ["Color", "Mover o animar las palabras", "Dos frases a la vez", "Música debajo del remate", "Explicar la metáfora con un rótulo"]
measured: [typography.base.cqw, typography.base.tracking, colors.ground, colors.ink, captions.entrance.kind, captions.exit.kind, rhythm.9:16.avgShotSec]
estimated: [audio.musicUnderVoiceDb]
---
## Intención
**Por qué existe:** deja una sola cosa para mirar, así que una frase corta pesa como una sentencia. El negro alrededor y el corte de la música hacen que el final se oiga.

**Qué tiene que ser verdad en la grabación:** alguien dice con seriedad y a cámara una idea que cierra sola en 8 a 14 s, con una pausa real antes del remate. El fondo es oscuro y hay sitio a un lado de la cara.

**Qué se queda quieto:** la tarjeta y la palabra, siempre en el mismo sitio. **Qué cambia:** el encuadre y cuánta tarjeta está encendida. **Qué lo hace cambiar:** que la idea gire (negativo y corte) o que se cierre (silencio y negro).

No usarlo en explicaciones con pasos, humor, listas ni con fondos claros.

## Firma
- **Tarjeta.** Calco. 1018 × 570 px en x 31, y 675, esquinas de 110 px, sobre negro puro. [medido]
- **Imagen.** Mecanismo. Blanco y negro, con el fondo de la tarjeta apenas por encima del negro (7 a 11 de 255). Donde cae la palabra, el 95 % de la imagen queda por debajo de 125 de 255: con la piel más luminosa, la letra se borra. Los brillos sueltos pueden pasar. [negro medido; tope, decisión: la prueba da de 53 a 125]
- **Palabra.** Calco. Arimo 400 de 158 px, estrechada al 86,3 %, juntada −0,0745 em. Centrada en x 540, apoyada en y 1015. Minúscula y sin puntuación. [medido, 0 a 2 px de diferencia]
- **Tinta.** Calco. La palabra resta la imagen de abajo (`mix-blend-mode: difference`): blanca sobre oscuro, gris sobre la piel, negra en el negativo. [medido]
- **Tiempo de la palabra.** Calco. Entra de golpe con su sonido y se queda hasta la siguiente. En una pausa de más de 0,4 s, la tarjeta queda sin texto. [visto en 1 de 1 pausa larga sin corte de sonido]
- **Palabras cortas.** Las que duran menos de 0,095 s van con la siguiente. De 18 letras en adelante, la palabra se encoge entera (el programa lo hace solo). [decisión: la referencia no baja de 0,1 s]

## Gramática
### La luz de la tarjeta dice la idea
- **Función:** que se vea en la propia tarjeta lo que la frase afirma, sin dibujar nada encima. Concepto.
- **Cuándo entra:** al abrir, y una vez más en la palabra que cierra la idea. En el medio, no.
- **Se mantiene:** mismo negro, mismo borde redondo, velocidad pareja, lo que dura la palabra que la mueve.
- **Formas vistas:** en la referencia, una rendija que se abre de arriba abajo en 0,6 s con «the only»: el vídeo arranca. No usa la tarjeta para la idea.
- **Por qué:** el editor podía empezar con el plano entero. Con la rendija, la primera palabra se lee antes que la cara. Que además cuente la idea es nuestro. [decisión]
- **En un tema nuevo:** «el 85 %»: se apaga el 85 % exacto del ancho y queda una lámpara. «Te quedaste solo»: se cierra hasta la cara. «Todo pasó en un segundo»: se abre en un solo fotograma. Rompería el estilo un gráfico de tarta o un icono.

### El negativo tapa el corte
- **Función:** que cambiar de encuadre se sienta como un golpe y no como un salto. Mecanismo.
- **Cuándo entra:** en un corte donde la idea gira. Nunca como adorno en un plano que sigue.
- **Se mantiene:** toda la tarjeta en negativo, unos 0,07 s, casi todo sobre el plano viejo y el último fotograma sobre el nuevo.
- **Formas vistas:** en «so big | that all of them», de lejos a cerca. En «exist | success», mismo encuadre con salto.
- **Por qué:** un corte seco mostraba el salto de la cabeza. Un fundido ablandaba la frase.
- **En un tema nuevo:** entre lo que se cree y lo que es, o antes de la cifra. Rompería el estilo uno por frase: con más de tres en 13 s cansa la vista.

### El silencio marca el remate
- **Función:** que la última frase suene desnuda. Concepto.
- **Cuándo entra:** la música se corta de golpe antes de la frase que cierra.
- **Se mantiene:** nada debajo de la voz; al terminar, negro y golpe de música en el mismo fotograma; 1,1 s después, la firma, 1 s.
- **Formas vistas:** en «the only revenge», con el negro a los 10,5 s.
- **Por qué:** bajarla un poco no se notaría. No sé si el editor cortó en ese punto por la frase o por la canción.
- **En un tema nuevo:** «y no volvió», «eso cuesta 900 €». Rompería el estilo seguir con música hasta el final.

## Anécdotas
- La gorra, el micrófono y el foco del fondo: vienen de la grabación.
- La marca de agua y el logo del autor: ajenos. En su lugar va el nombre de quien habla, con la misma letra.
- La canción de la referencia: ajena. En su lugar, piano y colchón propios.
- La apertura desde el centro: reemplazada por la que pide cada idea.

## Cómo decidir
- **Toma:** cara al 70 a 77 % del ancho de la tarjeta, con lo oscuro a la izquierda. Dos encuadres de la misma toma, el cercano 1,5 veces mayor. Si no hay sitio al lado, elige otra toma.
- **Cómo empieza:** con la primera palabra ya puesta. **Cómo termina:** negro, golpe, nombre.
- **Quien habla:** se nombra al final. Quien escucha no aparece.
- **La palabra y la cara:** la palabra puede rozar la mejilla, como en la referencia. No tapa los ojos. Si roza, manda bajar la luz de la piel; después, correr el encuadre.
- **Una mano cruza el texto:** no se hace nada; la tinta se adapta.
- **Si chocan:** leerse gana a la medida; la voz entera gana al ritmo.
- **A quién puede dañar:** el negativo dura 4 fotogramas y no deforma a nadie. Nunca se congela sobre una cara. Las cifras se dicen como de quien habla.
- **En qué se aparta de las reglas generales:** el texto puede tocar la cara y dura menos de lo habitual en pantalla.

## Evidencia
Piezas estudiadas: 1, este vídeo
Cuándo se usa cada recurso es una hipótesis: hay una o dos ocasiones de cada uno. Sin concluir: el volumen exacto de la música, porque nadie escuchó la referencia. No se hizo la prueba a ciegas. La referencia es un reel ajeno: se copia la forma, no sus palabras, su imagen ni su música.

## Los datos

Con `preparar` se saca el tramo, se copia `base/ejemplo/pieza.json` a la carpeta del clip y se cambia. Después:

```bash
node kit.mjs estilo remate-en-negro proyectos/MI-CLIP
```

Todo va en segundos. «Del clip» cuenta desde el principio del clip terminado; «de la fuente», desde el principio de `fuente-1.mp4`.

| Campo | Qué es |
|---|---|
| `dura`, `negro` | Cuánto dura el clip y en qué segundo se queda en negro |
| `tramos` | Los trozos de voz que quedan, `[desde, hasta]`, de la fuente |
| `planos` | Lo que se ve: `de` y `a` del clip, `desde` de la fuente y `recorte` (`ancho:alto:x:y`, en píxeles de la fuente, con la proporción 1018 × 570) |
| `apertura` | Qué `parte` del ancho está encendida al empezar y cuánto `dura` en abrirse |
| `apagados` | Cuándo se cierra la tarjeta (`de`, `a`, del clip) y qué `parte` del ancho se apaga. Vacío si la idea no lo pide |
| `negativos` | Los golpes en negativo, `[de, a]`, del clip, sobre un cambio de plano |
| `musica` | `calla`: cuándo se corta. `golpe`: el del negro. `debajo_db`: cuánto queda por debajo de la voz. `notas`: `[segundo, nota MIDI, fuerza, lado]`. La hace el programa: no es de nadie |
| `palabras` | `[texto, entra, sale]`, del clip. La última es la firma, después del negro |
