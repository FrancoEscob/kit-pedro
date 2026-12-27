# Un camino para cada pedido

En todos: la cuenta y la fecha se saben o se preguntan, el permiso se mira antes de empezar y nada se publica desde aquí.

## «Una para mañana»

Un día suelto, sin `semana.json`. La función sale del día en `historias.md`, salvo que pidan otra. **Si hay algo grabado hoy, va antes que un corte viejo.** Se entrega ese día, y una línea con lo que se quedó fuera.

Si el material es de una mentoría, un directo de alumnos o una llamada, primero el sí de Pedro. Mientras contesta, se hace una con material público.

## «Las de esta semana»

De lunes a domingo, con `semana.json`. Se hace entera con lo que haya; las preguntas van al final, cinco como mucho. A Pedro se le piden dos cosas por semana como máximo, con el móvil, y siempre hay una versión que sale sin él.

## Pedro manda algo por el móvil: «sube esto»

1. Qué cuenta y si es para hoy. Es lo único que se pregunta antes de empezar.
2. En `material.json`: `que` («WhatsApp de Pedro, 28 dic»), `permiso: "autorizado"`, `autorizado_por`, `fecha` y `cuentas`. Vale para eso y para esas cuentas.
3. Se mira qué más se ve: otra persona, una pantalla con datos, una matrícula, dónde está. Si sale alguien, falta su permiso. Si se ve dónde está, se publica cuando ya se fue.
4. Se toca poco. Encuadre, subtítulo y una frase como mucho. Su foto no necesita diseño.
5. Varias fotos sin orden: se propone uno y se dice cuál se dejó fuera y por qué.

## «Cambia esta pantalla»

Lo de `SKILL.md`. Si la nota llega por WhatsApp sin decir cuál, se pregunta enseñando las dos posibles.

## Algo ya publicado está mal

Una historia publicada no se edita. Lo primero es decir cuánto le queda (dura 24 horas) y qué se puede hacer:

- **Dato falso, nombre o permiso:** se borra ya. Lo hace una persona en el móvil. Después se decide si sale otra.
- **Errata o mal corte:** si le quedan pocas horas, se deja. Si no, se borra esa y se sube la nueva, que **aparece al final** de la secuencia: hay que mirar si así se entiende.
- En `pieza.json`, `publicado` con la fecha en la versión que salió. Desde ahí, un cambio va siempre en una versión nueva.

## Un lanzamiento

Carlos da cuatro cosas: qué se lanza, desde y hasta cuándo, cuántos avisos y a dónde lleva. Van en `campana`, dentro de `semana.json`: `que`, `hasta`, `avisos`, `confirmado_por` y, si durante esos días no hay otra venta, `sustituye_invitacion: true`.

- Los avisos son de función `campana`, en su propia carpeta y con `cierre.vence`. El programa frena el que pase del número acordado.
- Tres avisos del mismo lanzamiento son tres ideas distintas: qué es, una duda real, hoy termina. Nunca la misma pantalla con otra hora.
- Los demás días siguen con su función. Si todo vende, nadie mira.
- Sin prisa inventada. «Hoy termina» solo si hoy termina.

## Otra cuenta

Se abre `../../marcas/<cuenta>/historias.md` y se trabaja con ella desde cero: quién habla, cuánta cara, qué fondos. **No se adapta una secuencia de otra cuenta cambiándole los colores.** La misma idea sale en dos cuentas solo si en cada una la cuenta otro y enseña otra cosa: en `ejemplo-semana/` y `ejemplo-escala/` se ve la diferencia.

Si no hay carpeta, se crea `marca.md` e `historias.md` con lo que se sepa, se marca lo que es propuesta y se enseña un día antes de hacer una semana.

## No hay material nuevo

1. `semana.json` lleva `ya_salio`: la ruta a los `usado.json` de semanas anteriores, que escribe el programa. Un trozo ya publicado en esa cuenta frena.
2. Primero, lo que quedó en `para_otra_semana`. Después, los mismos vídeos por otro lado: otra escena, una cuenta que no se usó, un momento gracioso.
3. Con lo que la gente contestó en las encuestas y cajas ya hay un día: `respuestas`.
4. Si aun así falta, menos días. **Cinco buenos ganan a siete con relleno.** Se dice qué días quedan vacíos y qué quince segundos de Pedro los llenarían.

## Algo hecho en Figma, sin `pieza.json`

Se pide el archivo de cada pantalla a 1080 × 1920 y el texto. Se escribe un `pieza.json` con cada una como `foto` de fondo, sin texto encima, y desde ahí se corrige. Si hay que cambiar una palabra que ya está pintada en la imagen, esa pantalla se rehace aquí o la cambia Miguel en Figma: se pregunta cuál. No se tapa un texto con otro.

## La gente contestó una encuesta o una caja

El día siguiente es `respuestas`. Se copian las palabras tal cual, sin nombre, foto ni usuario, y se quita lo que permita reconocer a alguien. El resultado de una encuesta se cuenta solo si se miró el número. Si nadie contestó, no se inventa: ese día sale otra cosa.
