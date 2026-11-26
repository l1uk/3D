# =====================================================================
#  NOME PEZZO  —  modello parametrico build123d (eseguito con agentcad)
#
#  Sistema di riferimento (scrivilo SEMPRE, prima di qualsiasi geometria):
#    X = ...   (0 = ...)
#    Y = ...   (0 = ...)
#    Z = altezza (0 = faccia appoggiata sul piatto di stampa)
#
#  Misure: dal BRIEF_misure.md. Ogni valore non misurato è marcato STIMA.
# =====================================================================
from math import pi

# ---- Parametri (variabili top-level: modificabili con --params k=v) ----
L = 40.0        # lunghezza (mm)
W = 20.0        # larghezza (mm)
H = 10.0        # altezza (mm)
R = 2.0         # raggio spigoli verticali (STIMA)
GIOCO = 0.3     # gioco per lato negli incastri (mm)

# ---- Corpo ----
corpo = Box(L, W, H, align=(Align.MIN, Align.MIN, Align.MIN))
corpo = fillet(corpo.edges().filter_by(Axis.Z), radius=R)   # raccordi sugli spigoli verticali

# ---- Incastri (preferiti alla colla): clip a scatto, pressione con GIOCO, baionetta ----

show_object(corpo, options={"expect_solids": 1})
