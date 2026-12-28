# Recursos para un reel

Sirven con cualquier estilo y con cualquier vídeo: una cámara, varias, el papel, un plano que se mueve. El estilo dice cómo se ven; tú, si hacen falta. Combínalos, cámbialos o haz otra cosa si cuenta mejor la idea.

Cada programa hace una sola cosa, y corriéndolo solo dice qué datos lleva. Se encadenan así, **dentro de la carpeta del clip** (`cd proyectos/mi-clip`):

```bash
node ../../kit.mjs pausas fuente-1.mp4                                             # qué suena seguido y dónde calla, para elegir los cortes
node ../../kit.mjs tomas tomas.json salida                                         # la imagen encuadrada, la voz, en qué segundo cae cada palabra y cuánta luz tiene cada toma
node ../../kit.mjs iluminar salida/imagen.mp4 luces.json salida/iluminada.mp4      # si algo se enciende en el papel
node ../../kit.mjs palabra salida/imagen.mp4 palabras-grandes.json salida/palabras.mov    # letras en la escena
node ../../kit.mjs dibujar dibujo.py salida/imagen.mp4 salida/dibujo.mov
node ../../kit.mjs mezclar salida/voz.wav salida/mezcla.wav SEGUNDOS 18
node ../../kit.mjs ffmpeg -i salida/imagen.mp4 -i salida/mezcla.wav -c:v copy -c:a aac -b:a 256k -ar 48000 salida/limpio.mp4
node ../../kit.mjs ffmpeg -i salida/palabras.mov -i salida/dibujo.mov -filter_complex "[0][1]overlay=format=auto" -c:v qtrle -pix_fmt argb salida/dibujos.mov    # si hay más de una capa
node ../../kit.mjs subtitulos subtitulos.json salida/textos.ass
cd salida
node ../../../kit.mjs cara limpio.mp4 textos.ass clip.mp4 dibujos.mov              # junta las capas
```

`limpio.mp4` parte de la última imagen que hiciste: `iluminada.mp4` si algo se enciende, o la que deja `tarjeta`. `palabra` tarda alrededor de un segundo por cuadro la primera vez: déjalo de fondo.

## Abrir con la frase más fuerte

**Qué logra.** Quien pasa el dedo entiende en dos segundos qué se lleva si se queda.

**Cómo.** Es la primera toma, aunque Pedro lo diga más adelante. Después la explicación empieza desde el principio, y al llegar a esa frase vuelve a oírse en su sitio, o no, según lo que dure el clip. Los once reels «Paso N/11», los que Pedro toma de referencia, abren así: entre 4 y 11 segundos, con la frase escribiéndose en grande mientras la dice.

## La palabra en la escena

**Qué logra.** Deja a la vista lo que resume la frase, donde ya están mirando: junto a la cara. Quien ve sin sonido se queda con eso.

**Cómo.** `palabra`. Las letras van detrás de Pedro, que les tapa un poco el pie, y toman la luz de lo que tienen detrás. Son parte del lugar, como si estuvieran proyectadas en la pared. Entran una a una con su voz, subiendo un poco, y se van desenfocadas.

- **Dónde.** En el hueco que tenga el plano. Sobre la cabeza hace falta aire: se consigue con el recorte pegado arriba o con la cámara un poco más abierta. Si no hay, sirve un costado. Encima del papel o de la mesa no hay nadie delante: `"detras": false`.
- **Cuánto tapa la cabeza.** El pie de las letras, sin que deje de leerse. En el papel, lo que Pedro escribió manda: la palabra va en lo que está libre.
- **Una palabra o una frase.** Una sola, grande, para un remate. Dos renglones, la negrita y debajo la cursiva, para la frase con que se abre.
- **El subtítulo.** Descansa mientras las letras grandes dicen lo que se oye. Si arriba queda una palabra y la frase sigue, el subtítulo sigue también.

## La cursiva encendida

**Qué logra.** Es otra voz dentro de la misma frase: lo que se siente, lo que se exagera, el nombre de algo. Al lado de la negrita, se nota el cambio sin subir el tamaño.

**Cómo.** `"cursiva": true` en `palabra`, o `encendida(...)` en un dibujo. Playfair Display, casi blanca y con resplandor. Lleva la mitad de la frase que pesa: «la gente está en *piloto automático*».

## El dibujo

**Qué logra.** Enseña algo que las palabras no enseñan: cuántos son, cómo crece, qué se vacía, en qué orden va. Vale para una idea que se mueve.

**Cómo.** `dibujar`, con un `dibujo.py` que escribes para ese clip. Línea fina, pocas piezas, y cada una entra cuando Pedro la nombra.

- **Al costado.** La cámara lleva la cara a un lado (`cara: 330`, por ejemplo) y el dibujo ocupa el otro. El plano entero baja un poco de luz mientras está.
- **En el pecho.** Si la ropa es lisa y oscura, es un fondo hecho para eso, entre la barbilla y el subtítulo.
- **Piénsalo con un verbo.** Veinte personas que se tachan de a una, nueve círculos y la venta en el último, una llamada que se come el calendario. Una lista también sirve si se va marcando con su voz: cuenta cuántos llevan.

## Encender lo que se nombra

**Qué logra.** En un papel lleno, dice dónde mirar. Y como la que cambia es la imagen, no se siente un cartel encima.

**Cómo.** `iluminar`, con la zona donde está escrito. Los trazos quedan con luz alrededor y lo demás se apaga. Entra con la palabra, y si la mano todavía tapa la zona, cuando sale: si no, se enciende también el rotulador. `desenfoca` sirve para lo contrario: apartar lo que ya se explicó. Si la zona es grande o no hay trazos, `ilumina`.

El encuadre hace la mitad del trabajo: acércate hasta que lo que nombra se lea en un teléfono.

## El rótulo de serie

**Qué logra.** Que se entienda que hay más, y que este es uno.

**Cómo.** `rotulo`, sobre los textos ya escritos. «Paso 3/11», blanco y chico, arriba a la izquierda, desde que Pedro nombra el tema hasta el final. El número es el que él dice: una serie que no existe se nota en el siguiente vídeo.

## La tarjeta de cierre

**Qué logra.** Lleva a quien se quedó con ganas al vídeo entero.

**Cómo.** `tarjeta`, después de la última palabra. El último plano se desenfoca y aparecen «Míralo completo aquí», la miniatura y un pie. Si no tienes la miniatura, sirve un buen fotograma horizontal de la fuente. «Comenta TAL y te lo paso» promete que alguien va a contestar: va cuando te dan la palabra. Sin ella, la tarjeta dice dónde está el vídeo.
