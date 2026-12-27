# La hoja de estilo

Es para enseñar el estilo a quien no va a leer la ficha: la persona, su equipo o un cliente, en el teléfono. Hazla solo si la piden. Escribe `hoja.html` al lado de la ficha y saca la imagen con `node herramientas/hoja.mjs estilos/propios/<estilo>/hoja.html`.

- **Hecha con el estilo.** Fondo, colores y letras de la ficha, y las muestras en su formato, vertical u horizontal.
- **Se dibuja, no se describe.** Cada rasgo va como una muestra hecha con las piezas de verdad, en HTML y SVG, con su letra, su tamaño relativo y su sitio respecto de la persona. Marca cada muestra con `data-muestra`: dentro, la letra guarda su proporción aunque quede chica. Debajo, una frase corta que sí se lee.
- **Para un teléfono.** 720 px de ancho y letra de 18 px o más fuera de las muestras. Cuanto más larga, más chica llega la letra por WhatsApp: manda el aviso de la herramienta. Si no cabe, recorta primero el alto de las muestras y después el texto. Unas 13 muestras en dos columnas entran.
- **Con palabras de todos los días.** Sin «firma», «gramática», «anécdota» ni nombres de campos.
- **Sin inventar.** «Cómo quedó» lleva fotogramas de tu prueba. Si no la hay, la hoja lo dice. No le hagas decir a una persona real lo que no dijo.
- **Fotogramas ajenos,** dos o tres, chicos y con el nombre del autor. Si se va a repartir, haz una copia sin ellos. Si la referencia enseña víctimas o menores, describe la forma y no los muestres.
- **Sin conexión.** Letras e imágenes guardadas en `hoja/`, al lado, o en el `kit/` de su marca. Solo HTML y CSS: la herramienta no carga nada de fuera ni ejecuta scripts.

Lleva, en este orden: qué es y de cuántas piezas sale, dos o tres referencias, lo que va siempre igual, lo que cambia con cada idea, lo que no se copia, cómo quedó y dónde usarlo y dónde no.

Abre `hoja.jpg` y mírala entera antes de entregarla.
