# =====================================================================
#  Copritasto clacson  —  ricostruzione in build123d (B-rep)
#  Obiettivo: silhouette fedele allo schizzo e tetto a volta bombato.
#
#  Sistema di riferimento:
#    X = lato lungo  (0 = lato sinistro basso/stretto)
#    Y = lato corto  (0 = bordo "davanti", in basso nella vista dall'alto)
#    Z = altezza     (0 = bordo inferiore del guscio)
#
#  Fase corrente: SILHOUETTE in pianta, per validare la forma dall'alto
#  prima di curare profilo laterale, cavita' e clip.
# =====================================================================

# ---- Pianta: PARALLELOGRAMMA ricavato dalla foto (2026-11-18) ----
# Contorno estratto dalla foto dall'alto dell'originale (auto1.pdf, pag. 1,
# pezzo nero su fondo chiaro), adattato a un quadrilatero con 4 raccordi
# (errore medio ~0,15 mm), scalato sulla lunghezza 38,92 e specchiato in X
# (la foto e' nel verso della versione specchiata).
# I lati corti sono INCLINATI e nello stesso verso: destro (testata alta) ~8 gradi,
# sinistro (testata bassa) ~18 gradi. Angoli ottusi molto arrotondati.
# Verifica: diagonale tra gli angoli acuti 41,36 (misurata 41,17); tra gli
# ottusi il calibro legge 30..36 secondo l'inclinazione (misurata 32,18).
L        = 38.92   # ingombro in X (lunghezza totale)

P_BL = (-2.353, 0.0)       # vertici VIVI (prima del raccordo), telaio non specchiato
P_BR = (36.620, 0.0)
P_TR = (40.113, 25.966)
P_TL = (4.546, 20.839)
r_BL = 6.12    # acuto
r_BR = 10.75   # ottuso, largo
r_TR = 7.12    # acuto
r_TL = 11.51   # ottuso, il piu' largo
corner_pts = [P_BL, P_BR, P_TR, P_TL]
corner_r   = [r_BL, r_BR, r_TR, r_TL]

# Il tetto si costruisce con sezioni parallele al lato corto ALTO (destro):
# coordinata "inclinata" x' = x - k_testa * y (x' = x sul bordo davanti y=0).
k_testa = (P_TR[0] - P_BR[0]) / (P_TR[1] - P_BR[1])     # dx/dy del lato destro
x_alto  = P_BR[0]            # x' della testata alta (linea del lato destro)
x_basso = P_BL[0]            # x' di riferimento della testata bassa
# bordo dietro (lato lungo alto): y = a_dietro + b_dietro * x
b_dietro = (P_TR[1] - P_TL[1]) / (P_TR[0] - P_TL[0])
a_dietro = P_TL[1] - b_dietro * P_TL[0]


def plan_wire():
    """Contorno chiuso in pianta con 4 raggi d'angolo distinti."""
    with BuildLine() as ln:
        Polyline(*corner_pts, close=True)
        # raccorda ogni vertice con il suo raggio; i vertici della
        # Polyline chiusa sono i 4 punti vivi, in ordine
        for p, r in zip(corner_pts, corner_r):
            v = ln.vertices().sort_by_distance(Vector(*p))[0]
            fillet(v, radius=r)
    return ln.line


# ---- Altezze del corpo (dallo schizzo, mm) ----
# Il cielo e' una VOLTA bombata, non un piano inclinato. Quote agli angoli:
# Quote davanti tarate sullo schema del 2026-11-11 (reference/schema.png):
# altezza da terra (punta dei piedini, gambe da clip_len=9) 15.61 al lato
# corto basso e 18.71 a quello alto -> 6.61 e 9.71 sopra il bordo del guscio.
# z_FR e' piu' alta di 9.71 perche' il raccordo della testata (R_testa) abbassa
# la cima: tarata misurando la sagoma, il massimo risulta 18.71 da terra.
# Lo schizzo vecchio dava 6.84 / 10.08. Le quote dietro restano quelle vecchie.
z_FL = 6.40    # davanti-sinistra, tarata sulla sagoma: 15,61 da terra sulla testata bassa
z_FR = 10.07   # davanti-destra   (bordo Y=0, X=L), vedi sopra
z_BR = 8.51    # dietro-destra    (bordo Y=H, X=L)
z_BL = 5.3     # dietro-sinistra  (dallo schizzo lato sinistro ~4.9-5.9)

z_max = 11.0   # cresta della volta, un filo sopra z_FR

# ---- Corpo base: estrusione piena della silhouette ----
with BuildSketch(Plane.XY) as sk:
    add(plan_wire())
    make_face()

corpo = extrude(sk.sketch, amount=z_max + 5)

# ---- Tetto ----
# Dalla foto di testa (reference/side.png) il cielo NON e' una cupola
# simmetrica: e' una falda inclinata TRASVERSALMENTE.
#   - lato davanti (Y=0) ALTO, spigolo con raccordo stretto
#   - la superficie scende, leggermente bombata, verso il lato dietro
#   - lato dietro (Y=H) BASSO, chiuso da un raccordo ampio ("spalla tonda")
# Longitudinalmente sale da sinistra (X=0) a destra (X=L).
# Lo realizzo come LOFT di sezioni trasversali YZ, una per stazione X,
# ciascuna larga quanto il pezzo in quel punto (il lato dietro e' obliquo).

from math import degrees, atan2, sqrt, pi, sin

r_front   = 1.5    # raggio del raccordo stretto sul lato davanti (mm)
r_back    = 4.5    # raggio del raccordo ampio sul lato dietro (mm)
crown     = 0.4    # bombatura della falda a meta' larghezza (mm)
sporgenza = 0.3    # la sezione deborda dalla pianta, la pianta la rifila

# Testata ALTA (X=L) arrotondata: nello schema laterale e nello schizzo vecchio
# lo spigolo tetto/testata sul lato corto alto e' molto tondo, quello basso no.
# Non uso il fillet di OCC (si propaga lungo tutto il contorno tangente): il
# tetto cala con un arco di raggio R_testa negli ultimi R_testa mm in X.
# Sul tratto dritto della testata e' un raccordo esatto; sugli angoli in
# pianta (gia' arrotondati) il calo alla parete e' minore e sfuma da solo.
R_testa = 4.0      # raggio del raccordo sulla testata alta (mm)

def calo_testata(x, r=None):
    """Quanto si abbassa il tetto alla stazione x' per l'arco di raggio r
    (centro a x' = x_alto - R_testa: archi concentrici per guscio e cavita')."""
    r = R_testa if r is None else r
    u = x - (x_alto - R_testa)
    if u <= 0:
        return 0.0
    u = min(u, r)
    return r - sqrt(r * r - u * u)

def larghezza(x):
    """Y del bordo dietro lungo la sezione inclinata che parte da (x', 0)."""
    return (a_dietro + b_dietro * x) / (1 - b_dietro * k_testa)

def quote_bordi(x):
    """(quota lato davanti, quota lato dietro) alla stazione x'."""
    t = (x - x_basso) / (x_alto - x_basso)
    zf = z_FL + (z_FR - z_FL) * t
    zb = z_BL + (z_BR - z_BL) * t
    return zf, zb

def quota_tetto(x, y):
    """Quota Z approssimata della falda in (x,y), senza i raccordi di bordo.
    Usata solo come ripiego per posare i bollini."""
    x = x - k_testa * y                     # coordinata inclinata
    zf, zb = quote_bordi(x)
    s = max(0.0, min(1.0, y / larghezza(x)))
    return zf + (zb - zf) * s + 4 * crown * s * (1 - s)

def arco_trasversale(x, r_calo=None):
    """Faccia-sezione nel piano YZ alla stazione x: fianco davanti, falda
    ad arco poco bombato che scende verso dietro, fianco dietro; poi i due
    spigoli alti raccordati (stretto davanti, ampio dietro). Tutti archi e
    rette tangenti: niente ondulazioni da spline.
    r_calo: raggio dell'arco della testata (default R_testa; la cavita' usa
    R_testa - top_thk, concentrico, cosi' il cielo resta spesso top_thk)."""
    zf, zb = quote_bordi(x)
    c = calo_testata(x, r_calo)
    zf, zb = zf - c, zb - c
    rb = min(r_back, zb - 0.4)        # sulla testata il fianco dietro e' basso
    # piano verticale parallelo alla testata alta, passante per (x', 0):
    # le coordinate locali lungo il piano sono allungate di f rispetto a Y
    f = sqrt(1 + k_testa * k_testa)
    W = larghezza(x) * f
    y0, y1 = -sporgenza, W + sporgenza
    ym = 0.5 * (y0 + y1)
    piano = Plane(origin=(x, 0, 0), x_dir=(k_testa / f, 1 / f, 0),
                  z_dir=(1 / f, -k_testa / f, 0))
    with BuildSketch(piano) as s:
        with BuildLine():
            Line((y0, 0.0), (y0, zf))                                  # fianco davanti
            ThreePointArc((y0, zf), (ym, 0.5 * (zf + zb) + crown), (y1, zb))  # falda
            Line((y1, zb), (y1, 0.0))                                  # fianco dietro
            Line((y1, 0.0), (y0, 0.0))                                 # base
        make_face()
        vf = s.vertices().sort_by_distance(Vector(y0, zf, 0))[0]  # coord. locali
        fillet(vf, radius=r_front)
        vb = s.vertices().sort_by_distance(Vector(y1, zb, 0))[0]
        fillet(vb, radius=rb)
    return s.sketch

# loft delle sezioni, poi intersezione col corpo base (silhouette in pianta)
# stazioni regolari + fitte nella testata alta, dove il tetto cala ad arco
# (in x': dalla testata bassa, oltre la pianta, fino alla linea della testata alta)
x_min_tetto = min(P_BL[0], P_TL[0] - k_testa * P_TL[1]) - 0.5
stazioni = sorted(set(
    [x_min_tetto + (x_alto - R_testa - 1.0 - x_min_tetto) * k / 7 for k in range(0, 8)] +
    [x_alto - R_testa * (1 - k / 8) for k in range(0, 8)] + [x_alto - 0.001]))
sezioni = [arco_trasversale(x) for x in stazioni]
tetto = loft(sezioni)

corpo = corpo & tetto


# ---- Raccordo morbido dello spigolo tetto/fianco ----
# Lo spigolo perimetrale in alto (dove la cupola incontra il fianco)
# nell'originale e' arrotondato. Raccordo gli spigoli piu' alti.
# Nota: la morbidezza dello spigolo tetto/fianco e' gia' data dalla
# spline della sezione trasversale (vedi arco_trasversale), che arriva
# quasi tangente al fianco. Niente fillet esplicito qui: su questa volta
# a spline il raccordo perimetrale e' fragile e fa fallire lo shell.

# =====================================================================
#  Svuotamento interno (guscio a parete costante)
# =====================================================================
wall    = 1.78   # spessore parete laterale
top_thk = 1.6    # spessore del cielo (STIMA)

guscio_pieno = corpo   # riferimento del volume pieno

# Costruisco la CAVITA' come una copia interna del corpo: stessa volta,
# rimpicciolita di 'wall' sui lati (contorno in pianta offsettato verso
# l'interno) e ribassata di 'top_thk' sotto il cielo. Questo e' robusto
# dove l'offset/shell di OCC fallisce sulla volta a spline.

def plan_wire_inset(delta):
    """Contorno in pianta rientrato di 'delta' (offset 2D verso l'interno)."""
    with BuildSketch(Plane.XY) as s:
        add(plan_wire())
        make_face()
    inner = offset(s.sketch, amount=-delta, kind=Kind.INTERSECTION)
    return inner

# base interna estrusa
cav_sk = plan_wire_inset(wall)
cav = extrude(cav_sk, amount=z_max + 5)

# volta interna: come il tetto ma abbassata di top_thk, cosi' il cielo
# ha spessore costante. Rifaccio il loft delle sezioni traslate in -Z.
cav_sezioni = []
for x in stazioni:
    sec = arco_trasversale(x, R_testa - top_thk)
    cav_sezioni.append(sec.moved(Location((0, 0, -top_thk))))
cav_tetto = loft(cav_sezioni)
cav = cav & cav_tetto

# la cavita' deve essere aperta sul fondo: parte sotto z=0
corpo = guscio_pieno - cav

from math import cos, sin, pi

# =====================================================================
#  Clip a scatto (4, agli angoli, orientate in diagonale)
# =====================================================================
clip_len    = 9.0    # lunghezza gamba sotto il guscio
clip_w_top  = 4.9    # larghezza gamba all'attacco (PDF: 4,9 - prima letto 4,3)
clip_w_bot  = 3.17   # larghezza gamba in punta
clip_thk    = 2.12   # spessore gamba
clip_depth  = 3.11   # profondita' totale gamba + dente
hook_h      = 2.54   # altezza del dente (vista frontale)
hook_face   = 1.18   # parete verticale del dente, sotto c'e' lo smusso dritto

clip_hook_p = clip_depth - clip_thk   # sporgenza del dente OLTRE il contorno esterno
clip_up     = 0.5                     # la gamba risale nella parete per fondersi

# Le gambe partono dalla superficie ESTERNA del corpo e ne seguono il contorno
# (sugli angoli stretti una gamba larga 4,9 esce dall'arco e prosegue sui lati).
# Costruzione: un ANELLO lungo tutto il perimetro col profilo della linguetta
#   - gamba: dal contorno verso l'interno per clip_thk
#   - dente: sporge clip_hook_p, parete verticale hook_face, sotto smusso dritto
# e per ogni angolo una FASCIA rastremata (4,9 -> 3,17) che ne ritaglia un pezzo.
def pianta(d):
    """Faccia della pianta, offset di d (d>0 verso l'esterno)."""
    with BuildSketch(Plane.XY) as s:
        add(plan_wire())
        make_face()
    if abs(d) < 1e-9:
        return s.sketch
    return offset(s.sketch, amount=d, kind=Kind.ARC if d > 0 else Kind.INTERSECTION)

def a_quota(face, z):
    return face.moved(Location((0, 0, z)))

z_fondo  = -clip_len
z_dente0 = z_fondo + hook_h - hook_face          # fine smusso / inizio parete
z_dente1 = z_fondo + hook_h                      # sottosquadro
interno  = extrude(a_quota(pianta(-clip_thk), z_fondo - 1), amount=clip_len + 3)
gamba    = extrude(a_quota(pianta(0), z_fondo), amount=clip_len + clip_up)
parete   = extrude(a_quota(pianta(clip_hook_p), z_dente0), amount=hook_face)
smusso   = loft([a_quota(pianta(0), z_fondo), a_quota(pianta(clip_hook_p), z_dente0)])
anello_clip = (gamba + parete + smusso) - interno

def fascia_clip():
    """Fascia rastremata centrata sull'asse X locale (X = verso l'esterno)."""
    w_up = clip_w_top + (clip_w_top - clip_w_bot) * clip_up / clip_len
    with BuildSketch(Plane.YZ) as t:
        with BuildLine():
            Polyline((-w_up / 2, clip_up), (w_up / 2, clip_up),
                     (clip_w_bot / 2, -clip_len), (-clip_w_bot / 2, -clip_len),
                     close=True)
        make_face()
    f = extrude(t.sketch, amount=8, both=True)
    # solo dal lato del punto di contatto: da -(clip_thk+2) a +(dente+2)
    lim = Box(clip_thk + clip_hook_p + 4, 20, 4 * clip_len,
              align=(Align.MIN, Align.CENTER, Align.CENTER)).translate((-(clip_thk + 2), 0, 0))
    return f & lim

# Posizione: punto del raccordo sulla bisettrice dell'angolo (centro del
# raccordo a distanza r/sin(theta/2) dal vertice), fascia orientata lungo la
# bisettrice verso l'esterno.
from math import acos, hypot
fascia0 = fascia_clip()
clips = []
n_c = len(corner_pts)
for i, ((cx, cy), r) in enumerate(zip(corner_pts, corner_r)):
    (px, py), (nx, ny) = corner_pts[i - 1], corner_pts[(i + 1) % n_c]
    l1, l2 = hypot(px - cx, py - cy), hypot(nx - cx, ny - cy)
    u1 = ((px - cx) / l1, (py - cy) / l1)
    u2 = ((nx - cx) / l2, (ny - cy) / l2)
    half = acos(u1[0] * u2[0] + u1[1] * u2[1]) / 2.0
    bx, by = u1[0] + u2[0], u1[1] + u2[1]
    lb = hypot(bx, by)
    bx, by = bx / lb, by / lb                      # bisettrice verso l'interno
    k = r / sin(half)
    cen = (cx + bx * k, cy + by * k)               # centro del raccordo
    pc = (cen[0] - bx * r, cen[1] - by * r)        # punto di contatto sul contorno
    a = degrees(atan2(-by, -bx))                   # direzione verso l'esterno
    f = fascia0.rotate(Axis.Z, a).translate((pc[0], pc[1], 0))
    clips.append(anello_clip & f)

corpo = corpo + sum(clips[1:], clips[0])

# =====================================================================
#  Bollini INCAVATI (fossette) sul tetto (griglia come nell'originale)
# =====================================================================
domes   = True
dome_d  = 3.8
dome_h  = 0.7    # profondita' della fossetta
# Posizioni ricavate il 2026-11-18 dalla foto dall'alto dell'originale
# (auto1.pdf pag. 1, coerenti entro ~1 mm con reference/comparison.jpg), riportate nel telaio NON specchiato (x = L - x_foto).
# File centrale: 2 fossette dal lato alto (X grande), poi la trombetta, poi 1.
dome_pos = [
    (33.2,19.9),(27.0,20.1),(21.0,19.3),(14.9,18.0),(8.7,16.3),   # fila lato dietro
    (33.0,12.8),(12.6,11.8),(6.2,11.0),                           # fila centrale
    (30.3,5.8),(23.8,5.0),(17.7,5.0),(11.2,5.1),(4.8,5.3),        # fila lato davanti
]
if domes:
    # Ogni bollino = FOSSETTA incavata nel tetto (come nell'originale):
    # sfera il cui punto piu' basso sta dome_h SOTTO la superficie,
    # sottratta dal corpo. Resta una calotta concava di diametro dome_d.
    R_dome = (dome_d*dome_d/4 + dome_h*dome_h) / (2*dome_h)

    def quota_reale(px, py):
        """Z della superficie del tetto in (px,py): raggio verticale dall'
        alto verso il basso contro il corpo pieno, primo impatto."""
        ax = Axis((px, py, z_max + 20), (0, 0, -1))
        hits = guscio_pieno.find_intersection_points(ax)
        zs = [p[0].Z for p in hits] if hits else []
        return max(zs) if zs else quota_tetto(px, py)

    fossette = []
    for (px, py) in dome_pos:
        zs = quota_reale(px, py)
        fossette.append(Sphere(radius=R_dome).translate((px, py, zs - dome_h + R_dome)))
    # il cielo e' spesso top_thk: la fossetta non deve sfondarlo
    assert dome_h < top_thk - 0.5, "fossette troppo profonde per il cielo"
    corpo = corpo - sum(fossette[1:], fossette[0])

# =====================================================================
#  Simbolo clacson inciso sul tetto (zona centrale-sinistra)
# =====================================================================
horn       = True
horn_depth = 0.45        # profondita' dell'incisione
horn_pos   = (17.2, 12.9) # centro del bordo del bocchino (dalla foto dell'originale)

# manico della trombetta (sotto la canna)
handle_cx = horn_pos[0] + 3.2   # centro dell'ansa in X
handle_w  = 3.6                 # larghezza esterna dell'ansa
handle_h  = 2.7                 # quanto scende sotto l'asse della canna
handle_r  = 1.2                 # raggio degli angoli
handle_t  = 0.6                 # spessore del tratto

def horn_sketch():
    """Trombetta stilizzata, bocca verso destra:
      - bordo del bocchino: asola verticale arrotondata
      - coppa del bocchino che si stringe nella canna
      - canna sottile
      - campana a svasatura ESPONENZIALE (come uno strumento vero)
      - bocca bombata (arco) verso l'esterno
    Sta nella fascia centrale libera tra le file di bollini."""
    from math import exp, log
    ox, oy = horn_pos
    rim_w, rim_h = 0.7, 2.4          # bordo del bocchino
    x_cup0, x_cup1 = ox + 0.2, ox + 1.6
    hw_cup = 0.85                    # mezza larghezza coppa all'imbocco
    hw_tube = 0.38                   # mezza larghezza canna
    x_fl0, x_fl1 = ox + 4.4, ox + 9.9    # inizio / fine svasatura (bocca a ~10,5 dal bocchino, come l'originale)
    hw_bell = 2.9                    # mezza apertura della campana
    bulge = 0.7                      # bombatura della bocca

    k = log(hw_bell / hw_tube) / (x_fl1 - x_fl0)
    n = 7
    flare = [(x_fl0 + (x_fl1 - x_fl0) * i / n,
              hw_tube * exp(k * (x_fl1 - x_fl0) * i / n)) for i in range(1, n + 1)]
    top = ([(x_cup0, hw_cup), (x_cup1, hw_tube), (x_fl0, hw_tube)]
           + flare)
    with BuildSketch(Plane.XY) as s:
        with BuildLine():
            # coppa (rettilinea) + canna
            Polyline(*[(x, oy - y) for (x, y) in top[:3]][::-1])
            Spline(*[(x, oy - y) for (x, y) in top[2:]])           # svasatura sotto
            ThreePointArc((x_fl1, oy - hw_bell), (x_fl1 + bulge, oy),
                          (x_fl1, oy + hw_bell))                    # bocca
            Spline(*[(x, oy + y) for (x, y) in top[2:]][::-1])     # svasatura sopra
            Polyline(*[(x, oy + y) for (x, y) in top[:3]][::-1])
            Line((x_cup0, oy + hw_cup), (x_cup0, oy - hw_cup))
        make_face()
        # bordo del bocchino
        with Locations((ox, oy)):
            SlotCenterToCenter(rim_h - rim_w, rim_w, rotation=90)

    # MANICO: ansa a "U" arrotondata sotto la canna, tra coppa e campana.
    # Anello (rettangolo raccordato meno il suo interno) tenuto solo sotto
    # l'asse della canna, cosi' i due bracci si innestano nel tubo.
    with BuildSketch(Plane.XY) as m:
        with Locations((handle_cx, oy)):
            RectangleRounded(handle_w, 2 * handle_h, handle_r)
            RectangleRounded(handle_w - 2 * handle_t, 2 * (handle_h - handle_t),
                             handle_r - handle_t, mode=Mode.SUBTRACT)
        with Locations((handle_cx, oy + handle_h)):
            Rectangle(handle_w + 1, 2 * handle_h, mode=Mode.SUBTRACT)
    return s.sketch + m.sketch

if horn:
    sk_h = horn_sketch()
    # prisma verticale del simbolo
    prisma = extrude(sk_h, amount=z_max + 20)
    # colonna piena sotto il simbolo
    colonna = prisma & guscio_pieno
    # guscio abbassato di horn_depth: cio' che sta sopra e' il solco
    giu = guscio_pieno.translate((0, 0, -horn_depth))
    solco = colonna - giu
    if solco.volume > 1e-3:
        corpo = corpo - solco

# =====================================================================
#  Versione SPECCHIATA lungo il lato corto
# =====================================================================
# Specchio rispetto al piano parallelo al lato corto (YZ) passante per meta'
# lunghezza: sinistra e destra si scambiano, la sagoma resta in X 0..L.
# specchiato=False ridà la versione originale.
specchiato = True
if specchiato:
    corpo = corpo.mirror(Plane.YZ.offset(L / 2))

show_object(corpo)
