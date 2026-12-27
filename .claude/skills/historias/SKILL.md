---
name: historias
description: Hace historias de Instagram para las cuentas que tienen carpeta en `marcas/` (la secundaria y la principal de Pedro Buerbaum, Escala y las que se sumen) y las corrige pantalla a pantalla. Elige la idea, corta el vídeo, escribe, monta, comprueba y deja un archivo por pantalla a 1080 × 1920 y una página para mirarlas en el móvil. Úsala con «hazme las historias de esta semana», «una para mañana», «Pedro mandó esto, súbelo», «un lanzamiento», «cambia esta pantalla», «esto ya se publicó y está mal» o una nota de Carlos, Miguel o Pedro sobre una historia. No es para carruseles, reels ni miniaturas.
---

# Historias

Una historia es una pantalla. Una secuencia son las pantallas de un día que cuentan una sola idea. Cada día es una carpeta con su `pieza.json`; los programas lo montan y lo comprueban.

**Esta guía vale para todas las cuentas. Lo propio de cada una está en `../marcas/<cuenta>/`: `marca.md` e `historias.md`. Si no coinciden, manda la marca.** Una cuenta sin `historias.md` no se hace con la de otra.

## Lo que manda

1. **El permiso va primero.** Antes de dibujar, también al corregir: ¿se puede usar esto, en esta cuenta y ese día?
2. **Nada inventado en boca de nadie.** El subtítulo dice lo que se oye, palabra por palabra, con sus tacos. Cada cifra tiene su minuto.
3. **Antes un corte de la persona que un texto que la imita.** Lo escrito conserva algo vivo de ese minuto: la escena, el verbo, el contraste.
4. **Una idea por día y una frase por pantalla.** El primer fotograma ya se entiende quieto.
5. **Que se pueda tocar.** En una semana, tres días o más con encuesta, cuestionario o caja de preguntas. La respuesta llega en la pantalla siguiente.
6. **Se vende lo que diga la marca, y ni una más.** Un aviso de campaña también cuenta.
7. **Una nota cambia lo que dice la nota.**
8. **Nada se publica desde aquí.** Carlos revisa y Pedro aprueba.

## Primero, qué te han pedido

Abre `referencias/pedidos.md` y busca el pedido: qué preguntar, qué hacer y dónde parar. Hacen falta cuatro datos:

| Dato | Si no está |
|---|---|
| **Cuenta** y **fecha** | Se preguntan. No se da por hecho que es la secundaria |
| **Material**: vídeos, con quién lo mandó y para qué cuenta | Sin material no hay historias |
| **Qué se pide**, a dónde lleva, quién contesta y quién lo confirmó | Ese día queda en espera, con lo que sale en su lugar |
| **Qué salió ya** en esa cuenta | Se hace, y la página dice que no se comprobó |

Se pregunta todo junto y una sola vez, y solo lo que cambia el resultado.

## Los pasos

**1. Leer** `../comun/fuentes-y-permisos.md`, `../comun/voz-de-pedro.md` si habla él, la carpeta de la marca, las reglas vivas de `../comun/notas-y-reglas.md` y las transcripciones enteras.

**2. Repartir los días** con los de `historias.md` y el calendario delante: festivos, vísperas, campañas y si ese día alguien contesta.

**3. Elegir la idea** con `referencias/secuencias.md`. Se busca dónde la persona imita a alguien, hace una cuenta, dibuja, lleva la contraria o se ríe de sí misma. Ni el mismo ejemplo dos días seguidos ni el mismo trozo dos veces en la semana.

**4. Cortar.** `referencias/formato.md` explica cómo se prepara un trozo. `historias voz` enseña las palabras y los silencios: **se corta en un silencio.**

```bash
node kit.mjs historias voz proyectos/mi-semana/material/20dic-orgullo.mp4              # palabras y silencios
node kit.mjs historias voz proyectos/mi-semana/material/20dic-orgullo.mp4 0.62 17.5    # cómo queda ese corte
```

**5. Escribir `pieza.json`**, uno por día. Primero las frases seguidas, en voz alta. Si solas no cuentan la idea, no se diseña. `referencias/diseno.md` tiene las plantillas.

**6. Montar y comprobar.** Los programas se ejecutan desde la carpeta del kit, y la semana va en `proyectos/`.

```bash
node kit.mjs historias armar proyectos/mi-semana
node kit.mjs historias comprobar proyectos/mi-semana --transcripciones CARPETA
```

`FRENA` se arregla. `ESPERA` depende de una persona. `MIRAR` lo decide quien mira.

**7. Mirar y escuchar.** `pantallas/vN/mirar.jpg` tiene todas las pantallas de un día; la primera columna es el fotograma 0. Después, cada una en grande y cada corte con sonido:

- ¿Se entiende sin haber visto el vídeo de YouTube y sin sonido?
- Si tapas el nombre, ¿podría ser de otra cuenta?
- ¿El dibujo enseña lo que dice el texto? ¿Hay algún monigote, silueta o adorno que sobre?
- ¿Sale bien en el fotograma 0, con los ojos abiertos? ¿Asoma un cartel de YouTube?
- ¿Empieza y acaba en frase completa?

**8. Entregar `ver.html`.** Lleva las pantallas dentro: se manda como un archivo y se abre en el móvil. Con ella, tres líneas: qué está listo, qué espera y a quién, y qué no se comprobó.

## Una nota sobre una pantalla

1. Se busca qué falla. «No se entiende» suele ser una palabra del oficio o una frase sin nadie que haga algo. Se vuelve a ese minuto del vídeo.
2. Se cambia **esa parte**, se sube `version` y se escribe `nota`: `quien`, `texto`, `parte`, `sobre_version` y `que_hice`.
3. Se monta y se comprueba. Lo que no cambió se copia byte por byte. Si se toca otra o se quita una, se explica en `nota.tambien` o `nota.quita`; si no, frena.

Una nota no se vuelve regla sola: `../comun/notas-y-reglas.md`.

## Qué hay aquí

| Dónde | Qué |
|---|---|
| `referencias/pedidos.md` | Un camino para cada pedido de todos los días |
| `referencias/secuencias.md` | Cómo se monta cada función, y las que se tocan |
| `referencias/formato.md` | Los archivos: `pieza.json`, material y semana, con un ejemplo corto |
| `referencias/diseno.md` | Plantillas, cortes de vídeo y dibujos propios |
| `referencias/instagram.md` | Medidas y qué se pone a mano |
| `ejemplo-semana/`, `ejemplo-escala/` | Una semana de la secundaria con una corrección, y un día de Escala |

No hace falta instalar nada aparte del kit. Una semana tarda unos dos minutos.
