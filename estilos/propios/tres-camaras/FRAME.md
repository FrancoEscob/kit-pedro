---
version: 1
name: "Pedro · Clase a tres cámaras (a prueba)"
category: recorded
formats: ["9:16"]
description: "Una idea explicada como en clase. Tres cámaras a corte seco: frontal oscura, lateral amarilla y el papel, donde lo que Pedro nombra se ilumina. Subtítulo blanco pequeño, palabras doradas detrás de la cabeza, algún dibujo dorado y, si lleva a un vídeo largo, su tarjeta de cierre."
avoidFor: "Una sola cámara, un papel donde no se entiende lo escrito, una frase suelta, una historia o una opinión. Tramos de menos de 25 s."
colors: {ground: "#211A17", ink: "#FFFFFF", accent: "#E2B07C", accentFade: "#A8825C", line: "#CC9E74", glow: "#FFECCE", wall: "#BE9A5C", paper: "#967F77"}
typography:
  base: {fontFamily: Inter, fallback: "Helvetica Neue, Arial, sans-serif", weight: 500, cqw: 5.56, tracking: -0.05, color: ink}
  emphasis: {fontFamily: Inter, fallback: "Helvetica Neue, Arial, sans-serif", weight: 700, cqw: 13.7, tracking: -0.055, color: accent}
  glow: {fontFamily: Playfair Display, fallback: "Georgia, serif", weight: 450, cqw: 7.6, tracking: -0.035, italic: true, color: glow}
  label: {fontFamily: Inter, fallback: "Helvetica Neue, Arial, sans-serif", weight: 700, cqw: 4.07, tracking: -0.03, color: ink}
captions:
  grouping: {words: [1, 4], breakOnPauseMs: 300}
  emphasis: null
  entrance: {kind: none, ms: 0, ease: linear, by: group, alignTo: group-onset}
  exit: {kind: cut, ms: 0}
  position: {"9:16": {anchor: lower-third, bottomPx: 432, maxWidthPx: 700, align: center}}
  case: sentence
rhythm: {"9:16": {avgShotSec: 3, jumpCuts: tight, maxSilenceMs: 450}}
motion:
  transitions: [cut, zoom]
audio: {musicUnderVoiceDb: -18, lufs: -14, sfx: none}
banned: ["Listas con casillas o cualquier texto que repita lo que Pedro enumera", "Subtítulo, rótulo o dibujo sobre lo que ha escrito en el papel", "Rótulo de serie sin una serie de verdad", "Más de tres textos dorados y un dibujo por clip", "Fundidos, barridos o efectos entre cámaras", "Dorado sobre la cámara lateral", "Papel a plena luz debajo del subtítulo", "Tarjeta de cierre sin título, miniatura y palabra reales", "Teñir la piel para dar calor a la pared"]
measured: [colors.ground, colors.accent, colors.wall, colors.paper, typography.base.cqw, typography.base.tracking, typography.glow.fontFamily, typography.glow.tracking, rhythm.9:16.avgShotSec]
estimated: [typography.base.fontFamily, audio.musicUnderVoiceDb]
---

## Intención

Una clase de un minuto. Quien mira ve a Pedro pensar, lo ve escribir y se lleva una idea entera, con ganas de ver el resto.

- **Usarlo:** Pedro explica un paso, un perfil o un concepto, y en ese mismo tramo lo escribe o lo señala en el papel. Mejor si es parte de una serie que él cuenta.
- **Evitarlo:** una sola cámara; un papel ya lleno donde no se distingue lo que nombra; una frase que se dice y se remata (va «Palabra dorada detrás»); una historia.

**Cuántas cámaras tiene el tramo**
- **Tres:** este estilo, como está.
- **Dos, y una es el papel:** sirve igual. La otra hace de casa, y la palabra dorada va solo si es la frontal.
- **Dos, sin papel:** se pierde la clase. Usa «Palabra dorada detrás» con la frontal; si insisten, el dibujo de al lado sustituye al papel.
- **Una:** no es este estilo. No finjas otra cámara recortando la misma.

**Lo propio** es el turno de tres cámaras, la frontal como casa, abrir con una frase de más adelante y, si el clip lleva a un vídeo largo, cerrar con la tarjeta. **El rótulo de serie y la tarjeta sirven también con los demás estilos:** cómo se ponen está al final.

## Firma

Medido en los once reels «Paso N/11», de 720 × 1280, llevado a 1080 × 1920. `[n de 11]` es en cuántos se vio.

**Las cámaras**
- **Frontal oscura, la casa.** 51 % del tiempo (de 32 a 62). Pared en `#211A17`, luz de escalera arriba a la izquierda, camiseta negra. Luz media de la imagen: de 33 a 39 sobre 255. `[11 de 11]`
- **Lateral cerrada.** 17 % (de 5 a 33). Pared amarilla, la cara llena la pantalla. Luz media de 62 a 70. `[11 de 11]`
- **Papel desde arriba.** 29 % (de 17 a 56). La mano escribe o señala. Luz media de 117 a 141. `[11 de 11]`
- **Corte seco, siempre.** Cambia de cámara cada 2,9 a 5,3 s; la toma del medio dura 3,0 s. De 187 cambios, 163 entran o salen de la frontal: del papel a la lateral directo se pasa poco. `[11 de 11]`

**El orden**
- Abre de 4 a 11 s con una frase fuerte de más adelante, sin rótulo. `[11 de 11]` En siete, los subtítulos muestran que la misma frase vuelve después.
- Después, papel: destapa o señala el tema y se ilumina. «Paso N/11» entra ahí en siete; en los otros cuatro, una o dos tomas antes o después. `[11 de 11]`
- Explica turnando cámaras y cierra con la tarjeta. `[11 de 11]`

**Los textos**
- Subtítulo blanco sin caja, de 1 a 4 palabras, 57 px, espaciado −0,05, base en y = 1515. Entra y sale en seco. `[11 de 11]`
- Palabra dorada en negrita detrás de la cabeza, de 90 a 150 px, apagada hacia la derecha. `[11 de 11]`
- Cursiva con remates (Playfair Display), dorada o crema, de 69 a 87 px, casi siempre con resplandor cálido, sola o debajo de la negrita. `[11 de 11]`
- Dibujo de línea dorada, en el pecho o al lado: lista con casillas, personas, vehículos, números en círculos. Mientras está, el plano se oscurece. `[5 de 11]`
- Rótulo blanco en negrita, 40 px, en x = 69, y = 222. `[11 de 11]`
- Tarjeta: título de 80 px, miniatura de 866 × 488, dos líneas pequeñas. Se ve entera de 1,2 a 3,1 s. `[11 de 11]`

**Lo que cambia aquí** `[decisión]`: mandan las reglas de Pedro y lo que tapa Instagram.

| En los reels | Aquí | Por qué |
|---|---|---|
| Subtítulo con base en 1515, igual sobre el papel | Base en 1488; en el papel, la franja libre de cada toma | Se perdía sobre lo escrito |
| Papel a plena luz | El papel baja al 74 % | Blanco sobre papel claro no se lee |
| Rótulo en y = 222 | En x = 80, y = 270, 44 px | Ahí lo tapa Instagram |
| El primer texto se arma en 2 s, con poco contraste | Entero y encendido desde el primer fotograma | La primera imagen se entiende sin sonido |
| Lista con casillas de lo que enumera | Un dibujo que cambia | Las reglas no admiten repetir lo dicho |
| La tarjeta dura unos 2 s | 3,6 s entera | Hay doce palabras y una imagen |

## Gramática

### El turno de cámaras
- **Función:** que cada cambio diga algo: pienso, te lo digo, míralo.
- **Cuándo entra:** en frase o en pausa. Al papel, cuando Pedro nombra lo que escribe. A la lateral, en un detalle o una confidencia. A la frontal, para seguir.
- **Se mantiene:** de 2 a 6 s. Si una toma pasa de 6, cambia el encuadre en una pausa o mueve despacio el papel.
- **Formas vistas:** frontal, papel, frontal; frontal, lateral, frontal; papel largo cuando está escribiendo.
- **Por qué:** el ojo descansa y el corte parece montaje de clase, no recorte.
- **En un tema nuevo:** marca primero los ratos de papel que se entienden; son los que ordenan el clip.

### Abrir por el final
- **Función:** prometer.
- **Cuándo entra:** en el primer fotograma, con la frase más fuerte del tramo, en la frontal y con los ojos abiertos.
- **Se mantiene:** de 4 a 8 s, sin rótulo.
- **Formas vistas:** una pregunta del cliente, una exageración, una regla que sorprende.
- **Por qué:** el tema solo («el CPM») no frena a nadie.
- **En un tema nuevo:** si esa frase es el remate, no la repitas al final salvo que el clip pase de un minuto. Cierra con otra que se entienda sola.

### Lo que nombra se ilumina
- **Función:** que se sepa qué mirar en un papel lleno.
- **Cuándo entra:** con la palabra, en 0,3 s, y mejor cuando la mano ya ha salido. Se apaga en 0,3 s al pasar a otra cosa.
- **Se mantiene:** lo nombrado vuelve a su luz real; el resto baja al 40 % y se desenfoca apenas (2,6 px). Un rectángulo de bordes blandos, nunca un óvalo ni una caja con borde.
- **Formas vistas:** una sigla con halo, una zona con el resto a oscuras, lo ya dicho borroso.
- **Por qué:** señala sin dibujar encima.
- **En un tema nuevo:** una zona cada vez. Si no se puede encerrar en un rectángulo, no la ilumines.

### La palabra detrás de la cabeza
- **Función:** dejar escrita la palabra que resume.
- **Cuándo entra:** con su voz, solo en la frontal. Mientras está, el subtítulo no la repite.
- **Se mantiene:** de 1,5 a 2,5 s. Sube 54 px y se enciende de izquierda a derecha en medio segundo; se va desenfocada en 6 fotogramas. La cámara se acerca un 5 %, pegada arriba: así la cabeza baja y le deja sitio.
- **Formas vistas:** un sustantivo, una cifra, dos palabras.
- **Por qué:** el hueco ya está ahí.
- **En un tema nuevo:** hasta 9 letras a 148 px. Si el pelo tapa más de un tercio, no va.

### El dibujo de al lado
- **Función:** enseñar lo que las palabras no enseñan: algo que crece, se vacía, se corre.
- **Cuándo entra:** cuando Pedro nombra la cosa; cambia cuando nombra el cambio.
- **Se mantiene:** la cara va a un lado (centro en x = 335) y el dibujo al otro, de x = 640 a 1000, sobre lo oscuro. Todo el plano baja un 10 %. Línea dorada de 3 px, un solo bloque lleno y un título corto en cursiva encendida.
- **Formas vistas:** una llamada que se come el calendario (en la muestra); en los reels, veinte personas tachadas de una en una.
- **Por qué:** di la idea con un verbo y dibuja ese verbo.
- **En un tema nuevo:** si el dibujo queda igual de principio a fin, quítalo.

## Anécdotas

- El tema de los once pasos, las notas adhesivas, el rotulador azul, «VENTA».
- «clen clen clen» alrededor de la cabeza.
- La mesa gris encima del papel, donde a veces va el gancho en blanco.
- El bajo rítmico: no se copia. Va la música del kit.

## Cómo decidir

1. **Elige el tramo por el papel.** Busca dónde Pedro escribe algo que se entienda solo. Desde ahí, una frase para abrir y otra para cerrar. Se pueden unir momentos del mismo vídeo, en frases enteras.
2. **Reparte:** frontal de 35 a 60 %, papel de 20 a 45, lateral de 10 a 30. `[decisión]`
3. **Frontal:** todo el alto de la fuente, pegado arriba, siguiendo la cara despacio. Baja la luz del plano entero hasta una media de 35 a 42. **Si la pared ha quedado gris verdosa,** el programa la lleva al marrón (la parte con más luz, cerca de `#32251A`) con una corrección de color igual en toda la toma y sin recortar a Pedro, que toca solo lo oscuro y apenas cálido. Mide la piel antes y después: si cambia más de 2 niveles sobre 255, deja la pared como vino y lo dice. Un filtro parejo no sirve: enrojece el pelo.
4. **Lateral:** recorte de 1800 a 1860 de alto, pegado abajo, con el centro de la cara en x = 660 para que el rótulo no toque la frente. Si baja la cabeza, el subtítulo espera.
5. **Papel:** elige el recorte por lo que se nombra, con una franja libre para el subtítulo de 100 px o más. Fíjala por toma: en la muestra, base en 1345 y en 1290.
6. **Gancho:** cuatro líneas al lado de la cara, desde x = 648, hasta los 2,8 s: negrita dorada de 60 y 102 px, cursiva encendida de 82. Con aire sobre la cabeza, puede ir detrás del pelo.
7. **Subtítulo:** Inter Medium de 60 px con un borde negro casi transparente. Con comas y sin punto final. Lo que ya enseñan una palabra dorada o un dibujo queda escrito, pero no se ve.
8. **Colores.** Negrita: de `#E2B07C` a `#A8825C`, por la luz de la pared. Líneas: `#CC9E74`. Cursiva: `#FFECCE` con resplandor `#D6924E` de 5 y 16 px. Es Playfair Display Italic, peso 450, espaciado −0,035: tiene tildes, ñ, ¿ y ¡. Solo para el gancho y el título de un dibujo, de 60 px o más.
9. **Rótulo de serie:** solo si Pedro cuenta una serie, con el número que él le da. Entra con el primer papel y se esconde en la toma donde caería sobre algo escrito.
10. **Tarjeta de cierre:** es parte de este estilo, y la excepción a «sin pantalla de cierre» de las reglas. Va solo cuando el clip lleva a un vídeo largo. **Antes de montar, pregunta siempre dos cosas: qué palabra se comenta y qué vídeo se manda.** Alguien del equipo tiene que estar contestando a esa palabra. Si falta una de las dos, o no hay miniatura, no se pone y el clip se cierra como dicen las reglas. «PERFIL», la palabra de la muestra, es de ejemplo: nadie contesta a ella.

Lo marcado `[decisión]` es de esta ficha, no de los reels.

## Cómo se monta

Con `preparar` se sacan los trozos y se copia lo de `base/ejemplo/` a la carpeta del clip. Los segundos son siempre los de cada `fuente-N.mp4`, los mismos que trae `palabras-N.json`.

| Archivo | Qué se cambia |
|---|---|
| `datos.py` | Las tomas con su cámara, encuadre, luz y subtítulos; las palabras doradas y el gancho. Cada dato lleva su explicación |
| `dibujo.py` | El dibujo de ese clip. Es un ejemplo: se escribe otro, o se borra si no hace falta |
| `serie-y-cierre.json` | El rótulo y la tarjeta. Se borra si no lleva ninguno de los dos |
| `miniatura.jpg` | La del vídeo que se manda |

```bash
node kit.mjs estilo tres-camaras proyectos/MI-CLIP             # monta y comprueba; unos cinco minutos
node kit.mjs estilo tres-camaras proyectos/MI-CLIP --letras    # rehace solo los textos y lo dorado, si la imagen no ha cambiado
```

Al montar dice de qué segundo a qué segundo va cada toma en el clip: con eso se rellenan `desde` y `calla` del rótulo.

**El rótulo y la tarjeta, en cualquier estilo.** Se deja `serie-y-cierre.json` en la carpeta del clip y se ponen solos al montar. Si el clip ya está montado, `node kit.mjs serie-y-cierre proyectos/MI-CLIP` los añade o los cambia sin repetir lo demás. En «Remate en negro» no van.

- **La tarjeta** lleva `palabra`, `video`, `miniatura` y `confirma`, que es quién ha dicho la palabra y el vídeo. Sin los cuatro no se pone. Para una maqueta, `"muestra": true` en lugar de `confirma`, y sale con «(texto de muestra)».
- **La música** sigue hasta el final de la tarjeta en los estilos que la mezclan con `mezclar`. En «Título fijo» y «Tarjeta sobre negro», la tarjeta va en silencio.
- **La miniatura** es la que tiene el vídeo en YouTube. Pide el archivo, o permiso para bajarla.
- **Si el clip no lleva tarjeta,** la última toma dura de 0,5 a 0,8 s más que su voz.

## Evidencia

Piezas estudiadas: 11

Los once reels «Paso 1/11» a «Paso 11/11», de 49 a 102 s, a 25 fotogramas por segundo. Los once se miraron enteros a un fotograma por segundo, y se midieron fotograma a fotograma los cortes, la cámara de cada toma y la luz. Rótulo, en seis; subtítulo, en seis momentos de cinco reels; tarjeta, en los once; dorados, en cuatro. La cursiva es Playfair Display Italic: puesta encima de cuatro textos de los reels, coincide en un 78 %, y la siguiente de nueve, en un 53 %.

**La muestra** es de un vídeo público de Pedro ya editado, «Te han mentido sobre cómo vender» (16-dic). Con las tres cámaras grabadas por separado quedaría mejor: se elige la mejor en cada frase y hay más aire sobre la cabeza.

**Sin concluir:** qué letra es la recta (el subtítulo ajusta con Inter Medium de 57 px) y qué música llevan los reels: nadie los escuchó. La muestra tampoco: escucha el segundo 18,8 («Le mueve»), que empieza sin pausa, y el 39,2 (el final de «minutos»), donde la «s» casi no suena.
