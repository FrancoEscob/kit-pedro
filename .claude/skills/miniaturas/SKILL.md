---
name: miniaturas
description: Hace la miniatura y el título de un vídeo largo de YouTube de Pedro Buerbaum, con varias opciones para comparar, y las corrige con las notas del equipo. No es para portadas de reels, carruseles ni historias.
---

# Miniatura y título

Alguien baja con el pulgar por una lista de vídeos. Ve la miniatura del tamaño de una caja de cerillas y el título debajo, y en medio segundo decide. **Los dos se leen como una sola frase partida en dos,** así que si dicen lo mismo has perdido la mitad del sitio.

| Título | En la miniatura | Qué pasa al juntarlos |
|---|---|---|
| Por qué tu empresa se para si faltas tú | «Eres un cabezón», y el monigote de la cabeza enorme | El título explica; la miniatura insulta, y quieres saber por qué |
| 400 € por 20 minutos: por qué el cerrajero tiene razón | Pedro, tranquilísimo. «Es barato» | Una cifra que escuece y alguien que te lleva la contraria |
| Prefiero al comercial que vende menos | Su papel, con 100 y 190 rodeados | Hay una cuenta que no entiendes todavía |

Cómo habla Pedro está en `../comun/voz-de-pedro.md`. Sus colores, letras y fotos, en `../marcas/<marca>/marca.md`.

## Encontrarla

**Busca lo raro de esa idea.** El tema ya lo tienen otros mil. Lo que no tiene nadie es lo que dijo Pedro que te hizo parar: el insulto, la cuenta que no cuadra, la escena absurda. Suele estar en una frase suya, y esa frase casi siempre gana a la que escribirías tú.

**Busca el momento, no la pose.** Pasa muchos fotogramas y quédate con el que cuenta algo aunque quites el texto: la cara con la que imita al empresario, el dedo encima de la cifra, la mano a medio dibujar. Un gesto a media palabra o con los ojos a medio cerrar parece un error.

**Las opciones se distinguen de lejos.** Sirven para elegir por dónde entrar: por lo que ganas, por lo que estás haciendo mal, por lo que no te cuadra. La misma foto con otra frase es una sola opción.

**Promete fuerte y que el vídeo lo cumpla.** Pedro acepta en YouTube títulos más duros que en un texto. Lo que no hace es prometer algo que luego no está, ni enseñar como un caso real una cuenta de ejemplo.

## Que funcione en pequeño

- Mírala al tamaño del teléfono antes que en grande. Si hay que esforzarse para leerla o para entender la cara, sobra algo.
- El título se corta en el teléfono hacia las 50 letras: lo que engancha va delante.
- YouTube tapa la esquina de abajo a la derecha con la duración.
- La cara de Pedro es la suya: no se genera ni se retoca. Encuadrar, recortarlo del fondo, cambiar o apagar lo de detrás y corregir la luz, sí.

## Cómo se hace

`M` es `node kit.mjs miniatura`, desde la carpeta del kit. La carpeta de la pieza, dentro de `proyectos/`:

```
miniaturas/
  pieza.json
  1.html 2.html …    un dibujo de 1280 × 720 por opción
  img/               las imágenes que usan
```

```json
{
  "marca": "secundaria",
  "titulos": [{ "texto": "Por qué tu empresa se para si faltas tú" }],
  "miniaturas": [
    { "n": 1, "texto": "Eres un\ncabezón", "se_ve": "Pedro señala el monigote", "foto": "img/1.jpg", "de": "24:06" }
  ]
}
```

`de` es de qué minuto del vídeo sale la foto, o «marca» si es de las suyas.

El dibujo es HTML y admite lo que se te ocurra. El texto se pide con `{{texto}}`, para que una corrección cambie las palabras sin tocar el dibujo. Las letras de la marca son `var(--titular)` y `var(--texto)`; `Archivo` se puede apretar y llena bien un hueco estrecho. Para un fondo o un objeto que no está en el vídeo, `node kit.mjs imagen` lo genera si hay clave de Gemini. Un ejemplo de por dónde empezar:

```html
<img src="img/1.jpg" style="position:absolute;width:1420px;left:-60px;top:-40px">
<div style="position:absolute;inset:0;background:linear-gradient(90deg,rgba(0,0,0,.55),transparent 55%)"></div>
<h1 style="position:absolute;left:64px;bottom:58px;font:800 148px/.9 Archivo;font-stretch:75%;color:#fff">{{texto}}</h1>
```

```bash
M candidatas VIDEO 12 24 fotos.jpg    # veinticuatro fotogramas desde el segundo 12, con su segundo
M foto miniaturas                     # pruebas/hoja.jpg: cada una en grande y al tamaño del teléfono, con su título
```
