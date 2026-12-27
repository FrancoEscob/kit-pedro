---
version: 1
name: "Pedro · Mentoría (a prueba)"
category: recorded
formats: ["9:16"]
description: "SOLO PARA UNA MENTORÍA REAL. Pedro le enseña a un alumno de uno de sus programas y al alumno se lo tapa por privacidad: transmite autoridad. Dos vídeos del mismo momento, uno encima del otro, con título fijo y subtítulo en el medio. Sin ningún clip hecho todavía."
avoidFor: Todo lo que no sea una mentoría o una llamada real con un alumno. Podcasts, entrevistas, charlas y Pedro solo, aunque haya dos cámaras. Tampoco una mentoría sin los dos vídeos del mismo momento o sin el permiso escrito del alumno.
colors: {ground: "#040203", glow: "#251419", ink: "#FFFFFF", accent: "#FAD002", box: "#FFFFFF", boxInk: "#000000", boxAccent: "#FA0306", wall: "#DDDDDD"}
typography:
  base: {fontFamily: Inter, fallback: "Helvetica Neue, Arial, sans-serif", weight: 800, cqw: 5.9, tracking: -0.037, color: ink}
  emphasis: {fontFamily: Inter, fallback: "Helvetica Neue, Arial, sans-serif", weight: 900, cqw: 4.7, tracking: -0.04, color: accent}
captions:
  grouping: {words: [1, 4], breakOnPauseMs: 300}
  emphasis: null
  entrance: {kind: none, ms: 0, ease: linear, by: group, alignTo: group-onset}
  exit: {kind: cut, ms: 0}
  position: {"9:16": {anchor: center, bottomPx: 879, maxWidthPx: 860, align: center}}
  case: sentence
rhythm: {"9:16": {avgShotSec: 6.5, jumpCuts: tight, maxSilenceMs: 250}}
motion:
  transitions: [cut]
audio: {musicUnderVoiceDb: -20, lufs: -14, sfx: none}
banned: ["Un podcast, una entrevista o cualquier grabación que no sea una mentoría", "Un invitado, un actor o alguien del equipo en el lugar del alumno", "Desenfoque suave para tapar al alumno", "Una mancha que siga la cara", "La voz del alumno, también cambiada de tono", "Nombre, empresa, ciudad o cifras del alumno", "Una reacción traída de otro momento", "Zoom, dibujos, planos de apoyo o efectos de sonido", "Logo o marca de otra cuenta"]
measured: [colors.accent, colors.ground, colors.boxAccent, typography.base.cqw, captions.position, captions.grouping, audio.lufs]
estimated: [typography.base.weight, typography.emphasis.weight, rhythm.9:16.avgShotSec, audio.musicUnderVoiceDb]
---

> **Qué transmite: autoridad.** Es la grabación de una mentoría real que Pedro da en uno de sus programas. Se ve que le está enseñando a alguien, y a ese alguien se lo tapa porque es una sesión privada. El pixelado no es un adorno: está ahí porque hay una persona a la que cuidar.

> **Todavía no se puede hacer con este kit.** Falta el programa que tapa al alumno, que es lo que lo protege, y falta una mentoría de verdad con la que probarlo. Esta ficha dice cómo tiene que quedar y qué hay que conseguir antes. Si alguien lo pide, se cuenta esto y se ofrece otro estilo de la tabla. **No se improvisa un pixelado.**

> El aspecto sale de un solo reel ajeno (10-nov-2026, 85 s).

## Esta versión: qué cambia y manda

**Antes que nada, ¿es una mentoría?** Tienen que cumplirse las cuatro. Si falta una, este estilo no va.

1. Es una mentoría, o una llamada, en la que Pedro le enseña a un alumno real.
2. Están los dos vídeos, el de Pedro y el del alumno, **del mismo momento**.
3. El alumno dio su permiso por escrito.
4. Pedro dio el sí a ese clip.

No basta con que haya dos personas o dos cámaras. Tapar a un invitado de un podcast simula una sesión privada que no existió, y eso es engañar a quien mira.

**Qué estilo usar en su lugar:**

| Lo que hay | Va |
|---|---|
| Podcast, entrevista o charla, con una cámara o con varias | Título fijo y vídeo en medio |
| Pedro solo, para publicar en cantidad | Título fijo y vídeo en medio |
| Pedro solo, una idea que se remata con una palabra | Palabra dorada detrás |
| Pedro solo, una idea con partes que se puede dibujar, en primer plano o en la pizarra | Pulso |
| Mentoría real, pero sin el vídeo del alumno o sin los dos a la vez | Título fijo y vídeo en medio, solo con Pedro, con el sí de Pedro y sin la voz ni los datos del alumno |
| Mentoría real sin permiso del alumno | Ninguno, hasta tenerlo o hasta que Pedro y Carlos decidan |

**Nadie puede reconocer al alumno.** Si algo de esta ficha choca con eso, gana eso. Si no se puede cumplir, el clip no se entrega.

**Cuatro cambios sobre la referencia, a propósito:**
- Los cuadritos son el doble de grandes (51 px en vez de 26), cambian 5 veces por segundo y llevan pocos colores. Con cuadritos del tamaño de los suyos, un reconocedor de caras se acercó mucho más a la persona: ver «Tapar al alumno».
- Detrás del alumno va una pared gris lisa: su cuarto también lo delata, y sin él se entiende que ahí hay una persona.
- La caja del final lleva letra de 44 px (la referencia usa 34). Por eso admite menos texto: dos renglones.
- Comas y puntos en el subtítulo, como en toda la cuenta.

## Intención

Autoridad. Quien mira ve a Pedro enseñándole a alguien que está en su programa, y entiende que la sesión es privada porque al alumno no se lo muestra.

- **Usarlo:** en una mentoría real, cuando Pedro le explica al alumno algo que le sirve a cualquiera.
- **Evitarlo:** en todo lo que no sea una mentoría. Y dentro de una mentoría, si lo interesante es el caso del alumno (cuánto factura, qué vende) o si comparten pantalla.

## Firma

Medido sobre 1080 × 1920. Todo quieto en su sitio de principio a fin.

| Qué | Dónde y cómo | Origen |
|---|---|---|
| Fondo | Casi negro. Resplandor granate (`#251419` en lo más claro) que en 6 s va de arriba al centro a arriba a la derecha y vuelve, en bucle. Abajo, negro. Muy suave: si se ven escalones de color, falta grano | medido |
| Título | Dos renglones centrados, blanco y amarillo `#FAD002`. Inter Black, 51 px, muy apretado. Cada renglón llena el ancho del vídeo: 810–820 px. Líneas de base cerca de y = 354 y 404. Está del primer fotograma al último | medido; el peso, a ojo |
| Vídeo de quien enseña | x 130–950, y 446–912 (16:9), esquinas rectas, sin borde ni sombra. La cabeza ocupa alrededor del 60 % del alto, con un poco de aire arriba. Sin zoom | medido |
| Subtítulo | Blanco, Inter ExtraBold, 64 px, centrado en la franja negra entre los dos vídeos, base en y = 1028. Un renglón de 1 a 4 palabras. Sin caja, sin color, entra y sale en seco | medido |
| Vídeo del alumno | x 130–950, y 1106–1572, del mismo ancho que el de arriba y tapado entero | medido; en la referencia está 8 px corrido y no se copia |
| Caja del final | Blanca, x 160–920, desde y = 1130, encima del vídeo de abajo. 100 px de alto con un renglón, 155 con dos. Inter Bold 44 px, negro; «Comenta “PALABRA”» en rojo `#FA0306`. Entra en seco y se queda hasta el final | medido; el cuerpo, decisión |

- **Ritmo:** 155 cambios de subtítulo en 85 s, uno cada 0,55 s. Un corte cada 6 o 7 s, siempre un salto dentro de la misma cámara. Ningún silencio de más de 0,05 s.
- **Sonido:** −14 LUFS. Parece haber música muy baja, unos 20 dB debajo de la voz (deducido, sin escuchar). Sin efectos.
- **Lo que no hay:** zoom, dibujos, planos de apoyo, palabras de color, logo ni pantalla final.

**Los valores para el archivo de textos (ASS).** Los tamaños de arriba son el cuerpo de la letra. En ASS `Fontsize` mide la línea entera, y en Inter es **el cuerpo × 1,43**: si pones 64, la letra sale un 30 % más pequeña.

| Estilo | `Fontname` | Cuerpo | `Fontsize` | `Spacing` | Color | `\pos` (x, y) |
|---|---|---|---|---|---|---|
| Título, renglón 1 | `Inter Black` | 51 | 72,9 | −2,04 | `&H00FFFFFF` | 540, 297,5 |
| Título, renglón 2 | `Inter Black` | 51 | 72,9 | −2,04 | `&H0BD9F5&` | 540, 347,5 |
| `Dicho` | `Inter ExtraBold` | 64 | 91,5 | −2,37 | `&H00FFFFFF` | 540, 957,1 |
| Caja | `Inter Bold` | 44 | 62,9 | −2,16 | `&H00000000` y `&H0800E5&` | 540, 1146,3 |

- En el archivo, los decimales van con punto: `91.5`. `Bold` en 0, `Alignment` 8 (arriba al centro), sin borde ni sombra, y `PlayResX` 1080 por `PlayResY` 1920.
- Con ese `Alignment`, y = línea de base − cuerpo × 1,108. Si cambia el cuerpo del título para que el renglón llene el ancho, se recalculan `Fontsize`, `Spacing` (cuerpo × −0,04) e y.
- **Los colores vivos se corren** al pegar los textos. El amarillo y el rojo de la tabla son los que en el vídeo dan `#FAD002` y `#FA0306`, o casi.
- `Inter Black` e `Inter ExtraBold` no vienen en el kit: se bajan gratis de rsms.me/inter.

## Tapar al alumno

**Se tapa todo su recuadro, no la cara.** Una mancha que sigue la cara falla el día que se agacha, se acerca o entra otra persona. Con el recuadro entero no hay nada que pueda asomar.

1. Antes de editar, el recuadro del alumno se convierte en un vídeo de **16 × 9 puntos**. Es lo único que se usa para editar: el original del alumno no entra en la carpeta del clip.
2. En ese paso se pierde detalle tres veces: un color por cuadrito, 5 imágenes por segundo (cada una mezclada con las anteriores) y pocos tonos.
3. La cara no puede ocupar más de **4 cuadritos de ancho**. Si ocupa más, se abre el recorte.
4. Se agranda sin suavizar. Nada de desenfoque: no se probó cuánto protege.

**Por qué así.** Se probó con una persona que no era alumno. Un reconocedor de caras lo buscó entre 1.500 desconocidos, sabiendo dónde estaban sus ojos en cada fotograma. Cuanto más bajo el puesto, peor tapado.

| | Con un fotograma | Juntando todos los fotogramas |
|---|---|---|
| Sin tapar | 1.º siempre | |
| Cuadritos del tamaño de la referencia (32 de ancho, 25 por segundo) | puesto 39 | **puesto 4** |
| Estos (16 de ancho, 5 por segundo) | puesto 45 | puesto 95 |

Estos puestos tienen ruido: con tamaños parecidos al nuestro, juntando fotogramas, salieron 21, 26, 64 y 107. Sirven para comparar, no como garantía. No se comprobó si con esto se puede reconstruir la cara.

La prueba que mejor lo enseña es otra. Si el atacante tiene una foto del mismo día y pixela igual las de todos, con el tamaño de la referencia acertó en todas las imágenes probadas. Con estos acertó en 1 de 103, y en 20 de cada 100 la persona quedó entre las diez más parecidas de 700. Es mucho menos, no es cero.

**Lo que esto no tapa.** Protege de desconocidos. Quien conoce al alumno puede reconocerlo por el pelo, la ropa, los gestos o lo que cuenta. Por eso, tapado y todo, **hace falta su permiso por escrito** y el sí de Pedro.

**Su nombre.** Zoom y Meet lo escriben abajo a la izquierda de cada recuadro. Se recorta antes de tapar: el 8 % de abajo y 8 px por lado. Revisa también el vídeo de Pedro: ahí aparecen los avisos («Fulano salió de la reunión»), el chat y la barra con el título de la llamada. Si aparece uno, se cambia el recorte o el tramo.

**Su voz.** No sale. Ni cambiada de tono: eso se deshace, y la forma de hablar delata igual.
- Si la respuesta de Pedro se entiende sola, se corta la pregunta y listo.
- Si hace falta la pregunta, va escrita en el título, contada de nuevo y sin datos: «Un alumno no llega a fin de mes con su agencia».
- Si asiente mientras Pedro habla («claro», «sí») y no hay un archivo de sonido por persona, ese pedazo no se usa.

**Lo que dice Pedro del alumno.** Nombre, empresa, marca, ciudad, socios, clientes y cifras suyas (facturación, sueldo, deudas) no salen ni en el sonido, ni en los textos, ni en la descripción, ni en el nombre del archivo.
- Se corta la palabra, en silencio, si la frase sigue en pie. Si no, se elige otro tramo. Ni pitido ni voz inventada.
- Cuidado con las sumas: «una clínica dental de Málaga que factura 40.000» no da nombre y lo señala igual. De esos datos queda uno, como mucho, y el más general.
- Las cifras de Pedro y las de un ejemplo sí se quedan.

## El material

**Qué es:** la grabación de una mentoría que Pedro da en uno de sus programas. Si es en grupo, abajo va solo el alumno al que le está contestando, y los demás no aparecen.

**Las dos imágenes son del mismo momento.** Lo que hace el alumno abajo es lo que hacía mientras Pedro decía eso. Los dos vídeos comparten reloj y se cortan juntos. No se trae nada de otro minuto, ni para tapar un hueco: si falta un pedazo de uno de los dos, ese tramo no se usa.

**Lo mejor: un archivo por persona.** Pedro graba su cámara en su equipo, horizontal y en 1080p o más. El vídeo del alumno va aparte, y hay un sonido por participante. En Zoom eso último es una opción de la grabación en el equipo; ojo, el nombre del archivo lleva el del participante. Así la voz del alumno no puede colarse: se usa solo el sonido de Pedro.

**Lo aceptable: una sola grabación en mosaico,** con Pedro y el alumno a la vista a la vez, uno al lado del otro.
- La grabación propia de Google Meet guarda a quien está hablando, no el mosaico: no sirve para este estilo.
- En un mosaico de 720p, cada recuadro midió 418 px de ancho con dos personas y 326 con tres, y hay que llenar 820: se ve blando. Pide 1080p y que no entre el programa que toma notas.

**Cómo se separan las dos caras:**
1. Buscar los recuadros: son lo que no es el color liso del fondo. Quien habla lleva un borde azul que tapa la separación; se parte por las columnas donde no cambia nada.
2. Quedarse con los que tienen una cara, una sola por recuadro. El que toma notas y los que tienen la cámara apagada no cuentan.
3. Descartar la pantalla compartida: las fotos que muestra también cuentan como caras.
4. Saber cuál es Pedro comparando con una foto suya, **nunca por el lugar:** los recuadros cambian de sitio. Todo lo que no sea Pedro se tapa.
5. Repetirlo en cada fotograma del tramo. Donde la disposición cambia, o alguien comparte pantalla, se corta: ese fotograma no se usa.

## Gramática

### El título cuenta qué se lleva quien mira
- **Función:** dar el motivo para quedarse. Reemplaza al gancho: no hay otro.
- **Cuándo entra:** siempre, entero, desde el primer fotograma.
- **Se mantiene:** dos renglones de 30 a 40 letras y casi el mismo ancho, en primera persona de quien enseña. El corte entre blanco y amarillo cae donde la frase respira.
- **Formas vistas:** una sola frase, con el logro en blanco y el para qué en amarillo.
- **Por qué:** quien llega por la mitad entiende de qué va sin haber oído el principio.
- **En un tema nuevo:** di en primera persona lo que Pedro concluye en ese tramo, con sus palabras. Si promete algo que él no dice, está mal.

### La caja pide una sola cosa
- **Función:** convertir la atención en un comentario.
- **Cuándo entra:** en el último 15–20 %, con el comienzo de una frase, y nunca menos de 4 s.
- **Se mantiene:** tapa parte del alumno, nunca el subtítulo ni a Pedro.
- **Formas vistas:** «Comenta “247” y te envío el paso a paso para…», igual que la descripción del reel.
- **Por qué:** aparece cuando quien llegó hasta ahí ya está convencido, y ocupa el lugar que menos información da.
- **En un tema nuevo:** la palabra y lo que se envía los da Carlos en el encargo. **Si no vienen, no hay caja.** No los inventes.

## Anécdotas

No se copian: su set de luz naranja y violeta, la silla, el micrófono en primer plano, los puntitos en relieve de cada cuadrito (son del efecto que usó), el título, el «247» y los errores de tildes de sus subtítulos.

## Cómo decidir

1. ¿Es una mentoría real, con los dos vídeos del mismo momento? Si no, otro estilo: está en la tabla del principio.
2. ¿Está el permiso del alumno y el sí de Pedro? Si no, parar.
3. ¿Se entiende el tramo sin la voz del alumno y sin sus datos? Si no, otro tramo.
4. Separar los recuadros, saber cuál es Pedro y tapar todo lo demás.
5. Cortar a Pedro en silencio, sin pausas de más de 0,25 s. El corte es de los dos vídeos a la vez.
6. Escribir el título con lo que Pedro concluye.
7. Mirar el clip en un móvil: abajo tiene que verse una persona, y no quién es.

Si compiten la privacidad y que el clip se entienda, gana la privacidad. Si compiten el título y la caja, se queda el título.

**Cuando falta algo:** no se inventa un alumno ni se pone a otra persona en su lugar. Si Pedro mira a otro lado mientras escucha, se deja: es lo que pasó.

## Evidencia

Piezas estudiadas: 1

Un reel ajeno, 1080 × 1920 a 60 fotogramas por segundo, mirado entero a un fotograma por segundo, y a entre 6 y 15 el arranque, la entrada de la caja y el final. **Medido:** posiciones, colores, tiempos, bucle del fondo y volumen. **A ojo:** el peso de la letra. **Sin concluir:** si hay música, si el alumno habla en algún momento y si todo esto se repite en sus otros reels. No se hizo la prueba a ciegas. **Falta:** un clip con una mentoría de verdad. 
