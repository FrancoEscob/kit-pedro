---
name: historias
description: Hace historias de Instagram para las cuentas que tienen carpeta en `marcas/` y las corrige pantalla a pantalla. Corta el vídeo, escribe, dibuja y deja un archivo por pantalla a 1080 × 1920. No es para carruseles, reels ni miniaturas.
---

# Historias

Alguien está pasando las historias de sus amigos con el pulgar y casi siempre sin sonido. La tuya aparece ahí en medio, sin que la haya buscado. Se queda si reconoce a una persona, si pasa algo o si le hacen una pregunta que ya se había hecho. Se va en cuanto huele a publicación preparada.

Una historia es una pantalla. Una secuencia son las pantallas de un día que cuentan una sola idea.

- **Que salga la persona.** Su cara y su voz son lo que ningún otro tiene. Si el momento existe grabado, se ve; una pantalla escrita vale para lo que se lee mejor de lo que se oye: un dilema, una cuenta, un mensaje para copiar. Y conserva algo vivo de ese minuto.
- **El primer cuadro ya es la escena.** Se entiende quieto y sin sonido.
- **Cada pantalla se gana el toque.** Dice una cosa, se lee de una mirada y deja a medias la siguiente.
- **Si vende, vende.** Como lo haría Pedro: diciendo qué es, por qué lo ofrece y qué hay que hacer.
- **Se entiende sin haber visto el vídeo** del que sale.

Lo propio de cada cuenta está en `../marcas/<cuenta>/`: quién habla, colores, letras y cómo se ven sus historias. Lo que pide una persona va por delante de la marca, y la marca, por delante de esta guía.

## Cómo se hacen

1. **Mira los trozos** con sus palabras y elige qué se ve en cada pantalla. `referencias/secuencias.md` cuenta qué busca cada clase de historia.
2. **Escribe las frases seguidas** y léelas en voz alta. Si solas no cuentan la idea, dibujarlas no la arregla.
3. **Escribe `pieza.json`** (`referencias/formato.md`) con las plantillas, los cortes y los dibujos de `referencias/diseno.md`.
4. **Arma y mira.** `mirar.jpg` enseña todas las pantallas; después, cada una en grande.

```bash
node kit.mjs historias voz proyectos/mi-dia/material/13dic-vendedores.mp4             # palabras y silencios de un trozo
node kit.mjs historias voz proyectos/mi-dia/material/13dic-vendedores.mp4 3.1 9.4     # cómo queda ese corte
node kit.mjs historias armar proyectos/mi-dia/historias
```

En una corrección, `armar` copia las pantallas que no cambiaron y rehace las demás.

## De dónde salen los trozos

`node kit.mjs preparar VIDEO 16:57-17:32 --en proyectos/mi-dia/trozos` corta el vídeo y escucha lo que se dice. De ahí, `fuente-1.mp4` se copia a `material/` con un nombre que se entienda (`13dic-vendedores.mp4`) y `oido-1.json`, como `13dic-vendedores.palabras.json`. Una foto sacada del vídeo va también a `material/`.

Para ver qué suena justo fuera de un corte: `node kit.mjs voz bordes --fuente material/13dic-vendedores.mp4 --tramos 4.6-17.5 --salida mirar-voz-1`.

Al entregar, di dónde están las pantallas, qué hay que poner a mano en Instagram (la encuesta, la caja, el enlace) y qué segundos tiene que escuchar alguien. Si la historia vende y falta algo por confirmar, como el enlace o quién contesta, móntala entera y dilo.
