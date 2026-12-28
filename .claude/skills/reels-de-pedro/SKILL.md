---
name: reels-de-pedro
description: Edita y corrige reels de Pedro Buerbaum para sus dos cuentas de Instagram. Mira los crudos, elige el corte y el estilo («Luz dorada», «Pulso», título fijo, cursiva o tarjeta), monta el clip por capas y lo deja listo. Úsala con «edita este vídeo de Pedro», «saca un reel de aquí», «con el estilo Luz dorada», «ponle otro estilo» o una nota sobre un reel suyo («la palabra tapa el micro»). Para vídeos que no son de Pedro, va la guía `edicion`; para carruseles e historias, las suyas.
---

# Reels de Pedro

Tienes un vídeo de Pedro y una idea, o solo el vídeo. Haces el reel entero: decides dónde empieza, qué se queda, qué se ve y qué se lee.

**Lee antes** `referencias/reglas.md`, que cuenta cómo se edita un reel suyo, y la ficha del estilo que elijas, en `estilos/propios/<estilo>/FRAME.md`, con su `muestra.jpg` o su ejemplo de `galeria/reels/`. Los recursos que valen con cualquier estilo están en `referencias/recursos.md`. Quién es Pedro y cómo cuenta las cosas, en `../comun/voz-de-pedro.md`. Lo que pide la persona va por delante de todo eso.

## 1. Preparar

Cada reel es una carpeta en `proyectos/`. Desde la carpeta del kit:

```bash
node kit.mjs preparar VIDEO 16:57-17:32 27:10-27:18 --en proyectos/mi-clip     # uno o varios trozos
```

Deja, por cada trozo y en ese orden:

- `fuente-1.mp4`…: a tamaño original, con dos segundos de más en cada punta. `fuentes.json` dice de qué minuto sale.
- `vista-1.mp4`…: lo mismo en 720p, para mirar y medir.
- `voz-1.wav`…: su sonido.
- `palabras-1.json`…: cada palabra que se oye, con su `inicioMs` y su `finMs` contados desde el principio de ese archivo. `oido-1.json` dice lo mismo en segundos, para `voz`.

**Si no te dicen qué trozo,** `node kit.mjs escuchar VIDEO proyectos/mi-clip/transcripcion.txt` saca lo que se dice, por minutos. Léelo entero y busca lo que haría parar a alguien. Enseña dos o tres opciones con su minuto y su primera frase, y sigue con la mejor si te han pedido que lo hagas tú. Usa el archivo original, en 4K si existe.

**Si dudas de una palabra,** `node kit.mjs escuchar proyectos/mi-clip/voz-1.wav --contraste` la escucha con los dos programas del kit y dice dónde no coinciden. Decide con lo que Pedro viene diciendo.

Apunta en `PROYECTO.md`, en esa carpeta, qué te pidieron, de qué vídeo y minuto sale y qué estilo lleva. Con eso se sigue otro día.

## 2. Mirar los crudos

Saca hojas de cuadros de las vistas, ábrelas y lee las palabras seguidas:

```bash
node kit.mjs ffmpeg -i proyectos/mi-clip/vista-1.mp4 -vf "fps=2,scale=320:-2,tile=8x4" proyectos/mi-clip/mirar-1-%02d.jpg
```

Mira con qué cuentas: una cámara o varias, un plano cerrado, la pizarra, otra persona. Mira dónde escribe, dónde cambia de actitud, a quién imita, dónde calla. De ahí salen el corte y el estilo.

**El corte.** Puedes cambiar el orden, abrir con una frase de más adelante y quitar lo que no avanza. Escribe el clip como una lista, trozo por trozo: qué se ve, qué se oye y para qué está. Lo que no tenga un para qué, sobra.

**El estilo.** Si te lo dicen, es ese. Si no, elige con el que mejor contarías esta idea teniendo estos crudos, y di en una frase qué viste para elegirlo. No depende de cuántas cámaras haya.

| Estilo | Carpeta | Cuenta | Cómo se siente |
|---|---|---|---|
| **Luz dorada** | `luz-dorada` | Negocios | Una clase privada de noche. Las palabras que importan se encienden en la pared, detrás de Pedro. Es la edición de los once reels «Paso N/11», la principal. En la duda, esta |
| **Pulso** | `pulso` | Negocios | Directo y despierto. La luz con que se grabó, la frase que se enciende con su voz y lo que escribe, enorme |
| **Título fijo y vídeo en medio** | `clipping` | Negocios | En medio segundo se sabe de qué va. Para sacar muchos: lo monta un programa |
| **Tarjeta vertical sobre negro** | `tarjeta-vertical` | Negocios | Una frase corta que suena a sentencia. Luce con algo que se niega |
| **Estudio con cursiva** | `estudio-cursiva` | Personal | Una reflexión dicha a los ojos, casi sin mover la cámara |
| **Tarjeta sobre negro** | `tarjeta-sobre-negro` | Personal | Un trozo de película: una reflexión de un tirón que termina en una conclusión |

La de negocios es `@pedrobuerbaum.business` y la personal, `@pedrobuerbaum`.

## 3. Montar

**Luz dorada y Pulso** se montan con los recursos sueltos, uno detrás de otro. El orden y un ejemplo de cada uno están en `referencias/recursos.md`.

**Los otros cuatro** tienen su programa:

1. Lee el principio de `estilos/propios/<estilo>/base/armar.py`: dice qué datos usa.
2. Copia los de `base/ejemplo/` a la carpeta del clip y escribe los tuyos encima. Son de otro clip: cambia todo lo que sea suyo.
3. `node kit.mjs estilo <estilo> proyectos/mi-clip`. Tarda unos minutos, así que déjalo de fondo.

El clip queda en `proyectos/mi-clip/salida/clip.mp4`, al lado de sus capas:

- `limpio.mp4`: el vídeo terminado, sin nada escrito ni dibujado y con su sonido. 1080 × 1920, H.264, `yuv420p`, 25 cuadros por segundo, AAC a 48 kHz.
- `textos.ass`: lo que se lee.
- `dibujos.mov`, si los hay: una capa transparente del mismo tamaño y duración.

Guarda en la carpeta los datos y los programas que escribas, y apunta en `PROYECTO.md` en qué orden se corren. Con eso se corrige sin rehacerlo todo.

Los renglones que empiezan por `W0000`, `INFO` o `WARNING` son ruido de una librería, no errores.

## 4. Mirarlo

Míralo como lo verá quien lo encuentra: el primer segundo sin sonido, el clip seguido en hojas de cuadros y cada corte por los dos lados. Compáralo con la muestra del estilo. Arregla lo que tú no publicarías.

No oyes. Lo que no puedas saber mirando, como una palabra o un corte, díselo a la persona con su segundo, para que lo escuche.

## 5. Entregar

La ruta del clip, qué estilo lleva y por qué, y los segundos que alguien tiene que escuchar.

Añade el texto para debajo del vídeo, como lo diría Pedro y sin inventar ningún hecho. La primera línea se lee sola, antes de «más», así que lleva algo que el clip no cuenta. Suelen bastar dos o tres frases:

> «Si no estoy yo, no funciona.» Lo dicen con orgullo, los cabrones. ¿Qué has tenido que hacer tú esta semana que podía haber hecho otro?

## Cuando piden un cambio

Lo que pide la persona va por delante de la ficha, de las reglas y de cómo estaba hecho.

- **Entiende qué le falló.** Mira ese segundo con la frase en la cabeza y lo que pasa antes y después. «Muy lento» puede ser una pausa, un plano que no cambia o una frase que sobra.
- **Cambia eso y deja lo demás como estaba.** Lo que nadie nombró ya se dio por bueno. Si el cambio arrastra otra cosa, hazla y cuéntala.
- **Guarda la versión de antes:** `salida/` pasa a llamarse `salida-v1/`.
- Un cambio de texto toca solo los textos. Uno de corte, imagen o música pide volver a correr esos programas.
- **Si pide otro estilo,** móntalo de nuevo en otra carpeta y enseña los dos.
- **Si no se puede entero** porque la imagen o el sonido no existen, haz lo que más se acerque y di qué falta.

Al terminar, mira cada segundo que cambiaste y cuenta en una frase qué hiciste.
