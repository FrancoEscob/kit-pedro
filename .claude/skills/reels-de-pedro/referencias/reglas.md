# Cómo se edita un reel de Pedro

**Se edita con lo que hay.** Unas veces te dan una cámara, otras tres, a veces casi todo es pizarra. Míralo entero y decide con eso delante.

**Manda el estilo.** Su ficha cuenta qué aspecto tiene y qué consigue con cada cosa. Si cuenta con un plano que aquí no existe, busca otra manera de conseguir lo mismo. Lo que pide una persona para ese clip va por delante del estilo y de esta guía, que es lo que hace que cualquier estilo funcione y lo que ya costó aprender con este material.

## Enganchar desde el primer cuadro

Lo ve alguien con el pulgar ya en marcha y casi siempre sin sonido. En el primer segundo decide con tres cosas a la vez: lo que se ve, lo que se lee y lo que se oye. Si las tres tiran de la misma idea, frena.

- **Abre con lo más fuerte del tramo,** aunque se diga más adelante. Sirve lo que obliga a tomar partido, una escena a medio pasar, una exageración, una cifra que no cuadra. Un tema o una presentación no obligan a nada.
- **El primer cuadro ya está pasando.** Un gesto empezado, la mirada, la mano escribiendo. Un arranque congelado se nota: la voz suena y la boca está quieta.
- **La segunda frase abre otra pregunta** o empieza a cumplir la primera. Ahí se va quien se quedó por curiosidad.

El texto del principio puede ser su frase, grande, mientras la dice, o un título que le suma algo. Lo decide el estilo; en los dos casos se entiende sin sonido y el clip cumple lo que promete.

## Sostener

Quien mira se va cuando ya sabe lo que viene. Lo sostiene que cada pocos segundos cambie algo que importe: un paso nuevo de la idea, otra persona hablando por boca de Pedro, la cuenta que sube, el plano que ahora mira otra cosa.

- **El ritmo sale de su voz.** Donde se acelera, se corta más. Donde baja el tono, se le deja. Un corte cada tantos segundos porque sí se siente a máquina.
- **Fuera lo que no avanza:** el arranque en falso, la vuelta a lo mismo, la pausa de quien busca la palabra.
- **Se queda la pausa que trabaja:** la que prepara el disparate, la que te deja contestar antes que él. Es parte del chiste o de la cuenta.
- **Termina cuando cayó.** La última frase se entiende sola, y después queda el aire justo para que pese. Seguir explicando la mata.

## Elegir un recurso

Todos valen en cualquier plano y en cualquier clip. Se eligen por lo que consiguen: mira el crudo y pregúntate qué necesita quien mira en ese segundo.

| Necesita | Lo da |
|---|---|
| Quedarse con una palabra | Esa palabra, grande, con su voz. El subtítulo descansa mientras tanto |
| Saber dónde mirar | Luz o encuadre sobre lo que Pedro señala |
| Ver cómo cambia algo | Un dibujo que cambia: se parte, se llena, se vacía, se tacha, cuenta hasta ocho |
| Notar que esto es distinto | Otro plano, un acercamiento, un silencio, la música que entra o se va |
| Saber qué hacer ahora | El cierre que pida el estilo |

- **Piensa el dibujo con un verbo.** «El descuento se come el margen» ya es un dibujo; «margen» es una etiqueta. Si al terminar sigue igual que al entrar, no estaba contando nada. En `dibujos/` hay dos ejemplos de cómo se piensa, con su nota.
- **Lo que ya se ve no se repite encima.** Si Pedro lo está escribiendo, el recurso es que se lea bien lo que escribe.
- **Da igual cuántos sean.** Un clip aguanta muchos si cada uno empuja la idea, y uno solo de adorno ya sobra.
- **Un objeto, un sitio o un fondo que no está en el vídeo** se genera con `node kit.mjs imagen`, si hay clave de Gemini. Sin clave lo dice, y se sigue sin ella.
- **Lo que el kit no trae** (un sonido, un plano de recurso grabado, otra música) dilo al entregar, con el segundo donde lo pondrías.

## Con qué se hace

Todo va con `node kit.mjs ORDEN`. Dentro de la carpeta del clip es `node ../../kit.mjs ORDEN`. Cada orden explica cómo se usa si la corres sola.

**La voz.** Se corta en un silencio. La imagen puede cambiar antes o después: que la cara siguiente entre mientras termina la frase, o que las manos sigan debajo de lo que viene, une dos trozos mejor que cortar todo a la vez. Donde se vean los labios, la voz es la de ese momento.

- Los tiempos de las palabras se corren hasta medio segundo, y una f, una s o una t parecen silencio. Dos palabras pegadas en la lista pueden tener un hueco de verdad en el sonido, y al revés. Por eso un corte limpio en el papel se come sílabas. `voz` te enseña qué suena a cada lado de cada corte; hazlo antes de poner la música:

  ```bash
  # cortes-1.json: [{"fuente": "fuente-1.mp4", "desde": 2.1, "hasta": 9.7, "palabras": "oido-1.json"}, …], en segundos
  node ../../kit.mjs voz bordes --mapa cortes-1.json --salida mirar-voz-1
  ```

  Mira sus imágenes. Si lo que suena fuera es de la palabra que se queda, mueve el corte. Una respiración o la palabra que quitaste a propósito están bien.
- Si de verdad no hay hueco, el corte no cabe: quita la frase entera o déjala.
- No oyes. Lo que no puedas saber mirando, dilo con su segundo para que lo escuche alguien.

**La cara y el encuadre.** `node ../../kit.mjs cara vista-1.mp4` dice, por toma y a lo largo del tiempo, hasta dónde baja la barbilla, dónde están las cejas y los lados.

- La gente mira la cara. Cuando un texto la cruza porque lo busca el estilo, se nota; cuando la cruza porque no cabía, también. Pasa sobre todo cuando Pedro baja la cabeza para escribir.
- En sus primeros planos la barbilla llega casi al borde de abajo. Prueba un recorte más cerrado pegado abajo, cambia de encuadre entre frase y frase, o deja que el texto espere a que levante la cabeza.
- En la pizarra lo importante es lo que escribe y lo que señala. A veces el papel ya está lleno de garabatos de antes y lo que cuenta son las manos: entonces encuadra las manos. Mira cómo queda el papel al final de la toma y mueve el encuadre para que quepa. La mano explica: si la tapas o la cortas, «esto» y «aquí» se quedan sin sentido.
- La fuente suele ser 4K, así que hay sitio para acercarse. La imagen llena la pantalla, salvo que el estilo juegue con un marco.

**El texto.** Sale de `palabras-N.json`, que es lo que se oyó en ese corte, con sus tacos. Los subtítulos de YouTube los borran.

- Entra con su palabra. Con tildes, ¿ y ¡.
- Instagram tapa los bordes. Lo que se ve seguro va de x = 80 a 940 y de y = 270 a 1500 sobre 1080 × 1920. Es una medida nuestra, sin probar en un teléfono; los once reels que Pedro toma de referencia apoyan el subtítulo en 1515.
- Se escribe en ASS, con `PlayResX` 1080 y `PlayResY` 1920. Las letras están en `recursos/letras/`, y su `LEEME.md` dice por qué nombre se piden. El espaciado negativo solo funciona en cada línea, con `\fsp`. Para encender las palabras una a una, `\k`. Los subtítulos van en el estilo `Dicho`. Lo que se oye mientras lo dice una palabra grande o un dibujo va ahí también, como `Comment:`, que no se ve.

**Las capas.** El clip se junta con hasta tres piezas: el vídeo limpio con su sonido, los textos y, si hay, los dibujos con fondo transparente. Así una corrección cambia una sin rehacer las demás.

- Para que algo pase por detrás de Pedro, `recortar` saca su silueta. Lo que va detrás de su cabeza se entrega en la capa de dibujos, ya recortado.
- `node ../../kit.mjs cara limpio.mp4 textos.ass clip.mp4 [dibujos.mov]`, en la carpeta donde están, las junta y lleva el sonido a −14 LUFS.

**El sonido.** `mezclar` pone la música debajo de la voz al nivel que diga la ficha y lo deja a −14 LUFS, que es a lo que suenan los reels de Pedro. En `recursos/musica/LICENCIAS.md` está la pista que hay.

**El ordenador.** Recorta el 4K de una pasada por plano, con una entrada de ffmpeg por trozo, y no cargues un vídeo entero en memoria.

## Lo que es de Pedro

Cortar y ordenar cuanto haga falta, también juntar frases de momentos distintos si sostienen lo mismo. Lo que dice, lo dijo él: con palabras sueltas no se le arma una frase nueva, ni se le pone voz sintética. La cara no se retoca ni se genera.

## Variantes para probar

El mismo bruto se puede probar con distintos ganchos o formatos. Para que la prueba diga algo, cambia una cosa y que se note en los tres primeros segundos: otra frase para abrir, otro orden, otro ángulo en el texto. El resto del clip, igual.
