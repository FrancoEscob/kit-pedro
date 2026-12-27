# Plantilla de FRAME.md

La cabecera lleva los valores de diseño y el cuerpo, las reglas. Este ejemplo es de un estilo creado desde cero. `node herramientas/estilos.mjs --validar FRAME.md` dice de una vez todo lo que falta. «Correcto» quiere decir que el formato está bien, no que los datos sean ciertos.

```markdown
---
version: 1
name: Precio en foco
category: recorded
formats: ["9:16"]
description: Explicaciones a cámara con una cifra por plano.
colors: {ground: "#151515", ink: "#FFFFFF", accent: "#FFE682"}
typography:
  base: {fontFamily: Arial, weight: 400, cqw: 5, color: ink}
  emphasis: {fontFamily: Arial, weight: 700, cqw: 6, color: accent}
captions:
  grouping: {words: [2, 4], breakOnPauseMs: 350}
  emphasis: {triggers: [number], rate: "1/4", neverConsecutive: true, treatment: [color]}
  entrance: {kind: fade, ms: 120, ease: linear, by: group, alignTo: group-onset}
  exit: {kind: cut, ms: 0}
  position: {"9:16": {anchor: lower-third, maxWidthPx: 850, align: center}}
rhythm: {"9:16": {avgShotSec: 4, jumpCuts: tight, maxSilenceMs: 650}}
motion: {transitions: [cut]}
audio: {musicUnderVoiceDb: -22, lufs: -16, sfx: none}
banned: ["Tapar la cara con la cifra"]
measured: []
estimated: [rhythm.9:16.avgShotSec]
---
## Intención
Que se entienda el precio en una escucha. Para explicaciones de precios y márgenes. Evitar en historias sin cifras.

## Firma
- Una sola cifra en pantalla por plano, en `emphasis`, sobre el pecho. [decisión]
- Solo cortes secos. [decisión]

## Gramática
### La comparación
- **Función:** que se vea cuánto más grande es una cifra que otra sin leerlas.
- **Cuándo entra:** cuando se dicen dos cifras de la misma unidad. Con una sola cifra no entra.
- **Se mantiene:** dos elementos como mucho, misma escala, cada uno entra al nombrarlo. Ocupa la mitad del cuadro.
- **Formas vistas:** propuestas, sin referencias: dos columnas (precios de dos productos) y una línea que baja (el mismo precio antes y después).
- **Por qué:** el tamaño se entiende antes que el número.
- **En un tema nuevo:** elige la forma por lo que une a las dos cifras. Dos cosas distintas van lado a lado. La misma cosa en dos momentos es una sola que cambia.

## Anécdotas
Ninguna: estilo creado desde cero.

## Cómo decidir
Escribe la idea del clip en una frase. Si no hay dos cifras que comparar, deja el plano limpio. El material tiene que dejar el pecho a la vista.

## Evidencia
Piezas estudiadas: 0. Estilo creado desde cero; todo es decisión de quien lo creó.
```

## Reglas de la cabecera

- `rhythm` y `captions.position` llevan las mismas claves de formato (`9:16`, `16:9`).
- `cqw` es el alto de la letra en porcentaje del ancho del cuadro: 64 px en un video de 1080 son 5,9. Cada programa la pide a su manera: en un archivo de subtítulos ASS, ese tamaño de Inter se escribe 91,5. Pon en el cuerpo el valor que hay que escribir y en qué programa.
- Para leerse en un teléfono, `cqw` de 3,5 como mínimo en vertical (4,5 `base` si hay subtítulos) y 2,5 en horizontal. Si calcas una letra más chica, pon la medida real: el validador avisa y no frena.
- `tracking` separa las letras en proporción a su tamaño: −0,04 las junta un 4 %. En ASS va dentro del texto, con `\fsp`: en el estilo se ignora.
- `avgShotSec` es lo que duran los planos. En una toma única, el video entero.
- Valores que se admiten: `captions.entrance.kind` none, fade, rise, pop, rise-fade-blur, slide o typewriter; `by` word, group o line; `alignTo` word-onset o group-onset; `captions.exit.kind` cut, fade o fall; `anchor` lower-third, center o upper-third, con `bottomPx` para afinar la altura; `triggers` number, claim, contrast, name, question o promise; `treatment` color, weight, scale, italic-serif, underline o highlight-box; `jumpCuts` none, tight o aggressive; `transitions` cut, whip, zoom, fade, match, slide o mask; `sfx` none, subtle o punchy.
- `captions.emphasis` es para destacar unas palabras. Si no se destaca ninguna, o solo cambia de color la que suena, pon `emphasis: null`, sin `typography.emphasis`, y explícalo en la firma.
- En `measured` y `estimated` pon rutas que existan, sin repetir ninguna en las dos listas.
- Sin subtítulos, `captions: null`. Sin música bajo una voz, `musicUnderVoiceDb: null`. Esas rutas no van en `measured` ni en `estimated`.
- Con `category: animated` añade `surfaces`, `audio.musicUnderAnimation` y al menos dos `scenes` con `id`, `kind`, `when` y `recipe`. En `recipe` va la función de la escena, no un objeto concreto.
- Lo que la cabecera no puede decir (dos tipos de subtítulo, una cámara que se mueve) va en el cuerpo. Si un campo obligatorio no aplica, como `accent` con una sola tinta o `lufs` sin sonido, pon el valor más neutro y dilo.
- Si todo es calco, `## Gramática` dice «Ninguna: es un calco».
- Si copias un video concreto, la línea de `## Evidencia` es `Piezas estudiadas: 1, este video`.
- Sin claves ni código: lo que funciona va al lado, en `base/`.
