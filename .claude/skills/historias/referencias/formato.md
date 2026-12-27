# Los archivos

```
mi-semana/
  semana.json
  material/                 los vídeos y fotos que se usan
    material.json           de dónde sale cada uno y con qué permiso
    20dic-orgullo.mp4
    20dic-orgullo.palabras.json
  1-lunes/
    pieza.json
    pantallas/v1/           lo escribe el programa
```

Un día suelto es lo mismo, sin `semana.json`. Va en `proyectos/`, nunca dentro de la guía.

## `pieza.json`

Un día corto, entero. Los campos de arriba y de cada parte son los mismos en todas las skills.

```json
{
  "cuenta": "secundaria", "red": "instagram", "formato": "historias", "estilo": "historias",
  "fecha": "2026-12-31", "funcion": "creencias", "version": 1,
  "idea": "Un «sí, sí» de tu cliente es un no.",
  "para_que": "Cambiar una idea que casi todos dan por buena.",
  "mira": "Cuánto se reparten los votos.",
  "cierre": null,
  "partes": [
    { "n": 1, "tipo": "imagen", "funcion": "Que se moje",
      "se_lee": ["Le explicas todo y te dice *«sí, sí»*. ¿Qué te está diciendo?"],
      "se_dice": "", "se_ve": "Pedro con la cabeza ladeada.", "se_mueve": "",
      "a_mano": "Encuesta: «Que sí» y «Que no».",
      "toca": { "que": "encuesta", "opciones": ["Que sí", "Que no"], "x": 140, "y": 1230, "ancho": 800, "alto": 270 },
      "fuente": { "que": "Vídeo «Te han mentido sobre cómo vender», 16 dic", "minuto": "23:22", "cita": "Si te dice un sí, sí, no significa un sí", "permiso": "publico" },
      "diseno": { "fondo": "oscuro", "plantilla": "frase", "cuerpo": "medio", "y": 930,
        "foto": "marca:fotos/camara-duda.webp", "recorte": [0.29, 0, 0.434], "franja": { "y": 0, "alto": 1400, "funde": 640 } } },
    { "n": 2, "tipo": "video", "funcion": "La respuesta",
      "se_lee": [], "se_dice": "", "se_ve": "Pedro hace de vendedor y de cliente.", "se_mueve": "El vídeo original.", "a_mano": "",
      "fuente": { "que": "Vídeo «Te han mentido sobre cómo vender», 16 dic", "minuto": "26:51", "cita": "Y si me dices, «Sí, sí», eso es que no", "permiso": "publico" },
      "diseno": { "tomas": [ { "archivo": "../material/16dic-si-si.mp4", "desde": 8.9, "hasta": 11.5, "x": 0.5,
        "cara": [190, 250, 700, 870], "dice": [[9.0, "Y si me dices «sí, sí»,"], [10.86, "eso es que no."]] } ] } }
  ]
}
```

| Campo | Qué es |
|---|---|
| `se_lee` | Los textos, en el orden de la plantilla. Entre asteriscos va el énfasis de la marca, uno por pantalla |
| `se_dice` | Vacío en un corte: la página lo saca de los subtítulos |
| `toca` | El sitio de la etiqueta de Instagram. Se deja libre, y la página la pinta encima para que se entienda |
| `cifras` | Cada número escrito y de dónde sale: `{"190": "13 dic, 35:38"}`. «Por confirmar» deja el día en espera |
| `dura` | Segundos, en un dibujo que se mueve. Por defecto 5 |
| `portada` | Segundo del vídeo que hace de portada en la página. Sin él, el fotograma 0 |
| `pedro` | Si la puede grabar él: `graba` y `para_cuando` |
| `cierre` | `pide`, `entrega`, `vence`, `confirmado_por`. Solo en `invitacion` y `campana` |
| `espera` | Lo que depende de alguien: `[{"de": "Carlos", "que": "el enlace"}]` |
| `si_falta` | Qué sale si no llega |
| `publicado` | La fecha en que salió esa versión |
| `nota` | En una versión nueva: `quien`, `texto`, `parte`, `sobre_version`, `que_hice` y, si hace falta, `tambien` (`{"3": "por qué"}`) y `quita` (`[4]`) |

## `material/material.json`

Cada archivo que se usa, una vez. **Sin su línea no se monta.**

```json
{
  "20dic-orgullo.mp4": { "que": "Vídeo «Pasar de 0 a $10K/mes», 20 dic", "url": "https://…", "empieza": 1508.8, "quien": "Pedro", "permiso": "publico" },
  "pedro-sabado.jpg": { "que": "WhatsApp de Pedro, 2 ene", "quien": "Pedro", "boca": "sonríe", "cara": [0.4, 0.15, 0.2, 0.3], "mide": [3024, 4032],
    "permiso": "autorizado", "autorizado_por": "Pedro", "fecha": "2027-01-02", "cuentas": ["secundaria"], "hasta": "2027-01-31" }
}
```

`empieza` es el segundo del original en que empieza el trozo: con eso se sabe qué se gastó. Las fotos de la marca (`marca:fotos/…`) ya tienen su ficha en `fotos.json`.

## Preparar un trozo de vídeo

1. **Recortar con margen:** desde 0,8 segundos antes hasta 0,8 después de lo que se va a usar, sin cambiar el tamaño. El original, en 4K si se puede.

   ```bash
   node kit.mjs ffmpeg -ss 1508.8 -to 1527.2 -i original.mp4 -c:v libx264 -crf 20 -preset veryfast -pix_fmt yuv420p -c:a aac -ac 1 material/20dic-orgullo.mp4
   ```

   Un trozo copiado sin volver a codificar (`-c copy`) o bajado de internet por partes puede traer la imagen corrida varios segundos respecto de la voz. Se comprueba mirando la boca.
2. **Escuchar ese mismo archivo ya recortado**, con el transcriptor del kit. Queda como `[{"text", "start", "end"}]`:

   ```bash
   node kit.mjs escuchar material/20dic-orgullo.mp4 material/20dic-orgullo.palabras.json
   ```

3. Si el transcriptor entiende mal una palabra, se corrige a la vista, en la toma: `"oido_mal": {"apaga fuego": "apaga fuegos"}`. Solo después de escucharla.

**Los subtítulos automáticos de YouTube borran los tacos y fallan hasta dos segundos.** Sirven para buscar ideas y minutos, no para escribir lo que se dice.

## `semana.json`

| Campo | Qué es |
|---|---|
| `cuenta`, `titulo`, `resumen`, `desde`, `hasta` | Los datos de la semana |
| `dias` | Solo los que cambian respecto de la marca: `{"miercoles": "invitacion"}`. Con `"nada"`, ese día no sale nada |
| `campana` | `que`, `hasta`, `avisos`, `confirmado_por`, `sustituye_invitacion` |
| `ya_salio` | Rutas a los `usado.json` de otras semanas, o una lista con `que`, `desde`, `hasta`, `fecha` y `cuenta` |
| `cambios`, `preguntas`, `pedido_a_pedro`, `para_otra_semana` | Lo que se lee arriba en la página. Las preguntas, cinco como mucho |

Las transcripciones para cotejar las citas (`--transcripciones`) son archivos `.txt` con una línea por trozo, `25:02  lo que dice`, y un nombre que empieza por la fecha del vídeo: `20-dic-….txt`. Los hace `node kit.mjs escuchar`: `../../comun/fuentes-y-permisos.md`, «Un vídeo, por minutos».

Los nombres que no se pueden escribir no se guardan aquí, y el kit no trae ninguna lista. Si hay dudas con un nombre, se le pregunta a Carlos. Si alguien da una lista, va en un archivo aparte (`--reservados`).
