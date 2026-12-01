# =====================================================================
#  CUBI_NATALE  —  kit di costruzione a cubi "voxel" con meccanismi
#  Regalo di Natale 2026 (cugino, 12 anni). Modello build123d parametrico.
#
#  SISTEMA (griglia P = 15 mm, spessore unico SPESS = 5 mm):
#    - Tutti i pezzi strutturali hanno lo STESSO spessore SPESS dove passa
#      un perno: parete dei cubi, listelli, piastre.
#    - PERNI a scatto lunghi 2 × SPESS: uniscono sempre DUE pezzi, restano a
#      filo e le creste scattano sulla faccia lontana di ciascuno (nella
#      svasatura dei listelli o nella cavità dei cubi). Non c'è un lato giusto.
#    - CUBI cavi (parete SPESS, foro su ogni faccia): i perni non sporgono
#      nella cavità, quindi si usano tutte e 6 le facce insieme.
#    - LISTELLI e PIASTRE pieni, spessi SPESS, svasati su entrambe le facce:
#      reversibili. Listello = piastra di 1 × n celle.
#    - ASSI a doppio piatto (D = 4,8, piatti a 3,8): girano liberi nei fori,
#      bloccano in rotazione ingranaggi, manovella, rocchetto.
#    - INGRANAGGI modulo 1,5: z1 + z2 = 20 * n  ->  interasse n * P.
#      10+30 a 2 celle (rapporto 1:3), 20+20 a 2 celle (1:1).
#      Correzione di dentatura +X_CORR sul 10 denti (evita il sottotaglio),
#      -X_CORR sul 30: la somma è 0, quindi l'interasse resta 30 mm.
#
#  Riferimento: ogni pezzo è modellato già nell'orientamento di stampa,
#    Z = 0 faccia sul piatto. X, Y nel piano del piatto.
#
#  parte = "piatto_test" | "cubo" | "trave3" | "perno" | "asse" |
#          "ingr10" | "ingr30" | "manovella" | "rocchetto" |
#          "listello" (N_FORI) | "piastra" (NX × NY) | "gancio" | "cucchiaio"
# =====================================================================
from math import pi, cos, sin, tan, acos, sqrt

# ---- Parametri ----
parte = "piatto_test"
tipo_minerale = "ferro"   # per parte="minerali": carbone (PLA nero), ferro (PLA bianco), oro (PLA rovere)
n_minerali = 3

P = 15.0          # passo della griglia = lato del cubo (mm)
SPESS = 5.0       # spessore unico: parete dei cubi, listelli, piastre (mm)
PARETE = SPESS
SVASO_D = 6.4     # svasatura dei fori su listelli e piastre (sede della cresta)
SVASO_H = 0.8
D_FORO = 5.3      # foro dei blocchi (mm). Calibro 27/11: 5,2 stretto, 5,4 un po' largo
SMUSSO = 0.5      # smusso degli spigoli esterni (anche anti "piede d'elefante")

# Perno a scatto (stampato sdraiato su un piatto, i bracci flettono nel piano XY)
D_PERNO = 4.8     # gambo nella parete. Prova PETG 29/11 (giro 2): gambo 4,8 + cresta 5,4 (variante II) = gioco giusto
D_DENTE = 5.4     # cresta, clip in PETG (giro 2: 5,3 lenta, 5,4 giusta). Resta il difetto: affonda nel cubo (vedi BRIEF)
H_PIATTI = 3.8    # distanza tra i piatti del perno (appoggio sul piatto di stampa)
FESSURA = 1.4     # larghezza della fessura che rende elastici i bracci
PIENO = 1.6       # tratto pieno al centro del perno (dove lavora a taglio)
LUNG_DENTE = 0.25 # tratto cilindrico della cresta
INVITO = 0.35     # smusso d'imbocco in punta

# Collarino della clip e sedi a croce sulle facce esterne dei cubi (prova del 30/11).
# Collarino Ø6,2 spesso 1,2, tagliato dai piatti della clip (3,8): sta per 0,6 in ciascuno dei due cubi,
# nella sede a croce (due fessure incrociate). Ferma la clip (non affonda) e, coi suoi lati piatti,
# impedisce ai due cubi di ruotare. Ø6,2 entra anche nella svasatura Ø6,4 di listelli e piastre.
D_COLLARE, H_COLLARE = 6.2, 1.2
PROF_SEDE = 0.65                 # profondità della sede a croce (2 × 0,65 > 1,2: le facce si toccano)
GIOCHI_SEDE_PROVA = [0.2, 0.35, 0.5]   # gioco della sede sulla larghezza del collarino: 1 cubo per variante
GIOCO_SEDE = 0.2                 # 1/12: coppia 1+2 ok (facce a contatto, cedono appena con forza) → la più stretta

# Vite senza fine: stampata in piedi, il foro a D verticale esce più stretto (5,3 → ~5,05). Con costolina
# 0,5 l'asta 4,0 non entra (1/12) → costolina più bassa. Prova: 0,3 / 0,15 (tacche radiali 1–2)
NERV_VITE = 0.3
NERV_VITE_PROVA = [0.3, 0.15]

# Asse a doppio piatto
D_ASSE = 4.85     # tondo dell'asta: gira nei cubi. PETG 29/11: 4,9 fatica nei fori laterali dei cubi, 4,8 gira
PIATTI_ASSE = 4.0 # piatti: fanno presa nei fori a D (il tondo non tocca: foro 5,45). Mozzi PETG (30/11): 3,9 balla,
                  # 4,0 (aste II del giro 2) giusto. Nei mozzi PLA 3,9 bastava: 4,0 lì è più dura
D_DD, PIATTI_DD = 4.8, 3.8  # base dei fori a D dei mozzi (+ GIOCO_DD): tarati così, NON seguono l'asta
L_ASSE = 40.0
GIOCO_DD = 0.65   # gioco del foro a D nei mozzi. Calibro 27/11: 0,6 non entra, 0,7 troppo largo
NERV_DD = 0.5     # costoline nei fori a D: sporgenza (mm). Calibro 29/11: 0,5 tiene l'asta nuova, la vecchia entra a mano
LARG_NERV_DD = 1.2  # larghezza alla base delle costoline (triangolari)
LUNG_NERV_DD = 6.0  # tratto con le costoline nei mozzi lunghi (29/11: puleggia da 19 troppo dura con costoline su tutta l'altezza)
SMUSSO_DD = 0.5   # smusso d'imbocco dei fori a D (il primo strato stampato restringe il foro)

# Ingranaggi
MODULO = 1.5
ALFA = 20.0       # angolo di pressione (gradi)
SPESS_INGR = 6.0
X_CORR = 0.3      # correzione di dentatura sul pignone da 10
GIOCO_DENTI = 0.15  # gioco tra i fianchi (riduce lo spessore del dente)
TESTA_MIN = 0.6   # spessore minimo in testa al dente (mm): sotto, l'ugello da 0,4 non lo fa

# Listelli e piastre
N_FORI = 7        # listello di default
NX, NY = 5, 5     # piastra di default

VARIANTI_DENTE = [5.5, 5.6, 5.7]
CAL_DD = [0.3, 0.4, 0.5, 0.6, 0.7]      # calibro: gioco dei fori a D (tacche 1..5 sul lato lungo)
CAL_TONDI = [5.2, 5.4, 5.6]             # calibro: fori tondi (tacche 1..3 sull'altro lato)   # per il piatto di test: 1, 2, 3 puntini

# =====================================================================
# Blocco cavo nx × ny × nz celle
# =====================================================================
def blocco(nx=1, ny=1, nz=1, gioco_sede=None, goccia=False, tacche=0):
    Lx, Ly, Lz = nx * P, ny * P, nz * P
    esterno = Box(Lx, Ly, Lz, align=(Align.MIN, Align.MIN, Align.MIN))
    esterno = chamfer(esterno.edges(), SMUSSO)
    interno = Box(Lx - 2 * PARETE, Ly - 2 * PARETE, Lz - 2 * PARETE,
                  align=(Align.MIN, Align.MIN, Align.MIN)).translate(
        (PARETE, PARETE, PARETE))
    b = esterno - interno
    r = D_FORO / 2
    # svasature sulla faccia INTERNA delle pareti: lì scatta la cresta del perno
    rs, hs = SVASO_D / 2, SVASO_H
    for i in range(nx):
        for j in range(ny):
            b -= Cylinder(rs, Lz - 2 * PARETE + 2 * hs, align=(Align.CENTER, Align.CENTER, Align.MIN)
                          ).translate(((i + .5) * P, (j + .5) * P, PARETE - hs))
    for i in range(nx):
        for k in range(nz):
            b -= Cylinder(rs, Ly - 2 * PARETE + 2 * hs, align=(Align.CENTER, Align.CENTER, Align.MIN)
                          ).rotate(Axis.X, -90).translate(((i + .5) * P, PARETE - hs, (k + .5) * P))
    for j in range(ny):
        for k in range(nz):
            b -= Cylinder(rs, Lx - 2 * PARETE + 2 * hs, align=(Align.CENTER, Align.CENTER, Align.MIN)
                          ).rotate(Axis.Y, 90).translate((PARETE - hs, (j + .5) * P, (k + .5) * P))
    # fori passanti lungo i tre assi, uno per cella: tagliano solo le pareti
    for i in range(nx):
        for j in range(ny):
            b -= Cylinder(r, Lz + 2, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate(
                ((i + .5) * P, (j + .5) * P, -1))
    for i in range(nx):
        for k in range(nz):
            b -= Cylinder(r, Ly + 2, align=(Align.CENTER, Align.CENTER, Align.MIN)).rotate(
                Axis.X, -90).translate(((i + .5) * P, -1, (k + .5) * P))
    for j in range(ny):
        for k in range(nz):
            b -= Cylinder(r, Lx + 2, align=(Align.CENTER, Align.CENTER, Align.MIN)).rotate(
                Axis.Y, 90).translate((-1, (j + .5) * P, (k + .5) * P))
    if goccia:      # fori orizzontali a goccia (punta in su, fianchi a 45°): escono tondi e non schiacciati
        q = r / sqrt(2)
        tri = Face(Wire.make_polygon([Vector(0, 0, 0), Vector(q, q, 0), Vector(0, r * sqrt(2), 0),
                                      Vector(-q, q, 0)], close=True))
        pr = extrude(tri, amount=max(Lx, Ly) + 2)                 # lungo Z, punta verso +Y
        pr_y = pr.rotate(Axis.X, -90)                               # lungo +Y, punta verso +Z
        pr_y = pr_y.translate((0, -1 - pr_y.bounding_box().min.Y, 0))
        pr_x = pr.rotate(Axis.X, -90).rotate(Axis.Z, -90)           # lungo +X, punta verso +Z
        pr_x = pr_x.translate((-1 - pr_x.bounding_box().min.X, 0, 0))
        for i in range(nx):
            for k in range(nz):
                b -= pr_y.translate(((i + .5) * P, 0, (k + .5) * P))
        for j in range(ny):
            for k in range(nz):
                b -= pr_x.translate((0, (j + .5) * P, (k + .5) * P))
    if gioco_sede is not None:   # sedi a croce del collarino su tutte le facce esterne
        sede = sede_croce(gioco_sede)                               # da z=-PROF_SEDE a z=+1
        giu = sede.rotate(Axis.X, 180)
        for i in range(nx):
            for j in range(ny):
                c = ((i + .5) * P, (j + .5) * P)
                b -= sede.translate((*c, Lz)); b -= giu.translate((*c, 0))
        for i in range(nx):
            for k in range(nz):
                c = ((i + .5) * P, (k + .5) * P)
                b -= sede.rotate(Axis.X, -90).translate((c[0], Ly, c[1]))
                b -= sede.rotate(Axis.X, 90).translate((c[0], 0, c[1]))
        for j in range(ny):
            for k in range(nz):
                c = ((j + .5) * P, (k + .5) * P)
                b -= sede.rotate(Axis.Y, 90).translate((Lx, c[0], c[1]))
                b -= sede.rotate(Axis.Y, -90).translate((0, c[0], c[1]))
    for t in range(tacche):     # segno della variante: tacche sullo spigolo di sopra, vicino a un angolo
        b -= Box(0.8, 2.0, 0.6, align=(Align.CENTER, Align.MIN, Align.MAX)).translate((2.5 + t * 1.8, 0, Lz))
    return b

# =====================================================================
# Piastra / listello nx × ny celle: piena, spessa SPESS, fori svasati sulle
# due facce (reversibile). Si stampa piatta.
# =====================================================================
def sede_croce(g=None):
    """Sede a croce del collarino (due fessure incrociate), da z=-PROF_SEDE a z=+1: si sottrae su una faccia."""
    g = GIOCO_SEDE if g is None else g
    w, t = D_COLLARE + g, H_PIATTI + g
    return (Box(w, t, PROF_SEDE + 1, align=(Align.CENTER, Align.CENTER, Align.MIN))
            + Box(t, w, PROF_SEDE + 1, align=(Align.CENTER, Align.CENTER, Align.MIN))).translate((0, 0, -PROF_SEDE))

def piastra(nx=NX, ny=NY, sede=None):
    """sede = gioco della sede a croce (oltre alla svasatura tonda, sulle due facce); None = come prima.
    Tutti i fori e le sedi si tolgono con UNA sottrazione (50 sottrazioni una per una: troppo lento)."""
    Lx, Ly = nx * P, ny * P
    p = Box(Lx, Ly, SPESS, align=(Align.MIN, Align.MIN, Align.MIN))
    p = chamfer(p.edges(), SMUSSO)
    utensili = []
    foro = Cylinder(D_FORO / 2, SPESS + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    svaso = Cylinder(SVASO_D / 2, SVASO_H + 1, align=(Align.CENTER, Align.CENTER, Align.MIN))
    sc = sede_croce(sede) if sede is not None else None
    for i in range(nx):
        for j in range(ny):
            c = ((i + .5) * P, (j + .5) * P)
            utensili += [foro.translate((*c, -1)), svaso.translate((*c, SPESS - SVASO_H)),   # svasature
                         svaso.translate((*c, -1))]                                         # sulle due facce
            if sc is not None:
                utensili += [sc.translate((*c, SPESS)), sc.rotate(Axis.X, 180).translate((*c, 0))]
    return p - Compound(children=utensili)

def listello(n=N_FORI, sede=None):
    return piastra(n, 1, sede)

# =====================================================================
# Perno a scatto: asse lungo X, centro in X = 0, sdraiato sul piatto
# =====================================================================
def perno(d_dente=D_DENTE, puntini=0, d_gambo=None, collare=False):
    """Lungo 2 × SPESS: le creste stanno alle due estremità e scattano sulla
    faccia lontana dei due pezzi uniti. Asse lungo X, centro in X = 0."""
    L2 = SPESS                            # metà lunghezza
    rg, rd = (D_PERNO if d_gambo is None else d_gambo) / 2, d_dente / 2
    # la cresta deve stare tutta nella svasatura (ultimi SVASO_H mm del pezzo)
    x0 = SPESS - SVASO_H + 0.05           # inizio della rampa di ritenuta
    x1 = x0 + 0.15                        # retro della cresta, ripido: tiene
    x2 = x1 + LUNG_DENTE
    rp = rd - INVITO                      # punta smussata (imbocco a 45°)
    assert abs(x2 + INVITO - L2) < 0.05, "la cresta non finisce in punta"
    prof = [(-L2, 0), (-L2, rp), (-x2, rd), (-x1, rd), (-x0, rg),
            (x0, rg), (x1, rd), (x2, rd), (L2, rp), (L2, 0)]
    sez = Face(Wire.make_polygon([Vector(x, y, 0) for x, y in prof], close=True))
    p = revolve(sez, axis=Axis.X)
    if collare:     # battuta a metà: non affonda; RETTANGOLARE (spigoli vivi), tagliato dai piatti a 6,2 × 3,8:
        # gli spigoli (a 3,6 dal centro) non passano nei bracci larghi 4 della croce → i pezzi non ruotano.
        # (1/12: il collarino TONDO girava liscio nella croce: sporgeva solo 0,2 negli angoli)
        p += Box(H_COLLARE, D_COLLARE, 10)
    p = p & Box(2 * L2 + 2, 10, H_PIATTI)            # piatti sopra e sotto
    for seg in (1, -1):                               # fessure dalle due punte
        p -= Box(L2, FESSURA, 10, align=(Align.MIN if seg > 0 else Align.MAX,
                                         Align.CENTER, Align.CENTER)).translate(
            (seg * PIENO / 2, 0, 0))
    for n in range(puntini):                          # segno della variante
        y = (n - (puntini - 1) / 2) * 1.2
        p -= Cylinder(0.35, 1, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate(
            (0, y, H_PIATTI / 2 - 0.4))
    assert x0 > PIENO / 2 + 1.5, "bracci troppo corti"
    return p.translate((0, 0, H_PIATTI / 2))

# =====================================================================
# Sagoma a doppio piatto (asse e fori dei mozzi), lungo Z
# =====================================================================
def doppio_piatto(lung, gioco=0.0, z0=0.0, gioco_piatti=None):
    gp = gioco if gioco_piatti is None else gioco_piatti
    c = Cylinder((D_DD + gioco) / 2, lung, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return (c & Box(10, PIATTI_DD + gp, lung + 2,
                    align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((0, 0, -1))
            ).translate((0, 0, z0))

def foro_mozzo(h, nerv=None, gioco_piatti=None):
    """Foro a D passante per un mozzo alto h (da z=0 a z=h), con smusso
    d'imbocco SMUSSO_DD su tutte e due le facce e una COSTOLINA da
    schiacciare (crush ribs) a metà delle facce piatte: il foro resta largo
    (GIOCO_DD) e la tenuta la danno le costoline, che si deformano un po'
    quando entra l'asta. Così l'incastro regge le differenze tra un'asta e
    l'altra (±0,1 mm). nerv = quanto sporge la costolina (mm); ce n'è una sola (vedi sotto)."""
    nerv = NERV_DD if nerv is None else nerv
    gp = GIOCO_DD if gioco_piatti is None else gioco_piatti   # gioco sulle facce piatte (calibro PETG)
    f = doppio_piatto(h + 2, GIOCO_DD, -1, gp)
    yf = (PIATTI_DD + gp) / 2              # faccia piatta del foro
    # UNA costolina, sulla faccia piatta -Y. Fino al 29/11 il codice ne voleva due, ma quella su +Y
    # veniva estrusa verso il basso, fuori dal mozzo: tutti i pezzi stampati (e il calibro che ha dato
    # NERV_DD 0,5) ne hanno una sola, quindi si tiene così. Lungo Z sta in un tratto centrale di al
    # massimo LUNG_NERV_DD (il calibro era alto 6): nei mozzi lunghi (puleggia 19, vite 14, manovella 8)
    # il resto del foro fa solo da guida (29/11: puleggia troppo dura con la costolina su tutti i 19 mm).
    if h <= LUNG_NERV_DD:
        zn, ln = -2.0, h + 4                        # passante, come prima
    else:
        zn, ln = (h - LUNG_NERV_DD) / 2, LUNG_NERV_DD
    tri = [(-LARG_NERV_DD / 2, -(yf + 0.3)), (LARG_NERV_DD / 2, -(yf + 0.3)), (0, -(yf - nerv))]
    prisma = extrude(Face(Wire.make_polygon([Vector(x, y, 0) for x, y in tri], close=True)), amount=ln)
    pb = prisma.bounding_box()
    f -= prisma.translate((0, 0, zn - pb.min.Z))    # il verso dell'estrusione dipende dal giro del triangolo
    r = (D_DD + GIOCO_DD) / 2
    for z, verso in ((0, 1), (h, -1)):
        # cono a 45°: raggio r+SMUSSO_DD sulla faccia, r a profondità SMUSSO_DD
        cono = Cone(r + SMUSSO_DD + 1, r - 1, SMUSSO_DD + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
        if verso > 0:
            f += cono.translate((0, 0, -1))
        else:
            f += cono.rotate(Axis.X, 180).translate((0, 0, h + 1))
    return f

def asse(lung=L_ASSE, d=None, piatti=None, tacche=0):
    # sdraiato su un piatto: asse lungo X. tacche = segni incisi sulla faccia piatta di sopra,
    # vicino a una punta (varianti di prova): larghe 1, profonde 0,4, a 3 mm dalla punta
    d = D_ASSE if d is None else d
    piatti = PIATTI_ASSE if piatti is None else piatti
    a = Cylinder(d / 2, lung).rotate(Axis.Y, 90) & Box(lung + 2, 10, piatti)
    a = chamfer(a.edges().filter_by(GeomType.CIRCLE), 0.4)   # imbocco nei mozzi
    bb = a.bounding_box()
    a = a.translate((-bb.min.X, -bb.center().Y, -bb.min.Z))
    for t in range(tacche):
        a -= Box(1.0, 10, 1, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate(
            (3.5 + t * 2.2, 0, piatti - 0.4))
    return a

# =====================================================================
# Ingranaggio a evolvente (con correzione di dentatura x)
# =====================================================================
def ingranaggio(z, x=0.0, spess=SPESS_INGR):
    m, a = MODULO, ALFA * pi / 180
    inv = lambda t: tan(t) - t
    r = m * z / 2
    rb = r * cos(a)
    ra = r + m * (1 + x)
    rf = r - m * (1.25 - x)
    s = m * (pi / 2 + 2 * x * tan(a)) - GIOCO_DENTI   # spessore al primitivo
    psi = s / (2 * r)
    def theta(R):
        R = max(R, rb)
        return psi + inv(a) - inv(acos(rb / R))
    # testa accorciata se il dente diventa a punta: spessore in testa >= TESTA_MIN
    while 2 * ra * theta(ra) < TESTA_MIN:
        ra -= 0.02
    assert ra > r + 0.6 * m, f"addendum troppo corto (z={z}, x={x})"
    n = 12
    raggi = [max(rb, rf) + (ra - max(rb, rf)) * k / n for k in range(n + 1)]
    pts = []
    for i in range(z):
        phi = 2 * pi * i / z
        fianco = []
        if rf < rb:
            fianco.append((rf, theta(rb)))
        fianco += [(R, theta(R)) for R in raggi]
        dx = [(R, phi - t) for R, t in fianco]                 # dal fondo alla testa
        sx = [(R, phi + t) for R, t in reversed(fianco)]       # dalla testa al fondo
        pts += dx + sx
        # fondo tra i denti: due punti sul cerchio di piede
        a0 = phi + theta(rb if rf < rb else rf)
        a1 = phi + 2 * pi / z - theta(rb if rf < rb else rf)
        for k in (1, 2):
            pts.append((rf, a0 + (a1 - a0) * k / 3))
    vv = [Vector(R * cos(t), R * sin(t), 0) for R, t in pts]
    sez = Face(Wire.make_polygon(vv, close=True))
    g = extrude(sez, amount=spess)
    g -= foro_mozzo(spess)
    return g, ra

# =====================================================================
# Manovella e rocchetto (argano)
# =====================================================================
def manovella():
    braccio = 30.0
    b = extrude(SlotCenterToCenter(braccio, 11), amount=5).translate((braccio / 2, 0, 0))
    b += Cylinder(6, 8, align=(Align.CENTER, Align.CENTER, Align.MIN))          # mozzo
    b += Cylinder(3.2, 20, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((braccio, 0, 0))
    b -= foro_mozzo(8)                                # mozzo alto 8
    return b

def rocchetto():
    prof = [(0, 0), (11, 0), (11, 2), (5, 2.5), (5, 12), (11, 18), (11, 19), (0, 19)]
    sez = Face(Wire.make_polygon([Vector(x, 0, y) for x, y in prof], close=True))
    r = revolve(sez, axis=Axis.Z)
    r -= foro_mozzo(19)
    # foro per legare lo spago
    r -= Cylinder(1.0, 12, align=(Align.CENTER, Align.CENTER, Align.CENTER)).rotate(
        Axis.X, 90).translate((0, 0, 7))
    return r

def croce():
    """Croce: 5 quadretti (centro + 4 bracci), spessa SPESS. Al centro un foro a D
    con costoline (si blocca sull'asta e gira con lei), sui bracci fori tondi svasati
    a 15 mm dal centro: ci si fissano listelli, piastre, cubi con le clip.
    Serve per far girare i pezzi bianchi: pale, eliche, bracci rotanti."""
    c = Box(3 * P, P, SPESS, align=(Align.CENTER, Align.CENTER, Align.MIN)) + \
        Box(P, 3 * P, SPESS, align=(Align.CENTER, Align.CENTER, Align.MIN))
    c = chamfer(c.edges().filter_by(Axis.Z), SMUSSO)
    c -= foro_mozzo(SPESS)
    for x, y in ((P, 0), (-P, 0), (0, P), (0, -P)):
        c -= Cylinder(D_FORO / 2, SPESS + 2, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((x, y, -1))
        for z in (-1, SPESS - SVASO_H):
            c -= Cylinder(SVASO_D / 2, SVASO_H + 1, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((x, y, z))
    return c

def vite(lung=14.0, gioco=0.5, nerv=None):
    """Vite senza fine: modulo MODULO, 1 principio, diametro primitivo 15 -> ingrana con
    l'ingranaggio da 30 a 30 mm (due fori). Angolo d'elica 5,7°: non si lascia girare
    all'indietro (autobloccante). Verificata al CAD: 0 interferenza col 30 denti su un
    giro intero (gioco sul filetto 0,3). Foro a D con costoline: gira con l'asta.
    Lunga 14 (3 passi): sta in una cella libera tra due supporti.
    Stampa IN PIEDI (asse Z): i fianchi del filetto sono a ~20° dall'orizzontale,
    sbalzo corto (3,4 mm) — DA PROVARE."""
    m = MODULO
    r1 = 7.5
    passo = pi * m
    rf, ra = r1 - 1.25 * m, r1 + m
    mezzo = (passo / 2 - gioco) / 2
    t20 = tan(ALFA * pi / 180)
    prof = [(rf - 0.4, -(mezzo + (r1 - rf + 0.4) * t20)), (ra, -(mezzo - (ra - r1) * t20)),
            (ra, (mezzo - (ra - r1) * t20)), (rf - 0.4, (mezzo + (r1 - rf + 0.4) * t20))]
    eli = Helix(passo, lung + 2 * passo, r1, center=(0, 0, -passo))
    sez = Face(Wire.make_polygon([Vector(r, 0, z - passo) for r, z in prof], close=True))
    filetto = sweep(sez, path=eli, is_frenet=True)
    corpo = Cylinder(rf, lung, align=(Align.CENTER, Align.CENTER, Align.MIN))
    v = corpo + (filetto & Cylinder(ra + 1, lung, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    v -= foro_mozzo(lung, NERV_VITE if nerv is None else nerv)   # foro verticale: esce più stretto
    return v

def ruota(d=28.0, spess=6.0):
    """Ruota Ø28 (due ruote stanno a 30 mm, cioè due fori, con 2 mm d'aria): foro a D con costoline al centro (gira con l'asta), gola sul bordo per un
    elastico che fa da gomma, 5 fori di alleggerimento. Stampa piatta."""
    r = d / 2
    w = Cylinder(r, spess, align=(Align.CENTER, Align.CENTER, Align.MIN))
    w = chamfer(w.edges(), 0.6)
    # gola per l'elastico (sezione tonda r 1,2, a metà spessore, profonda ~1)
    gola = Torus(r + 0.2, 1.2).translate((0, 0, spess / 2))
    w -= gola
    for k in range(5):
        a = 2 * pi * k / 5
        w -= Cylinder(2.4, spess + 2, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate(
            (8.3 * cos(a), 8.3 * sin(a), -1))
    w -= foro_mozzo(spess)
    return w

def gancio():
    """Gancio della gru: occhiello per lo spago + uncino a J. Stampa piatto."""
    sp = 5.0
    cil = lambda r: Cylinder(r, sp, align=(Align.CENTER, Align.CENTER, Align.MIN))
    occhio = cil(5) - cil(2)
    gambo = Box(4, 14, sp, align=(Align.CENTER, Align.MAX, Align.MIN)).translate((0, -3, 0))
    uncino = (cil(9) - cil(5)).translate((0, -24, 0))
    uncino -= Box(12, 12, sp, align=(Align.MAX, Align.MIN, Align.MIN)).translate((-2.5, -24, 0))
    return occhio + gambo + uncino

# =====================================================================
# La miniera (1/12): carichi da muovere. Minerali = cubi PIENI da 15 con un motivo a quadretti
# inciso su 5 facce (si riconoscono anche al tatto); secchio col manico ad arco per il gancio.
# =====================================================================
MOTIVI_MINERALE = {
    "carbone": [(0, 0), (1, 3), (3, 1), (3, 4), (4, 2)],          # macchie sparse
    "ferro":   [(0, 1), (1, 1), (2, 3), (3, 3), (4, 0), (1, 4)],   # coppie
    "oro":     [(1, 1), (2, 2), (3, 3), (3, 1), (1, 3)],           # a X
}

def minerale(tipo="ferro"):
    """Cubo pieno da 15 (z da 0 a 15), spigoli smussati 0,8, quadretti da 2 incisi 0,6 su sopra e
    4 fianchi (il fondo resta liscio: va sul piatto)."""
    b = chamfer(Box(P, P, P).edges(), 0.8)
    passo, lato, prof = 2.6, 2.0, 0.6
    stampo = Compound(children=[Box(lato, lato, 2 * prof).translate(((c - 2) * passo, (r - 2) * passo, P / 2))
                                for c, r in MOTIVI_MINERALE[tipo]])
    for ax, ang in ((Axis.X, 0), (Axis.X, 90), (Axis.X, -90), (Axis.Y, 90), (Axis.Y, -90)):
        b -= stampo.rotate(ax, ang)
    return b.translate((0, 0, P / 2))

L_SECCHIO, H_SECCHIO, PARETE_SECCHIO = 38.0, 22.0, 1.6   # dentro 34,8: 4 minerali (2 × 2)
ALTEZZA_MANICO = 8.0     # cima della sbarra del manico sopra il bordo (dentro l'uncino: sbarra 3 × 3)

def secchio():
    """Secchio PETG col manico ad arco (Ø esterno 38, spesso 2,6 × 3: entra nell'uncino Ø10 del gancio).
    Si stampa in piedi: il manico è un arco verticale, sbalzo solo in cima."""
    L, H, s = L_SECCHIO, H_SECCHIO, PARETE_SECCHIO
    v = chamfer(Box(L, L, H, align=(Align.CENTER, Align.CENTER, Align.MIN)).edges().group_by(Axis.Z)[0], 1)
    v -= Box(L - 2 * s, L - 2 * s, H, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((0, 0, s))
    # manico BASSO (1/12): due montanti sul bordo e una sbarra 3 × 3 a ALTEZZA_MANICO sopra il bordo
    # (ponte di 35 mm in stampa). Rispetto all'arco (in cima a +18) il secchio sale ~10 mm più in alto.
    hm = ALTEZZA_MANICO
    for sx in (-1, 1):
        v += Box(3, 3, hm + 1, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((sx * (L / 2 - 1.5), 0, H - 1))
    v += Box(L, 3, 3, align=(Align.CENTER, Align.CENTER, Align.MAX)).translate((0, 0, H + hm))
    return v

def tamburo(d=40.0, lung=16.0):
    """Tamburo dell'ascensore (1/12): come la puleggia ma Ø40, così ogni giro del 30 avvolge ~12,5 cm
    di spago (puleggia: ~3 cm). Si stampa in piedi: disco pieno sul piatto (fa da flangia), tubo
    sottile, flangia in cima a 45°, mozzo con foro a D. Foro radiale per legare lo spago."""
    r, s, fl = d / 2, 1.6, 4.0
    prof_disco = [(0, 0), (r + fl, 0), (r + fl, 2), (0, 2)]
    prof_tubo = [(r - s, 2), (r, 2), (r, lung - fl), (r + fl, lung), (r + fl - s, lung), (r - s, lung - fl + s * 0.4)]
    prof_mozzo = [(0, 2), (6, 2), (6, lung), (0, lung)]
    t = None
    for pr in (prof_disco, prof_tubo, prof_mozzo):
        sz = revolve(Face(Wire.make_polygon([Vector(x, 0, z) for x, z in pr], close=True)), axis=Axis.Z)
        t = sz if t is None else t + sz
    for a in (0, 90, 180, 270):       # 4 razze sul disco, per rigidità
        t += Box(r - 6, 2, 4, align=(Align.MIN, Align.CENTER, Align.MIN)).translate((6, 0, 2)).rotate(Axis.Z, a + 45)
    t -= foro_mozzo(lung)
    t -= Cylinder(1.0, 6).rotate(Axis.Y, 90).translate((r - s / 2, 0, lung / 2))   # foro per lo spago
    return t

def cucchiaio():
    """Cucchiaio della catapulta: linguetta con 2 fori (si fissa di fianco al
    braccio con 2 perni) + coppa per una biglia da 16 mm in punta.
    Stampa: linguetta IN PIEDI (X 0..2P, Y 0..SPESS, Z 0..P), fori lungo Y;
    la coppa appoggia sul piatto con l'incavo verso l'alto: niente supporti."""
    tab = Box(2 * P, SPESS, P, align=(Align.MIN, Align.MIN, Align.MIN))
    for i in range(2):
        tab -= Cylinder(D_FORO / 2, 20, align=(Align.CENTER, Align.CENTER, Align.CENTER)).rotate(
            Axis.X, 90).translate(((i + .5) * P, SPESS / 2, P / 2))
        # svasature sulle due facce, come nei listelli: lì scatta la cresta della clip
        for y0 in (-1, SPESS - SVASO_H):
            tab -= Cylinder(SVASO_D / 2, SVASO_H + 1, align=(Align.CENTER, Align.CENTER, Align.MIN)).rotate(
                Axis.X, -90).translate(((i + .5) * P, y0, P / 2))
    r_est, h = 11.0, P
    coppa = Cylinder(r_est, h, align=(Align.CENTER, Align.CENTER, Align.MIN))
    coppa -= Sphere(9.0).translate((0, 0, h + 2.5))       # incavo per la biglia
    coppa = coppa.translate((2 * P + r_est, SPESS / 2, 0))
    collo = Box(6, SPESS, P, align=(Align.MIN, Align.MIN, Align.MIN)).translate((2 * P - 2, 0, 0))
    return tab + collo + coppa

def calibro_fori():
    """Stecca 5 mm (come un listello) con i fori a D per i mozzi (gioco CAL_DD)
    e i fori tondi per la rotazione (CAL_TONDI). Fori verticali come negli
    ingranaggi. Le tacche sul bordo dicono il numero del foro."""
    passo, larg = 12.0, 16.0
    n = len(CAL_DD) + len(CAL_TONDI)
    L = passo * n + 4
    s = Box(L, larg, SPESS, align=(Align.MIN, Align.MIN, Align.MIN))
    s = chamfer(s.edges().filter_by(Axis.Z), SMUSSO)
    for i, g in enumerate(CAL_DD + CAL_TONDI):
        x = 2 + passo * (i + .5)
        if i < len(CAL_DD):
            s -= doppio_piatto(SPESS + 2, g, -1).translate((x, larg / 2, 0))
            k, y0, ay = i + 1, 0, Align.MIN                       # tacche sul bordo davanti
        else:
            s -= Cylinder(g / 2, SPESS + 2, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate(
                (x, larg / 2, -1))
            k, y0, ay = i - len(CAL_DD) + 1, larg, Align.MAX       # tacche sul bordo dietro
        for t in range(k):
            s -= Box(0.8, 1.5, SPESS + 2, align=(Align.CENTER, ay, Align.MIN)).translate(
                (x + (t - (k - 1) / 2) * 1.8, y0, -1))
    return s

# piatto notturno della struttura (quantità)
N_PIASTRE55, N_PIASTRE52, N_LIST7, N_LIST5, N_TRAVI, N_CUBI = 0, 2, 2, 2, 2, 8   # ~8 h
CON_CALIBRO_NERV = 1   # aggiunge il calibro delle costoline (+~20 min)
N_ASTE_PETG = 6        # piatto PETG: aste (le uniche finora sono 4 avanzi delle prove)
N_ASTE_KIT = 6        # piatto di produzione PETG: aste da L_ASSE (2–3 per modello)
L_ASSE_LUNGA, N_ASTE_LUNGHE = 70.0, 4   # aste lunghe: passano due cubi a 2 quadretti (45 mm, vite in mezzo) e
                                        # sporgono per manovella/ingranaggio; assali larghi, cascate di ingranaggi
# Calibro clip in PETG (29/11). Le clip del piatto meccanismi (gambo 5,0, creste 5,5–5,7) non entrano
# in nessun foro, nemmeno nei listelli; le vecchie (4,9 / 5,4–5,6) entrano a fatica. Dal calibro dei
# fori un foro verticale da 5,3 esce reale ~5,05 (5,2 già stretto per l'asta da 4,8): gambo e creste
# vanno tarati sul foro vero. 4 clip per variante, una fila per variante con il suo cartellino a tacche
# (i puntini da 0,7 non si stampano con l'ugello da 0,4).
D_GAMBO_PROVA = 4.8      # giro 1 (29/11): 4,7 con creste 5,1/5,2/5,3 → va solo la 5,3, e ancora "affonda"
VARIANTI_CLIP_PROVA = [5.3, 5.4, 5.5]   # nei cubi e lascia ruotare troppo i pezzi uniti → gambo +0,1, creste su
# Aste di prova (giro 2): le PETG da 4,8 / 3,8 sono un po' lente → +0,1 e +0,2 (tacche 1, 2 sull'asta)
VARIANTI_ASTA_PROVA = [(4.9, 3.9), (5.0, 4.0)]
GIOCHI_VITE_PROVA = [0.3, 0.5]   # vite in PETG: 0,3 = quella del CAD (in PLA ingrana ma s'impunta sulle barbette)
LATO_PETG = 90.0       # piatto PETG compatto, al centro della lamina
LATO_PIATTO, SPAZIO = 180.0, 5.0     # 180: lascia posto al contorno di spurgo (X 3..217)
CAL_NERV = [0.3, 0.4, 0.5]              # calibro costoline (tacche 1..3)
# Calibro dei fori a D in PETG (30/11): con le aste PETG 4,85/3,9 i mozzi PETG (costolina 0,5, gioco 0,65)
# ballano. Si stringono le sole facce piatte (il tondo non tocca): tacche 1..4
CAL_PIATTI_PETG = [0.65, 0.55, 0.45, 0.35]

def cartellino(n):
    """Targhetta 10 × 7 × 1,6 con n tacche larghe 1 mm sul bordo: segna la variante di una fila
    di pezzi piccoli (va nel sacchetto insieme a loro)."""
    t = Box(10, 7, 1.6, align=(Align.MIN, Align.MIN, Align.MIN))
    for i in range(n):
        t -= Box(1.0, 2.5, 4, align=(Align.CENTER, Align.MIN, Align.MIN)).translate(
            (5 + (i - (n - 1) / 2) * 2.2, -0.01, -1))
    return t

def calibro_piatti(giochi=None):
    """Come il calibro delle costoline, ma varia il gioco delle FACCE PIATTE del foro a D
    (costolina NERV_DD fissa). Mozzi Ø14 alti 6 come gli ingranaggi; tacche = numero."""
    giochi = CAL_PIATTI_PETG if giochi is None else giochi
    pezzo = None
    for i, g in enumerate(giochi):
        x = i * 20.0
        m = Cylinder(7, SPESS_INGR, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((x, 0, 0))
        m -= foro_mozzo(SPESS_INGR, gioco_piatti=g).translate((x, 0, 0))
        for t in range(i + 1):
            m -= Box(0.8, 1.6, SPESS_INGR + 2, align=(Align.CENTER, Align.MIN, Align.MIN)).translate(
                (x + (t - i / 2) * 1.8, -7.2, -1))
        pezzo = m if pezzo is None else pezzo + m
    n = len(giochi)
    barra = Box(20 * (n - 1), 4, 2, align=(Align.MIN, Align.CENTER, Align.MIN)).translate((0, 9, 0))
    for i in range(n):
        barra += Box(4, 5, 2, align=(Align.CENTER, Align.MIN, Align.MIN)).translate((i * 20, 5.5, 0))
    return pezzo + barra

def calibro_nervature():
    """3 mozzi tondi (Ø14, alti 6 come gli ingranaggi) uniti da una barretta,
    col foro a D e le costoline CAL_NERV. Tacche sul bordo = numero."""
    pezzo = None
    for i, n in enumerate(CAL_NERV):
        x = i * 20.0
        m = Cylinder(7, SPESS_INGR, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((x, 0, 0))
        m -= foro_mozzo(SPESS_INGR, n).translate((x, 0, 0))
        for t in range(i + 1):
            m -= Box(0.8, 1.6, SPESS_INGR + 2, align=(Align.CENTER, Align.MIN, Align.MIN)).translate(
                (x + (t - i / 2) * 1.8, -7.2, -1))
        pezzo = m if pezzo is None else pezzo + m
    barra = Box(40, 4, 2, align=(Align.MIN, Align.CENTER, Align.MIN)).translate((0, 9, 0))
    for i in range(3):
        barra += Box(4, 5, 2, align=(Align.CENTER, Align.MIN, Align.MIN)).translate((i * 20, 5.5, 0))
    return pezzo + barra

# =====================================================================
# Pezzo selezionato
# =====================================================================
def al_piatto(s, x, y):
    bb = s.bounding_box()
    return s.translate((x - bb.min.X, y - bb.min.Y, -bb.min.Z))

def impacca(elenco, lato=None):
    """Dispone i pezzi sul piatto a righe "first fit": ogni pezzo va nella prima riga dove
    ci sta (larghezza libera e altezza della riga), così i pezzi piccoli riempiono i buchi."""
    lato = LATO_PIATTO if lato is None else lato
    pezzi, righe = [], []                            # riga = [y, altezza, x libera]
    for s_ in elenco:
        bb = s_.bounding_box()
        w, h = bb.size.X, bb.size.Y
        for r in righe:
            if r[2] + w <= lato and h <= r[1]:
                break
        else:
            y0 = righe[-1][0] + righe[-1][1] + SPAZIO if righe else 0.0
            r = [y0, h, 0.0]
            righe.append(r)
        pezzi.append(al_piatto(s_, r[2], r[0]))
        r[2] += w + SPAZIO
    alto = righe[-1][0] + righe[-1][1]
    assert alto <= lato, f"non ci sta sul piatto ({alto:.0f} mm)"
    return Compound(children=pezzi)

if parte == "cubo":
    risultato = blocco()
elif parte == "trave3":
    risultato = blocco(3)
elif parte == "perno":
    risultato = perno()
elif parte == "asse":
    risultato = asse()
elif parte == "ingr10":
    risultato = ingranaggio(10, X_CORR)[0]
elif parte == "ingr30":
    risultato = ingranaggio(30, -X_CORR)[0]
elif parte == "manovella":
    risultato = manovella()
elif parte == "rocchetto":
    risultato = rocchetto()
elif parte == "listello":
    risultato = listello()
elif parte == "piastra":
    risultato = piastra()
elif parte == "piatto_struttura":
    # ---- pezzi bianchi del kit (fori tondi tarati): impaccati a righe sul piatto
    elenco = ([piastra(5, 5)] * N_PIASTRE55 + [piastra(5, 2)] * N_PIASTRE52 + [listello(7)] * N_LIST7
              + [listello(5)] * N_LIST5 + [blocco(1, 1, 3).rotate(Axis.Y, 90)] * N_TRAVI
              + [blocco()] * N_CUBI + [calibro_nervature()] * CON_CALIBRO_NERV)
    # righe "first fit": ogni pezzo va nella prima riga dove ci sta (larghezza libera e
    # altezza della riga), così i cubi riempiono i buchi in fondo alle righe alte
    pezzi, righe = [], []                            # riga = [y, altezza, x libera]
    for s_ in elenco:
        bb = s_.bounding_box()
        w, h = bb.size.X, bb.size.Y
        for r in righe:
            if r[2] + w <= LATO_PIATTO and h <= r[1]:
                break
        else:
            y0 = righe[-1][0] + righe[-1][1] + SPAZIO if righe else 0.0
            r = [y0, h, 0.0]
            righe.append(r)
        # nelle righe alte i pezzi bassi si impilano in colonna
        pezzi.append(al_piatto(s_, r[2], r[0]))
        r[2] += w + SPAZIO
    alto = righe[-1][0] + righe[-1][1]
    assert alto <= LATO_PIATTO, f"non ci sta sul piatto ({alto:.0f} mm)"
    risultato = Compound(children=pezzi)
elif parte == "piatto_meccanismi":
    # ---- pezzi neri per costruire tutti i modelli (uno alla volta), costoline 0,5 + clip da provare
    elenco = ([ingranaggio(30, -X_CORR)[0], croce(), cucchiaio(), manovella(), gancio()]
              + [ruota()] * 4 + [ingranaggio(10, X_CORR)[0], rocchetto()] + [vite()] * 2
              + [perno(d, v + 1) for v, d in enumerate(VARIANTI_DENTE) for _ in range(4)])
    risultato = impacca(elenco)
elif parte == "piatto_petg":
    # ---- PETG nero, prove (29/11). Giro 1 (gcode/piatto_petg_PETG): clip gambo 4,7, creste 5,1/5,2/5,3
    # + 6 aste standard. Giro 2 (gcode/piatto_petg_2_PETG): clip gambo 4,8, creste 5,3/5,4/5,5 (cartellini
    # 1–3), aste +0,1 e +0,2 (tacche 1–2 incise), puleggia con la costolina corta
    pezzi, y = [], 0.0
    for v, d in enumerate(VARIANTI_CLIP_PROVA):     # una fila per variante: cartellino + 4 clip
        pezzi.append(al_piatto(cartellino(v + 1), 0, y))
        for k in range(4):
            pezzi.append(al_piatto(perno(d, 0, D_GAMBO_PROVA), 15 + k * 15, y))
        y += 12
    for v, (da, pa) in enumerate(VARIANTI_ASTA_PROVA):   # una colonna per variante, 3 aste
        for k in range(3):
            pezzi.append(al_piatto(asse(d=da, piatti=pa, tacche=v + 1), v * (L_ASSE + 6), y + 2 + k * 9))
    pezzi.append(al_piatto(rocchetto(), 2 * (L_ASSE + 6), y))   # puleggia: costolina solo nei 6 mm centrali
    for v, g_ in enumerate(GIOCHI_VITE_PROVA):      # viti: gioco del filetto, tacche radiali sulla faccia di sopra
        vt = vite(gioco=g_)
        for t in range(v + 1):
            vt -= Box(2.4, 1.0, 1, align=(Align.MIN, Align.CENTER, Align.MIN)).translate(
                (3.1, 0, 14.0 - 0.4)).rotate(Axis.Z, 90 + t * 40)   # sul nocciolo (r 3,1–5,5), fuori dal foro
        pezzi.append(al_piatto(vt, 2 * (L_ASSE + 6) + v * 22, y + 28))
    risultato = Compound(children=pezzi)
elif parte == "piatto_kit_petg":
    # ---- PETG nero, produzione (29/11 sera): set di meccanica del kit con le misure del giro 2.
    # Ingranaggi doppi (cascata 1:9 del laboratorio), aste 4,85/3,9. Niente clip (aspettano il collarino).
    # Viti senza fine: la prova del giro 2 ingrana (difetti trascurabili), meglio la gioco 0,5 → nel kit 2 viti
    viti = [vite()] * 2
    elenco = ([ingranaggio(30, -X_CORR)[0]] * 2 + [croce(), cucchiaio(), gancio()] + [manovella()] * 2
              + [ruota()] * 4 + [ingranaggio(10, X_CORR)[0]] * 2 + [rocchetto()] + viti
              + [asse()] * N_ASTE_KIT + [asse(L_ASSE_LUNGA)] * N_ASTE_LUNGHE)
    risultato = impacca(elenco)
elif parte == "piatto_piastra":
    risultato = piastra(5, 5)
elif parte == "calibro_nervature":
    risultato = calibro_nervature()
elif parte == "prova_collare_petg":
    # ---- PETG (30/11): 8 clip col collarino (gambo 4,8, cresta 5,4) + 6 aste 4,85/4,0.
    # Il calibro dei fori a D (calibro_piatti) non serve più: le aste II del giro 2 (piatti 4,0)
    # tengono già bene nei mozzi PETG → si allargano i piatti dell'asta, non si stringono i fori
    elenco = [perno(collare=True)] * 8 + [asse()] * 6
    risultato = impacca(elenco, 100)
elif parte == "piatto_aste_petg":
    # ---- PETG (1/12): aste di produzione 4,85/4,0 (prova del 1/12: tengono nei mozzi PETG, girano nei cubi)
    # 10 corte + 4 lunghe; le lunghe del piatto_kit_petg (piatti 3,9) ballano nei mozzi.
    # + 2 viti con la costolina più bassa (l'asta 4,0 non entra nelle viti con costolina 0,5)
    viti = []
    for v, n_ in enumerate(NERV_VITE_PROVA):
        vt = vite(nerv=n_)
        for t in range(v + 1):
            vt -= Box(2.4, 1.0, 1, align=(Align.MIN, Align.CENTER, Align.MIN)).translate(
                (3.1, 0, 14.0 - 0.4)).rotate(Axis.Z, 90 + t * 40)
        viti.append(vt)
    risultato = impacca([asse()] * 10 + [asse(L_ASSE_LUNGA)] * 4 + viti, 120)
elif parte == "piatto_clip_petg":
    # ---- PETG (1/12): 30 clip di produzione col collarino (gambo 4,8, cresta 5,4, collarino Ø6,2 × 1,2)
    risultato = impacca([perno(collare=True)] * 30, 120)
elif parte == "piatto_struttura_2":
    # ---- PLA bianco (notte del 3/12): struttura definitiva con sedi a croce (0,2) e fori a goccia.
    # 16 cubi + 4 travi da 3 (coricate) + 1 piastra 5×5. Senza brim.
    c, t = blocco(gioco_sede=GIOCO_SEDE, goccia=True), blocco(3, 1, 1, gioco_sede=GIOCO_SEDE, goccia=True)
    risultato = impacca([piastra(5, 5, GIOCO_SEDE)] + [t] * 4 + [c] * 16, LATO_PIATTO)
elif parte == "prova_collare_2_petg":
    # ---- PETG (1/12): 6 clip col collarino RETTANGOLARE, da provare nei 3 cubi di prova già stampati
    risultato = impacca([perno(collare=True)] * 6, 60)
elif parte == "piatto_listelli_2":
    # ---- PLA bianco: listelli e piastre 5×2 con la sede a croce (il collarino rettangolare non entra
    # nella sola svasatura tonda). 4 listelli da 7, 4 da 5, 2 piastre 5×2
    risultato = impacca([listello(7, GIOCO_SEDE)] * 4 + [listello(5, GIOCO_SEDE)] * 4
                        + [piastra(5, 2, GIOCO_SEDE)] * 2, LATO_PIATTO)
elif parte == "minerali":
    # ---- n_minerali di tipo_minerale, in fila (un colore per piatto)
    risultato = Compound(children=[al_piatto(minerale(tipo_minerale), k * (P + 6), 0) for k in range(n_minerali)])
elif parte == "secchio":
    risultato = secchio()
elif parte == "tamburo":
    risultato = tamburo()
elif parte == "prova_collare_pla":
    # ---- PLA bianco (30/11): 3 cubi con sedi a croce (gioco 0,2/0,35/0,5 = tacche 1–3) e fori a goccia
    # + 3 minerali di ferro (1/12: stessa bobina, nessun cambio)
    risultato = Compound(children=[al_piatto(blocco(gioco_sede=g, goccia=True, tacche=v + 1), v * (P + 6), 0)
                                   for v, g in enumerate(GIOCHI_SEDE_PROVA)]
                         + [al_piatto(minerale("ferro"), k * (P + 6), P + 8) for k in range(3)])
elif parte == "calibro_fori":
    risultato = calibro_fori()
elif parte == "vite":
    risultato = vite()
elif parte == "piatto_novita":
    # pezzi nuovi da provare: croce, vite senza fine (in piedi), 2 listelli da 5 per la girandola, 4 ruote
    risultato = Compound(children=[
        al_piatto(croce(), 0, 0),
        al_piatto(vite(), 52, 0),
        al_piatto(vite(), 52, 22),
        al_piatto(listello(5), 0, 52),
        al_piatto(listello(5), 0, 72),
    ] + [al_piatto(ruota(), 85 + (k % 2) * 33, (k // 2) * 33) for k in range(4)])
elif parte == "croce":
    risultato = croce()
elif parte == "ruota":
    risultato = ruota()
elif parte == "gancio":
    risultato = gancio()
elif parte == "cucchiaio":
    risultato = cucchiaio()
elif parte == "piatto_argano":
    # ---- verifica dei mozzi col gioco nuovo (0,65 + smussi): i pezzi neri dell'argano
    risultato = Compound(children=[
        al_piatto(ingranaggio(30, -X_CORR)[0], 0, 0),
        al_piatto(ingranaggio(10, X_CORR)[0], 52, 0),
        al_piatto(manovella(), 52, 24),
        al_piatto(rocchetto(), 75, 0),
        al_piatto(asse(), 0, 52),
        al_piatto(asse(), 0, 60),
    ])
else:
    # ---- piatto di test: tutto il necessario per provare scatto e argano 1:3 ----
    pezzi = []
    pezzi.append(al_piatto(blocco(), 0, 0))
    pezzi.append(al_piatto(blocco(), 20, 0))
    pezzi.append(al_piatto(blocco(3), 0, 20))
    pezzi.append(al_piatto(ingranaggio(30, -X_CORR)[0], 52, 0))
    pezzi.append(al_piatto(ingranaggio(10, X_CORR)[0], 0, 40))
    pezzi.append(al_piatto(manovella(), 23, 41))
    pezzi.append(al_piatto(rocchetto(), 105, 0))
    pezzi.append(al_piatto(asse(), 105, 27))
    pezzi.append(al_piatto(asse(), 105, 35))
    pezzi.append(al_piatto(listello(5), 105, 45))
    # 3 varianti di perno × 3 pezzi: riga per variante, puntini = n. variante
    for v, d in enumerate(VARIANTI_DENTE):
        for k in range(3):
            pezzi.append(al_piatto(perno(d, v + 1), 60 + k * 14, 52 + v * 8))
    risultato = Compound(children=pezzi)

show_object(risultato)
