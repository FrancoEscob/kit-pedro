"""El dibujo de este clip: una llamada de hora y media que se come el calendario del cliente.

Cada clip lleva el suyo, o ninguno: este archivo es un ejemplo de cómo se escribe. `pinta(s)` recibe el segundo de la fuente, en la toma que
tiene `dibujo=True`, y devuelve color y opacidad. Lo que hay para pintar está en `dorado.py`.
"""
import numpy as np
from dorado import ALTO, IZQ, LINEA, Y0, caja, encendida, encima, letras, lienzo, suave

X, Y, ANCHO, ALTURA, PASO, ESQUINA = 640, 470, 360, 106, 118, 16  # Cinco huecos, uno debajo de otro
ENTRA, LLAMA, CRECE, DEJA, HORA = 6.12, 6.56, 7.27, 8.27, 7.94  # «Convocarle», «una llamada», «y bloquearle», «una hora y media»
titulo = encendida(letras("su calendario", X + ANCHO / 2, 428, 64, cursiva=True, ancla="centro"))
huecos = [caja(X, Y + k * PASO, ANCHO, ALTURA, ESQUINA) for k in range(5)]
hora = letras("1 h 30", X + ANCHO / 2, Y + PASO * 2 + ALTURA / 2 + 30, 84, ancla="centro")
llega = lambda s, cuando, tarda=.24: float(suave((s - cuando) / tarda))


def pinta(s):
    capa = encima(lienzo(), titulo[0], titulo[1] * llega(s, ENTRA, .35))
    # La llamada ocupa el segundo hueco y va creciendo hasta comerse los dos de abajo.
    arriba = Y + PASO
    abajo = arriba + ALTURA + 2 * PASO * llega(s, CRECE, DEJA - CRECE)
    for k, m in enumerate(huecos):
        libre = 1 - llega(s, LLAMA) if k == 1 else float(np.clip((Y + k * PASO + 30 - abajo) / 40 + .5, 0, 1)) if k in (2, 3) else 1
        capa = encima(capa, LINEA, m * .62 * llega(s, ENTRA + .05 * k) * libre)
    if s >= LLAMA:
        baja = np.clip((np.arange(Y0, Y0 + ALTO) - arriba) / (3 * PASO), 0, 1)[:, None, None]
        capa = encima(capa, IZQ * (1 - baja) + np.float32([186, 140, 96]) * baja, caja(X, arriba, ANCHO, abajo - arriba, ESQUINA, llena=True) * llega(s, LLAMA, .2) * .94)
    if s >= HORA:
        capa = encima(capa, np.float32([38, 28, 20]), hora * llega(s, HORA, .2))
    return capa
