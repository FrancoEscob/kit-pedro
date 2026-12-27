"""Todo lo que cambia de un clip a otro. Los segundos son los de fuente-N.mp4, y los cortes caen en fotogramas de 25 por segundo.

Este ejemplo sale de «Te han mentido sobre cómo vender» (16-dic, youtube.com/watch?v=YYwyR_pYYiY). Para volver a sacarlo:
  node kit.mjs preparar VIDEO 3:37-3:48 7:33-7:39 7:57-8:11 11:44-11:52 12:29-12:47 --en proyectos/tiburon
"""
ORO = True  # Lo que ya enseña una palabra dorada o un dibujo: se oye y queda escrito, pero el subtítulo descansa.

# Cada toma, en el orden del clip:
#   camara  "frontal" (la oscura), "lateral" (la amarilla) o "papel" (desde arriba)
#   fuente, desde, hasta   de qué fuente-N.mp4 sale la imagen, y qué segundos. `suena`, si la voz se corta en otro punto
#   luz     cuánta queda en todo el plano. 1 es como vino. El papel va a .74: con más, el subtítulo blanco no se lee
#   dicho   los subtítulos: (segundo, texto). Cada uno se queda hasta el siguiente
# En frontal y lateral, el encuadre: `alto` del recorte (de 2160) y `cara`, en qué x del clip (de 1080) queda el centro de la cara.
#   Un número, o una lista de (segundo, valor) para que la cámara se mueva despacio de uno a otro
#   dorada  la palabra de detrás de la cabeza, solo en la frontal: `base` es el pie de las letras
#   dibujo  True si en esta toma va lo que pinta dibujo.py
#   pared   False si la pared de la frontal ya es marrón y no hay que corregirla
# En papel: `cuadro`, lista de (segundo, x, y, alto) del recorte en la fuente, de 3840 × 2160
#   base    dónde acaba el subtítulo, si va en otra franja libre (1345 si no se dice)
#   luces   lo que se ilumina: (desde, hasta, (centro x, y), (medio ancho, medio alto)), en píxeles de la fuente
# Si el clip no lleva tarjeta de cierre, la última toma dura de 0,5 a 0,8 s más que su voz: `hasta` más tarde y `suena` hasta la última palabra.
TOMAS = [
    dict(camara="frontal", fuente=5, desde=13.80, hasta=19.24, suena=(13.835, 19.22), luz=.80,
         alto=[(13.80, 2160), (17.00, 2160), (19.24, 2060)], cara=[(13.80, 312), (16.55, 312), (17.25, 540)],
         dorada=dict(texto="más corta", entra=17.12, sale=19.32, base=386),
         dicho=[(13.84, "Cuanto más dinero", ORO), (14.44, "tenga tu cliente,"), (15.34, "cuanto más"), (15.64, "importante"), (16.26, "sea tu cliente,"),
                (17.12, "más corta", ORO), (18.04, "tiene que ser"), (18.62, "la llamada")]),
    dict(camara="papel", fuente=1, desde=2.44, hasta=4.16, luz=.74, cuadro=[(2.44, 2440, 0, 2160), (4.16, 2470, 30, 2130)],
         dicho=[(2.70, "La persona"), (3.28, "que se mueve")]),
    dict(camara="papel", fuente=1, desde=4.52, hasta=8.44, luz=.74, cuadro=[(4.52, 1400, 750, 1410), (6.94, 1408, 762, 1398), (7.22, 2485, 73, 2087)],
         luces=[(5.84, 7.17, (1650, 1395), (270, 360)),  # El «$»: «las cifras»
                (7.07, 8.07, (3110, 1760), (700, 320))],  # La flecha y el rayo: «rápido»
         dicho=[(4.58, "pensando"), (5.48, "en las cifras"), (7.10, "y se mueve"), (7.96, "rápido")]),
    dict(camara="papel", fuente=1, desde=9.84, hasta=12.16, luz=.74, cuadro=[(9.84, 2485, 73, 2087), (11.14, 2485, 73, 2087), (12.16, 2520, 140, 2010)],
         luces=[(11.22, 13.12, (3290, 1150), (430, 370))],  # La «T» de tiburón, cuando la mano ya ha salido
         dicho=[(9.94, "es el perfil de"), (11.32, "tiburón")]),
    dict(camara="lateral", fuente=2, desde=2.00, hasta=7.28, suena=(2.00, 7.27), luz=.90, alto=[(2.00, 1860), (7.28, 1800)], cara=664,
         dicho=[(2.02, "Es un perfil"), (2.90, "que lo vas"), (3.26, "a reconocer"), (3.86, "rápidamente,"), (4.36, "porque te pregunta"), (5.14, "el precio"),
                (5.78, "rápido"), (6.28, "en el primer minuto")]),
    dict(camara="frontal", fuente=3, desde=2.84, hasta=5.96, suena=(2.925, 5.96), luz=.80, alto=[(2.84, 2090), (3.44, 2090), (3.79, 1970), (5.96, 1920)], cara=540,
         dorada=dict(texto="ganar", entra=3.60, sale=5.42, base=350),
         dicho=[(2.92, "Le mueve"), (3.60, "ganar,", ORO), (4.30, "le mueve"), (5.03, "tener el control")]),
    dict(camara="lateral", fuente=3, desde=12.88, hasta=15.84, luz=.90, alto=[(12.88, 1840), (15.84, 1780)], cara=648,
         dicho=[(12.94, "Es un perfil,"), (13.54, "el tiburón,"), (14.10, "que tiene miedo"), (14.68, "a perder"), (15.06, "el tiempo")]),
    dict(camara="frontal", fuente=4, desde=2.64, hasta=5.44, luz=.80, alto=[(2.64, 2100), (5.44, 2160)], cara=500,
         dicho=[(2.68, "¿Sabes algo"), (3.44, "que no se puede"), (4.14, "hacer"), (4.40, "con un rico?")]),
    dict(camara="frontal", fuente=4, desde=6.04, hasta=9.28, luz=.72, alto=[(6.04, 2040), (9.28, 1990)], cara=335, dibujo=True,
         dicho=[(6.10, "Convocarle"), (6.54, "una llamada"), (7.18, "y bloquearle"), (7.88, "una hora y media", ORO), (8.48, "en el calendario")]),
    dict(camara="lateral", fuente=5, desde=2.56, hasta=5.08, suena=(2.58, 5.08), luz=.90, alto=[(2.56, 1560), (2.91, 1580), (3.66, 1820), (4.46, 1800), (5.08, 1660)], cara=610,
         dicho=[(3.20, "Yo quiero una llamada,"), (3.46, "si puede ser, de")]),  # Al principio baja la cabeza y no cabe: el subtítulo espera
    dict(camara="papel", fuente=5, desde=5.08, hasta=10.88, suena=(5.08, 11.00), luz=.74, cuadro=[(5.08, 2090, 0, 1580)], base=1290,
         luces=[(4.32, 11.32, (2470, 420), (1900, 400))],  # 15 → 20 → 30, una franja de lado a lado
         dicho=[(5.08, "15"), (5.89, "Si no pueden"), (6.34, "ser 15,"), (6.96, "que sean 20,"), (7.78, "y si no pueden"), (8.24, "ser 20,"), (8.82, "que sean 30,"),
                (9.34, "pero no me pidas"), (10.06, "más de"), (10.32, "30 minutos")]),
]

# El gancho, al lado de la cara desde el primer fotograma de la primera toma: cuándo se va, desde qué x y sus líneas (texto, en cursiva, cuerpo,
# pie de las letras). None si no lleva.
GANCHO = dict(sale=16.62, x=648, lineas=[("Cuanto más", False, 60, 424), ("dinero,", False, 102, 520), ("más corta", True, 82, 618), ("la llamada", True, 82, 706)])
