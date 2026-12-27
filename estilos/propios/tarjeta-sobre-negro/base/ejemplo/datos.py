"""Todo lo que cambia de un clip a otro. Los segundos son los de fuente-1.mp4."""
FPS = 25
DESDE, HASTA = 19.72, 47.76   # Una sola toma. DESDE: «las» empieza en 19,74, pegada a «que»; el transcriptor la pone en 20,09 y está mal.
                              # HASTA: último fotograma con la boca quieta; después se sostiene ese fotograma.
COLA = 0.72                   # Con lo de arriba, 0,8 s desde que termina la última sílaba.
DURA = round((HASTA - DESDE + COLA) * FPS) / FPS

MARCO = (80, 615, 1000, 1305)  # x0, y0, x1, y1 en 1080 x 1920. Medido en la referencia.
RADIO = 29
RECORTE = (2880, 2160, 40, 0)  # ancho, alto, x, y en la fuente, contada como si midiera 3840 × 2160: la cara queda a tres cuartos del ancho y las manos no llegan al texto.
ABRE, DESDE_DONDE = 0.07, (0.74, 0.36)  # La cámara de origen está fija: empieza 7 % más cerca de la cara y se abre muy despacio.
GAMA, CONTRASTE, COLOR = 1.38, 1.10, 1.04  # Ajuste parejo de luz: el plató es muy oscuro y el marco se perdía en el negro.

# El final: la imagen baja, el texto pasa a rojo y entran los graves.
OSCURECE = (43.96, 45.60)
QUEDA = 0.45                  # Cuánta luz queda. La referencia baja al 22 % desde una playa; esta parte de un plató oscuro.
ROJO_DESDE = 44.84
BLANCO, ROJO = "FFFFFF", "DD0021"  # Se ve #F0161F, el de la referencia: FFmpeg pinta los textos con otra matriz de color.

CENTRO = (247, 960)           # El centro del texto. Es el mismo en todos los grupos.
CUERPO = 32                   # Alto de letra (em) en 1080 de ancho. La referencia tiene 28.
ANCHO = 286                   # Ningún grupo más ancho: deja 24 px hasta el borde del marco.
ANTES = 0.08                  # Cada grupo entra dos fotogramas antes que su primera palabra.

GRUPOS = [
    (19.72, "Las personas"), (20.63, "por lo general"), (21.78, "delegan"), (22.40, "su criterio"),
    (23.21, "Si alguien"), (23.59, "te escucha a ti"), (24.35, "desplegar"), (24.85, "una opinión"),
    (25.41, "que consideran"), (26.04, "razonable"), (26.88, "que consideran"), (27.52, "bien"), (27.72, "fundamentada"),
    (29.04, "la primera"), (29.75, "te… te escuchan"), (30.96, "y la ponen"), (31.77, "en tela de juicio"),
    (32.74, "La segunda"), (34.06, "también"), (34.64, "la tercera"), (35.20, "la cuarta"),
    (35.56, "pero a la sexta"), (36.33, "la séptima"), (37.06, "ya han delegado"), (38.30, "su criterio"), (39.00, "en ti"),
    (39.28, "porque"), (39.50, "te consideran"), (40.00, "una persona"), (40.85, "probablemente"),
    (41.59, "más competente"), (42.53, "que ellos"), (42.94, "mismos"), (43.22, "a la hora"), (43.52, "de razonar"),
    (44.06, "Entonces"), (44.84, "lo que dices"), (45.66, "tú"), (46.24, "lo toman"), (46.75, "como propio"),
]
