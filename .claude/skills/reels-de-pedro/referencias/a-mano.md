# Montar un reel a mano, por capas

Para Pulso, o para un estilo nuevo que todavía no tiene programa. El clip se junta con tres archivos, todos en la misma carpeta (`proyectos/mi-clip/salida/`) y con nombres sin tildes ni espacios:

- **`limpio.mp4`**: el vídeo terminado **sin nada escrito ni dibujado**, con su música. 1080 × 1920, H.264, `yuv420p`, 25 fotogramas por segundo, sonido AAC a 48 kHz.
- **`textos.ass`**: todo lo que se lee, con `PlayResX: 1080` y `PlayResY: 1920`. Los subtítulos van en el estilo `Dicho`, un `Dialogue` por grupo y sin pisarse. Las letras se piden por su nombre exacto, que está en `recursos/letras/LEEME.md`, y con `Bold` en 0.
- **`dibujos.mov`**, solo si hacen falta: una capa transparente de 1080 × 1920, a la misma velocidad y desde el segundo 0, en MOV con `qtrle` y `argb`.

```bash
node kit.mjs cara limpio.mp4 textos.ass clip.mp4 estilo.json [dibujos.mov]
```

`estilo.json` es el del estilo, en `estilos/propios/<estilo>/`. El programa junta las capas, mira todos los fotogramas y dice `BIEN` o en qué segundo falla.

## El encuadre

1. `node kit.mjs cara vista-1.mp4` dice, toma por toma, hasta dónde baja la barbilla en su peor fotograma y qué recorte le deja sitio al texto, en píxeles del original.
2. En plano medio suele caber a todo el alto. Si el tramo tiene dos tomas y puedes elegir, quédate con el plano medio.
3. En primer plano hay que cerrar: un recorte más pequeño, pegado al borde de abajo del original. La cabeza puede cortarse por arriba; los ojos y la boca, no. Las cejas van de y = 160 para abajo. Ahí el subtítulo va en una sola línea.
4. Si un encuadre no basta para toda la toma, se cambia en seco entre frase y frase, con el más abierto que quepa. Ninguno de menos de un segundo.
5. Donde dice `NO ENTRA`, ningún encuadre sirve: esos fotogramas van sin texto. El grupo anterior termina antes y el siguiente entra cuando Pedro levanta la cabeza.
6. En la pizarra no hay cara. **Ningún texto tapa lo que Pedro escribe,** tampoco lo de antes. Mira cómo queda el papel al final de la toma y deja una franja libre para el subtítulo.
7. La imagen llena la pantalla: sin franjas negras ni fondo desenfocado.

## Los textos

- Con `Alignment` 2, que el borde de abajo quede en y = 1500 es un `MarginV` de unos 410.
- Para que las palabras se enciendan una a una se usa `\k`, con lo no dicho en `SecondaryColour`.
- Una sombra suave se hace con un borde negro casi transparente y `\blur`.
- Lo que lleva una palabra grande o un dibujo se escribe igual en `Dicho`, con sus tiempos, pero como `Comment:` en vez de `Dialogue:`. No se ve, y así queda anotado todo lo que se oye.

## La voz y la música

1. Se corta la voz con los mismos cortes que la imagen, y se mide con `voz bordes`.
2. `node kit.mjs mezclar voz.wav mezcla.wav SEGUNDOS 20` pone la música 20 dB por debajo y la apaga al final.
3. La mezcla se une al vídeo sin tocar su duración.

## Detrás de la cabeza

`node kit.mjs recortar limpio.mp4 silueta DESDE HASTA` separa a Pedro del fondo, para que una palabra pase por detrás. Tarda más o menos un segundo por fotograma: pide solo el rato que hace falta.

## El rótulo de serie y la tarjeta de cierre

Con las capas ya en `salida/`, se deja `serie-y-cierre.json` en la carpeta del clip y se ejecuta:

```bash
node kit.mjs serie-y-cierre proyectos/mi-clip estilos/propios/<estilo>/estilo.json
```

Pone las dos cosas, o una, y comprueba el clip entero. No toca las capas: deja las suyas al lado. Qué lleva ese archivo está al final de la ficha de «Clase a tres cámaras».

## Los programas propios

Los que escribas para hacer una capa se guardan en la carpeta del clip, no en la de temporales, y en `PROYECTO.md` se apunta cuál va después de cuál. Se ejecutan con `node kit.mjs proyectos/mi-clip/limpio.py`: llevan NumPy, OpenCV y Pillow. **No tengas nunca un vídeo entero en memoria.**
