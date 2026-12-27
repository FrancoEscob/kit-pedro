# Biblioteca

Todo está ya hecho y sin fondo. Se ve de un vistazo en `indice.jpg`. En el dibujo se llama con `{{bib}}/…`.

## Objetos en 3D, `objetos/`

Los hizo Miguel en Blender. Van en un lienzo de 1080 × 1350, con su sombra aparte, y se ponen con `<div data-obj="llave"></div>`. Encajan entre sí sin mover nada: la etiqueta de la derecha cuelga del casquillo y la de la izquierda, de la llave. **Los papeles y etiquetas están en blanco:** lo escrito va dentro del `div`, desde `pieza.json`.

| Nombre | Qué es | Sirve para | Dónde escribir (x, y, ancho) |
|---|---|---|---|
| `bombilla` y `bombilla-on` | Bombilla colgada, apagada y encendida. La segunda va encima, con `data-sin-sombra` | Un servicio, algo que se funde o se enciende | |
| `casquillo` | Portalámparas vacío | Lo que falta, lo que no se compra | |
| `llave` | Llave antigua dorada | Abrir, resolver, dar acceso | |
| `etiqueta-derecha` | Etiqueta con el cordel a la derecha | Dueño, precio | 128, 640, 360 |
| `etiqueta-izquierda` | Etiqueta con el cordel a la izquierda | Precio | 638, 740, 300 |
| `etiqueta-colgada` | Etiqueta en un clavo, vertical | Comparar varios precios en fila | 385, 740, 310 |
| `hoja` | Hoja con pinza | Una oferta floja, un encargo suelto | 388, 540, 320 |
| `taco` | Varias hojas con pinza grande | La oferta entera, un informe | 318, 470, 476 |
| `papel` y `papel-pequeno` | Papel con chincheta dorada | Contrato, presupuesto, nota | 240, 420, 600 y 320, 500, 370 |
| `tique` | Tique estrecho | Una cuenta, un total | 350, 460, 360 |
| `cartel-rojo` | Calendario de pared con cabecera roja | Una fecha, un día | 230, 640, 570 |

Para cambiarles el tamaño, van dentro de un `<div class="esc">` con `transform:scale()`: así cuelgan bien. Hay cinco en `../../marcas/secundaria/estilos/casquillo/modelo/`.

## Lo que es de una marca

El cristal, los iconos y el logo de Escala están en `../../marcas/escala/recursos/` y `logo/`. Las fotos de Pedro, en `../../marcas/secundaria/fotos/`, con `fotos.json`: quién sale, con qué cara, de qué minuto y con qué permiso. En el dibujo se llaman con `data-foto` o `{{marca}}/…`.

## Lo demás

- **`imprenta/`:** `telefono` y `auricular` (van uno encima del otro, a la misma medida) y `moneda`, a dos tintas. Para el estilo Eco.
- **`anuncios/`:** siete anuncios inventados y difuminados, para hablar de anuncios sin enseñar los de nadie.
- **`texturas/`:** `pared-azul`, `grano` y `tinta`.

## Cómo sumar algo

Un `.webp` sin fondo, a 1080 × 1350 si es un objeto, en su carpeta, con una fila en esta tabla y de dónde salió. Un objeto con texto pintado no entra: no se podría corregir.

## De dónde sale

Los objetos, la imprenta y los anuncios vienen de los carruseles de Miguel. Los papeles se dejaron en blanco el 26 de diciembre de 2026, tapando solo la tinta.
