# Kit de contenido de Pedro y Escala

Con este kit, Claude Code hace los reels, carruseles, historias, textos y miniaturas de Pedro y de Escala. Le hablas normal, como a una persona del equipo.

## Instalarlo

Necesitas Claude Code con tu cuenta de Claude de pago ([se baja aquí](https://claude.com/claude-code)), unos 7 GB libres y haber recibido la invitación a este repositorio en tu cuenta de GitHub.

Abre Claude Code en cualquier carpeta y pégale esto:

```text
Instálame el kit de contenido de Pedro. Está en https://github.com/FrancoEscob/kit-pedro, un repositorio privado al que me han invitado con mi cuenta de GitHub.

1. Si faltan Git, GitHub CLI (gh) o Node.js 22 o posterior, instálalos.
2. Entra en mi cuenta de GitHub con gh. Dime qué página abrir y qué código pegar, y espera a que lo haga. Si la invitación al repositorio está pendiente, acéptala.
3. Clona el repositorio en C:\kit-pedro si esto es Windows, o en la carpeta kit-pedro de mi carpeta personal si es Mac o Linux. Nunca dentro de OneDrive, iCloud ni Dropbox.
4. Entra en esa carpeta, lee CLAUDE.md y .claude/skills/herramientas/SKILL.md, y sigue la guía hasta que `node kit.mjs instalar` diga «Todo listo».
5. Abre estilos.html, dime en qué carpeta ha quedado el kit y pregúntame qué quiero hacer primero.

No sé programar: haz tú los pasos y cuéntame cada uno en una línea, sin palabras técnicas. Si algo falla, lee el error, arréglalo y sigue. Párate solo si hace falta mi contraseña o que yo pulse algo, y dime exactamente qué tengo que hacer.
```

Te pedirá permiso para ejecutar cosas: di que sí. Descarga unos 4 GB una sola vez, así que tarda entre diez minutos y una hora según tu conexión.

Los demás días, abre Claude Code en la carpeta del kit.

## Pedirle cosas

Arrastra el vídeo a la ventana o dile dónde está. Usa el archivo original, no el que baja WhatsApp.

- «Edita este vídeo con el estilo tarjeta sobre negro»
- «Saca tres reels de este vídeo con el estilo de título fijo»
- «Hazme un carrusel para la secundaria con este vídeo»
- «Cambia la lámina 3: no se entiende de dónde sale el 30»
- «Hazme las historias de esta semana para la secundaria»
- «Convierte este vídeo en un post de LinkedIn»
- «Dame tres miniaturas con su título para este vídeo»

Los estilos se ven moviéndose en `estilos.html`, con la frase para pedir cada uno. Casi todos están a prueba y la página dice cuáles.

## Actualizarlo

Cuando Franco avise de que hay cambios, dile a Claude «actualiza el kit». Tus proyectos no se tocan.

## Conviene saber

- Lo que haces queda en `proyectos/`, solo en tu ordenador. Para seguir otro día, di «sigue con el carrusel de los cuatro clientes».
- El kit no publica nada. Te deja los archivos y los subes tú.
- Claude no oye. Escucha tú cada reel e historia con voz antes de publicar; él te dice en qué segundos duda.
- No uses reuniones, mentorías ni directos privados sin el sí de Pedro. Si sale el nombre de alguien y tienes dudas, pregúntale a Carlos.

## Lo que falta

- El diseño de los carruseles de Escala está cambiando. Espera al aviso de Franco antes de hacer uno con el kit.
- El estilo «Mentoría tapada» no se puede hacer todavía: falta el programa que tapa al alumno.
- «Tarjeta vertical» viene sin sus planos de apoyo, porque la licencia no permite repartirlos. Son gratis y Claude te dice dónde bajarlos.
- La instalación completa se ha probado en Linux. En Windows y en Mac, todavía no.

Quién ha hecho cada letra, música y programa está en [LICENCIAS.md](LICENCIAS.md).
