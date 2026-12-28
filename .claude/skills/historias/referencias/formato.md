# Los archivos

```
historias/
  pieza.json
  pantallas/v1/            lo escribe el programa: 1.jpg, 2.mp4…, mirar.jpg
material/
  material.json            de dónde sale cada trozo
  13dic-vendedores.mp4
  13dic-vendedores.palabras.json
```

## `pieza.json`

Un día entero, de dos pantallas:

```json
{
  "cuenta": "secundaria", "version": 1,
  "funcion": "creencias", "idea": "El que más vende puede ser el que más te cuesta.",
  "partes": [
    { "n": 1, "tipo": "imagen", "funcion": "Que elija",
      "se_lee": ["¿A quién le pasas *más contactos* mañana?", "1.000.000", "vendió, con 100 contactos", "1.300.000", "vendió, con 190 contactos"],
      "se_ve": "Las dos cifras, una encima de la otra.",
      "a_mano": "Encuesta: «Al del millón» y «Al otro».",
      "toca": { "que": "encuesta", "opciones": ["Al del millón", "Al otro"], "x": 140, "y": 1210, "ancho": 800, "alto": 280 },
      "fuente": { "que": "Vídeo «Cómo convertir a desconocidos en clientes», 13 dic", "minuto": "35:18", "cita": "yo tengo un vendedor que vende 1 millón en total" },
      "diseno": { "fondo": "oscuro", "plantilla": "dos" } },
    { "n": 2, "tipo": "video", "funcion": "Pedro elige",
      "se_lee": [], "se_ve": "Pedro señala al primero.",
      "fuente": { "que": "Vídeo «Cómo convertir a desconocidos en clientes», 13 dic", "minuto": "35:41", "cita": "Prefiero este vendedor aunque venda menos" },
      "diseno": { "tomas": [ { "archivo": "../material/13dic-vendedores.mp4", "desde": 3.1, "hasta": 9.4, "x": 0.5,
        "dice": [[3.2, "Prefiero este vendedor"], [4.6, "aunque venda menos."], [6.9, "Cuida más a los leads."]] } ] } }
  ]
}
```

| Campo | Qué es |
|---|---|
| `n` | El número de la pantalla. No cambia aunque se quite otra: con él se sabe cuál señala una nota |
| `funcion` de cada parte | Cómo se llama esa pantalla. Es lo que el equipo lee debajo |
| `se_lee` | Los textos, en el orden de la plantilla. Entre asteriscos va el énfasis de la marca |
| `a_mano` y `toca` | Lo que se pone en Instagram y el sitio que se le deja libre |
| `fuente` | De qué vídeo y minuto sale, para encontrarlo. En una escrita, el minuto que mejor la sostiene |
| `dura` | Segundos, en un dibujo que se mueve. Por defecto, 5 |

## `material/material.json`

Cada archivo que se usa, una vez: `que` dice de qué vídeo es y `empieza`, el segundo del original donde empieza el trozo. Las fotos de la marca (`marca:fotos/…`) ya tienen su ficha en `fotos.json`.

## Las palabras

`<nombre>.palabras.json` sale de escuchar ese trozo, con sus tacos. Los subtítulos automáticos de YouTube los borran y se corren hasta dos segundos: sirven para buscar, no para escribir lo que se dice. Si el transcriptor entendió mal una palabra, se escribe bien en `dice` de la toma. Lo que no puedas saber sin oír, díselo a la persona.
