# Fuentes y permisos

Todo lo que se publica con la cara o el nombre de una persona sale de algo que dijo o hizo, con su sitio y su minuto. Si falta el dato, la pieza lo dice y espera. No se rellena.

## El permiso va primero

Antes de empezar, y también al corregir, cada fuente y cada archivo contestan tres preguntas:

1. **¿Para qué cuenta?** Un sí para la secundaria no vale en Escala.
2. **¿Hasta cuándo?** Se mira contra el día en que se publica, no contra hoy.
3. **¿Para qué exactamente?** Quien mandó una foto para una historia no dio permiso para un anuncio.

Si una no tiene respuesta, no se dibuja ni una prueba: se pregunta. Una prueba bonita empuja a publicar lo que no se podía.

## De dónde puede salir

| Fuente | Sirve para | Permiso |
|---|---|---|
| Sus vídeos de YouTube desde el 13 de diciembre de 2026 | Temas, frases, cifras, cortes y fotogramas | `publico` |
| Sus vídeos anteriores | Aprender cómo habla. No para sacar temas | `publico`, solo la voz |
| Lo publicado en sus cuentas | Ver qué se ha contado ya y qué estilo tiene | `publico`. No se repite como nuevo |
| Fotos o vídeos que manda Pedro, Carlos o Miguel | Lo que digan al mandarlos | `autorizado`, con quién y para qué cuenta |
| Reuniones, directos con alumnos, mentorías, llamadas de venta, WhatsApp | Saber qué preocupa a la gente. Nada sale tal cual | `preguntar` a Pedro **antes** de empezar |
| Un alumno o un cliente reconocible | Nada, aunque se tape el nombre | `nunca`, salvo permiso escrito de esa persona |
| Internet y estudios | Datos de contexto, con su fuente original abierta y leída | `publico`. Nunca como si lo dijera Pedro |

**Si la misma idea está en un directo privado y en un vídeo público, se usa el vídeo.**

## Un vídeo, por minutos

Para leerlo entero, buscar la idea y comprobar cada cita hace falta su transcripción con minutos. Se guarda en la carpeta del trabajo, con la fecha del vídeo delante:

```bash
node kit.mjs escuchar VIDEO.mp4 proyectos/mi-trabajo/transcripciones/20-dic-pasar-de-0.txt
```

Si solo hay un enlace de YouTube, se bajan sus subtítulos, que tarda menos que bajar el vídeo:

```bash
node kit.mjs herramientas/bajar.mjs --texto ENLACE                                   # dice dónde deja el .json3
node kit.mjs escuchar ESE.json3 proyectos/mi-trabajo/transcripciones/20-dic-pasar-de-0.txt
```

Esa carpeta es la que se pasa en `--transcripciones`. **Ninguna de las dos es perfecta:** los subtítulos de YouTube borran los tacos, y el programa que escucha confunde palabras. Una cita que va en pantalla se comprueba escuchando ese minuto.

## Los cuatro permisos

| En `fuente.permiso` | Qué pasa |
|---|---|
| `publico` | Se hace y pasa a revisión |
| `autorizado` | Igual, con `autorizado_por`, `fecha`, `cuentas` y, si vence, `hasta`. Si falta uno de los tres primeros, no se hace |
| `preguntar` | No se hace hasta el sí. Cuando llega, pasa a `autorizado` con sus datos |
| `nunca` | Se aparta y no se vuelve a proponer |

**Lo que manda Pedro por el móvil** queda autorizado para lo que dijo al mandarlo. Antes se mira qué más se ve: otra persona, una pantalla con datos, el sitio donde está.

## Cada tipo de dato

- **Una cita** se copia tal como la dijo, con vídeo y minuto. Recortar, sí. Juntar dos trozos para que diga algo nuevo, no.
- **Un subtítulo** sale de escuchar el corte, no de la transcripción de YouTube, que borra los tacos y se come palabras.
- **Una cifra suya** va exacta. Si no da la cifra, van sus palabras. «Algunos» o «unos meses» no la sustituyen. Si está por confirmar, la pieza espera.
- **Una cuenta nuestra** a partir de sus cifras se apunta entera: `1.300.000 ÷ 190 = 6.842`.
- **Un ejercicio de pizarra no es un resultado.** Las 200 llamadas, los 30 cierres y los dos vendedores del 13 de diciembre son ejemplos. Se presentan con «imagina» o «un ejemplo».
- **Un estudio** se abre en su fuente original. Si Pedro lo cita de memoria, se comprueba antes.
- **Un testimonio** necesita cinco cosas: quién es, cómo estaba, qué se hizo, qué cambió con sus fechas, y su permiso para esa cuenta. Con cuatro no sale.
- **Una oferta** (precio, plazas, duración, enlace, garantía) se confirma cada vez. Lo que dijo en un vídeo puede haber cambiado.

## Escala y los demás negocios

- **Escala:** se puede contar qué hace con las palabras de sus vídeos. Se entra con un formulario y, si el negocio encaja, un diagnóstico gratis con un consultor. No se promete que sea con Pedro.
- **Los demás negocios de Pedro:** no se nombran sin preguntar, aunque los cuente en YouTube. Si el ejemplo se entiende sin el nombre, se cuenta sin el nombre. La Pollería sí, con ese nombre.

## Fotos, vídeo y voz

- Solo de sus vídeos públicos o de lo que mande el equipo.
- No se le retoca la cara, el cuerpo ni la ropa. No se genera su imagen ni su voz. No se le cambia la velocidad.
- Recortar, encuadrar, oscurecer el fondo entero y poner texto encima, sí.
- Una imagen de archivo no se presenta como de hoy. Si puede confundir, lleva la fecha: «Del vídeo del 20 de diciembre».
- Las personas que aparecen con él también tienen que dar permiso.
- **El nombre de otra persona** se escribe solo si salió en público y nadie ha pedido que no salga. **El kit no trae ninguna lista de nombres y no lo comprueba:** en la duda, se le pregunta a Carlos antes. Si no salió en público, no se escribe.

## A quién se pregunta

| Duda | A quién |
|---|---|
| Material privado, su vida, una burla a una persona o a un grupo, una persona conocida, su opinión | Pedro |
| Qué se ofrece y si sigue vigente | Pedro |
| Enlace, formulario, quién contesta, qué cuenta, fechas de campaña | Carlos |
| Si una idea ya salió o está en marcha, qué fotos hay | Miguel |

Se hace una pregunta por línea, con lo que se recomienda y lo que pasa si no contestan.

## Qué frena una pieza

1. Una frase, cifra o caso sin fuente.
2. Material privado sin el sí de Pedro.
3. Un cliente, alumno o nombre reservado reconocible.
4. Un cierre vencido, sin enlace confirmado o sin nadie que conteste. Tampoco vale quitar el aviso y dejar la oferta escrita.
5. Primera persona sobre algo que Pedro no ha dicho ni hecho.
6. Una imagen retocada, generada o presentada como de hoy sin serlo.

Un cierre sin confirmar o un permiso por preguntar dejan la pieza **en espera**. Lo demás se quita o se cambia.

## Dudas conocidas de los tres vídeos

| Dónde | Qué pasa | Qué se hace |
|---|---|---|
| 13 dic, 5:04 | La transcripción dice 10.000 en anuncios, 5 por contacto y 400 contactos. No cuadra: serían 25 por contacto | Escuchar ese minuto, o empezar la cuenta en los 400 contactos |
| 13 dic, 16:41 | «aumenta como un 400% la probabilidad de convertirlo», y luego duda: «No sé si era de contactarlos o de convertirlos» | No se usa |
| 13 dic, 20:41 | La media tarda 42 horas en contactar, según Harvard Business Review | Existe un artículo de 2011. Abrirlo antes de citarlo |
| 16 dic, 43:46 | Dice una hora de consultoría y corrige a 45 minutos | No dar duración |
| 13 dic, 35:18 | El vendedor del millón es de otro de sus negocios, y lo plantea como ejemplo | Contarlo como ejemplo y sin nombre |
