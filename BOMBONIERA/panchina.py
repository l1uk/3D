# =====================================================================
#  BOMBONIERA DI LAUREA: porta-telefono a forma di panchina (v7 "Horta")
#  Modello parametrico build123d, eseguito con agentcad.
#
#  Porting 1:1 del design OpenSCAD v7 (reference/v7_openscad/phone_holder_v7_horta.scad):
#  stesse quote, stessi incastri, stessi giochi. Il design NON e' cambiato.
#    - il telefono sta a 65 gradi, la seduta e' alta quanto serve al cavo USB-C dritto
#    - la gamba posteriore lunga (u_coda) evita il ribaltamento al tocco dello schermo
#    - due Manneken Pis fanno da fermo anti-scivolamento
#    - 4 pezzi piatti a incastro (fianco destro e sinistro speculari, seduta, schienale) + 2 Manneken,
#      linguette e tenoni a pressione, senza colla
#
#  Sistema di riferimento (ASSIEME, parte = "assemblato"):
#    X = larghezza  (0 = centro della panchina; i fianchi stanno a +-x_in)
#    Y = verso il retro (0 = angolo tra seduta e schienale; il davanti e' Y negativo)
#    Z = altezza dal tavolo (0 = piano del tavolo)
#  Sistema dei SINGOLI PEZZI (orientamento di stampa, parte = fianco / seduta / ...):
#    Z = 0 e' la faccia sul piatto; tutti i pezzi si stampano piatti, senza supporti.
#    Fianco: X = Y dell'assieme (verso il retro), Y = altezza dal tavolo, Z = spessore.
#    Seduta / schienale: X = larghezza, Y = verso il retro lungo il pezzo, Z = spessore.
#
#  Selezione con --params parte=...:
#    assemblato | fianco | fianco_sx | seduta | schienale | manneken   (pezzi singoli)
#    piatto_panchina_x1 | piatto_fianchi_x4 (destri) | piatto_fianchi_sx_x4 | piatto_sedute_x8 |
#    piatto_sedute_x2 (ristampa) |
#    piatto_schienali_x6 | piatto_manneken                      (piatti di stampa)
#    test_giunti | test_tenone                                  (provini dei giochi)
#
#  I contorni 2D si costruiscono con shapely (stessa costruzione di offset/hull di
#  OpenSCAD: le curve sono poligoni da 40 lati per cerchio, come $fn = 40 della v7)
#  e si estrudono in build123d. Le misure vengono dal sorgente OpenSCAD v7.
# =====================================================================
import math
import os

from shapely import affinity
from shapely.geometry import Point
from shapely.geometry import Polygon as SPoly
from shapely.geometry import box as sbox
from shapely.ops import unary_union

# ---------------------------------------------------------------------
#  PARAMETRI (variabili top-level: modificabili con --params k=v)
# ---------------------------------------------------------------------
parte = "assemblato"      # vedi sopra
mostra_telefono = False   # solo "assemblato": ingombro del telefono e del cavo, come fantasmi

# Testi
# (28/11) le scritte piccole venivano impastate: al posto della targa c'e' un waffle, sulla doga
# davanti una sola riga in maiuscolo bastoni, alta quanto la doga permette
frase = "BRUXELLES · 2026"
h_frase = 4.2             # altezza delle maiuscole (mm): minimo ~4 per l'ugello 0.4
prof_frase = 0.6          # profondita' dell'incisione (3 strati)
punto_frase = 1.8         # (4/12) diametro del punto "·" della frase; 0 = quello del font. Il punto del
                          # font (0,82 x 0,87) e' un foro di 2 linee: Cura ci gira attorno e viene un grumo
mostra_frase = True
mostra_waffle = True      # waffle di Bruxelles inciso nella doga alta dello schienale
waffle_righe, waffle_colonne = 4, 4   # quadrato, 20.4 x 20.4 mm
waffle_cella = 3.4        # lato delle celle
waffle_costola = 1.2      # costole tra le celle
waffle_bordo = 1.6        # bordo pieno attorno alle celle
waffle_prof = 0.8         # profondita' delle celle (4 strati)
mostra_bandiera = True    # 12 stelle europee incise sulla stessa doga, a destra del waffle
bandiera_anello = 18.0    # diametro del cerchio dei centri delle stelle
bandiera_stella = 3.6     # stella da punta a punta (ufficiale 3.0 su Ø18: ingrandita per l'ugello 0.4)
bandiera_prof = 0.8       # profondita' delle stelle (4 strati)
x_simboli = 23.0          # waffle a -x_simboli, bandiera a +x_simboli (solo waffle: al centro)
tocco = "uno"             # tocco di laurea sui Manneken: "uno" (il sinistro), "due", "nessuno"

# Panchina (mm)
alpha = 65.0         # inclinazione schienale = telefono (gradi dall'orizzontale)
beta = 6.0           # inclinazione all'indietro della seduta (gradi)
sp = 3.2             # spessore dei pannelli
L_in = 92.0          # luce tra i fianchi (telefoni fino a ~86 mm con cover)
w_front = -36.0      # bordo anteriore della seduta (dall'angolo seduta/schienale)
w_back = 4.3         # la seduta passa sotto lo schienale
h_back = 62.0        # altezza dello schienale lungo l'inclinazione
bracciolo = 18.0     # altezza dei braccioli sopra la seduta
u_coda = 90.0        # fin dove la gamba posteriore tocca il tavolo (stabilita')

# Giochi degli incastri (gioco TOTALE, mm). Valori di partenza: da tarare col provino
# test_giunti stampato in PLA con le impostazioni definitive.
clearance = 0.55        # linguette di seduta e schienale nei fianchi. TARATO col provino
                        # test_giunti_v2 in PLA, ugello 0.4: entra tra 0.50 e 0.60 (19/11/2026)
gioco_schienale = 2.0   # aria tra il fondo dello schienale e la seduta (si vede, va bene). Prima era 0:
                        # con i pezzi gia' tenuti dalle linguette nei fianchi, ogni errore di stampa
                        # diventava interferenza (provino panchina_x1 del 28/11: schienale da accorciare)
gioco_manneken = 0.55   # tenone dei Manneken nella doga. PROVVISORIO: stesso valore di clearance
                        # (anche la fessura e' stampata con l'ugello 0.4); da tarare con
                        # test_tenone stampato con l'ugello 0.2
                        # Dal 29/11 vale solo per la FESSURA nella seduta (sedute gia' in stampa):
gioco_tenone = 0.35     # gioco vero del tenone: il tenone cresce di (gioco_manneken - gioco_tenone)
                        # in larghezza e spessore. Con 0.55 i Manneken di prova (ugello 0.4)
                        # entravano e uscivano troppo facilmente; provati 0.35, 0.25, 0.15 (29/11): entra solo 0.35

# Fermo anti-scivolamento (Manneken Pis)
spessore_max_tel = 12.0   # telefono + cover piu' spesso che deve entrare. Era 14.5: con i telefoni
                          # normali (9-11 mm con cover) restavano 4-6 mm davanti, il telefono si
                          # staccava dallo schienale e la presa finiva davanti al foro del cavo
costola_tenone = 1.2      # materiale minimo tra la fessura del tenone e la fessura delle doghe dietro
x_manneken = 30.0         # posizione dei piedi dal centro
t_manneken = 2.4          # spessore della sagoma
t_tenone = 1.6            # spessore del tenone (lato telefono)
h_manneken = 21.0         # altezza della statuina (piedistallo escluso)
w_zampillo = 1.0          # larghezza dello zampillo (minimo ~1 mm con ugello 0.4)
prof_dettagli = 0.5       # profondita' delle incisioni
mp_sep = 0.04             # le tasche di incisione si restringono di tanto: due tasche che
                          # si toccano in un vertice restano separate (solido manifold)
mp_soglia = 5.0           # le zone di luce piu' piccole di cosi' (unita' svg^2) non si incidono
mp_chiusura = 3.5         # unita' svg (~0.75 mm reali): riempie le tacche del contorno
mp_base = 1.2             # altezza del piedistallo

# Rilievo (dal 28/11): i fianchi come ferri tondi, le volute che salgono verso l'occhio,
# i bordi di seduta e schienale smussati come legno. Tutto sulla faccia di sopra (stampa piatta,
# senza supporti): i fianchi diventano destro e sinistro speculari, con il rilievo verso l'esterno.
rilievo = True
z_tondo = 1.6        # i ferri del fianco sono dritti fino a qui, poi a mezzo tondo (ellisse) fino a sp
r_fasce = 1.0        # le fasce con i fori delle linguette: solo lo spigolo arrotondato
h_voluta = 2.0       # quanto l'occhio della voluta del bracciolo sale sopra sp
h_riccioli = 1.4     # idem per gli altri riccioli (piedini, gamba posteriore, frusta)
r_legno = 0.6        # raggio dello smusso dei bordi di sopra di seduta e schienale
dz_rilievo = 0.12    # passo degli strati del rilievo = strato di stampa dei fianchi (dal 29/11)
strato_0 = 0.2       # primo strato dei fianchi: con 0.2 + 25 x 0.12 la griglia cade su sp = 3.2
cima_piatta = 0.3    # le barre finiscono con un piano largo il 30% (niente ultimo gradino enorme)
larg_min_rilievo = 0.8   # ogni strato del rilievo: via le parti piu' strette di 2 linee (grumi)

# Cavo USB-C
spazio_cavo = 55.0   # tratto dritto: dalla punta del plug a dove si piega
inserzione = 6.5     # quanto il plug entra nel telefono
asse = 4.5           # asse della porta dalla schiena del telefono (cover inclusa)
margine = 4.0        # aria tra la piega del cavo e il tavolo

# Verifica di stabilita': telefono di riferimento = grande e leggero (caso peggiore)
L_tel = 175.0        # mm
m_tel = 170.0        # g
t_tel = 10.0         # spessore con cover
F_minima = 0.8       # N: un tap medio e' ~0.5 N, uno swipe 0.8-1.2 N
m_panca = 33.0       # g
u_cg_panca = 9.0     # baricentro della panchina (dall'STL)

# Modello B-rep: i contorni sono poligoni; si tolgono i vertici che spostano il bordo di meno
# di tol_contorni (0.01 mm, ben sotto la larghezza di linea 0.22-0.42). Senza, il Manneken ha
# 3100 facce e agentcad impiega ~15 minuti a validarlo; con 0.01 mm ne ha 840, volume invariato.
tol_contorni = 0.01

# Provini dei giochi
# Il primo provino (0 ... 0.30 mm) era troppo stretto: nessuna linguetta e' entrata. Il G-code
# prevedeva i fori esatti, ma la linguetta stampata e' spessa 3.28 mm (16 strati: 0.28 + 15 x 0.2)
# invece di 3.2, e in FDM i fori vengono piu' piccoli del nominale. Il nuovo intervallo parte da
# 0.20 e arriva a 0.80 (gioco TOTALE, cioe' 0.10 ... 0.40 per lato).
giochi_test = [0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80]    # fori delle linguette
giochi_tenone = [0.10, 0.20, 0.30, 0.40, 0.50]              # fessure del tenone

# Piatti di stampa
coppie_per_piatto = 10    # coppie di Manneken per piatto (ugello 0.2)
mp_colonne = 5

# ---------------------------------------------------------------------
#  Costanti di progetto (non regolabili) e geometria derivata
# ---------------------------------------------------------------------
QS = 10                  # quad_segs di shapely: 40 lati per cerchio come $fn=40
lt = 9.0                 # lunghezza delle linguette
ling_seduta = [-26.0, -4.0]        # posizioni delle linguette lungo la seduta (w)
ling_schienale = [8.0, 52.0]       # posizioni lungo lo schienale (a)
rs = 2.6                 # semilarghezza delle barre strutturali del fianco
u_attacco = 66.0         # dove la frusta della gamba posteriore tocca il tavolo
n_s = 5                  # doghe della seduta
gap_s = 1.6              # fessure tra le doghe della seduta
gap_b = 2.4              # fessure tra le doghe dello schienale
doghe_b = [(0.0, 16.0), (18.4, 35.0), (37.4, h_back)]   # [inizio, fine] lungo lo schienale

rad = math.radians
d = (math.cos(rad(alpha)), math.sin(rad(alpha)))      # lungo lo schienale, verso l'alto
n = (-math.sin(rad(alpha)), math.cos(rad(alpha)))     # normale allo schienale, verso il davanti
g = (math.cos(rad(beta)), -math.sin(rad(beta)))       # lungo la seduta, verso il retro
m = (math.sin(rad(beta)), math.cos(rad(beta)))        # normale alla seduta, verso l'alto
z_E = margine + (spazio_cavo - inserzione) * d[1] - asse * n[1]   # angolo seduta/schienale

x_in = L_in / 2
x_out = x_in + sp
xi = x_in - 0.15         # fine di seduta e schienale
c2 = clearance / 2
mp_c = gioco_manneken / 2
z_arm = z_E + bracciolo
r_band = sp / 2 + 3.6    # fasce che portano i fori delle linguette
a_arm = (z_arm - z_E + (sp / 2) * n[1]) / d[1]
doga_s = (w_back - w_front - (n_s - 1) * gap_s) / n_s
w_fermo_in = -(spessore_max_tel / math.sin(rad(180 - alpha - beta)) + 0.4)
# inizio delle fessure tra le doghe: passo uniforme, ma quella tra 3a e 4a doga sta subito dietro
# la fessura del tenone (costola_tenone di materiale in mezzo)
w_fessure_s = [w_front + i * doga_s + (i - 1) * gap_s for i in range(1, n_s)]
w_fessure_s[2] = w_fermo_in + gioco_manneken / 2 + costola_tenone
w_foro_davanti = w_fessure_s[2] + gap_s / 2


def Pb(a, b):
    """Punto (u, z) nel piano dello schienale: a lungo lo schienale, b dalla sua faccia."""
    return (a * d[0] + b * n[0], z_E + a * d[1] + b * n[1])


def S(w, h):
    """Punto (u, z) nel piano della seduta: w lungo la seduta, h sopra il suo piano."""
    return (w * g[0] + h * m[0], z_E + w * g[1] + h * m[1])


# Sistemi di riferimento locali -> assieme
seduta_loc = Plane(origin=(0, 0, z_E), x_dir=(1, 0, 0), z_dir=(0, m[0], m[1])).location
schienale_loc = Plane(origin=(0, 0, z_E), x_dir=(1, 0, 0), z_dir=(0, n[0], n[1])).location

# ---------------------------------------------------------------------
#  Verifica di stabilita' (ribaltamento all'indietro attorno alla gamba posteriore)
#  Forza di un dito che preme perpendicolare allo schermo, a una frazione dell'altezza
#  del telefono, che solleva il telefono + la panchina: F_crit.
# ---------------------------------------------------------------------
def F_crit(L, mt, frac=0.85):
    up = L / 2 * d[0] + t_tel / 2 * n[0]
    uc = (mt * up + m_panca * u_cg_panca) / (mt + m_panca)
    Mr = (mt + m_panca) / 1000 * 9.81 * (u_coda - uc)
    pa, pz = Pb(frac * L, t_tel)
    braccio = math.sin(rad(alpha)) * pz - math.cos(rad(alpha)) * (u_coda - pa)
    return Mr / braccio


u_cg_tel = L_tel / 2 * d[0] + t_tel / 2 * n[0]
assert u_cg_tel < u_coda - 30, "Instabile anche da fermo: allunga u_coda"
assert F_crit(L_tel, m_tel) >= F_minima, "Si ribalta toccando lo schermo: allunga u_coda"
print(f"Seduta a {z_E:.2f} mm dal tavolo; baricentro telefono u={u_cg_tel:.1f}, appoggio u={u_coda}")
for L_, m_ in [(140, 150), (150, 170), (165, 200), (175, 170), (185, 250)]:
    print(f"Telefono {L_} mm / {m_} g: forza di tocco che lo ribalta = "
          f"{F_crit(L_, m_):.2f} N (in alto), {F_crit(L_, m_, 0.5):.2f} N (centro)")

# ---------------------------------------------------------------------
#  Dati del Manneken (CC BY-SA 4.0, vedi manneken_dati.py)
# ---------------------------------------------------------------------
_dati = {}
exec(open(os.path.join(os.getcwd(), "manneken_dati.py")).read(), _dati)
mp_main, mp_holes, mp_islands = _dati["mp_main"], _dati["mp_holes"], _dati["mp_islands"]


# =====================================================================
#  UTILITA' 2D (shapely) -> 3D (build123d)
# =====================================================================
def cerchio(c, r):
    return Point(c).buffer(r, quad_segs=QS)


def arrotonda(poly, r):
    """offset(r) offset(delta=-r): angoli convessi raccordati con raggio r."""
    return poly.buffer(-r, join_style=2).buffer(r, quad_segs=QS)


def stadio(x0, y0, larg, alt, r):
    """square([larg, alt]) con offset(r) offset(delta=-r), r poco meno di alt/2."""
    return sbox(x0, y0, x0 + larg, y0 + alt).buffer(-r, join_style=2).buffer(r, quad_segs=QS)


def tratto(pts, r0, r1=None):
    """Barra tondeggiante: hull di cerchi successivi, raggio da r0 a r1 (ferro che si assottiglia)."""
    r1 = r0 if r1 is None else r1
    k = len(pts) - 1
    parti = []
    for i in range(k):
        ra = r0 + (r1 - r0) * i / k
        rb = r0 + (r1 - r0) * (i + 1) / k
        parti.append(unary_union([cerchio(pts[i], ra), cerchio(pts[i + 1], rb)]).convex_hull)
    return unary_union(parti)


def bez3(p0, p1, p2, p3, k=28):
    out = []
    for i in range(k + 1):
        t = i / k
        a, b, c, e = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + e * p3[0],
                    a * p0[1] + b * p1[1] + c * p2[1] + e * p3[1]))
    return out


def bez2(p0, p1, p2, k=24):
    out = []
    for i in range(k + 1):
        t = i / k
        out.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                    (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
    return out


def spirale(c, r0, r1, a0, a1, k=28):
    out = []
    for i in range(k + 1):
        t = i / k
        r, a = r0 + (r1 - r0) * t, rad(a0 + (a1 - a0) * t)
        out.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a)))
    return out


def faccia(p):
    """Poligono shapely (con buchi) -> Face di build123d nel piano z = 0."""
    esterno = Wire.make_polygon([Vector(x, y, 0) for x, y in list(p.exterior.coords)[:-1]], close=True)
    buchi = [Wire.make_polygon([Vector(x, y, 0) for x, y in list(r.coords)[:-1]], close=True)
             for r in p.interiors]
    return Face(esterno, buchi)


def estrudi(geom, h, z0=0.0):
    """Estrude in +Z una geometria shapely (Polygon o MultiPolygon)."""
    poligoni = list(geom.geoms) if geom.geom_type == "MultiPolygon" else [geom]
    solidi = [extrude(faccia(p), amount=h, dir=(0, 0, 1)) for p in poligoni if p.area > 1e-6]
    s = solidi[0] if len(solidi) == 1 else Compound(solidi)
    return s.moved(Location((0, 0, z0))) if z0 else s


def testo(txt, size, stile, spacing=1.0, h=1.0):
    """Testo centrato, estruso h in +Z. `size` e' quello di OpenSCAD (build123d usa size/0.72;
    spacing > 1 allarga lo spazio tra le lettere come in OpenSCAD)."""
    t = Text(txt, size / 0.72, font="Liberation Sans", font_style=stile,
             align=(Align.CENTER, Align.CENTER))
    facce = list(t.faces())
    if spacing != 1.0:
        x0 = t.bounding_box().min.X
        facce = [Pos((spacing - 1.0) * (f.bounding_box().min.X - x0), 0, 0) * f for f in facce]
        c = Compound(facce).bounding_box()
        facce = [Pos(-(c.min.X + c.max.X) / 2, 0, 0) * f for f in facce]
    return Compound([extrude(f, amount=h, dir=(0, 0, 1)) for f in facce])


# =====================================================================
#  FIANCO (due pezzi uguali). Piano del pezzo: X = u, Y = altezza dal tavolo.
# =====================================================================
def tratto_elementi(pts, r0, r1=None, h0=None, h1=None, z0=None):
    """Come tratto(), ma restituisce i pezzi (poligono, semilarghezza, altezza, z0) per il
    rilievo: l'altezza va da h0 a h1 lungo il tratto (default sp, cioe' piatto)."""
    r1 = r0 if r1 is None else r1
    h0 = sp if h0 is None else h0
    h1 = h0 if h1 is None else h1
    z0 = z_tondo if z0 is None else z0
    cappello = h0 - z0          # la parte arrotondata ha sempre la stessa altezza: sale tutta
    k = len(pts) - 1
    lung = [0.0]
    for i in range(k):
        lung.append(lung[-1] + math.dist(pts[i], pts[i + 1]))
    out = []
    for i in range(k):
        ra = r0 + (r1 - r0) * i / k
        rb = r0 + (r1 - r0) * (i + 1) / k
        poly = unary_union([cerchio(pts[i], ra), cerchio(pts[i + 1], rb)]).convex_hull
        # salita uniforme lungo la spirale, a gradini interi di strato (tutti uguali)
        h = h0 + (h1 - h0) * (lung[i] + lung[i + 1]) / 2 / lung[-1]
        h = h0 + dz_rilievo * round((h - h0) / dz_rilievo)
        out.append((poly, max(ra, rb), h, h - cappello))
    return out


def elementi_fianco():
    """Barre del fianco come (poligono, semilarghezza, altezza, z0). Fasce: spigolo r_fasce;
    ferri: mezzo tondo da z_tondo; riccioli e volute: salgono fino all'occhio."""
    hv = sp + (h_voluta if rilievo else 0)
    hr = sp + (h_riccioli if rilievo else 0)
    E = []
    E += tratto_elementi([S(w_front + 2, -sp / 2), S(w_back + 1, -sp / 2)], r_band, z0=sp - r_fasce)
    E += tratto_elementi([Pb(-1, -sp / 2), Pb(h_back - 2, -sp / 2)], r_band, z0=sp - r_fasce)
    E += tratto_elementi(bez3(S(w_back, -sp / 2), (20, 38), (36, rs), (u_attacco, rs)), 3.4, rs)
    E += tratto_elementi([(u_attacco, rs), (u_coda, rs)], rs)
    E += tratto_elementi(spirale((u_coda, rs + 5.5), 5.5, 1.8, -90, 215), rs, 1.2, sp, hr)
    E += tratto_elementi(bez3(Pb(40, -sp - 3), (46, 74), (36, 26), (56, rs)), 2.0, 1.4)
    E += tratto_elementi(bez3((-33, rs), (-29, 22), (-38, 40), (-35.5, z_arm)), rs)
    E += tratto_elementi([(-40, rs), (-28, rs)], rs)
    E += tratto_elementi(spirale((-40, rs + 4), 4, 1.4, -90, -330), rs, 1.1, sp, hr)
    E += tratto_elementi([(-40, z_arm), (Pb(a_arm, -sp / 2)[0], z_arm)], rs)
    E += tratto_elementi(spirale((-40, z_arm - 4.4), 4.4, 1.5, 90, 400), rs, 1.2, sp, hv)
    E += tratto_elementi(bez3((-32.5, 13), (-10, 0), (-22, 34), (-4, 31)), 1.7, 1.4)
    E += tratto_elementi(spirale((-4, 26), 5, 1.8, 90, -200), 1.4, 1.1, sp, hr)
    E += tratto_elementi(bez3((-15, z_arm), (-21, z_arm - 4), (-11, z_E + 6), (-24, z_E + 5)) + [S(-26, 3)], 1.4, 1.1)
    return E


def rientro(w, z, h, z0, piatta=0.0):
    """Di quanto si restringe un elemento alla quota z: profilo a quarto di ellisse
    (semiasse orizzontale w, verticale h - z0); None se z e' sopra l'elemento.
    piatta: frazione di w che resta piana in cima (l'ellisse si ferma prima)."""
    if z > h + 1e-9:
        return None
    if z <= z0:
        return 0.0
    t = min(1.0, (z - z0) / (h - z0))
    return w * (1 - piatta) * (1 - math.sqrt(max(0.0, 1 - t * t)))


def a_strati(regione, z_pieno, z_max, dz=None, z_griglia=None, larg_min=0.0):
    """Solido stampabile a strati: regione(z) e' la sezione 2D alla quota z (shapely).
    Pieno fino a z_pieno, poi strati da dz fino a z_max, ognuno contenuto in quello sotto.
    z_griglia: quota di uno strato di stampa (gli strati del modello cadono su quelli della
    stampante); larg_min: in ogni strato si tolgono le parti piu' strette (non stampabili)."""
    dz = dz or dz_rilievo
    if z_griglia is not None:
        z_pieno = z_griglia + dz * math.floor((z_pieno - z_griglia) / dz + 1e-6)
    parti = [estrudi(regione(z_pieno), z_pieno)]
    z, sotto = z_pieno, regione(z_pieno)
    while z < z_max - 1e-6:
        z1 = min(z + dz, z_max)
        sez = regione((z + z1) / 2).intersection(sotto)
        if larg_min:
            sez = sez.buffer(-larg_min / 2, quad_segs=QS).buffer(larg_min / 2, quad_segs=QS).intersection(sotto)
        sez = sez.simplify(tol_contorni)
        if sez.is_empty or sez.area < 0.05:
            break
        parti.append(estrudi(sez, z1 - z, z))
        sotto, z = sez, z1
    solidi = []
    for p in parti:
        solidi += p.solids() if isinstance(p, Compound) else [p]
    return Part() + solidi if len(solidi) > 1 else solidi[0]


def fori_fianco():
    fori = []
    for w in ling_seduta:
        fori.append(SPoly([S(w - lt / 2 - c2, -sp - c2), S(w + lt / 2 + c2, -sp - c2),
                           S(w + lt / 2 + c2, c2), S(w - lt / 2 - c2, c2)]))
    for a in ling_schienale:
        fori.append(SPoly([Pb(a - lt / 2 - c2, -sp - c2), Pb(a + lt / 2 + c2, -sp - c2),
                           Pb(a + lt / 2 + c2, c2), Pb(a - lt / 2 - c2, c2)]))
    return unary_union(fori).union(sbox(-200, -50, 200, 0))     # e il piano del tavolo


def sezione_fianco(z, E=None, fori=None):
    E = E or elementi_fianco()
    fori = fori if fori is not None else fori_fianco()
    pezzi = []
    for poly, w, h, z0 in E:
        r = rientro(w, z, h, z0, cima_piatta)
        if r is not None and r < w - 0.05:
            pezzi.append(poly.buffer(-r, quad_segs=QS) if r > 0 else poly)
    return unary_union(pezzi).difference(fori)


def profilo_fianco():
    return sezione_fianco(0.0).simplify(tol_contorni)


def fianco():
    """Fianco DESTRO (rilievo verso l'esterno = in alto sul piatto)."""
    if not rilievo:
        return estrudi(profilo_fianco(), sp)
    E, fori = elementi_fianco(), fori_fianco()
    h_max = max(e[2] for e in E)
    return a_strati(lambda z: sezione_fianco(z, E, fori), min(e[3] for e in E), h_max,
                    z_griglia=strato_0, larg_min=larg_min_rilievo)


def fianco_sx():
    """Fianco SINISTRO: speculare del destro, per avere il rilievo verso l'esterno."""
    return mirror(fianco(), Plane.YZ)


# =====================================================================
#  SEDUTA. Piano del pezzo: X = larghezza, Y = w (verso il retro).
# =====================================================================
def profilo_seduta():
    base = arrotonda(sbox(-xi, w_front, xi, w_back), 1.2)
    ali = [sbox(xs0, w - lt / 2, xs0 + sp + 0.65, w + lt / 2)
           for sgn in (-1, 1) for w in ling_seduta
           for xs0 in [xi - 0.5 if sgn > 0 else -x_out]]
    forma = unary_union([base] + ali)
    # fessure tra le doghe (stadi)
    fessure = [stadio(-xi + 4, w0, 2 * xi - 8, gap_s, gap_s / 2 - 0.01) for w0 in w_fessure_s]
    # foro per plug e cavo: hull di due rettangoli arrotondati. Davanti arriva a meta' della
    # fessura tra 3a e 4a doga (niente costola sottile): la spina ci sta anche con il
    # telefono appoggiato al fermo
    foro = unary_union([sbox(-4.5, w - 0.005, 4.5, w + 0.005).buffer(3, quad_segs=QS)
                        for w in (w_foro_davanti + 3, -0.3 - 3)]).convex_hull
    return forma.difference(unary_union(fessure + [foro])).simplify(tol_contorni)


def parti_seduta():
    base = arrotonda(sbox(-xi, w_front, xi, w_back), 1.2)
    ali = unary_union([sbox(xs0, w - lt / 2, xs0 + sp + 0.65, w + lt / 2)
                       for sgn in (-1, 1) for w in ling_seduta
                       for xs0 in [xi - 0.5 if sgn > 0 else -x_out]])
    vuoti = profilo_seduta().symmetric_difference(unary_union([base, ali])).intersection(base)
    return base, ali, vuoti


def legno_a_strati(base, ali, vuoti):
    """Pannello con i bordi di sopra smussati (raggio r_legno), fessure comprese; le ali
    (linguette) restano a spigolo vivo per l'incastro."""
    if not rilievo or r_legno <= 0:
        return estrudi(unary_union([base, ali]).difference(vuoti).simplify(tol_contorni), sp)
    z0 = sp - r_legno

    def regione(z):
        r = rientro(r_legno, z, sp, z0)
        b = base.buffer(-r, quad_segs=QS) if r else base
        v = vuoti.buffer(r, quad_segs=QS) if r else vuoti
        return unary_union([b, ali]).difference(v)
    return a_strati(regione, z0, sp, dz=0.2)


def seduta():
    s = legno_a_strati(*parti_seduta())
    # fessure del tenone dei Manneken (passanti)
    for sgn in (-1, 1):
        s = s - Pos(sgn * x_manneken - 3 - mp_c, w_fermo_in - t_tenone - mp_c, -1) * \
            Box(6 + 2 * mp_c, t_tenone + 2 * mp_c, sp + 2, align=Align.MIN)
    if mostra_frase:
        s = s - Pos(0, w_front + doga_s / 2, sp - prof_frase) * frase_incisa()
    return s


def frase_incisa():
    """La frase della seduta, estrusa 1 mm; il punto "·" del font diventa un tondo di punto_frase."""
    t = testo(frase, h_frase, FontStyle.BOLD, h=1.0)
    if not punto_frase:
        return t
    solidi = list(t.solids())
    punti = [x for x in solidi if max(x.bounding_box().size.X, x.bounding_box().size.Y) < 1.2]
    assert len(punti) == 1, f"punto della frase non trovato ({len(punti)} candidati)"
    c = punti[0].bounding_box().center()
    tondo = Pos(c.X, c.Y, 0) * Cylinder(punto_frase / 2, 1.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return Compound([x for x in solidi if x is not punti[0]] + [tondo])


# =====================================================================
#  SCHIENALE. Piano del pezzo: X = larghezza, Y = a (verso l'alto lungo lo schienale).
# =====================================================================
def profilo_schienale():
    base = arrotonda(sbox(-xi, -3, xi, h_back), 3)
    fondo = sbox(-xi, -3, xi, 3)                          # base dritta
    ali = [sbox(xs0, a - lt / 2, xs0 + sp + 0.65, a + lt / 2)
           for sgn in (-1, 1) for a in ling_schienale
           for xs0 in [xi - 0.5 if sgn > 0 else -x_out]]
    fessure = [stadio(-xi + 4, doghe_b[i][1], 2 * xi - 8, gap_b, gap_b / 2 - 0.01)
               for i in range(len(doghe_b) - 1)]
    return unary_union([base, fondo] + ali).difference(unary_union(fessure)).simplify(tol_contorni)


def parti_schienale():
    base = unary_union([arrotonda(sbox(-xi, -3, xi, h_back), 3), sbox(-xi, -3, xi, 3)])
    ali = unary_union([sbox(xs0, a - lt / 2, xs0 + sp + 0.65, a + lt / 2)
                       for sgn in (-1, 1) for a in ling_schienale
                       for xs0 in [xi - 0.5 if sgn > 0 else -x_out]])
    vuoti = unary_union([stadio(-xi + 4, doghe_b[i][1], 2 * xi - 8, gap_b, gap_b / 2 - 0.01)
                         for i in range(len(doghe_b) - 1)])
    return base, ali, vuoti


def waffle_2d():
    """Celle del waffle (da incidere) e solco attorno, centrati in (0, 0)."""
    p = waffle_cella + waffle_costola
    W = waffle_colonne * waffle_cella + (waffle_colonne - 1) * waffle_costola + 2 * waffle_bordo
    H = waffle_righe * waffle_cella + (waffle_righe - 1) * waffle_costola + 2 * waffle_bordo
    celle = [arrotonda(sbox(-W / 2 + waffle_bordo + c * p, -H / 2 + waffle_bordo + r * p,
                            -W / 2 + waffle_bordo + c * p + waffle_cella,
                            -H / 2 + waffle_bordo + r * p + waffle_cella), 0.4)
             for r in range(waffle_righe) for c in range(waffle_colonne)]
    sagoma = arrotonda(sbox(-W / 2, -H / 2, W / 2, H / 2), 2.0)
    solco = sagoma.buffer(0.8, quad_segs=QS).difference(sagoma)     # stacca il waffle dal legno
    return unary_union(celle + [solco])


def bandiera_2d():
    """12 stelle a cinque punte in cerchio, centrate in (0, 0), una in alto come nella bandiera."""
    R, r, Rc = bandiera_stella / 2, bandiera_stella / 2 * 0.382, bandiera_anello / 2
    stelle = []
    for k in range(12):
        cx, cy = Rc * math.sin(math.pi * k / 6), Rc * math.cos(math.pi * k / 6)
        stelle.append(SPoly([(cx + (R if i % 2 == 0 else r) * math.sin(math.pi * i / 5),
                                cy + (R if i % 2 == 0 else r) * math.cos(math.pi * i / 5))
                               for i in range(10)]))
    return unary_union(stelle)


def schienale():
    s = legno_a_strati(*parti_schienale())
    y_doga = (doghe_b[2][0] + h_back) / 2
    x_w = -x_simboli if mostra_bandiera else 0.0
    if mostra_waffle:
        s = s - estrudi(waffle_2d(), 1.0, sp - waffle_prof).moved(Location((x_w, y_doga, 0)))
    if mostra_bandiera:
        s = s - estrudi(bandiera_2d(), 1.0, sp - bandiera_prof).moved(Location((x_simboli, y_doga, 0)))
    # lo schienale si ferma gioco_schienale sopra il piano della seduta: si rifila con quel piano
    semispazio = seduta_loc * (Pos(-100, -100, gioco_schienale) * Box(200, 300, 200, align=Align.MIN))
    semispazio_locale = (schienale_loc * Location((0, 0, -sp))).inverse() * semispazio
    return s & semispazio_locale


# =====================================================================
#  MANNEKEN PIS. Piano del pezzo: X = in avanti, Y = altezza; Z = spessore.
#  Contorno e zone di luce: stencil di Wikimedia Commons (CC BY-SA 4.0, manneken_dati.py).
#  Zampillo e piedistallo sono ridisegnati per la stampa.
# =====================================================================
mp_k = h_manneken / (109.7 - 13.9)          # scala da unita' svg a mm
mp_S = ((46.6 - 31) * mp_k, (55.6 - 13.9) * mp_k + mp_base)        # la manina


def mp_frame(poly):
    p = affinity.translate(poly, -31, -13.9)
    p = affinity.scale(p, mp_k, mp_k, origin=(0, 0))
    return affinity.translate(p, 0, mp_base)


def mp_corpo_2d():
    p = SPoly(mp_main).buffer(0)
    p = p.difference(sbox(-10, -10, 190, 13.9)).difference(sbox(46.3, 0, 76.3, 53))
    p = p.buffer(mp_chiusura, quad_segs=QS).buffer(-mp_chiusura, quad_segs=QS)   # chiude le tacche fini
    return mp_frame(p)


def mp_dettagli_2d():
    luci = unary_union([SPoly(h).buffer(0) for h in mp_holes if SPoly(h).buffer(0).area > mp_soglia])
    isole = unary_union([SPoly(i).buffer(0) for i in mp_islands])
    return mp_frame(luci.difference(isole))


def manneken_2d():
    corpo = mp_corpo_2d()
    piedistallo = arrotonda(sbox(-3.6, 0, 3.8, mp_base + 0.3), 0.5)
    getto = bez2(mp_S, (mp_S[0] + 3.6, mp_S[1] + 0.8), (mp_S[0] + 6.2, 0.6))
    zampillo = tratto(getto, w_zampillo / 2)
    schizzo = affinity.scale(cerchio((0, 0), 1), 1.5, 0.5)
    schizzo = affinity.translate(schizzo, mp_S[0] + 6.2, 0.5)
    return unary_union([corpo, piedistallo, zampillo, schizzo]).simplify(tol_contorni)


def tocco_2d():
    """Tocco di laurea visto di lato, sulla testa (che sta tra x -2.5 e 3, cima a 22.2):
    calotta, tavoletta inclinata e nappina che pende dietro. Larghezze >= 0.6 (ugello 0.2)."""
    calotta = SPoly([(-2.4, 20.2), (2.9, 20.2), (2.7, 22.9), (-2.2, 22.9)])
    tavola = affinity.rotate(sbox(-4.2, 22.7, 4.6, 23.6), -7, origin=(0.2, 23.1))
    nappina = tratto([(-3.9, 23.2), (-4.4, 21.6), (-4.4, 19.6)], 0.35)
    fiocco = affinity.scale(cerchio((-4.4, 19.3), 0.6), 1.0, 1.4)
    return unary_union([calotta, tavola, nappina, fiocco])


def manneken(con_tocco=False, gioco=None, segni=0):
    """gioco: gioco del tenone nella fessura (default gioco_tenone); segni: fori di
    riconoscimento nel corpo (solo per i provini)."""
    sagoma = manneken_2d()
    if con_tocco:
        sagoma = unary_union([sagoma, tocco_2d()]).simplify(tol_contorni)
    corpo = estrudi(sagoma, t_manneken)
    incisioni = mp_dettagli_2d().buffer(-mp_sep, join_style=2).intersection(
        mp_corpo_2d().buffer(-0.35, quad_segs=QS))
    if con_tocco:
        incisioni = incisioni.difference(tocco_2d().buffer(0.4))
    incisioni = incisioni.simplify(tol_contorni)
    if not incisioni.is_empty:
        corpo = corpo - estrudi(incisioni, 1.0, t_manneken - prof_dettagli)
    extra = max(0.0, gioco_manneken - (gioco_tenone if gioco is None else gioco))
    # cresce in larghezza al centro e in spessore verso l'interno (la faccia sul piatto resta)
    tenone = Pos(-3 - extra / 2, -sp + 0.2, 0) * Box(6 + extra, sp, t_tenone + extra, align=Align.MIN)
    for i in range(segni):
        corpo = corpo - Pos(0.5, 5 + 3 * i, -1) * Cylinder(0.6, t_manneken + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return corpo + tenone


giochi_prova_tenoni = (0.35, 0.25, 0.15)   # 1, 2, 3 fori nel corpo


def prova_tenoni():
    """Tre Manneken (ugello 0.4) con il tenone sempre piu' grosso, da provare nella seduta vera."""
    return Compound([Pos(22 * i, 0, 0) * manneken(False, g, i + 1)
                     for i, g in enumerate(giochi_prova_tenoni)])


def coppia_manneken():
    """Destro e sinistro sono speculari: il tenone sta sempre sul lato del telefono."""
    return Compound([Pos(0, 4, 0) * manneken(tocco in ("uno", "due")),
                     Pos(16, 30, 0) * mirror(manneken(tocco == "due"), Plane.YZ)])


# =====================================================================
#  PROVINI DEI GIOCHI (si stampano con le impostazioni definitive)
# =====================================================================
def etichetta(gioco):
    return testo(str(round(gioco * 100)), 4.4, FontStyle.BOLD, h=1.0)


def test_giunti():
    nf = len(giochi_test)
    passo = 14.0
    W = nf * passo + 4
    # A) piastra "fianco" con i fori delle linguette
    A = estrudi(arrotonda(sbox(0, 0, W, 20), 2), sp)
    for i, gg in enumerate(giochi_test):
        x = 2 + passo * (i + 0.5)
        A = A - Pos(x - (sp + gg) / 2, 11 - (lt + gg) / 2, -1) * Box(sp + gg, lt + gg, sp + 2, align=Align.MIN)
        A = A - Pos(x, 3.3, sp - 0.6) * etichetta(gg)
    # B) linguetta campione, identica a quelle di seduta e schienale
    B = estrudi(arrotonda(sbox(0, 0, 18, 14), 2), sp)
    B = B + Pos(18 - 0.5, 7 - lt / 2, 0) * Box(sp + 0.65, lt, sp, align=Align.MIN)
    # C) striscia "doga" con le fessure del tenone (bordo sottile come sulla seduta)
    bordo = 19.2 + w_fermo_in - t_tenone - gioco_manneken / 2
    C = Box(56, 14, sp, align=Align.MIN)
    for i, gg in enumerate(giochi_tenone):
        x = 7 + 10.5 * i
        C = C - Pos(x - 3 - gg / 2, bordo, -1) * Box(6 + gg, t_tenone + gg, sp + 2, align=Align.MIN)
        C = C - Pos(x, 9.5, sp - 0.6) * etichetta(gg)
    return Compound([A, Pos(0, 26, 0) * B, Pos(32, 26, 0) * C])


def test_tenone():
    pezzi = []
    for i in range(3):
        base = estrudi(arrotonda(sbox(0, 0, 14, 10), 1.5), t_manneken)
        pezzi.append(Pos(i * 18, 0, 0) * (base + Pos(4, 10 - 0.01, 0) * Box(6, sp, t_tenone, align=Align.MIN)))
    return Compound(pezzi)


# =====================================================================
#  ASSIEME e PIATTI DI STAMPA
# =====================================================================
def fianco_montato(lato):
    """lato = -1 (sinistro) o +1 (destro). Il fianco ruota: X = spessore, Y = u, Z = altezza."""
    loc = Plane(origin=(x_in, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)).location
    f = loc * fianco()
    return f if lato > 0 else mirror(f, Plane.YZ)


def seduta_montata():
    return (seduta_loc * Location((0, 0, -sp))) * seduta()


def schienale_montato():
    return (schienale_loc * Location((0, 0, -sp))) * schienale()


def manneken_montato(lato):
    fig = manneken(tocco == "due" or (tocco == "uno" and lato < 0))
    if lato > 0:
        fig = mirror(fig, Plane.YZ)
    loc = Plane(origin=(lato * x_manneken, w_fermo_in, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0)).location
    return (seduta_loc * loc) * fig


# [pezzo, rotazione, x, y]: Pos(x, y) * Rot(Z=rot) * pezzo. Disposizioni calcolate con una
# ricerca su griglia da 0.5 mm (almeno 2 mm tra i pezzi, area utile ~212 x 212 mm).
layout_panchina_x1 = [("fianco", 0, 45.84, 0.00), ("fianco_sx", 90, 190.96, 96.69),
                      ("seduta", 90, 4.30, 119.20), ("schienale", 90, 106.00, 154.20)]   # 28/11, 3 mm tra i pezzi
layout_fianchi_x4 = [("fianco", 0, 45.84, 0.00), ("fianco", -270, 210.96, 50.84),
                     ("fianco", 0, 47.84, 89.00), ("fianco", -180, 135.69, 201.96)]
FUNZIONI = {"fianco": fianco, "fianco_sx": fianco_sx, "seduta": seduta, "schienale": schienale, "coppia_manneken": coppia_manneken}


def piatto(layout):
    cache = {}
    pezzi = []
    for nome, rot, x, y in layout:
        cache.setdefault(nome, FUNZIONI[nome]())
        pezzi.append(Pos(x, y, 0) * Rot(0, 0, rot) * cache[nome])
    return Compound(pezzi)


def griglia(nome, colonne, righe, dx, dy, quanti=None):
    base = FUNZIONI[nome]()
    pezzi = []
    for r in range(righe):
        for c in range(colonne):
            if quanti is None or r * colonne + c < quanti:
                pezzi.append(Pos(c * dx, r * dy, 0) * base)
    return Compound(pezzi)


def conta_solidi(shape):
    return len(shape.solids())


if parte == "assemblato":
    ferro, legno, bronzo = "#1e1e20", "#b0804c", "#1e1e20"   # colori di serie (29/11): PLA nero e rovere
    show_object(fianco_montato(-1), id="fianco_sx", name="Fianco sinistro", options={"color": ferro})
    show_object(fianco_montato(1), id="fianco_dx", name="Fianco destro", options={"color": ferro})
    show_object(seduta_montata(), id="seduta", name="Seduta", options={"color": legno})
    show_object(schienale_montato(), id="schienale", name="Schienale", options={"color": legno})
    show_object(manneken_montato(-1), id="manneken_sx", name="Manneken sinistro", options={"color": bronzo})
    show_object(manneken_montato(1), id="manneken_dx", name="Manneken destro", options={"color": bronzo})
    if mostra_telefono:
        tel = schienale_loc * (Pos(-38, 0, 0) * Box(76, L_tel, 9, align=Align.MIN))
        cavo = Pos(0, inserzione, asse) * Rot(90, 0, 0) * Cylinder(2, spazio_cavo, align=(Align.CENTER, Align.CENTER, Align.MIN))
        overmold = Pos(-5.5, -20, asse - 3) * Box(11, 20, 6, align=Align.MIN)
        show_object(tel, id="telefono", name="Telefono (ingombro)", options={"color": "#8a8f95", "floating": True})
        show_object(schienale_loc * (cavo + overmold), id="cavo", name="Cavo USB-C", options={"color": "#d8d8d8", "floating": True})
elif parte == "fianco":
    show_object(fianco(), options={"expect_solids": 1})
elif parte == "fianco_sx":
    show_object(fianco_sx(), options={"expect_solids": 1})
elif parte == "seduta":
    show_object(seduta(), options={"expect_solids": 1})
elif parte == "schienale":
    show_object(schienale(), options={"expect_solids": 1})
elif parte == "manneken":
    c = coppia_manneken()
    show_object(c, options={"expect_solids": 2})
elif parte == "piatto_panchina_x1":
    show_object(piatto(layout_panchina_x1), options={"expect_solids": 4})
elif parte == "piatto_fianchi_x4":        # 4 fianchi DESTRI
    show_object(piatto(layout_fianchi_x4), options={"expect_solids": 4})
elif parte == "piatto_fianchi_sx_x4":     # 4 fianchi SINISTRI: lo stesso piatto, speculare
    # speculare di quello destro pezzo per pezzo (lo specchio del piatto intero non e' valido)
    show_object(piatto([("fianco_sx", -r, -x, y) for _, r, x, y in layout_fianchi_x4]),
                options={"expect_solids": 4})
elif parte == "piatto_sedute_x8":
    show_object(griglia("seduta", 2, 4, 102, 44), options={"expect_solids": 8})
elif parte == "piatto_sedute_x2":           # (4/12) ristampa di 2 sedute
    show_object(griglia("seduta", 2, 1, 102, 44), options={"expect_solids": 2})
elif parte == "piatto_schienali_x6":
    show_object(griglia("schienale", 2, 3, 102, 65), options={"expect_solids": 6})
elif parte == "piatto_manneken":
    righe = -(-coppie_per_piatto // mp_colonne)
    show_object(griglia("coppia_manneken", mp_colonne, righe, 34, 56, coppie_per_piatto),
                options={"expect_solids": 2 * coppie_per_piatto})
elif parte == "test_giunti":
    show_object(test_giunti(), options={"expect_solids": 3})
elif parte == "prova_tenoni":
    show_object(prova_tenoni(), options={"expect_solids": 3})
elif parte == "test_tenone":
    show_object(test_tenone(), options={"expect_solids": 3})
else:
    raise ValueError(f"parte sconosciuta: {parte}")
