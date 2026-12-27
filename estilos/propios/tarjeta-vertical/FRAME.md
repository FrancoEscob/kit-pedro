---
version: 1
name: "Pedro · Tarjeta vertical sobre negro (a prueba)"
category: recorded
formats: ["9:16"]
description: "A PRUEBA, dos reels. Pedro dentro de un marco vertical redondeado sobre negro. Subtítulo de una o dos palabras, palabras que crecen sobre el pecho, tarjetas blancas donde una frase se escribe sola y planos de apoyo en blanco y negro. Para @pedrobuerbaum.business."
avoidFor: "Tramos de pizarra, explicaciones con pasos o cifras, y primeros planos sin pecho donde poner el texto."
colors: {ground: "#000000", ink: "#FFFFFF", accent: "#FFFFFF", card: "#FFFFFF", label: "#000000"}
typography:
  base: {fontFamily: "Schibsted Grotesk", fallback: "Inter, Arial, sans-serif", weight: 600, cqw: 4.45, color: ink}
  emphasis: {fontFamily: "Schibsted Grotesk", fallback: "Inter, Arial, sans-serif", weight: 700, cqw: 11, color: accent}
  small: {fontFamily: "Schibsted Grotesk", fallback: "Inter, Arial, sans-serif", weight: 400, cqw: 4.3, color: ink}
captions:
  grouping: {words: [1, 2], breakOnPauseMs: 250}
  emphasis: {triggers: [claim, contrast], rate: "1/15", neverConsecutive: false, treatment: [scale, weight]}
  entrance: {kind: none, ms: 0, ease: linear, by: group, alignTo: group-onset}
  exit: {kind: cut, ms: 0}
  position: {"9:16": {anchor: lower-third, bottomPx: 563, maxWidthPx: 420, align: center}}
  case: sentence
rhythm: {"9:16": {avgShotSec: 3, jumpCuts: tight, maxSilenceMs: 700}}
motion:
  transitions: [cut]
  broll: {everySec: 12, maxSec: 6, kind: [stock]}
surfaces: {background: solid, shadow: soft, radiusPx: 64}
audio: {musicUnderVoiceDb: -20, lufs: -14, sfx: none}
banned: ["Sacar algo fuera del marco", "Color en los textos o en los planos de apoyo", "Fundidos entre planos", "Zoom sobre Pedro", "Logo, barra de progreso o pantalla final"]
measured: [colors.ground, colors.card, captions.position, captions.grouping.words, surfaces.radiusPx, audio.lufs]
estimated: [typography.base.fontFamily, typography.base.cqw, typography.emphasis.cqw, typography.small.cqw, captions.emphasis.rate, captions.grouping.breakOnPauseMs, rhythm.9:16.avgShotSec, rhythm.9:16.maxSilenceMs, motion.broll, audio.musicUnderVoiceDb]
---

> **A prueba: dos reels,** medidos fotograma a fotograma el del 15-nov. No confundir con «Tarjeta sobre negro» de la cuenta principal, que es horizontal.

## Intención

Que una frase corta suene a sentencia. El negro aísla a Pedro, y el blanco de las tarjetas da el golpe.

- **Usarlo:** una opinión a cámara, en plano medio, que tenga una frase para recordar y algo que se niegue.
- **Evitarlo:** pizarra, pasos, cifras o un plano tan cerrado que no quede pecho.

## Firma

Sobre 1080 × 1920, 25 fotogramas por segundo. Lo que no lleva etiqueta está medido en el reel del 15-nov.

- **El marco:** 904 × 1080 px, de x = 88 a 992 y de y = 420 a 1500, esquinas de 64. Fuera, negro puro y vacío, siempre.
- **Pedro:** centrado, de la cabeza a las manos. El pelo empieza al 7 % del alto del marco y la barbilla queda al 43–45 %. El plano no se mueve ni hace zoom. En la fuente 4K, un recorte de 1506 × 1800.
- **Subtítulo:** una o dos palabras, seminegrita, cuerpo 48, blanco, centrado. Renglón en y = 1357 (85 % del marco) y **no cambia de sitio en todo el clip**. Entra y sale en seco. Sombra muy suave, que solo se nota sobre un plano claro `[decisión]`.
- **Palabras que crecen:** en el pecho, en lugar del subtítulo. Un renglón fino de cuerpo 46 y, pegada debajo, la palabra que importa en negrita de cuerpo 107 a 124. Renglón grande en y = 1345. Cada parte entra cuando Pedro la dice: sube 60 px, de borrosa a nítida, en 0,25 s y frenando. Se va en seco.
- **Tarjeta blanca:** el marco se vuelve blanco de golpe. Dos renglones en cajas negras, con sombra suave: arriba fino, cuerpo 95; abajo negrita, 111 a 160, que casi llena el ancho. El de arriba corrido unos 70 px a la derecha del de abajo. El bloque va de y = 794 a unos 1080.
- **Cómo se escribe:** letra por letra, una cada 0,1 s, y la caja crece con el texto. El segundo renglón arranca 0,3 s antes de que termine el primero. Un asterisco hace de cursor y parpadea. Completa, se queda de 0,7 a 2 s.
- **Tachón:** sobre la palabra que se niega, dos manojos de rayas blancas a mano que se cruzan en X, en 0,45 s, y tiemblan un poco.
- **Planos de apoyo:** siempre en blanco y negro, dentro del marco, con el subtítulo en su sitio. De 0,8 a 2,7 s cada uno, dos o tres seguidos.
- **Cambios de imagen:** en seco, con la frase. Nunca un fundido.
- **Letra:** la del reel no está identificada. **Schibsted Grotesk** (libre) es la más parecida entre unas 70 comparadas. En ASS: `Schibsted Grotesk Regular`, `SemiBold` y `Bold`.
- **Sonido:** −14 LUFS, música unos 20 dB debajo de la voz (estimado en los silencios, sin escuchar).
- **Final:** la última frase crece en tres renglones y el clip se corta.

## Gramática

### La frase que se recuerda va en blanco
- **Función:** quitar la cara un momento y obligar a leer.
- **Cuándo entra:** con una orden, la tesis o lo que se niega. Una o dos por clip, con 8 s o más entre ellas. La primera, si se puede, antes del segundo 5.
- **Se mantiene:** palabras textuales de Pedro, de tres a cinco, y la que importa abajo en negrita. Se pueden dejar fuera «y» o «que».
- **Formas vistas:** el final de la primera frase («contra la / irrelevancia»); una negación con la palabra tachada («No depende / de un contrato»).
- **Por qué:** después de tanto negro, un cuadro blanco no se puede pasar por alto.
- **En un tema nuevo:** si algo se niega o se rechaza, esa va con tachón. Si no, sin él: el tachón nunca es adorno.

### Las palabras crecen en la apertura, en los pares y en el cierre
- **Función:** marcar el peso sin sacar a Pedro de cuadro.
- **Cuándo entra:** en la primera frase, cuando repite una estructura cambiando una palabra, y en la última.
- **Se mantiene:** renglón fino con lo que se repite, negrita con lo que cambia. El subtítulo descansa.
- **Formas vistas:** «La marca / personal» al abrir; «tiene / comunidad», «tiene / autoridad» en un par; «no tiene / precio y no / desaparece» al cerrar, cada renglón más grande.
- **Por qué:** el tamaño hace lo que la voz hace con el énfasis.
- **En un tema nuevo:** busca el par que Pedro repite. Si no hay, basta con apertura y cierre.

### Un ejemplo se ve
- **Función:** que se vea de qué habla, y que descanse la cara.
- **Cuándo entra:** cuando nombra una escena, un objeto o una situación. No en una opinión abstracta.
- **Se mantiene:** blanco y negro, manos, espaldas o gente movida; ninguna cara reconocible ni marca. Zona de abajo tranquila, para que se lea el subtítulo.
- **Formas vistas:** alguien con su bolso que sale del trabajo; un oficinista de espaldas frente a su ordenador.
- **Por qué:** el gris separa lo ajeno de lo de Pedro.
- **En un tema nuevo:** un plano por cosa nombrada, y que entre ellos cuenten algo: una caja que se dibuja y después se cierra. Hasta 6 s seguidos y un tercio del clip `[decisión]`; si necesitas más, falta Pedro: elige otro tramo.

## Anécdotas

- La luz de sol, las gafas, el puerto, el bolso y el ascensor.
- Un golpe grave de medio segundo con cada tarjeta. Está en el reel (medido, sin escuchar), pero las reglas de Pedro no admiten efectos de sonido: **no va**.
- Se salta palabras en el subtítulo («gente dispuesto trabajar»). Aquí se escribe todo lo que se oye.
- Cinco cambios de imagen en los primeros diez segundos: solo en una de las dos piezas.

## Cómo decidir

1. **Mira quién está en cámara.** Pedro tiene que estar a cámara, en plano medio, en la primera y la última frase y en más de la mitad del tramo. Si no, este estilo no va.
2. **Reparte los recursos antes de montar:** qué crece al abrir, qué va en blanco, qué se tacha, qué se ve, qué crece al cerrar.
3. **Si una tarjeta y un plano de apoyo coinciden,** gana la tarjeta.
4. **Nada escrito toca la cara.** Si Pedro mira la hoja, la barbilla baja: baja el bloque hasta 30 px (renglón grande en y = 1374) o cambia el encuadre.
5. **Las manos sí pueden pasar por detrás del texto:** en el reel pasa todo el tiempo y con el subtítulo fijo no se evita. Es una excepción a las reglas generales y Pedro no la aprobó.
6. **Los planos claros se bajan** hasta que el blanco del subtítulo se lea en un móvil.
7. **Material oscuro:** aclarar los medios de todo el plano por igual, sin tocar el color.
8. **Se monta con su programa** y un plan. No animes las tarjetas a mano.

## Cómo se monta

Con `preparar` se saca el tramo, se copia `base/ejemplo/plan.json` a la carpeta del clip y se cambia. Los tiempos son segundos de `fuente-1.mp4`, siempre en múltiplos de 0,04.

```bash
node kit.mjs estilo tarjeta-vertical proyectos/MI-CLIP
```

- `cortes`: los trozos de la fuente que quedan. El programa dice si alguno deja voz fuera.
- `recorte` y `luz`: el encuadre (x, y, ancho y alto en la fuente contada como 3840 × 2160) y cuánto se aclara.
- `imagenes`: qué se ve y hasta cuándo: `pedro`, `tarjeta` o `apoyo`.
- Lo demás son los subtítulos, las palabras que crecen y las tarjetas; el ejemplo tiene uno de cada.

Si el tramo no nombra nada que se vea, el clip va sin planos de apoyo: solo Pedro y tarjetas.

## Planos de apoyo

**El kit no los trae: sus licencias dejan usarlos en un clip, pero no repartirlos sueltos.** El ejemplo nombra cuatro, que se bajan gratis y sin cuenta y se dejan en `proyectos/MI-CLIP/planos/`:

| Archivo del ejemplo | Dónde está |
|---|---|
| `portatil.mp4` | Coverr, «A casual man typing on a laptop» |
| `dibujo.mp4` | Coverr, «Sketching a 3D rectangle» |
| `calle.mp4` | Mixkit 3428, «Street with people walking at dusk», licencia «Free» |
| `caja.mp4` | Mixkit 42137, «Hands of two people sealing a package with tape», licencia «Free» |

Para un clip nuevo se buscan otros: manos, espaldas o gente en movimiento, sin caras reconocibles ni marcas. En Mixkit, solo los que dicen «Free», nunca «Restricted». Apunta en `PROYECTO.md` de dónde salió cada uno. Claude pregunta antes de bajar nada.

## Evidencia

Piezas estudiadas: 2

Reels de @pedrobuerbaum.business del 11 y el 15 de noviembre de 2026. El del 15 se midió fotograma a fotograma; el del 11 se miró entero.

| Rasgo | 11-nov | 15-nov |
|---|---|---|
| Duración | 85 s | 60 s |
| Cambios de imagen | 7 | 7 |
| Tarjetas blancas | 1 (8 s) | 2 (1,5 a 4,3 s y 38,8 a 43 s) |
| Planos en blanco y negro | 4,5 s | 5,4 s, tres planos |
| Palabras que crecen | sin medir | 4 (0,1; 29,8; 30,7 y 57,5 s) |

**Sin concluir:** la letra exacta; si el formato sigue en uso; el sonido, que nadie escuchó. No se hizo la prueba a ciegas.
