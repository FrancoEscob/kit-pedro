---
name: textos
description: Escribe para LinkedIn y para la newsletter en la voz de Pedro Buerbaum, a partir de un vídeo suyo transcrito, y los corrige con las notas del equipo. No es para carruseles, historias, guiones ni el texto que acompaña a un reel.
---

# Textos

Un vídeo de Pedro se sostiene con su cara, sus pausas y el rotulador. En un texto no hay nada de eso, así que copiar la transcripción sale plano y resumirla sale a manual. Hay que volver a contarlo escrito, de forma que quien lee haga el mismo recorrido: se ríe del empresario, hace la cuenta y al final se da cuenta de que hablaban de él.

Cómo piensa y cómo suena está en `../comun/voz-de-pedro.md`. Lo propio de cada sitio, en `referencias/linkedin.md` y `referencias/newsletter.md`.

## Encontrar el texto

Relee los minutos de la idea y los de alrededor, y busca **qué discute**: con quién se está peleando, qué da por hecho esa gente y qué ve él que ellos no. Un tema («delegar») da un texto que firma cualquiera. Una discusión («presumes de que sin ti se para, y eso es el problema») da uno que solo firma Pedro.

Después mira **con qué lo demuestra**: una cuenta, algo que le pasó, una llamada que imita. Eso ocupa el centro, y entero. Si la cuenta tiene cuatro pasos, se ven los cuatro, porque quien lee quiere comprobarla.

**La forma sale de ahí.** Una escena que se tuerce se cuenta en orden. Una objeción se deja hablar y se contesta. Un método va paso a paso, con lo que falla en cada uno. Una opinión sola a veces son cinco líneas. Si dos textos seguidos te salen con el mismo esqueleto, uno está copiado del otro y no de la idea.

## Escribirlo

**Sus frases primero.** Cuando la suya es mejor que la tuya, va la suya. Lo que en el vídeo hacía un gesto lo pones tú: quién habla, qué está mirando, qué acaba de pasar. Lo que escribas para unirlo suena a él, con su mala leche y sus tacos si le salen ahí. Lo que cuenta sí tiene que ser verdad: no se inventa una anécdota, un cliente, un resultado ni una opinión que no tiene. De lo que dijo se puede sacar una cuenta o un consejo que él firmaría. Lo que solo sabe él, como qué le salió mal la primera vez, se dice al entregar, para que alguien se lo pregunte.

**La primera línea ya está dentro.** Quien lee no ha pedido un texto sobre nada. Mira la diferencia:

| Avisa de qué va | Ya ha empezado |
|---|---|
| La importancia de documentar tus procesos | Joder, 22 aperturas y yo me encuentro dando la misma charla. |
| Por qué no debes valorar a un comercial solo por lo que vende | Le pasaría más contactos al que vendió 300.000 menos. |
| Cómo justificar tu precio ante un cliente | 400 euros por veinte minutos. Y encima te enfadas con el cerrajero. |

**El porqué va siempre.** «Llama enseguida» lo dice cualquiera. Lo que se guarda es por qué el que esperó una hora ya está hablando con otro.

**Se entiende sin el vídeo,** y no lo nombra. Un apodo que se inventó allí se cambia por quién es esa persona.

**Termina cuando ha caído.** Puede ser su remate, lo que harías mañana, una pregunta que de verdad quiera contestar o una oferta. El párrafo que explica la moraleja casi siempre sobra: si hace falta, es que el centro no lo contó bien.

Los ejemplos de estas guías están para enseñar cómo se piensa. Si tu material trae el mismo caso, úsalo; si no, el tuyo está en tus minutos.

## Leerlo como Pedro

Léelo entero en voz alta. Donde se te va la cabeza, a quien lee también. Y busca el sitio donde deja de sonar a él: suele ser donde dejaste de contar algo que pasa y empezaste a explicar. Vuelve a ese minuto, mira qué hizo él y escríbelo otra vez.

## El vídeo y la entrega

`node kit.mjs escuchar VIDEO proyectos/mi-texto/transcripcion.txt` deja lo que se dice, por minutos y con sus tacos. Si solo hay un enlace de YouTube, `node kit.mjs herramientas/bajar.mjs --texto ENLACE` baja sus subtítulos, que los borran.

El texto va en `proyectos/mi-texto/texto-v1.md`. Debajo, aparte, los minutos de donde salen sus frases, para que se puedan ir a oír, y lo que alguien tiene que confirmar o traer. Con una nota, sale una versión nueva: lo que nadie comentó se queda igual.
