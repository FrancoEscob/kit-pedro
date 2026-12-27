---
version: 1
name: "Pedro · Palabra dorada detrás (a prueba)"
category: recorded
formats: ["9:16"]
description: "Pedro a cámara en plano medio, como si fuera una sola toma. Subtítulo blanco pequeño en el pecho y, dos o tres veces por clip, una palabra dorada que sube por detrás de su cabeza mientras la cámara se acerca. Sin dibujos ni imágenes de apoyo."
avoidFor: "Primer plano, pizarra, o cualquier toma con menos de un 14 % de aire sobre el pelo. Explicaciones con cifras, pasos o partes que haya que ver."
colors: {ground: "#3C2D1F", ink: "#FFFFFF", accent: "#DEAA76", accentFade: "#745E42"}
typography:
  base: {fontFamily: Inter, fallback: "Helvetica Neue, Arial, sans-serif", weight: 500, cqw: 5.74, tracking: -0.05, color: ink}
  emphasis: {fontFamily: Inter, fallback: "Helvetica Neue, Arial, sans-serif", weight: 700, cqw: 13.7, tracking: -0.055, color: accent}
captions:
  grouping: {words: [1, 4], breakOnPauseMs: 300}
  emphasis: null
  entrance: {kind: none, ms: 0, ease: linear, by: group, alignTo: group-onset}
  exit: {kind: cut, ms: 0}
  position: {"9:16": {anchor: lower-third, bottomPx: 432, maxWidthPx: 620, align: center}}
  case: sentence
rhythm: {"9:16": {avgShotSec: 30, jumpCuts: none, maxSilenceMs: 600}}
motion:
  transitions: [cut, zoom]
audio: {musicUnderVoiceDb: -18, lufs: -14, sfx: none}
banned: ["Dibujos, iconos, tarjetas, imágenes de apoyo o pantalla partida", "Título o gancho escrito arriba", "Palabra dorada delante de Pedro, o que repita lo que ya dice el subtítulo", "Más de una palabra dorada a la vez, o más de tres por clip", "Negrita, color, caja, borde o sombra dura en el subtítulo", "Dorado liso: la letra se apaga hacia la derecha", "Cámara quieta más de cinco segundos, o zoom rápido sin palabra dorada ni unión que lo pida"]
measured: [colors.accent, colors.accentFade, typography.base.cqw, typography.base.tracking, typography.emphasis.fontFamily, typography.emphasis.cqw, typography.emphasis.tracking, audio.lufs]
estimated: [colors.ground, typography.base.fontFamily, captions.position, rhythm.9:16.maxSilenceMs, audio.musicUnderVoiceDb]
---

## Intención

Una idea dicha a los ojos, de noche, sin nada que distraiga. Quien mira sin sonido se queda con dos o tres palabras: las doradas.

- **Usarlo:** una idea que se dice en una frase y se remata con una palabra. Pedro en plano medio, fondo oscuro y cálido, aire sobre la cabeza.
- **Evitarlo:** primer plano, pizarra, listas, cifras o procesos.

Si la idea tiene partes que se mueven y hay que verlas dibujadas, va con «Pulso».

## Firma

Medido sobre 1080 × 1920, fotograma a fotograma, en el reel de referencia. «Alto» se cuenta desde arriba. `[1 de 1]` es lo que se vio ahí; `[7 de 7]`, lo que además está en los seis reels anteriores de la cuenta.

**El cuadro**
- Pedro centrado, de la mesa para arriba, mirando a cámara. Pared en penumbra detrás, luz cálida a la izquierda. `[7 de 7]`
- Tres alturas: palabra dorada sobre el pelo, cara, subtítulo en el pecho. Nada más en pantalla. `[1 de 1]`
- Una sola toma de 58 s, sin saltos a la vista y sin planos de apoyo. `[1 de 1]`

**La palabra dorada**
- Inter Bold de 148 px siempre (de 148 a 151, según cómo se mida): no se agranda para llenar el ancho. Minúscula, espaciado −0,055. Centrada en x = 540, ocupa de 510 a 590 px. `[1 de 1]`
- La base de las letras cae justo en la línea del pelo: la cabeza tapa de 0 a 30 px del pie de las letras del medio con la palabra ya encendida. La base va de y = 393 a 422. `[1 de 1]` En los vídeos de YouTube, base en y = 384, tapada hasta un tercio como mucho y con el tope debajo de y = 270, porque más arriba la tapa Instagram. `[decisión]`
- **El dorado es la luz de la pared al doble.** Cada letra es 2,1 veces más luminosa que lo que tiene detrás, en los tres canales; por eso va de `#DEAA76` en la izquierda a `#745E42` en la derecha y se ve la pared a través. `[1 de 1]`
- Hay 3 en 58 s: a los 4, 30 y 49 s. Están en pantalla el 22 % del tiempo. `[1 de 1]`

**El subtítulo**
- Inter Medium de 62 px, blanco puro, espaciado −0,05, una línea, de 1 a 4 palabras. Sin caja, borde, sombra ni negrita. Mayúscula solo al empezar frase. `[1 de 1]`
- **Sin comas ni puntos,** como el reel. `[1 de 1]` En esto la ficha se aparta a propósito de las reglas comunes, que piden comas: aquí manda la ficha. Las tildes y los signos ¿ ¡ se mantienen.
- Entra en seco con su primera palabra y se queda hasta el grupo siguiente, también en las pausas cortas. `[7 de 7]`
- En la referencia su base está en y = 1094 (57 % del alto), 150 px debajo de la barbilla. En los vídeos de YouTube de Pedro la cabeza es un 40 % más grande y ahí está el micrófono de solapa: va **debajo del micrófono, con la base en y = 1488**. `[decisión]`

**La cámara**
- Casi siempre en movimiento: va y viene entre 0,91 y 1,04 de escala, a un 1 % por segundo al abrirse y hasta un 4 % al cerrarse. Hay dos ratos casi quietos, del segundo 1 al 4 y del 18 al 22. `[1 de 1]`
- Rápida en momentos contados: se acerca un 4 % en 0,3 s cuando entra «puntual», y se abre un 8 % en 0,24 s, con desenfoque de movimiento, cuando se van «puntual» e «impactar». Una vez se acerca así sin palabra, al empezar una frase. `[1 de 1]`
- Arranca cerrada (1,23) y se abre en tres fotogramas. `[6 de 7]`

**El sonido**
- Música sostenida, sin melodía, unos 17 dB debajo de la voz. −14 LUFS. Un pulso grave los primeros 11 s: no se copia. (Deducido de las frecuencias; nadie lo escuchó.) `[1 de 1]`
- Final: después de la última frase quedan 1,7 s de gesto y exclamaciones, sin subtítulo. Aquí manda la regla común: 0,5 a 0,8 s de plano quieto. `[1 de 1]`

## Gramática

### La frase se parte en dos alturas
- **Función:** que la palabra que importa se vea con la cara, sin leer dos veces lo mismo.
- **Cuándo entra:** cuando la frase cae en una palabra que la resume: el resultado, lo que se pierde, a quien se señala. No con enlaces, verbos auxiliares ni una palabra que se entienda solo con la siguiente.
- **Se mantiene:** el subtítulo se frena justo antes y la palabra aparece arriba: «ser un momento» abajo, «puntual» arriba. Mientras está, el subtítulo de antes se queda o sigue la frase, pero nunca la repite. Una o dos palabras. Hasta 9 letras `[decisión]`; en el reel, la más larga tiene 8.
- **Formas vistas:** «puntual», un adjetivo que niega (2,1 s); «impactar», el verbo de la idea, que se queda mientras la frase sigue (8,2 s); «número 1», en dos golpes, cada parte con su voz (2,8 s).
- **Por qué:** el hueco sobre la cabeza está libre y el ojo ya está ahí. Si se repitiera abajo, sería un rótulo.
- **En un tema nuevo:** tapa la frase y deja una palabra. Si con esa sola se adivina la idea, es esa. Si ninguna basta, el clip lleva dos y no tres.

### Cómo entra y cómo se va
- **Función:** que salga de detrás de Pedro, no que se pegue encima.
- **Cuándo entra:** con su propia voz, con un margen de 0,15 s.
- **Se mantiene:** sube unos 55 px desde detrás del pelo, frenando, y se enciende. Se va en 6 fotogramas: se desenfoca hasta 25 px y se apaga en el sitio.
- **Formas vistas:** normal, sube en 0,35 s y se enciende en 0,5 s; lenta, tarda unos 3 s en llegar a su luz porque la palabra dura mucho; por golpes, 0,15 s cada parte.
- **Por qué:** la velocidad copia la voz. Un remate entra seco; una idea que se sostiene, despacio.
- **En un tema nuevo:** menos de 2 s en pantalla, normal; más de 4 s, lenta; dos palabras dichas con pausa, por golpes. Los dos cortes, 2 y 4 s, son `[decisión]`.

### La cámara acompaña a la palabra
- **Función:** marcar qué frase importa y dar aire a la siguiente.
- **Cuándo entra:** el acercamiento, con la palabra. La apertura, cuando se va o cuando cambia la frase. Entre medio, solo deriva.
- **Se mantiene:** el recorte va pegado al borde de arriba de la fuente. Así, al acercarse, la cabeza baja y deja más sitio a la palabra. `[decisión]` En el reel, el zoom gira alrededor del micrófono de mesa.
- **Formas vistas:** acercamiento corto con «puntual»; ocho segundos de acercamiento parejo con «impactar» y apertura de golpe al cambiar de frase.
- **Por qué:** en una toma sin cortes, es lo único que puntúa.
- **En un tema nuevo:** si hay que unir dos momentos, la unión cae al final de una frase y la apertura rápida la cruza: empieza en una toma y termina en la otra.

## Anécdotas

- «puntual», «impactar», «número 1» y el resto de sus textos.
- El micrófono de mesa, la planta, la camiseta blanca.
- El subtítulo blanco sobre la camiseta blanca: se lee mal (2,5 a 1). Con ropa de color claro, bájalo a una zona oscura.
- El pulso grave del principio y las tres exclamaciones del final.

## Cómo decidir

1. **Elige la toma antes que la frase.** Tiene que ser plano medio y con el pelo a más del 14 % del alto `[decisión]`. En el vídeo del 20-dic el plano medio es cerca del 39 % del tiempo, y el tramo más largo dura unos 27 s `[estimado, un fotograma cada 4 s]`. `cara` sobre la vista dice dónde cambia la cámara.
2. **Si el tramo mezcla cámaras,** no metas el primer plano: ahí no entra la palabra y muchas veces tampoco el subtítulo. Quedate con las frases enteras en plano medio, aunque haya que unir dos o tres momentos del mismo vídeo, y dilo al entregar.
3. **Marca las palabras doradas** y deja al menos 4 s entre una y otra. La primera, entre los segundos 3 y 6. La última puede ser el cierre: entra con la voz y se queda hasta el final. `[decisión]` En el reel la primera entra a los 4 s, y entre una y otra pasan 24 y 11 s.
4. **Encuadre:** todo el alto de la fuente, pegado arriba, con la cara centrada. Escala entre 1,00 y 1,10. El primer fotograma, a 1,17 y nítido; se abre en cuatro. `[decisión]`
5. **Silueta:** `recortar` sobre un cuadrado de 1080 px alrededor de la cabeza, no sobre el fotograma entero: el borde del pelo sale con 1,8 veces más detalle a lo alto (a lo ancho, igual). Después, afínalo con la imagen (filtro guiado, radio 14). El programa ya hace las dos cosas. `[decisión]`
6. **Color de la letra.** Si la pared es cálida y media (de 50 a 105 de luz), 2,1 veces la pared. Si es gris o muy oscura, como la escalera de YouTube, el degradado de `#DEAA76` a `#745E42`, con un 20 % de la luz de la pared encima. Lo primero es del reel; los límites y la mezcla para pared gris, `[decisión]`.
7. **Subtítulo en ASS:** estilo con `Fontname` Inter Medium, `Fontsize` 88.7 (da 62 px reales), `Alignment` 2, `MarginV` 412 y sin borde ni sombra. El espaciado apretado va en cada línea, `{\fsp-3.1}`: en el estilo, los valores negativos se ignoran sin avisar. La palabra dorada va en `dibujos`, y su texto en `Dicho` como `Comment`.
8. **Si la grabación tiene el encuadre de la referencia** (barbilla a la mitad del alto, sin micrófono de solapa), el subtítulo vuelve al pecho, con la base en y = 1094. La comprobación automática lo rechaza, porque solo acepta de 1430 a 1520: ahí se mira a ojo.

Lo marcado `[decisión]` es de esta ficha, no del reel, y se puede cambiar. También lo es no pasar de tres palabras. En los seis reels anteriores había de 6 a 18.

## Cómo se monta

Con `preparar` se sacan los trozos (uno por toma), se copia `base/ejemplo/datos.py` a la carpeta del clip y se cambia: tomas, cámara, palabras doradas y subtítulos. Cada dato lleva su explicación al lado.

```bash
node kit.mjs estilo palabra-dorada proyectos/MI-CLIP             # monta y comprueba; entre dos y cinco minutos
node kit.mjs estilo palabra-dorada proyectos/MI-CLIP --letras    # rehace solo los textos, si la imagen no cambió
```

## Evidencia

Piezas estudiadas: 1

Un reel de @pedrobuerbaum.business, 26-nov-2026, 58 s. Mirado entero a 2 fotogramas por segundo, y fotograma a fotograma en el arranque y en cada entrada y salida de palabra. La cámara se midió en 25 fotogramas por segundo con dos puntos fijos (el aplique de la pared y el micrófono). Lo marcado de 7 sale de cruzarlo con la ficha de los seis reels de octubre y noviembre.

**Qué letra es:** por el ancho, Inter Tight SemiBold de 142 px ajusta igual que Inter Bold de 148 (1,2 y 1,3 px de error). Superpuestas en grande se distinguen, y es **Inter Bold**: en «puntual» sobra un 2 % contra un 9 %, porque a la otra le falta grosor en todos los trazos. En «impactar», 9 % contra 15 %. «número 1» no sirvió para decidir. No se compararon otras letras.

**Sin concluir:** la letra del subtítulo, porque es blanco sobre camiseta blanca y no se pudo superponer (por el ancho, Inter Medium e Inter Tight SemiBold ajustan parecido, con unos 5 px de error); qué música es; si la toma es única o tiene uniones tapadas.
