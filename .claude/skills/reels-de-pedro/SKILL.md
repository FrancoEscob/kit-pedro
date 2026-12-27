---
name: reels-de-pedro
description: Edita y corrige reels de Pedro Buerbaum para sus dos cuentas de Instagram, con sus nueve estilos. Elige el tramo, corta la voz, monta, comprueba que nada le tape la cara y deja el clip listo. Úsala con «edita este vídeo con el estilo tarjeta sobre negro», «saca un reel de este vídeo de Pedro», «ponle otro estilo» o una nota sobre un reel suyo («la palabra tapa el micro»). Para vídeos que no son de Pedro, va la guía `edicion`; para carruseles e historias, las suyas.
---

# Reels de Pedro

Un reel es una carpeta en `proyectos/`: los trozos del vídeo, un archivo con los datos del clip y `salida/clip.mp4`. Casi todos los estilos tienen un programa que lo monta: tú decides qué se dice, dónde se corta y qué se destaca.

**Lee, en este orden:** `referencias/reglas.md`, que vale para todos; la ficha del estilo, en `estilos/propios/<estilo>/FRAME.md`; y `../comun/fuentes-y-permisos.md`. Si no coinciden, manda la ficha del estilo en lo que ella misma dice que cambia, y las reglas en lo demás.

Todo se ejecuta desde la carpeta del kit, con `node kit.mjs …`.

## Lo que manda

1. **El permiso va primero.** Un vídeo público suyo se puede usar. Una reunión, un directo privado o una mentoría, no, hasta que Pedro diga que sí a ese trozo.
2. **Nada toca la cara,** ni un texto ni un dibujo, en ningún fotograma. La excepción es Remate en negro, y lo dice su ficha.
3. **No se inventa.** Cortar y ordenar, sí. Juntar palabras para que diga otra cosa, voz falsa, cambiar la velocidad o retocarle la cara, no.
4. **No se censura.** Los tacos van como los dice, en la voz y en el texto.
5. **La edición no se nota.** Si alguien ve el recurso antes que la idea, sobra.
6. **Nada se publica desde aquí.** Lo revisa Carlos.

## 1. Qué hace falta saber

- **El vídeo.** El archivo original, en 4K si existe. Si solo hay un enlace, se pregunta antes de bajarlo.
- **La cuenta.** Secundaria (`@pedrobuerbaum.business`) o principal (`@pedrobuerbaum`). Si no lo dicen, se pregunta.
- **El tramo.** Si no lo dicen, se saca su transcripción por minutos (`node kit.mjs escuchar VIDEO proyectos/mi-clip/transcripciones/20-dic-titulo.txt`), se lee entera y se proponen tres, con su minuto y su primera frase. Se elige antes de montar.
- **El estilo.** Si lo nombran, es ese. Si no, se elige con la tabla y se dice en una línea por qué.
- **Si lleva a un vídeo largo,** qué palabra se comenta y qué vídeo se manda. Con «Clase a tres cámaras» se pregunta siempre; con los demás, si piden la tarjeta. Sin las dos respuestas no hay tarjeta. No se inventa ni se deja la del ejemplo, «PERFIL»: a esa palabra no contesta nadie.

## 2. El estilo

| Estilo | Carpeta | Cuenta | Cuándo |
|---|---|---|---|
| **Pulso** | `pulso` | Secundaria | Con mucho gesto, en primer plano o de pizarra. Se monta a mano |
| **Título fijo y vídeo en medio** | `clipping` | Secundaria | Casi cualquier idea que quepa en un título de dos líneas. El más rápido |
| **Palabra dorada detrás** | `palabra-dorada` | Secundaria | Plano medio, y una idea que se remata con una palabra |
| **Clase a tres cámaras** | `tres-camaras` | Secundaria | Un paso, un perfil o un concepto que Pedro escribe en el papel mientras lo cuenta, con dos o tres cámaras. Es el que Pedro quiere seguir |
| **Tarjeta vertical sobre negro** | `tarjeta-vertical` | Secundaria | Una opinión en plano medio, con algo que se niega |
| **Remate en negro** | `remate-en-negro` | Secundaria | Una frase seria de 8 a 14 segundos, con pausa antes del final |
| **Estudio con cursiva** | `estudio-cursiva` | Principal | Una reflexión mirando a cámara, casi sin cortes |
| **Tarjeta sobre negro** | `tarjeta-sobre-negro` | Principal | Una reflexión de un tirón, con un lado del plano libre |
| **Mentoría tapada** | `mentoria` | Secundaria | **No se puede hacer todavía:** falta el programa que tapa al alumno |

Antes de elegir se mira el tramo entero: cuánto es a cámara y cuánto pizarra, si el plano es medio o cerrado, y qué se explica. **Que uno sea más fácil no es un motivo.** Si piden uno que no va con ese tramo, se dice por qué y se ofrece otro; si insisten, se hace.

Solo Pulso está en uso. Los demás están a prueba: se dice al entregar.

## 3. Preparar

```bash
node kit.mjs preparar VIDEO 16:57-17:32 --en proyectos/mi-clip       # se pueden pedir varios trozos
node kit.mjs cara proyectos/mi-clip/vista-1.mp4                      # dónde está la cara en cada toma y qué recorte le deja sitio al texto
```

`preparar` deja cada trozo con dos segundos de más en cada punta (`fuente-1.mp4`), una copia pequeña para mirar (`vista-1.mp4`), la voz sola (`voz-1.wav`) y las palabras con su segundo (`palabras-1.json`).

Luego se escribe `PROYECTO.md` en la carpeta: qué se pidió, de qué vídeo y minuto sale, el estilo y por qué, y lo que quede pendiente. Con eso se puede seguir otro día.

**Las palabras hay que comprobarlas.** El programa que escucha se equivoca alguna vez, y los tiempos se corren hasta medio segundo. En las frases que importan se escucha con los dos que trae el kit, y se mira dónde no coinciden:

```bash
node kit.mjs escuchar proyectos/mi-clip/voz-1.wav --contraste
```

Lo que siga sin quedar claro se apunta con su segundo, para que lo escuche una persona. No se elige una palabra porque quede mejor.

## 4. Cortar la voz

- Se empieza y se acaba en frase completa, y se corta en un silencio.
- Fuera las pausas largas y los tropiezos. Nunca una palabra que cambie el sentido.
- **Que ningún corte se coma una sílaba.** Una f, una s o una t parecen silencio. Antes de poner la música se mide:

```bash
node kit.mjs voz bordes --fuente proyectos/mi-clip/voz-1.wav --tramos 2.10-9.70,10.40-18.2 --palabras proyectos/mi-clip/palabras-1.json --salida proyectos/mi-clip/voz-v1
```

Deja una imagen de cada corte dudoso. Se abre: si lo que suena fuera es de la palabra que queda, se mueve el corte y se mide otra vez.

## 5. Montar

**Si el estilo tiene programa,** se copia su archivo de `base/ejemplo/` a la carpeta del clip, se cambian los datos y se monta. Qué lleva cada archivo está en la ficha, en «Cómo se monta».

```bash
node kit.mjs estilo tarjeta-sobre-negro proyectos/mi-clip
```

Deja en `salida/` el clip y sus capas: el vídeo sin nada encima, los textos y, si los hay, los dibujos. Al final comprueba la cara. Las líneas que empiezan por `W0000` o `INFO` son ruido de una librería: no son errores. Si algo la toca, dice en qué segundo y deja el peor fotograma en `control-cara.jpg`: se corrigen los datos y se repite hasta que diga `BIEN`.

**El rótulo de una serie («Paso 3/11») y la tarjeta que lleva a un vídeo largo** nacen de «Clase a tres cámaras» y sirven con todos menos «Remate en negro». Van en `serie-y-cierre.json`, en la carpeta del clip, y se ponen solos al montar; qué lleva está al final de la ficha de ese estilo. El rótulo, solo si Pedro cuenta una serie de verdad. En «Título fijo», la tarjeta sustituye al recuadro final: nunca los dos.

**Si no lo tiene** (Pulso), se monta por capas: `referencias/a-mano.md`.

## 6. Mirarlo

El programa mide la cara. No ve si la idea se entiende. Se sacan fotogramas y se abren:

```bash
node kit.mjs ffmpeg -i proyectos/mi-clip/salida/clip.mp4 -vf "fps=2,scale=270:-2,tile=8x4" proyectos/mi-clip/salida/hoja-%02d.jpg
```

- El primer fotograma, en grande: Pedro con los ojos abiertos, sin negro y sin medio movimiento.
- El último: la frase entera, y la idea cerrada.
- Los dos lados de cada corte.
- Cada palabra grande, tarjeta o dibujo.
- Al lado de la muestra del estilo, que está en `galeria/`. Si no se parece, algo está mal.

## 7. Entregar

La ruta del clip y cuatro líneas: de qué va, qué estilo lleva y por qué, qué segundos tiene que escuchar alguien y qué queda por confirmar. Y el texto para debajo del vídeo: dos o tres frases con las palabras de Pedro, sin emojis y sin prometer dinero.

**Tú no oyes el vídeo.** Dilo siempre: el clip hay que escucharlo antes de publicarlo.

## Una nota

1. Se busca qué falla y en qué segundo. Si no lo dicen, se pregunta.
2. **Se cambia lo que dice la nota y nada más.** Lo demás se queda igual, también el estilo.
3. Se guarda la versión anterior: `salida/` pasa a llamarse `salida-v1/` antes de volver a montar.
4. Se cambian los datos y se monta otra vez. Después se mira ese segundo, no solo el resultado del programa.
5. Se contesta en una frase qué ha cambiado. Si choca con una regla, se dice con cuál.

«Ponlo en otro estilo» no es una corrección: se monta de nuevo, en otra carpeta, y se enseñan los dos.

Una nota que valga para siempre se apunta como dice `../comun/notas-y-reglas.md`.
