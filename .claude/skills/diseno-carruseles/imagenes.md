# Imágenes para un carrusel

En un carrusel hay dos capas. Abajo, la imagen: una foto, un fondo, una textura, un collage. Arriba, lo que se lee: textos y logo. **Lo que se lee va siempre en HTML**, con la letra de la marca y su logo original. A un generador de imágenes no se le pide texto, logos ni cifras.

## De dónde salen: decídelo al empezar

Generar imágenes depende de lo que incluya la cuenta de cada persona. Mira qué hay antes de diseñar, díselo a la persona y elige las láminas según eso. Un estilo pensado para imágenes generadas no se puede hacer a mitad de camino con otra cosa.

| Hay | Cómo se trabaja |
| --- | --- |
| Fotos de la persona o de la marca | Es el mejor camino y el único para lo que la marca afirma que existe. Pide las que hagan falta en un solo mensaje. |
| Solo fotos con licencia libre | Sirven para ambiente y detalle. Elige pocas, del mismo autor o que ya se parezcan, e iguálalas (ver «Fotos reales»). |
| Ninguna foto que sirva | Láminas de color liso con la letra, y materiales hechos en la plantilla con HTML y SVG: tramas, formas, un dibujo del kit de marca. Muchos estilos de carrusel son así. |
| Un generador de imágenes ya pagado y a mano | Además de lo anterior, para ambiente, fondos y materiales (ver «Si hay generador»). |

No instales, contrates ni pidas claves para generar. Si la persona quiere sumar un generador, la guía `recursos` dice cómo comparar costos y pedir permiso.

## Cuándo real y cuándo generada

Pregúntate qué va a creer quien mira.

| La imagen… | Usa |
| --- | --- |
| muestra algo que la marca afirma que existe: su producto, su local, su obra, un resultado, una captura, la cara de alguien | **Foto real** de la marca. Si no la hay, pídela o cambia la lámina. |
| lleva el nombre de un lugar real | **Foto real** de ese lugar, propia o con licencia. |
| es un render de algo que todavía no existe | El **render de la marca**, rotulado «Render ilustrativo». |
| da ambiente o detalle: luz, vegetación, materiales, un paisaje cualquiera sin nombre | Foto con licencia, o generada si hay generador. |
| es fondo, textura o material: papel, piedra, tela, cinta, un collage | Hecho en la plantilla, una textura con licencia, o generado. |

## Lo que nunca se genera

- **Personas reales,** ni un parecido. Manos o una figura anónima de espaldas valen si el estilo las usa.
- **Texto, logos, cifras, sellos y marcas de terceros** dentro de la imagen.
- **Las imágenes de la cuenta de referencia** no se pasan como guía: se describe el trato con palabras.

**Si la marca vende lugares o cosas concretas** (una inmobiliaria, un hotel, una tienda), una imagen generada nunca lleva el nombre de un lugar real ni se presenta como un proyecto, un edificio, un producto o una vista que alguien pueda comprar. Si la lámina nombra un sitio, va foto real con licencia. Las generadas quedan para ambiente y detalle.

Lee `## Imagen` y `## Prohibido` de `MARCA.md`: la marca puede pedir más.

**El rótulo «Imagen ilustrativa» es opcional.** Va solo si la persona lo pide o si está en las reglas de la marca (`MARCA.md`). No lo añadas por tu cuenta ni insistas. La plantilla lo trae apagado. Qué imágenes son generadas queda siempre anotado en `fuentes.md`.

## Fotos reales: de dónde salen y cuánto se pueden tocar

- **De la marca,** primero, sin texto pegado.
- **Comprueba que sea una foto y no un render** antes de presentarla como algo que existe. Mira de dónde viene: quién la hizo, cómo se llama el archivo y cómo la nombra la propia marca en su web («render», «ilustrativo»). Delatan un render el tamaño redondo de un generador, las superficies sin desgaste y la gente borrosa o repetida. Si no lo puedes comprobar, pregunta; mientras tanto se trata como render y se rotula.
- **Con licencia libre,** si no hay: Wikimedia Commons, colecciones abiertas de museos, Unsplash y Pexels con sus licencias. Lee la licencia de cada foto para el uso previsto, como pide la guía `recursos`. Lo más cómodo es dominio público, CC0 o CC BY con su crédito. CC BY-SA obliga a compartir la lámina con la misma licencia, y las NC y ND no sirven para un negocio ni para recortarlas.
- **Cómo buscar en Commons:** `https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrsearch=PALABRAS%20filetype:bitmap&gsrnamespace=6&gsrlimit=20&prop=imageinfo&iiprop=url|size|extmetadata&iiurlwidth=1600&format=json` devuelve de cada foto el tamaño, el autor, la licencia y una copia de 1600 px. Busca en inglés, pocas consultas y con pausa entre ellas: si responde que está ocupado o da 429, espera un minuto. Si sigue igual, recorre una categoría (`generator=categorymembers&gcmtitle=Category:Houseplants&gcmtype=file`) o busca en Openverse (`https://api.openverse.org/v1/images/?q=PALABRAS&license=cc0,pdm,by`). No te saltes un control antibots. Baja solo las que vas a mirar.
- **Iguala la serie:** fotos de varios autores no parecen de la misma marca. Elige las que ya se parecen en luz y color, recórtalas con el mismo criterio (el sujeto en el mismo tercio, la misma franja libre para el texto) y dales la misma corrección suave de luz y color. Una corrección fuerte se nota más que la diferencia. Una imagen fija sacada de un video sale blanda.
- **Di dónde va el texto antes de elegir:** busca fotos con una zona tranquila del tamaño que pide la grilla. Si no la tienen, el texto va en una franja de color aparte y no encima.
- **Se puede:** recortar, enderezar, corregir luz y color en conjunto, recortar un objeto por su silueta, pasarlo a trama.
- **No se puede:** añadir, quitar o cambiar algo que altere lo que la foto afirma.
- Una foto real también trae marcas (el logo de un aparato, un cartel): tápalas o elige otra.

`node herramientas/carruseles/encajar.mjs foto.jpg --salida recursos/foto.jpg` recorta cualquier imagen a la proporción de la lámina y la lleva a su tamaño (`--alto 1440` si el estilo es 3:4). Con `--corte` eliges qué borde se conserva: `arriba` o `abajo` en una foto vertical, `izquierda` o `derecha` en una apaisada.

## Si hay generador

Probado con la herramienta de imágenes de Antigravity (`generate_image`), que va incluida en algunos planes de Google. Con otro generador cambia el modo de pedir, no las reglas.

- Acepta una o más imágenes de referencia y estas proporciones: 1:1, 2:3, 3:2, 3:4, 4:3, 9:16 y 16:9. **No hay 4:5.**
- Para una lámina entera pide **3:4** (sale de 864 × 1152) y pásala por `encajar.mjs`: recorta a 4:5 y la lleva a 1080 × 1350. Pierde unos 36 px arriba y otros 36 abajo, y se agranda 1,25 veces. Dilo en el pedido («keep the outer 5% at top and bottom free») y ábrela a tamaño real para ver que no quedó blanda.
- Si trabajas desde otro agente y puedes pasarle un encargo a Antigravity, mándale la tanda entera en un archivo: una sección por imagen con el nombre de salida, las referencias y el pedido completo. Pídele una sola generación por pedido y que no reformule nada.
- A veces responde que no hay capacidad: se reintenta al minuto, hasta tres veces.
- **El cupo del plan no se ve.** Fija un tope de imágenes antes de empezar, contando descartes. Si aparece un aviso de límite o de comprar créditos, para ahí y avisa. No se compra nada.

### Una serie que se vea de la misma mano

Una serie se rompe cuando cada imagen se pide por separado y con otras palabras.

1. **Escribe la dirección de imagen una vez,** en la ficha (`## Imágenes`): qué se fotografía o arma, con qué luz, qué colores, qué lente o qué materiales, qué acabado y qué no aparece nunca. Ese párrafo va **igual, palabra por palabra, en todos los pedidos**.
2. **Haz primero una sola imagen: el ancla.** Mírala. Cuando sale bien, se pasa como referencia en todas las demás, con la frase «match the light, colour palette and finish of the reference image».
3. **Cambia solo el sujeto** de un pedido a otro. Misma dirección, misma ancla, misma proporción.
4. **Di dónde va a ir el texto,** en porcentajes del cuadro: «the top 42% is calm, clean sky reserved for a headline». Sale de la grilla del estilo. Pide de más: suele dejar menos de lo pedido.
5. **Pide en positivo y sé concreto:** «an empty two-lane coastal road» funciona mejor que «no cars».
6. **La referencia tira fuerte.** Con un paisaje como ancla, el siguiente sale casi el mismo paisaje. Sirve para un antes y un después; si querías otra escena, descríbela muy distinta o pasa el ancla solo por la luz y dilo.
7. **Si la pieza lleva una foto real, esa foto es el ancla de luz.** Pásala como referencia de las generadas («take only the light, the colour palette and the finish from the reference image») en vez de corregir la foto para acercarla a ellas: corregida se sigue viendo de otra mano. Si su luz no calza con la serie del estilo, busca otra foto. En la portada, que no nombra ningún lugar, vale más una generada sin nombre que una foto que se separa del resto.
8. **Los materiales del estilo también se piden:** un papel rasgado en blanco, una cinta de pintor, un recorte de revista con trama. Pide las superficies **en blanco** («every paper surface is blank») para escribir encima en HTML, y di dónde quedan.

Cada pedido lleva tres partes: `SUBJECT` (lo que cambia), `DIRECTION` (el párrafo fijo) y `COMPOSITION` (dónde queda libre para el texto).

Dos intentos por imagen. Si al segundo no sale, cambia de idea de imagen. El fallo más común es que el sujeto ocupe la franja que pediste libre: repite el pedido con la franja más grande y diciendo por dónde entra cada cosa («no hand comes from the bottom of the frame»).

## Cómo revisar cada imagen

Abre cada una a tamaño completo, sea foto o generada.

1. **Letras y marcas coladas:** carteles, etiquetas, garabatos que parecen escritura. Una generada con eso se repite; una foto se recorta o se cambia.
2. **Personas y lugares:** ninguna cara reconocible sin permiso. En una generada, nada que se lea como un edificio o un sitio concreto.
3. **La zona del texto** está tranquila y es del tamaño que pide la grilla.
4. **Lo que dice la lámina y lo que muestra la imagen coinciden.** Una lámina sobre obras en marcha no lleva un edificio terminado.
5. **La serie junta,** en una hoja con `contacto.mjs`, al lado de dos o tres imágenes reales de la marca: misma luz, mismos colores, mismo acabado. La que desentona se cambia.
6. **Con el texto puesto,** a tamaño real y al ancho de un teléfono.

## Qué se anota

En `recursos/LICENCIAS-imagenes.md`, una fila por imagen usada: archivo, si es **real de la marca**, **con licencia** (autor, enlace y licencia) o **generada** (con qué y cuándo), y en qué lámina va. Al entregar, di cuántas son de cada clase y, si hubo generadas, cuántas se generaron y cuántas se usaron.
