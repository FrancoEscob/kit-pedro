# Qué hace falta instalado

Lo instala el kit: `node kit.mjs instalar`. Aquí solo está por si algo falla.

| Qué | De dónde sale |
|---|---|
| Python con `playwright` | La carpeta `.venv` del kit |
| Un Chromium sin ventana | El mismo que usa el kit para montar vídeo |
| `ffmpeg` y `ffprobe` | Los del ordenador, si sirven, o los que baja el kit |

`node kit.mjs carrusel prepara` dice si falta algo. Tiene que acabar en «Está todo».

- El programa del kit cierra la red del navegador: una lámina no puede cargar nada de internet. Todo tiene que estar en la carpeta.
- Las letras vienen en `../marcas/<marca>/letras/` y en `letras/`, todas con licencia libre (`letras/LICENCIAS.md`).
- **Memoria:** `CARRUSELES_A_LA_VEZ` dice cuántas láminas salen a la vez; por defecto, dos. Si el ordenador va justo, se pone a 1.
- **Tiempo:** nueve láminas animadas salen en un minuto, más o menos; siete quietas, en unos segundos.
