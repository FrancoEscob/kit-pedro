# Plantilla de ESTILO.md

La cabecera lleva los valores que se copian tal cual a la plantilla (colores, letras, medidas). El cuerpo lleva las reglas. Las medidas van en px de una lámina de 1080 × 1350. Este ejemplo es de un estilo creado desde cero: todo es decisión y nada está medido.

```markdown
---
version: 1
name: Taller Norte · Paso a paso
tipo: carrusel
formato: 1080x1350
laminas: [5, 7]
marca: ../MARCA.md
colores: {fondo: "#F5F0E6", tinta: "#1B1B1B", acento: "#C8441F"}
letras:
  titular: {familia: "Fraunces", archivo: recursos/fraunces.woff2, px: 96, caja: normal, interlineado: 1.0}
  titulo: {familia: "Fraunces", archivo: recursos/fraunces.woff2, px: 60, caja: normal, interlineado: 1.05}
  cuerpo: {familia: "Inter", archivo: recursos/inter.woff2, px: 36, interlineado: 1.35}
  pie: {familia: "Inter", archivo: recursos/inter.woff2, px: 24}
margenes: {lados: 72, arriba: 72, abajo: 96}
logo: {archivo: recursos/logo.svg, alto: 40, donde: "arriba a la izquierda, solo en portada y cierre"}
medido: []
estimado: []
---
## Intención
Que alguien que nunca hizo el arreglo sienta que puede hacerlo esta tarde. Para procesos de 3 a 5 pasos. Evitar en opiniones y noticias.

## Firma
- Fondo crema liso en todas las láminas. Una sola foto por lámina, en una caja de 936 × 620 con esquinas rectas, pegada al margen de arriba. [decisión]
- El texto va debajo de la foto, alineado a la izquierda, en dos niveles: título y cuerpo. Nunca sobre la foto. [decisión]
- El número del paso va en `acento`, del tamaño del título, delante del título. [decisión]
- Logo solo en portada y cierre. [decisión]

## Gramática
### La portada
- **Función:** que se vea el resultado terminado y cuánto cuesta llegar.
- **Cuándo entra:** siempre, lámina 1.
- **Se mantiene:** foto del resultado a sangre en los dos tercios de arriba, titular de hasta 7 palabras debajo, una línea de cuerpo con el tiempo o el número de pasos.
- **Formas vistas:** propuestas, sin referencias: el objeto arreglado en uso («Una silla que ya no cojea, en 20 minutos») y el antes y el después partidos por la mitad.
- **Por qué:** quien desliza quiere saber si le compensa antes de leer los pasos.
- **En un tema nuevo:** busca la foto donde el resultado se entiende sin leer. Si no existe, el antes y el después.

### La secuencia
- **Función:** que cada lámina deje hecho un paso.
- **Cuándo entra:** láminas 2 a la penúltima, un paso por lámina.
- **Se mantiene:** foto del paso con las manos trabajando, número, título que es una orden («Lija las patas») y hasta 25 palabras de cuerpo.
- **Formas vistas:** propuestas: paso con herramienta a la vista y paso con detalle ampliado cuando el gesto es chico.
- **Por qué:** la foto dice el cómo y el texto dice lo que la foto no puede: cuánto, con qué, hasta cuándo.
- **En un tema nuevo:** si un paso no se puede fotografiar, únelo al anterior. Con más de 5 pasos, agrupa.

### El cierre
- **Función:** cerrar la promesa de la portada.
- **Cuándo entra:** última lámina.
- **Se mantiene:** la foto del resultado otra vez, más cerca, y una sola acción.
- **Formas vistas:** propuestas: «Guárdalo para el sábado» y «¿Qué arreglamos la semana que viene?».
- **Por qué:** quien llegó al final quiere confirmar que era así de fácil.
- **En un tema nuevo:** pide la acción que tiene sentido justo después de leer.

## Anécdotas
Ninguna: estilo creado desde cero.

## Imágenes
- **Qué son:** fotos reales del taller, hechas para cada pieza. [decisión]
- **Dirección:** luz de ventana lateral, mesa de madera clara, manos sin joyas, encuadre desde arriba o a 45 grados, sin flash.
- **De dónde salen:** las hace el taller con el teléfono. Sin generador de imágenes. Cada una se anota en `recursos/LICENCIAS-imagenes.md`.
- **Nunca:** caras, marcas de herramientas a la vista, fotos de banco.

## Cómo decidir
Escribe la idea en una frase. Cuenta los pasos: de 3 a 5, un paso por lámina. Si falta la foto de un paso, pídela antes de escribir. El estilo exige una foto real por lámina; sin fotos no se usa este estilo.

## Evidencia
Piezas estudiadas: 0. Estilo creado desde cero; todo es decisión de quien lo creó.
```

## Reglas de la ficha

- **Cada línea de la firma y de las imágenes lleva su origen:** `[visto en 5 de 6]`, `[medido]`, `[estimado]`, `[de MARCA.md]` o `[decisión]`.
- **Las medidas son de una lámina de 1080 px de ancho.** Si las referencias vienen más grandes, convierte: medida × 1080 ÷ ancho de la imagen.
- **`marca: ../MARCA.md`** apunta a la base de la marca, una carpeta más arriba. Lo que esté ahí (letra, color, logo, imagen, tono, prohibiciones) no se repite en la ficha: se cita con `[de MARCA.md]`. Si la ficha y la base se contradicen, manda la base.
- **Letras:** el archivo va en `recursos/`. Si es una letra de pago, tiene que ser la licencia de la marca. Con una cuenta ajena, la letra es la de la marca que publica. Si no tiene, una libre que cumpla la misma función, sin buscar la más parecida: `[decisión: titulares cortos que pesen; se eligió X, libre]`.
- **`laminas`** es el rango visto, no una orden. Si conviene otro número, dilo en `## Cómo decidir`.
- **`provisional: true`** cuando el aspecto sale de menos de cinco piezas independientes. Di en `## Evidencia` qué falta para confirmarlo.
- **Un tamaño puede ser un rango** (`px: [224, 268]`) si se ajusta a la frase. **Varios fondos** van en lista (`fondos: ["#D63A4A", "#1E6B4A"]`) con su orden en la firma. **Sin logo:** `logo: {archivo: ninguno, donde: "el nombre escrito, arriba a la izquierda"}`.
- **Materiales:** si el estilo usa papel rasgado, trama, recortes u otro material hecho en la plantilla, nómbralo en la firma con la clase o el archivo que lo hace.
- **En `medido` y `estimado`** van las rutas de la cabecera que mediste o estimaste (`letras.cuerpo.px`, `margenes.lados`).
- **Sin claves, rutas de tu máquina ni código.**
- La ficha se entiende sin haber visto las referencias: nada de «como en el carrusel de la referencia».
