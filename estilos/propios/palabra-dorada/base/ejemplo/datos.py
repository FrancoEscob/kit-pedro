"""Todo lo que cambia de un clip a otro. Los cortes caen en fotogramas de 25 por segundo."""
# Cada toma: qué fuente-N.mp4, desde y hasta (segundos de ese archivo), centro de la cara en x (contado como si midiera 3840 de ancho) y
# cuántos dB se sube si se grabó más baja.
TOMAS = [
    dict(fuente=1, desde=2.00, hasta=14.16, cara=1868),
    dict(fuente=2, desde=2.00, hasta=6.16, cara=1915, sube=3.5),
    dict(fuente=3, desde=2.00, hasta=5.76, cara=1918),
    dict(fuente=3, desde=6.40, hasta=12.52, cara=1918),
]
CONGELA = 11  # Fotogramas quietos al final.

# De aquí en adelante, en segundos del clip terminado.
# La cámara: (segundo, escala). 1 es todo el alto de la fuente. Lento casi siempre; rápido solo cuando entra o sale una palabra dorada y
# en las uniones, donde tapa el salto.
CAMARA = [(0, 1.17), (.16, 1.030), (4.80, 1.038), (5.14, 1.092), (6.32, 1.096), (6.58, 1.012), (12.06, 1.070), (12.16, 1.085), (12.40, 1.026), (13.88, 1.036), (14.22, 1.088),
          (16.12, 1.094), (16.44, 1.008), (20.06, 1.040), (20.08, 1.046), (20.44, 1.012), (25.34, 1.044), (25.66, 1.084), (26.64, 1.092)]
# Si Pedro cambia de sitio dentro de una toma: (desde, hasta, cuántos píxeles se mueve el encuadre, empezando por cuántos).
PANEO = [(6.6, 9.0, 4, -50)]

# Las palabras doradas: sus partes (texto, cuándo entra, cuánto tarda en encenderse) y cuándo se va. 99 es que se queda hasta el final.
DORADAS = [
    dict(partes=[("dinero", 4.80, .50)], sale=6.28),
    dict(partes=[("cabeza", 13.90, .50)], sale=15.96),
    dict(partes=[("eres", 25.36, .16), ("tú", 25.66, .16)], sale=99),
]
# Los subtítulos: (entra, texto). Se queda hasta el siguiente. Con tres datos, (entra, acaba, texto), es lo que ya dice la palabra dorada: no
# se ve, pero queda escrito.
GRUPOS = [
    (0, "Si no lo"), (.32, "estás midiendo"), (1.64, "no sabes"), (2.42, "no tienes"), (2.76, "ni idea"), (3.18, "de por dónde"), (3.68, "se te escapa el"), (4.84, 5.16, "dinero"),
    (5.16, "En Escala"), (6.17, "a veces"), (6.43, "nos llegan"), (6.85, "clientes"), (7.39, "que no tienen"), (7.87, "ni una sola"), (8.47, "automatización"), (10.10, "que hacen"),
    (10.34, "las cosas"), (11.43, "a mano"), (12.17, "Tienes que"), (12.49, "aprender a"), (12.97, "sacar las cosas"), (13.63, "de tu"), (13.95, 14.49, "cabeza"), (14.87, "para poder"),
    (15.39, "escalar"), (16.33, "Siempre"), (16.88, "va a haber"), (17.52, "un cuello de botella"), (19.46, "nuevo"), (20.30, "Y si no lo"), (20.66, "estás encontrando"),
    (22.00, "significa que"), (23.92, "el cuello de botella"), (25.39, 25.93, "eres tú"),
]
