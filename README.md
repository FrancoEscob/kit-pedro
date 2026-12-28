# Kit de contenido de Pedro y Escala

Con este kit, Claude Code hace los reels, carruseles, historias, textos y miniaturas de Pedro y de Escala. Le hablas normal, como a una persona del equipo.

## Instalarlo o ponerlo al día

Necesitas Claude Code con tu cuenta de Claude de pago ([se baja aquí](https://claude.com/claude-code)) y unos 7 GB libres. No hace falta cuenta de GitHub.

Abre Claude Code en cualquier carpeta y pégale esto. **Es el mismo texto si ya lo tenías:** lo pone al día sin tocar tus proyectos.

```text
Instálame el kit de contenido de Pedro, o ponlo al día si ya lo tengo. Está en https://github.com/FrancoEscob/kit-pedro, un repositorio público.

1. Mira si ya está: en C:\kit-pedro si esto es Windows, o en la carpeta kit-pedro de mi carpeta personal si es Mac o Linux. Si no aparece ahí, pregúntame si lo tengo en otro sitio.
2. Si faltan Git o Node.js 22 o posterior, instálalos.
3. Si el kit no está, clónalo en esa carpeta. Nunca dentro de OneDrive, iCloud ni Dropbox. Si ya está, entra en él y tráete lo último sin perder nada mío: lo que haya en proyectos/ no se toca, y si cambié alguna guía, guárdala antes y dime qué era.
4. Entra en la carpeta, lee CLAUDE.md y .claude/skills/herramientas/SKILL.md, y sigue la guía hasta que `node kit.mjs instalar` diga «Todo listo». Eso baja todo: las letras, el programa de vídeo, el navegador y los que escuchan en español. Déjalo trabajando de fondo, porque puede tardar una hora.
5. Abre estilos.html, dime en qué carpeta ha quedado el kit y pregúntame qué quiero hacer primero.

No sé programar: haz tú los pasos y cuéntame cada uno en una línea, sin palabras técnicas. Si algo falla, lee el error, arréglalo y sigue. Párate solo si hace falta mi contraseña o que yo pulse algo, y dime exactamente qué tengo que hacer.
```

Te pedirá permiso para ejecutar cosas: di que sí. La primera vez descarga unos 4 GB, así que tarda entre diez minutos y una hora según tu conexión.

Los demás días, abre Claude Code en la carpeta del kit.

## Pedirle cosas

Arrastra el vídeo a la ventana o dile dónde está. Usa el archivo original, no el que baja WhatsApp.

- «Edita este vídeo con el estilo Luz dorada»
- «Saca tres reels de este vídeo con el estilo de título fijo»
- «Hazme un carrusel para la cuenta de negocios con este vídeo»
- «Hazme un carrusel de Escala con este vídeo, en oscuro»
- «Cambia la lámina 3: no se entiende de dónde sale el 30»
- «Hazme las historias de esta semana para la cuenta de negocios»
- «Convierte este vídeo en un post de LinkedIn»
- «Dame tres miniaturas con su título para este vídeo»

Los estilos se ven moviéndose en `estilos.html`, con la frase para pedir cada uno. Si no dices ninguno, Claude mira el vídeo y elige.

## Imágenes hechas con IA

Los carruseles, las historias y las miniaturas pueden llevar escenas y objetos generados. Para eso hace falta una clave de Gemini, de Google, tuya, y cada imagen cuesta unos 5 céntimos. **Sin ella todo lo demás funciona:** Claude trabaja con las fotos de Pedro, la letra y lo que dibuja.

Para ponerla, dile a Claude «quiero poner mi clave de Gemini». Te dirá dónde se crea y te abrirá el archivo donde se pega. No la escribas en el chat ni se la mandes a nadie.

## Conviene saber

- Lo que haces queda en `proyectos/`, solo en tu ordenador. Para seguir otro día, di «sigue con el carrusel de los cuatro clientes».
- El kit no publica nada. Te deja los archivos y los subes tú.
- Claude no oye. Escucha tú cada reel e historia con voz antes de publicar; él te dice en qué segundos duda.
- Un reel con «Luz dorada» tarda un buen rato en montarse, sobre todo en un portátil. Déjalo trabajando.
- «Tarjeta vertical» viene sin planos de apoyo, porque la licencia no permite repartirlos. Son gratis y Claude te dice dónde bajarlos.
- La instalación completa se ha probado en Linux. En Windows y en Mac, todavía no: si algo se atasca, Claude lee el error y lo intenta arreglar. Si no puede, mándale a Franco lo que diga.

Quién ha hecho cada letra, música y programa está en [LICENCIAS.md](LICENCIAS.md).
