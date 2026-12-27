# Un camino para cada pedido

Se busca el pedido y se sigue su fila entera. Si encaja en dos, mandan las paradas de los dos. Las preguntas van juntas, una por línea, con lo que se recomienda.

## Hacer

### Una pieza suelta
«Hazme un carrusel de este vídeo.»
- **Se pregunta** la cuenta si no la dicen, y el cierre si no hay uno confirmado.
- **Se hace** con los pasos de `SKILL.md`. Si el vídeo da para varias ideas, se elige la mejor y las otras se nombran en una línea.

### Varias juntas
«Diez para la secundaria esta semana, que no se parezcan.»
1. **Se pide una vez para todas:** el material, los cierres, qué está publicado y en qué días salen.
2. Se entrega **la lista antes de dibujar**: idea, tipo, estilo y portada de cada una. Aquí es barato cambiarlas.
3. Se reparten tipos y portadas. Ningún estilo pasa de su tope (`maximo_de_cada_diez`), y dos piezas no comparten foto ni cierre.
4. `C tanda CARPETA --publicado publicado.json` dice qué se repite. `publicado.json` es una lista de `{"fecha", "idea"}`; si no llega, se avisa de que no se comprobó.
5. **Si el material no da para diez buenas, se entregan las que da** y se dice cuántas faltan y de qué.

### Lo que manda Pedro por el móvil
Un audio, una foto o un texto por WhatsApp, a veces a medias.
- Un **audio** se transcribe y es la fuente: su fecha en lugar del minuto. Lo que se escriba sale de ahí.
- Que lo mande Pedro autoriza ese material para lo que él diga. **Si no dice en qué cuenta, se pregunta.** Va como `autorizado`, con su nombre, la fecha y la cuenta.
- Si nombra o enseña a otra persona, hace falta también el sí de esa persona.
- Con un audio de dos frases no se rellena un carrusel: se le devuelven tres preguntas cortas que pueda contestar con otro audio.

### Un lanzamiento
Un evento, una oferta o plazas con fecha.
- **Se para hasta tener:** qué se ofrece, el enlace probado, quién contesta, quién lo confirmó y hasta cuándo. Eso es `cierre`.
- `publica` lleva el día en que sale. Si el cierre vence antes, no sale.
- La campaña se queda en su pieza: ni el color del evento ni la palabra que se comenta pasan a las reglas.
- Si hay varias piezas, cada una lleva una razón distinta para apuntarse. No la misma con otra portada.

### Una reunión o la llamada de un consultor
- **Se para.** Es material privado: antes de escribir hace falta el sí de Pedro y, si se reconoce a un cliente, el suyo. Que lo pida Carlos no lo sustituye.
- Se dice qué se quiere usar, en qué cuenta y qué quedaría fuera. Si la misma idea está en un vídeo público, se ofrece hacerlo con ese vídeo.
- Con el sí: habla la marca, y el consultor va citado con su nombre solo si lo autorizó.

### «Uno como el de este competidor»
- Se pide el archivo o las capturas si no están. Aquí no hay internet.
- **Se toma la mecánica:** cómo cuenta, el ritmo, un mapa que se va completando. **No se toman** la idea, las palabras, los colores ni el logo.
- Antes de dibujar se dice en una línea qué se copia y qué cambia.

### Otra marca
- Con carpeta en `marcas/` y su `carruseles.md`, se hace igual que las demás.
- Sin ella, **se para y se pide:** quién habla y a quién, colores, letras con su licencia, logo, tres piezas aprobadas, qué está prohibido y quién aprueba. No se usa la carpeta de otra ni se escribe una a ojo.

### Una semana sin material nuevo
Lo que hay ya salió. Se propone, por este orden, y se dice cuál es:
1. Una idea del mismo vídeo que no se usó. La lista de publicados dice cuáles sí.
2. La misma idea **para otra cuenta**, contada para esa gente.
3. Una que funcionó, con otro ejemplo y otra portada, cuando hayan pasado al menos dos meses.
4. Pedir a Pedro un audio de dos minutos con una pregunta concreta.

No se rellena con consejos generales.

### Diez ideas
Se entregan diez con la ficha de `guion.md` y se para. No se dibuja hasta que elijan.

### El texto ya viene escrito
No se redacta. Entra tal cual en `pieza.json` y se comprueba. Si algo no cabe o rompe una regla, se propone el recorte con el antes y el después.

## Corregir

### Cambiar algo de una lámina
Con `nota` y `resuelve`, como dice `SKILL.md`. Si la nota pide un dato («pon que facturamos X»), hace falta su fuente antes de tocar nada.

### Una nota que no dice qué lámina
«No me gusta, muy recargado.» **Se pregunta** si es el estilo, todo el carrusel o una lámina, y se le ofrece la que se cree que es: «¿Lo dices por la 4? Tiene tres bloques de texto. Le quitaría dos». Mientras no conteste no se cambia nada. Si pide aligerarlo todo, la nota va a todas: `--lamina 1 2 3…`.

### Corregir algo ya publicado
1. **Se mira qué deja la red.** En Instagram se puede cambiar el texto que lo acompaña y borrar una lámina suelta, si quedan al menos dos. No se puede cambiar una por otra ni añadir: para eso se vuelve a subir entero y se pierden los comentarios. Mirado en guías de terceros el 27 de diciembre de 2026; la ayuda oficial no se pudo abrir.
2. Si es una cifra, un enlace o un permiso, **se avisa a Carlos en el momento**. Él decide si se baja.
3. Se corrige con `nota` igual, y la versión nueva queda lista. Se propone una de cuatro: cambiar solo el texto, borrar esa lámina, volver a subirlo o dejarlo.
4. El cierre se confirma otra vez: puede haber vencido.

### Uno hecho fuera, sin `pieza.json`
Un Figma, un Canva o una carpeta de imágenes.

```bash
C trae mi-carrusel --cuenta secundaria --de "Miguel, Figma, 26 dic" --permiso publico 1.png 2.png 3.mp4
C nota mi-carrusel --lamina 4 --quien Miguel --dice "la cifra es 1.800"
```

- Entra tal cual y queda como v1. Solo admite PNG, JPG y MP4 de 1080 × 1350, uno por lámina: **el Figma se exporta antes**.
- Para cambiar la 4, en su parte se quita `hecho`, se escribe el texto y se dibuja `laminas/4.html` imitando el original. Se completa también `cierre`, que llega vacío. Las demás salen idénticas a como llegaron.
- **La lámina redibujada se enseña antes de darla por buena:** es una copia hecha a mano, y las letras o los objetos pueden no ser los mismos. Si Miguel tiene el Figma y es una palabra, la cambia él más rápido. Se le dice.
