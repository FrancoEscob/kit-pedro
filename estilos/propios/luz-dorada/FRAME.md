---
version: 2
name: "Pedro · Luz dorada"
category: recorded
formats: ["9:16"]
description: "Penumbra cálida, como una sala de noche. Las palabras que importan aparecen detrás de Pedro, encendidas con la luz de la propia pared. Subtítulo blanco y chico, cortes secos y nada más encima."
colors: {ground: "#211A17", ink: "#FFFFFF", accent: "#C1885A", accentFade: "#654E3D", glow: "#FFFEE5", line: "#CC9E74"}
typography:
  base: {fontFamily: Inter, fallback: "Helvetica Neue, Arial, sans-serif", weight: 500, cqw: 5.28, tracking: -0.05, color: ink}
  emphasis: {fontFamily: Inter, fallback: "Helvetica Neue, Arial, sans-serif", weight: 700, cqw: 11, tracking: -0.055, color: accent}
  glow: {fontFamily: Playfair Display, fallback: "Georgia, serif", weight: 450, cqw: 7.6, tracking: -0.035, italic: true, color: glow}
captions:
  grouping: {words: [1, 4]}
  entrance: {kind: none, ms: 0, by: group, alignTo: group-onset}
  exit: {kind: cut, ms: 0}
  position: {"9:16": {anchor: lower-third, bottomPx: 405, align: center}}
  case: sentence
motion: {transitions: [cut]}
audio: {musicUnderVoiceDb: -18, lufs: -14}
---

## Qué transmite

Una clase privada, de noche, con alguien que sabe. Todo está a media luz y muy quieto, así que lo que se enciende pesa: una palabra en la pared, una sigla en el papel, un dibujo de línea. Se siente caro y cercano a la vez. Quien lo ve sin sonido entiende de qué va leyendo solo lo que se enciende.

Es la edición principal de la cuenta de negocios: la de los once reels «Paso N/11».

## Cómo se ve

Medido en esos once reels y llevado a 1080 × 1920.

**La luz.** Es lo primero que se reconoce. En el plano general, Pedro sale de la oscuridad: pared en `#211A17`, ropa negra, la cara como lo más claro. La imagen entera promedia entre 33 y 39 de 255. En los primeros planos sube a 62–70, con el fondo amarillo; en el papel, a 117–141. La sombra es marrón, nunca gris ni verde. Con un vídeo más claro o más frío se llega bajando la luz de todo el plano y entibiando el fondo; la piel queda como es.

**Las letras grandes.** No están pintadas de dorado: son la pared, aclarada. Cada letra tiene el color de lo que tiene detrás, multiplicado por lo mismo en los tres canales, y por eso parecen luz. Sobre la pared, unas 2,5 veces: de `#C1885A` cerca de la luz a `#654E3D` en la sombra. Sobre el papel, 1,5 veces, y quedan rosadas. Sobre la mesa gris, 1,3, y quedan casi blancas.

- Inter Bold, letras juntas (−0,055), en minúscula: unos 148 px si es una palabra, de 70 a 100 si es media frase. Van arriba, con el pie donde empieza el pelo, que les tapa un poco.
- Entran una a una con la voz, subiendo unos 40 px, en 0,4 segundos. Se van desenfocadas en 0,24.
- Además de la frase del principio, hay reels con una sola y reels con seis.

**La cursiva encendida.** Playfair Display cursiva, de 84 a 110 px, casi blanca (`#FFFEE5`), con resplandor cálido. Va pegada debajo de la negrita y lleva lo que remata la frase: «si yo no te digo eso / *en el anuncio*». También titula los dibujos, más chica.

**El subtítulo.** Inter Medium de 57 px, blanco, letras juntas (−0,05), sin caja. De 1 a 4 palabras, con la base en y = 1515, igual en todos los planos. Entra y sale en seco. Sin comas ni puntos; con tildes, ¿ y ¡. Casi siempre se calla mientras una palabra grande dice lo mismo que se oye. Sobre el papel a plena luz se pierde, y es lo que peor les sale a esos reels: se lee si el papel baja al 75 % de su luz y el texto cae donde no hay nada escrito.

**Los dibujos.** Línea de 3 px en `#CC9E74`, con el título en cursiva encendida: una lista que se marca mientras Pedro enumera, veinte personas que se tachan, nueve círculos y la venta en el último. Van en el pecho o a un costado, y el plano se oscurece un poco más mientras están. Hay en cinco de los once.

**El papel.** Llena la pantalla. Lo que Pedro nombra se enciende en su sitio, con un resplandor blanco alrededor de los trazos, y el resto se apaga o se desenfoca.

**El ritmo.** Duran de 49 a 102 segundos. Corte seco siempre. Cambia de plano cada 3 a 5 segundos, cuando cambia lo que Pedro está haciendo: piensa, te mira, escribe. Con una sola cámara ese cambio lo da el encuadre, o algo que se enciende.

**El arranque.** De 4 a 11 segundos con la frase más fuerte, y esa misma frase, literal, escribiéndose en grande con la voz. En dos renglones: la negrita con el pie entre y = 250 y 294, la cursiva entre 336 y 392. En nueve va detrás del pelo; en dos, en el pecho, con un dibujo al lado. Sobre el papel, en la parte lisa. Después empieza la explicación, y ahí entra el rótulo si es una serie: Inter Bold de 40 px, blanco, arriba a la izquierda.

**El cierre.** Los once terminan con la tarjeta que lleva al vídeo completo.

**El sonido.** Voz a −14 LUFS y música debajo, continua, con un bajo lento que marca el pulso. La que trae el kit va a 18 dB por debajo de la voz.

Cómo se hace cada una de estas cosas está en `recursos.md`, de la guía `reels-de-pedro`.

## Qué mirar para saber si salió bien

- **Las letras son parte del lugar.** Tapa el subtítulo y mira una palabra encendida: tiene que parecer proyectada en la pared. Si parece pegada, la pared es muy clara, muy gris, o la letra está demasiado aclarada.
- **Solo con lo que se enciende se entiende la idea.** Léelo seguido, sin lo demás.
- **La cara se ve.** En penumbra, no a oscuras: en un teléfono con el brillo a la mitad se le leen los ojos.
- **En el papel se sabe dónde mirar,** y lo que nombra se lee.
- **El primer segundo, sin sonido, ya dice algo.**
- **Al lado de un «Paso N/11» no desentona.** `muestra.jpg` son cuatro cuadros de ellos.
