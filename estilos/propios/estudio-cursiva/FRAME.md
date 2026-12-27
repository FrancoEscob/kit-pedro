---
version: 1
name: "Pedro · Estudio con cursiva (a prueba)"
category: recorded
formats: ["9:16"]
description: A PRUEBA, sale de un solo reel. Pedro sentado, de frente a cámara, a pantalla completa y con una sola cámara. Subtítulo blanco en el pecho; cada tanto una palabra pasa a cursiva grande con adornos o a negrita. La cámara casi no se mueve.
avoidFor: Pizarra, pasos, cifras, primeros planos con la cabeza baja, ropa con dibujos y planos sin pecho a la vista.
colors: {ground: "#372A27", ink: "#FFFFFF", accent: "#FFFFFF"}
typography:
  base: {fontFamily: Inter, fallback: "Helvetica Neue, Arial, sans-serif", weight: 500, cqw: 5.8, lineHeight: 1.2, tracking: -0.03, color: ink}
  emphasis: {fontFamily: Fraunces, fallback: "Georgia, serif", weight: 450, cqw: 15, tracking: -0.06, color: accent}
captions:
  grouping: {words: [1, 5], breakOnPauseMs: 300}
  emphasis: {triggers: [claim, contrast], rate: "1/6", neverConsecutive: true, treatment: [weight, scale]}
  entrance: {kind: rise-fade-blur, ms: 280, ease: ease-out, by: word, alignTo: word-onset}
  exit: {kind: fade, ms: 240}
  position: {"9:16": {anchor: center, bottomPx: 745, maxWidthPx: 860, align: center}}
  case: sentence
rhythm: {"9:16": {avgShotSec: 20, jumpCuts: tight, maxSilenceMs: 800}}
motion:
  transitions: [cut, zoom]
audio: {musicUnderVoiceDb: -18, lufs: -14, sfx: none}
banned: ["Título de gancho", "Dibujos, flechas o planos de apoyo", "Caja, borde o sombra en el texto", "Color en las palabras", "Dos palabras destacadas en grupos seguidos", "Barra de progreso, logo o pantalla final"]
measured: [captions.position, captions.entrance.ms, captions.exit, typography.base.cqw, typography.emphasis.cqw, audio.lufs]
estimated: [colors.ground, typography.base.fontFamily, typography.emphasis.fontFamily, typography.emphasis.weight, captions.emphasis.rate, captions.grouping.breakOnPauseMs, rhythm.9:16.avgShotSec, rhythm.9:16.maxSilenceMs, audio.musicUnderVoiceDb, audio.sfx]
---

> **A prueba: sale de un reel** (@pedrobuerbaum, 29-oct-2026, 64 s, elegido por Carlos). Los números son de ese reel, medidos fotograma a fotograma a 1080 × 1920 y 25 fotogramas por segundo. Lo marcado `[decisión]` no está en el reel: se probó en un clip.

## Lo que manda sobre las reglas comunes

- **La altura.** El texto va en el pecho, no abajo en y = 1500. Se elige una sola altura y no se mueve en todo el clip.
- **Sin puntuación** en pantalla: ni comas, ni puntos, ni signos de pregunta. Las tildes, sí.
- **No se censura.** Pedro es crudo y es parte de su marca: las malas palabras se oyen y se escriben enteras. Ni se sacan, ni se tapan con un pitido, ni llevan asteriscos. Vale para todo lo de Pedro, no solo para este estilo.
- **Cierre con fundido.** Los últimos 8 o 9 fotogramas van a negro, con el texto puesto. Si no se quiere, basta con no hacerlo: nada más depende de eso.

Todo lo demás de las reglas vale, y primero que ninguna: **el texto no toca la cara en ningún fotograma.**

## Intención

Una reflexión dicha a los ojos, de noche. El subtítulo es pequeño y casi no se nota; por eso, cuando una palabra crece y cambia de letra, pesa.

- **Usarlo:** una opinión o una idea de 20 a 65 s, a cámara, con frases cortas y pausas.
- **Evitarlo:** listas, cifras, pizarra, o si Pedro mira la mesa la mitad del tiempo.

## Firma

**Composición**
- **Una sola cámara, la de frente, de punta a punta.** En sus vídeos largos es la de la escalera. Ni primer plano de lado ni pizarra.
- Pedro solo, centrado, de la cintura o el pecho para arriba. Barbilla a la mitad del alto y, sobre la cabeza, aire: cerca del 14 % del alto, a ojo. Imagen de borde a borde.
- La línea de base del texto queda en y = 1175 (61 % del alto), unos 200 px debajo de la barbilla. Centrado en x = 540. Va delante de todo: micrófono, ropa y manos.

**El subtítulo**
- Inter Medium blanca, letras juntas, sin sombra ni caja. En ASS: `Inter Medium`, cuerpo 90, `\fsp-2`. Mayúscula solo al empezar una frase.
- De 1 a 5 palabras en un renglón; en el reel, 69 grupos en 64 s (0,9 s cada uno). Se corta donde la voz respira o cambia la idea.

**Las palabras que cambian** (7 en 64 s; en los primeros 24 s, una cada 5 s)
- **Cursiva con adornos,** 4 veces: «mejor», «deprimidas», «Sí», «en absoluto». Blanca, enorme: la `x` mide 75 px, el doble que en el subtítulo. En ASS: `Fraunces Cursiva`, cuerpo 238, `ScaleX` 112, `\fsp-11` y el espacio entre palabras con `\fsp14`. Las letras se tocan: es a propósito.
- **Negrita,** 3 veces: «de acuerdo», «materiales», «un proceso». `Inter Bold`, de 1,3 a 1,6 veces el subtítulo (cuerpo 115 a 145, `\fsp-3`), hasta unos 530 px de ancho.

**El movimiento del texto**, en fotogramas de 40 ms:

| Qué | Cómo entra |
|---|---|
| Subtítulo que sube, palabra por palabra | Cada palabra arranca un fotograma antes de oírse, 142 px más abajo, y frena: faltan 142, 96, 64, 40, 22, 10, 2, 0 px. Opacidad: 15, 35, 52, 66, 82, 94, 100 % |
| Subtítulo en seco | El grupo entero, de golpe, en su sitio |
| Cursiva debajo del subtítulo | Sube 66 px y se enfoca: faltan 66, 44, 28, 18, 10, 6, 3, 1, 0 px; desenfoque de 9 a 0 en 6 fotogramas. La opacidad sigue hasta el fotograma 12 |
| Cursiva sola, arriba | Aparece en su sitio, en 5 fotogramas, sin moverse |
| Negrita | Sustituye al subtítulo, en su sitio, y se enfoca en 7 fotogramas (desenfoque de 10 a 0). La más pequeña de las tres, «de acuerdo», entra en seco |

**Cómo se va:** en seco si la voz sigue. Si hay pausa, todo el grupo se apaga en 6 fotogramas (97, 87, 72, 55, 35, 18 %) y la imagen queda sin texto hasta la palabra siguiente.

**La cámara, casi quieta.** El tamaño cambia poco y pocas veces:
- **Quieta** es lo normal: entre los 6,6 y los 18 s varía menos de 2 %.
- **Empuje,** 2 veces en 64 s: en «mejor» (4,4 s) y en «materiales» (18,2 s). Se acerca de 7 a 10 % en 0,3 a 0,5 s, justo cuando entra la palabra, y frena. En «de acuerdo», «deprimidas», «Sí» y «un proceso» no hay; en «en absoluto» no se pudo medir.
- **Vuelta:** después de «mejor» espera 1,4 s y vuelve en 0,6 s. Después de «materiales» espera 3 s y suelta despacio, 8 % en 4 s.
- **Arranque:** se aleja 3,5 % en los primeros 3,4 s. Más adelante hay tres ajustes de alrededor de 3 % al empezar una frase.
- El encuadre sigue la cabeza hacia los lados, con retraso y suave, para que quede centrada.

**Sonido:** −14 LUFS. Música continua, sin golpes; en las pausas queda de 13 a 18 dB por debajo de la voz.

## Gramática

### La palabra que pesa cambia de letra
- **Función:** que la idea se entienda leyendo solo las palabras grandes.
- **Cuándo entra:** una cada 5 o 6 s al principio, más espaciadas después. Nunca en dos grupos seguidos.
- **Cursiva:** la palabra que remata y lleva la emoción o el absoluto (mejor, deprimidas, en absoluto). Casi siempre es la última de la frase.
- **Negrita:** el sustantivo o el acuerdo del que se habla (materiales, un proceso). Es más fría.
- **Se mantiene:** blanca, de una a tres palabras, en el mismo bloque del subtítulo, medio segundo o más en pantalla.
- **Formas vistas:** subtítulo arriba y cursiva abajo, «A veces incluso / *mejor*» (la frase prepara y la palabra cae); cursiva arriba y subtítulo abajo, «*Sí* / puede ser» (cuando la palabra abre la frase); negrita sola en el lugar del subtítulo.
- **Por qué:** sin dibujos ni color, es lo único que separa lo importante de lo demás.
- **En un tema nuevo:** lee la frase en voz alta. Donde la voz aprieta y se frena, cursiva; donde nombra el tema, negrita. Si dudas, déjala pequeña; si la frase no tiene una palabra fuerte, no destaques ninguna.

### Cuándo sube y cuándo entra en seco
- **Función:** la subida avisa que empieza algo; el seco deja leer.
- **Cuándo entra:** suben los primeros 4 o 5 grupos del clip, hasta el primer destacado, y casi siempre el primero después de una pausa. En el reel, 9 de 69. Todos los demás, en seco.
- **Se mantiene:** el mismo recorrido y los mismos fotogramas en todo el clip. La salida no depende de la entrada.
- **Formas vistas:** palabra por palabra al ritmo de la voz («No / querer / algo», en el arranque); tres palabras casi juntas («no / le / importan», antes del remate); segundo renglón que sube debajo de una cursiva («puede / ser»).
- **Por qué:** si subieran todos, cansaría y ya no avisaría nada. Es una suposición.
- **En un tema nuevo:** marca dónde empieza cada idea; ahí sube. En el medio de una frase, nunca.

### El silencio también se ve
- **Función:** que la palabra grande termine de caer.
- **Cuándo entra:** después de un remate o al cerrar una idea, si Pedro hace pausa. En el reel, 7 veces.
- **Se mantiene:** todo el grupo se apaga junto, en 6 fotogramas, y quedan de 0,2 a 0,5 s sin nada escrito.
- **Formas vistas:** después de una palabra grande («mejor», «materiales»); al terminar una lista («recuerdos bonitos»); antes del remate final («a las que en realidad»).
- **Por qué:** el hueco hace esperar la frase siguiente.
- **En un tema nuevo:** deja la pausa que Pedro ya hizo, hasta 0,8 s. No la fabriques. El tope es decisión nuestra.

## Medidas para cada pieza

- **Línea de base del subtítulo:** `y`. La de la cursiva de abajo, `y + 95`. Si la cursiva va arriba, la suya es `y + 32` y la del subtítulo de abajo `y + 112` (en el reel, + 91; se separa para que la `p` no lo pise).
- **Cuál es `y`:** la barbilla más baja del clip, ya con el zoom, más 72 px, y nunca menos de 1175. Con la cámara de frente da entre 1175 y 1330. Si pide más, el tramo no sirve.
- **`\pos` con `Alignment` 2 marca el pie de la caja, no la línea de base.** Hay que sumar: 0,226 del cuerpo en Inter Medium, 0,221 en Inter Bold y 0,198 en Fraunces Cursiva.
- **`Spacing` negativo no funciona en el estilo:** el programa lo toma como cero. Va en cada línea, con `\fsp`.

El programa ya hace todo esto a partir de una lista de grupos.

## Cómo se monta

Con `preparar` se saca el tramo, se copian `cortes.json` y `grupos.json` de `base/ejemplo/` a la carpeta del clip y se cambian. Los cortes son segundos de `fuente-1.mp4`; los grupos, del clip terminado.

```bash
node kit.mjs estilos/propios/estudio-cursiva/base/de_frente.py VIDEO    # en qué ratos de un vídeo entero está la cámara de frente
node kit.mjs estilo estudio-cursiva proyectos/MI-CLIP                   # monta y comprueba
```

Qué lleva cada archivo está escrito al principio de `base/armar.py` y de `base/textos.py`.

## Anécdotas

No se copian: el micrófono negro sobre el pecho, la camiseta blanca, los temas del reel, «Si» escrito sin tilde.

## Cómo decidir

1. **Busca dónde está la cámara de frente** (`de_frente.py` lo dice para un vídeo entero) y lee qué dice Pedro ahí. El tramo sale de esos ratos, no al revés. Lo mejor es una sola toma; dos de la misma historia también sirven.
2. **Elige por cómo abre y cómo cierra.** Abre con una frase corta y con carga («Estoy harto»), mirando a cámara. Cierra en la palabra más fuerte, con una pausa después y, si se puede, también mirando.
3. **Mira la barbilla.** Si baja del 69 % del alto de la fuente, ese rato no sirve. Cortes: el reel no tiene. Si hay que sacar una pausa o un tropiezo, el corte cae en silencio y, si se nota, con un salto de tamaño de 4 a 8 %. Antes de darlo por bueno, mide el corte con `voz bordes`: una f, una s o una t parecen silencio.
4. Haz los grupos, elige los destacados (uno cada 5 s, el último en la frase final) y pon el empuje de cámara en uno o dos cada 25 s, nunca en todos.
5. La última palabra destacada es el cierre: queda puesta hasta el final.
6. Si chocan, gana la cara; después, que se lea; después, el movimiento.

**Decisiones nuestras, no vistas en el reel:**
- El zoom crece desde el centro, para que quede aire sobre la cabeza. Cuando Pedro la agacha, crece desde abajo: la barbilla sube y no llega al texto. El programa lo hace solo. `[decisión]`
- Si Pedro agacha la cabeza, no lo resuelvas con más zoom: baja la `y` de todo el clip. Entre varias palabras que pueden llevar el empuje, elige la que cae justo antes de que la agache: también sube la barbilla. El tope sigue siendo 1,1 veces. `[decisión]`
- El texto puede pasar por delante de una mano, como en el reel pasa por delante del micrófono. No por delante de la boca. `[decisión]`

## Evidencia

Piezas estudiadas: 1
- **Medido:** posición, tamaños, entradas y salidas fotograma a fotograma; zoom, por el tamaño del micrófono en un fotograma de cada cinco (no vale mientras lo tapa la cursiva); sonoridad.
- **Deducido sin escuchar:** la música y su nivel. **A ojo:** la familia de las letras; la cursiva original no está identificada.
- **En otros cuatro reels de la cuenta principal** también se ve: texto en el pecho, sin gancho, sin dibujos, −14 LUFS.
- Probada con un tramo real de Pedro. Sin prueba a ciegas.
