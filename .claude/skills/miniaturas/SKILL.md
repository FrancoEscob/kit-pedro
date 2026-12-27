---
name: miniaturas
description: Hace la miniatura y el título de un vídeo largo de YouTube de Pedro Buerbaum, hasta tres opciones para comparar, con fotogramas del propio vídeo, y las corrige con las notas del equipo. Úsala con «la miniatura de este vídeo», «dame títulos» o «la cara más grande». No es para portadas de reels, carruseles ni historias.
---

# Miniatura y título

Se miran juntos y en pequeño: en el móvil la miniatura mide lo que un pulgar, con el título debajo. **Cada uno dice una mitad.** Si dicen lo mismo, sobra uno.

Cómo habla Pedro está en `../comun/voz-de-pedro.md`, y sus colores, letras y fotos, en `../marcas/<marca>/marca.md`.

## El título

- Entre 30 y 65 letras. En el móvil se ven unas 50: lo importante, delante.
- **Con las palabras con las que él lo dice en el vídeo.** Suele estar en el primer minuto, cuando promete de qué va, o en su frase más fuerte. Se apunta el minuto.
- Promete solo lo que el vídeo da. Aquí Pedro acepta títulos más fuertes que en un texto, y decide él; inventar, no.
- Tres opciones que empujen por sitios distintos: lo que gana quien mira, lo que está haciendo mal, la frase rara. No la misma con otro orden.
- Sin mayúsculas para gritar, sin emojis, sin «(NO TE LO PIERDAS)».

## La miniatura

- **Una cara, de una a cinco palabras y nada más.** O una cosa que se reconozca de lejos: su papel lleno de rotulador, con la mano encima.
- **La cara, grande:** al menos un tercio del alto, y mejor la mitad. Con una expresión que diga lo que dice el texto. **Ojos abiertos y nunca a media palabra.** Se miran muchos fotogramas antes de elegir.
- **El texto es lo raro del vídeo,** no su tema: «Eres un cabezón» y no «Delegar tu negocio». Suyo, si puede ser.
- Letra gruesa, de una a tres líneas, y que se lea a 168 píxeles de ancho.
- Nada en la esquina de abajo a la derecha: YouTube pone ahí la duración.
- Fuera flechas rojas, círculos, bocas abiertas de asombro, billetes, coches y logos.
- La cara, el cuerpo y la ropa no se retocan. Se puede recortar, encuadrar, oscurecer el fondo y darle un poco más de luz al fotograma entero.
- **Las tres son tres ideas,** no tres tamaños: otra foto y otro texto. Si una es la pizarra, otra es la cara.

## Cómo se hace

`M` es `node kit.mjs miniatura`, desde la carpeta del kit. La carpeta de la pieza:

```
proyectos/mi-video/
  pieza.json
  1.html 2.html 3.html    un dibujo de 1280 × 720 por opción
  img/                    los fotogramas elegidos
```

```json
{
  "marca": "secundaria",
  "titulos": [{ "texto": "La forma más fácil de ganar dinero en 2027", "minuto": "0:09" }],
  "miniaturas": [
    { "n": 1, "texto": "Eres un\ncabezón", "se_ve": "Pedro mira de lado, serio", "foto": "img/1.jpg", "de": "24:06", "cara": [0.42, 0.08, 0.24, 0.52] }
  ]
}
```

- `cara` es dónde queda la cara **en la miniatura terminada**: izquierda, arriba, ancho y alto, de 0 a 1. `null` si no sale ninguna. De ahí se mide el tamaño y que nada la pise: hay que ponerla bien.
- En el dibujo, el texto se pide con `{{texto}}` y no se escribe. Las letras de la marca son `var(--titular)` y `var(--texto)`; para una miniatura va mejor **Archivo**, que se puede apretar: `font-family:Archivo;font-weight:800;font-stretch:75%`.

```html
<img src="img/1.jpg" style="position:absolute;width:1420px;left:-60px;top:-40px">
<div style="position:absolute;inset:0;background:linear-gradient(90deg,rgba(0,0,0,.55),transparent 55%)"></div>
<h1 style="position:absolute;left:64px;bottom:58px;font:800 148px/.9 Archivo;font-stretch:75%;color:#fff">{{texto}}</h1>
```

```bash
M candidatas VIDEO 12 24 proyectos/mi-video/fotos.jpg    # veinticuatro fotogramas, desde el segundo 12, con su segundo
M foto proyectos/mi-video             # pruebas/hoja.jpg: cada una en grande y al tamaño del móvil, con su título
M comprueba proyectos/mi-video
```

## Una nota

Cambia la opción que señala, o el título si es sobre él. Las demás quedan como estaban, y el orden también: la primera es la elegida. «La cara más grande» es acercar o cambiar de fotograma, no solo estirar.

## Antes de entregar

1. Mirando solo la versión pequeña, ¿se lee el texto y se entiende la cara?
2. Título y miniatura juntos, ¿dejan una pregunta? ¿Dicen dos cosas distintas?
3. ¿El vídeo contesta esa pregunta?
4. Entre otras diez miniaturas de negocios, ¿se sabe que es él?
