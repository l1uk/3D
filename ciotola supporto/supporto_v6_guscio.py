"""Supporto ciotole gatto v6 "GUSCIO": l'aspetto della v3 (scatola a pianta quadrata arrotondata,
piano inclinato di 15°) con molto meno materiale, e le barrette scorrevoli della v5 per tenere
ciotole di diametro diverso tutte alla stessa profondità.

Pezzi, uniti a incastro (niente colla):
  BASE   guscio a pareti sottili (1,35 mm) con coste verticali, fascia di fondo e canale per la
         zavorra, finestre negli angoli per le code delle barrette. STL affettato con Cura in modo
         normale: il bordo alto viene a scalini da 0,2 mm, nascosti sotto il piano.
         (Resta disponibile la variante con strati NON PLANARI, G-code scritto qui: argomento
         "base_nonplanare". Qui non conviene: il bordo è nascosto e il non planare costa corsa Z,
         tempo e rischio di collisione col blocco riscaldante.)
  PIANO  piano inclinato con apertura tonda + colletto + labbro che entra nella base + 4 guide
         sotto il piano, sulle diagonali. STL affettato con Cura, a faccia in giù sul piatto.
  BARRETTE  4 uguali, scorrono nelle guide; ognuna ha una mensola su cui appoggia la base della
         ciotola e un dito che ne tocca il fianco. Scatto su tacche ogni 3 mm (linguetta nella
         guida). Coprono le ciotole da Ø56 a ~Ø153: con quelle grandi la coda esce dalle finestre
         negli angoli della base (sotto il piano).

Sistema di riferimento (mondo): origine al centro dell'impronta, sul pavimento. X a destra,
Y verso il lato ALTO del piano inclinato, Z in su. In stampa la base va col lato alto verso
il fondo del piatto (Y+ macchina): così la trave dell'asse X e il convogliatore della ventola,
davanti all'ugello, non incontrano mai parti più alte dell'ugello (vedi controllo_collisioni).

Uso (dalla radice del repo):
  .venv/bin/python "ciotola supporto/supporto_v6_guscio.py"            # STL di base, piano, barrette, provino guida
  poi: tools/slicing/affetta.sh pla "ciotola supporto/v6/<pezzo>.stl" (vedi v6/README.md)
Output in "ciotola supporto/v6/".
"""
import math
import pathlib
import sys

import numpy as np

QUI = pathlib.Path(__file__).resolve().parent
OUT = QUI / "v6"

# ===================== macchina e materiale =====================
T_UGELLO = 205      # °C, bobina nuova (etichetta + torre di temperature)
T_PIATTO = 60       # °C (50-60 per la bobina nuova; 60 per l'impronta grande)
FLUSSO = 1.05       # moltiplicatore che ha vinto nei test di G-code scritto a mano con questa bobina
FIL_D = 1.75
SEZ_FIL = math.pi * (FIL_D / 2) ** 2
CX, CY = 110.0, 110.0
Z_PRIMO = 0.28
H_STRATO = 0.2
V_PRIMO = 18        # mm/s
V_PIANI = 35        # mm/s, strati piani
V_INCL = 25         # mm/s, strati inclinati (l'asse Z della Ender è lento: max ~5 mm/s)
# Ingombro del blocco riscaldante attorno all'ugello: entro R_BLOCCO dalla punta non deve esserci
# materiale più alto di GIOCO_BLOCCO sopra la punta. MISURARE sulla propria macchina:
# distanza verticale tra la punta dell'ugello e il punto più basso di blocco/calza in silicone.
GIOCO_BLOCCO = 3.0  # mm  # STIMA (ugello MK8 della Ender 3 V2 con calza)
R_BLOCCO = 11.0     # mm  # STIMA (metà del blocco da ~20 mm, ugello circa al centro)

# ===================== geometria (dalla v3 dove non detto) =====================
P = dict(
    tilt=15.0,          # ° inclinazione del piano (v3)
    h_front=50.0,       # mm, altezza del piano sul bordo davanti (v3)
    W=193.0,            # mm, lato dell'impronta (v3: sede 181 + 2 x 6)
    corner_r=22.0,      # mm, raggio degli angoli (v3: 9; più morbido, e meglio per il guscio)
    plate_t=2.4,        # mm, piano (v3: 7)
    # guscio
    w=0.45,             # mm, larghezza linea
    pareti=3,           # linee di parete: 1,35 mm (con 0,9 mm Cura stampa una linea sola)
    onda_a=1.0,         # mm, profondità delle coste (± sul contorno)
    onda_lambda=14.0,   # mm, passo delle coste (arrotondato a un numero intero multiplo di 4)
    brim=4,             # anelli di brim
    # zavorra: fascia piena sul fondo + parete interna = canale aperto in alto, chiuso dal piano
    fascia=16.0,        # mm, larghezza del canale
    strati_fondo=4,     # strati pieni del fondo (0,88 mm)
    h_zav=14.0,         # mm, altezza della parete interna del canale (~140 cm3 di sabbia)
    t_max=0.26,         # mm, spessore massimo degli strati inclinati (sul lato alto)
    # incastro del piano
    lip_h=6.0, lip_t=1.6, lip_clr=0.3,
    # apertura e barrette scorrevoli (idea della v5)
    apertura_r=82.0,    # mm, raggio dell'apertura: passa una ciotola fino a ~Ø153 (la inox con gomma è Ø150)
    colletto_t=1.6,     # mm, anello attorno all'apertura (scende fino al fondo delle guide)
    sede=10.0,          # mm, profondità sotto il piano della faccia su cui appoggia la ciotola
    bar_w=8.0, bar_h=5.0,   # mm, sezione delle barrette (v5)
    clr=0.3,            # mm, gioco barretta-feritoia per lato: provino 25/11 ok (duro all'inizio, poi scorre)
    parete_guida=1.6,   # mm
    guida_l=34.0,       # mm, lunghezza delle guide (dall'apertura verso l'angolo, fin quasi al labbro)
    ling_l=8.0,         # mm, larghezza della linguetta a scatto
    fessura=0.8,        # mm, fessure attorno alla linguetta
    dente_r=0.6,        # mm, dentino della linguetta (sporge 0,3 mm oltre il gioco): provato, va bene
    tacca_r=0.7, tacca_p=3.0,   # mm, tacche sulle barrette: raggio e passo (v5: 3)
    shelf=12.0,         # mm, mensola tra la punta e il dito
    finger_t=5.0, finger_h=8.0, # mm, dito (v5)
    impegno_min=20.0,   # mm, quanto la barretta resta minimo dentro la guida
    ciotola_min=56.0,   # mm, Ø della ciotola più piccola (v5)
    # finestre negli angoli della base: le code delle barrette escono di lì (un solo tipo di barretta)
    finestra_prof=16.5, # mm sotto la faccia del piano (fondo barretta a 15 + 1,5 di margine)
    finestra_w=11.0,    # mm, larghezza (barretta 8 + 1,5 per lato)
)
# provino: stesso profilo di inclinazione (15°) su un pezzo piccolo, senza piano né zavorra.
# Le eventuali collisioni dipendono dall'angolo, non dalla grandezza: se il provino passa, passa la base.
PROVINO = dict(P, W=60.0, corner_r=10.0, h_front=8.0, plate_t=0.0, onda_a=0.6, onda_lambda=10.0,
               brim=3, fascia=2.0, strati_fondo=3, h_zav=0.0, finestra_prof=0.0)


def derivati(p):
    t = math.tan(math.radians(p["tilt"]))
    hc = p["h_front"] + p["W"] / 2 * t
    return t, hc


# ===================== contorno: quadrato arrotondato con coste =====================
class Contorno:
    def __init__(self, p):
        self.H = p["W"] / 2
        self.r = p["corner_r"]
        self.Ls = p["W"] - 2 * self.r
        self.P = 4 * self.Ls + 2 * math.pi * self.r
        self.nw = 4 * max(1, round(self.P / p["onda_lambda"] / 4))  # multiplo di 4: simmetria a 90°
        self.a = p["onda_a"]
        # attacco degli anelli: metà dell'angolo dietro a sinistra (cucitura nascosta sul retro)
        self.t0 = 2 * (self.Ls + math.pi * self.r / 2) - math.pi * self.r / 4

    def base(self, t):
        """Contorno liscio: punto e normale uscente per l'ascissa curvilinea t (array)."""
        t = np.mod(t, self.P)
        lato = self.Ls + math.pi * self.r / 2
        i = np.floor(t / lato).astype(int)
        u = t - i * lato
        dritto = u < self.Ls
        ang = np.where(dritto, 0.0, (u - self.Ls) / self.r)
        x = np.where(dritto, self.H, self.H - self.r + self.r * np.cos(ang))
        y = np.where(dritto, -(self.H - self.r) + u, self.H - self.r + self.r * np.sin(ang))
        nx, ny = np.cos(ang), np.sin(ang)
        c, s = np.cos(i * np.pi / 2), np.sin(i * np.pi / 2)
        return c * x - s * y, s * x + c * y, c * nx - s * ny, s * nx + c * ny

    def anello(self, off, amp, passo=0.8):
        """Anello chiuso spostato di off lungo la normale (+ fuori) con coste di ampiezza amp."""
        n = int(round(self.P / passo))
        t = self.t0 + self.P * np.arange(n + 1) / n
        x, y, nx, ny = self.base(t)
        d = off + amp * np.sin(2 * np.pi * self.nw * (t - self.t0) / self.P)
        return x + nx * d, y + ny * d


# ===================== G-code della base (non planare) =====================
class Scrittore:
    def __init__(self):
        self.r = []
        self.x = self.y = self.z = 0.0
        self.e = 0.0
        self.tempo = 0.0
        self.t_min, self.t_max, self.pend_max = 9.0, 0.0, 0.0

    def vai(self, x, y, z, v):
        self.r.append(f"G0 F{v*60:.0f} X{x:.3f} Y{y:.3f} Z{z:.3f}")
        self.tempo += math.dist((self.x, self.y, self.z), (x, y, z)) / v
        self.x, self.y, self.z = x, y, z

    def anello(self, X, Y, Z, T, w, v):
        """Estrude lungo i punti (X,Y,Z) mondo->piatto, T = spessore locale nei punti."""
        X = X + CX
        Y = Y + CY
        if math.dist((self.x, self.y), (X[0], Y[0])) > 2.0:      # salto lungo: ritrae
            self.r.append("G1 E-1.0 F2400")
            self.vai(self.x, self.y, max(self.z, Z[0]) + 1.0, 10)
            self.vai(X[0], Y[0], max(self.z, Z[0]), 120)
            self.vai(X[0], Y[0], Z[0], 10)
            self.r.append("G1 E1.0 F2400")
        else:
            self.vai(X[0], Y[0], Z[0], v)
        dx, dy, dz = np.diff(X), np.diff(Y), np.diff(Z)
        Lxy = np.hypot(dx, dy)
        L = np.sqrt(Lxy ** 2 + dz ** 2)
        Tm = np.maximum((T[1:] + T[:-1]) / 2, 0.0)
        E = FLUSSO * w * Tm * L / SEZ_FIL
        f = f"{v*60:.0f}"
        self.r.extend(f"G1 F{f} X{a:.3f} Y{b:.3f} Z{c:.3f} E{e:.5f}"
                      for a, b, c, e in zip(X[1:], Y[1:], Z[1:], E))
        self.e += E.sum()
        self.tempo += L.sum() / v
        self.t_min = min(self.t_min, Tm.min())
        self.t_max = max(self.t_max, Tm.max())
        self.pend_max = max(self.pend_max, (np.abs(dz) / np.maximum(Lxy, 1e-6)).max())
        self.x, self.y, self.z = X[-1], Y[-1], Z[-1]

    def inizio(self, x0, y0):
        self.r += [
            "; ciotola supporto v6: G-code non planare generato da supporto_v6_guscio.py",
            f"M140 S{T_PIATTO}", f"M104 S{T_UGELLO}", f"M190 S{T_PIATTO}", f"M109 S{T_UGELLO}",
            "M107", "G28 ; home", "G90", "M83 ; estrusione relativa",
            "G1 Z2.0 F3000",
            "G1 X0.1 Y20 Z0.3 F5000",
            "G1 X0.1 Y200.0 Z0.3 F1500 E15 ; linea di spurgo",
            "G1 X0.4 Y200.0 Z0.3 F5000",
            "G1 X0.4 Y20 Z0.3 F1500 E15",
            "G1 E-2 F2400",
            "G1 X5.0 Y20 Z0.3 F5000 ; wipe a terra",
            "G1 Z2.0 F3000",
        ]
        self.x, self.y, self.z = 5.0, 20.0, 2.0
        self.vai(x0 + CX, y0 + CY, 2.0, 100)
        self.vai(x0 + CX, y0 + CY, Z_PRIMO, 10)
        self.r.append("G1 E2 F2400")

    def fine(self):
        self.r += ["G1 E-2 F2400", "G91", "G1 Z10 F600", "G90",
                   "G1 X0 Y220 F3000 ; presenta il pezzo",
                   "M107", "M104 S0", "M140 S0", "M84 X Y E", "M82"]


def in_finestra(p, X, Y, Z):
    """True dove il punto (mondo) cade in una delle 4 finestre d'angolo per le code delle barrette."""
    out = np.zeros(len(X), bool)
    if p.get("finestra_prof", 0) <= 0:
        return out
    tg, hc = derivati(p)
    al = math.radians(p["tilt"])
    yp = Y * math.cos(al) + (Z - hc) * math.sin(al)       # coordinate nel riferimento del piano
    zp = -Y * math.sin(al) + (Z - hc) * math.cos(al)
    for ang in (45, 135, 225, 315):
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        u, v = X * ca + yp * sa, -X * sa + yp * ca
        out |= (u > 100) & (np.abs(v) < p["finestra_w"] / 2) & (zp > -p["finestra_prof"])
    return out


def tratti(salta):
    """Divide un anello chiuso (ultimo punto = primo) nei tratti da stampare, saltando le finestre."""
    n = len(salta) - 1
    if not salta[:n].any():
        return [np.arange(n + 1)]
    tieni = ~salta[:n]
    inizi = [i for i in range(n) if tieni[i] and not tieni[i - 1]]
    if not inizi:
        return []
    idx = (np.arange(n) + inizi[0]) % n
    out, cur = [], []
    for i in idx:
        if tieni[i]:
            cur.append(i)
        elif cur:
            out.append(np.array(cur)); cur = []
    if cur:
        out.append(np.array(cur))
    return [t for t in out if len(t) > 1]


def genera_base(p, nome):
    c = Contorno(p)
    tg, hc = derivati(p)
    w, a = p["w"], p["onda_a"]
    cos_t = math.cos(math.radians(p["tilt"]))

    def T_alto(y):   # quota del bordo alto della base (sotto il piano)
        return hc + y * tg - p["plate_t"] / cos_t

    # anelli: (scostamento, ampiezza coste)
    pareti = [(-k * w, a) for k in range(p["pareti"])]
    K = int(p["fascia"] / w)
    fondo = [(-k * w, max(0.0, a - (k - p["pareti"] + 1) * 0.15)) for k in range(p["pareti"], K + 1)]
    canale = [(-(K - 1) * w, fondo[-2][1] if len(fondo) > 1 else 0.0), (-K * w, fondo[-1][1])] \
        if p["h_zav"] > 0 else []
    brim = [(j * w, a) for j in range(p["brim"], 0, -1)]
    geo = {}

    def punti(off, amp):
        if (off, amp) not in geo:
            geo[(off, amp)] = c.anello(off, amp)
        return geo[(off, amp)]

    # --- strati: superficie z(x, y) di ognuno ---
    z_incl = p["h_zav"] + 2.0 if p["h_zav"] > 0 else Z_PRIMO + p["strati_fondo"] * H_STRATO + 1.0
    piani = [Z_PRIMO + n * H_STRATO for n in range(int((z_incl - Z_PRIMO) / H_STRATO) + 1)]
    Zp = piani[-1]
    ys = np.array([-c.H - a, c.H + a])
    salto = T_alto(ys) - Zp
    assert salto.min() > 1.0, "il bordo alto davanti è sotto l'inizio degli strati inclinati"
    N = math.ceil(salto.max() / p["t_max"])
    superfici = [(lambda X, Y, z=z: np.full_like(X, z)) for z in piani]
    superfici += [(lambda X, Y, s=j / N: Zp + s * (T_alto(Y) - Zp)) for j in range(1, N + 1)]

    g = Scrittore()
    x0, y0 = punti(*(brim[0] if brim else pareti[0]))
    g.inizio(x0[0], y0[0])
    griglia = np.zeros((230, 230))          # mappa delle altezze già stampate (celle da 1 mm)
    ecc_max, ecc_dove = -9.0, None
    for n, surf in enumerate(superfici):
        z_lay = piani[n] if n < len(piani) else None
        if n == 0:
            anelli = brim + pareti + fondo
            v, wl = V_PRIMO, w * 1.15
        else:
            anelli = []
            if n < p["strati_fondo"]:
                anelli += fondo[::-1]
            elif z_lay is not None and z_lay <= p["h_zav"]:
                anelli += canale[::-1]
            anelli += pareti[::-1]
            v, wl = (V_PIANI if z_lay is not None else V_INCL), w
        if n == 1:
            g.r.append("M106 S255")
        for off, amp in anelli:
            X, Y = punti(off, amp)
            Z = surf(X, Y)
            Tk = Z - (superfici[n - 1](X, Y) if n else 0.0)
            for t in tratti(in_finestra(p, X, Y, Z)):
                g.anello(X[t], Y[t], Z[t], Tk[t], wl, v)
            ix = np.clip((X + CX).astype(int), 0, 229)
            iy = np.clip((Y + CY).astype(int), 0, 229)
            np.maximum.at(griglia, (ix, iy), Z)
        # controllo collisioni sugli strati inclinati: materiale più alto dell'ugello vicino all'ugello
        if z_lay is None:
            X, Y = punti(*pareti[0])
            Z = surf(X, Y)
            R = int(R_BLOCCO)
            gx, gy = np.mgrid[-R:R + 1, -R:R + 1]
            disco = np.where(np.hypot(gx, gy) <= R_BLOCCO, 0.0, -1e9)    # impronta circolare del blocco
            for k in range(0, len(X), 6):
                ix, iy = int(X[k] + CX), int(Y[k] + CY)
                e = (griglia[ix - R:ix + R + 1, iy - R:iy + R + 1] + disco).max() - Z[k]
                if e > ecc_max:
                    ecc_max, ecc_dove = e, (X[k], Y[k], Z[k])
    g.fine()

    out = OUT / f"{nome}_PLA.gcode"
    out.write_text("\n".join(g.r) + "\n")
    m = g.e / 1000 + 0.03
    print(f"[ok] {out}")
    print(f"  strati: {len(piani)} piani + {N} inclinati;  coste: {c.nw};  "
          f"filamento {m:.1f} m (~{m*1000*SEZ_FIL*1.24e-3:.0f} g), tempo ~{g.tempo/3600:.1f} h (più i rallentamenti dell'asse Z)")
    allX = np.concatenate([geo[k][0] for k in geo]) + CX
    allY = np.concatenate([geo[k][1] for k in geo]) + CY
    print(f"  piatto X {allX.min():.1f}-{allX.max():.1f}  Y {allY.min():.1f}-{allY.max():.1f};  "
          f"Z max {superfici[-1](np.array([0.0]), np.array([c.H + a]))[0]:.1f}")
    print(f"  spessore locale {g.t_min:.2f}-{g.t_max:.2f} mm, pendenza massima {math.degrees(math.atan(g.pend_max)):.0f}°")
    ko = []
    if allX.min() < 1 or allX.max() > 219 or allY.min() < 1 or allY.max() > 219:
        ko.append("fuori dal piatto")
    if g.t_max > 0.32 or g.t_min < 0:
        ko.append("spessore locale fuori da 0-0,32")
    print(f"  collisioni: materiale fino a {ecc_max:.2f} mm sopra la punta entro {R_BLOCCO:.0f} mm "
          f"(gioco ammesso {GIOCO_BLOCCO} mm) vicino a X{ecc_dove[0]+CX:.0f} Y{ecc_dove[1]+CY:.0f} Z{ecc_dove[2]:.0f}")
    if ecc_max > GIOCO_BLOCCO:
        ko.append("il blocco riscaldante tocca il pezzo: ridurre tilt o verificare GIOCO_BLOCCO")
    print("  [OK] controlli superati" if not ko else "  [ATTENZIONE] " + "; ".join(ko))
    anteprima(superfici, piani, punti, pareti, out.with_suffix(".png"), nome)
    return g


def anteprima(superfici, piani, punti, pareti, png, nome):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Line3DCollection
    X, Y = punti(*pareti[0])
    passo = max(1, len(superfici) // 70)
    seg, col = [], []
    for n in range(0, len(superfici), passo):
        Z = superfici[n](X, Y)
        P3 = np.stack([X, Y, Z], 1)
        seg += list(np.stack([P3[:-1], P3[1:]], 1))
        col += list(Z[1:])
    fig = plt.figure(figsize=(13, 6))
    ax = fig.add_subplot(1, 2, 1, projection="3d")
    lc = Line3DCollection(seg, linewidths=0.5, cmap="viridis")
    lc.set_array(np.array(col))
    ax.add_collection(lc)
    s = max(X.max(), Y.max()) * 1.05
    zt = max(col)
    ax.set_xlim(-s, s); ax.set_ylim(-s, s); ax.set_zlim(0, zt)
    ax.set_box_aspect((1, 1, zt / (2 * s)))
    ax.view_init(22, -65)
    ax.set_title(f"{nome}: uno strato ogni {passo} (colore = Z)")
    ax2 = fig.add_subplot(1, 2, 2)
    sel = np.abs(X) < 2
    for n in range(0, len(superfici), passo):
        Z = superfici[n](X, Y)
        ax2.plot(Y[np.abs(X - X.max()) < 1.5], Z[np.abs(X - X.max()) < 1.5], ".", ms=1, color="tab:blue")
    ax2.set_aspect("equal"); ax2.set_xlabel("Y (mm), lato alto a destra"); ax2.set_ylabel("Z (mm)")
    ax2.set_title("parete destra vista di lato: gli strati si inclinano piano piano")
    fig.tight_layout()
    fig.savefig(png, dpi=110)
    plt.close(fig)


# ===================== solidi: piano con guide, barrette, base (anteprima) =====================
# Riferimento del piano (x', y', z'): z' = 0 è la faccia superiore del piano, z' < 0 sotto.
# Le 4 guide stanno sulle diagonali (45° + k·90°): è l'unico posto dove tra l'apertura e le pareti
# c'è spazio per far scorrere le barrette (sui lati restano ~10 mm).
def _box(Manifold, u0, u1, v0, v1, z0, z1):
    return Manifold.cube([u1 - u0, v1 - v0, z1 - z0]).translate([u0, v0, z0])


def _tm(m):
    import trimesh
    corpi = [k for k in m.decompose() if k.volume() > 1.0]   # scarta schegge degeneri dei booleani
    m = sum(corpi[1:], corpi[0])
    mm = m.simplify(1e-4).to_mesh()                          # toglie i triangoli a ago dei booleani
    return trimesh.Trimesh(mm.vert_properties[:, :3], mm.tri_verts)


def guida(M, p):
    """Una guida nel riferimento locale: u radiale verso l'esterno, v laterale, z' come il piano.
    Restituisce (materiale, vuoti da togliere a tutto il pezzo)."""
    r_o, pt = p["apertura_r"], p["plate_t"]
    hb = p["bar_w"] / 2 + p["clr"]                 # metà larghezza della feritoia
    zs_top = -p["sede"] + p["clr"]
    zs_bot = -p["sede"] - p["bar_h"] - p["clr"]
    zb = zs_bot - p["parete_guida"]                # fondo della guida
    vo = hb + p["parete_guida"]
    u0, u1 = r_o, r_o + p["guida_l"]
    f = p["fessura"]
    pezzo = (_box(M, u0, u1, hb, vo, zb, -pt + 0.5) + _box(M, u0, u1, -vo, -hb, zb, -pt + 0.5)   # fianchi
             + _box(M, u0, u1, -vo, vo, zb, zs_bot)                                            # fondo
             + _box(M, u0, u1, -vo, vo, zs_top, zs_top + p["parete_guida"]))                   # cielo
    # linguetta a scatto nel fianco +v: due fessure verticali, staccata da fondo e cielo,
    # attaccata solo al piano (radice) -> molla lunga ~13 mm
    t0, t1 = r_o + 4, r_o + 4 + p["ling_l"]
    taglio = (_box(M, t0 - f, t0, hb - 0.01, vo + 0.01, zb - 0.1, -pt)
              + _box(M, t1, t1 + f, hb - 0.01, vo + 0.01, zb - 0.1, -pt)
              + _box(M, t0 - f, t1 + f, hb - f, vo + 0.01, zb - 0.1, zs_bot)
              + _box(M, t0 - f, t1 + f, hb - f, hb, zs_top - 0.01, zs_top + p["parete_guida"] + 0.01))
    pezzo = pezzo - taglio
    dente = M.cylinder(p["bar_h"], p["dente_r"], p["dente_r"], 24).translate(
        [(t0 + t1) / 2, hb, -p["sede"] - p["bar_h"]])
    pezzo = pezzo + dente
    feritoia = _box(M, r_o - 6, u1 + 0.01, -hb, hb, zs_bot, zs_top)
    return pezzo, feritoia - dente


def barretta(M, p, L, tacche):
    """Barretta nel riferimento locale: punta a u = 0, coda a u = L, faccia d'appoggio a z = 0.
    Mensola tra la punta e il dito (u < shelf), dito a u = shelf, tacche laterali sui due fianchi."""
    bw, bh, ft, fh = p["bar_w"], p["bar_h"], p["finger_t"], p["finger_h"]
    b = _box(M, 0, L, -bw / 2, bw / 2, -bh, 0)
    dito = M.batch_hull([_box(M, p["shelf"], p["shelf"] + ft, -bw / 2, bw / 2, 0, 0.01),
                         M.cylinder(bw, ft / 2, ft / 2, 32).rotate([90, 0, 0])
                         .translate([p["shelf"] + ft / 2, bw / 2, fh - ft / 2])])
    b = b + dito
    for x in tacche:
        for s in (-1, 1):
            b = b - M.cylinder(bh + 0.2, p["tacca_r"], p["tacca_r"], 20).translate([x, s * bw / 2, -bh - 0.1])
    return b


def set_barrette(p):
    """Un solo tipo di barretta: con la ciotola più piccola la coda resta impegno_min dentro la
    guida; con la più grande la coda esce dalla finestra d'angolo."""
    r_o, sh, ft = p["apertura_r"], p["shelf"], p["finger_t"]
    R_hi, R_lo = r_o - 0.5 - ft, p["ciotola_min"] / 2
    L = (r_o + p["impegno_min"]) - R_lo + sh
    return [(L, R_hi, R_lo)]


def solidi(p):
    from manifold3d import CrossSection, FillRule, Manifold as M

    c = Contorno(p)
    tg, hc = derivati(p)
    al = math.radians(p["tilt"])
    w, a = p["w"], p["onda_a"]
    Rt = np.array([[1, 0, 0, 0], [0, math.cos(al), -math.sin(al), 0], [0, math.sin(al), math.cos(al), hc]])
    Rinv = np.array([[1, 0, 0, 0], [0, math.cos(al), math.sin(al), 0], [0, -math.sin(al), math.cos(al), 0]])

    def poly(off, amp):
        X, Y = c.anello(off, amp, passo=0.5)
        return np.stack([X[:-1], Y[:-1]], 1)

    def prisma(contorni, z0=-50.0, h=400.0):
        return M.extrude(CrossSection(contorni, FillRule.EvenOdd), h).translate([0, 0, z0])

    def lastra(z_lo, z_hi):   # strato del riferimento inclinato tra z' = z_lo e z_hi
        return M.cube([1000, 1000, z_hi - z_lo]).translate([-500, -500, z_lo]).transform(Rt)

    def a_stampa(m):          # faccia superiore del piano sul piatto
        s = m.translate([0, 0, -hc]).transform(Rinv).rotate([180, 0, 0])
        return s.translate([0, 0, -s.bounding_box()[2]])

    off_int = -(p["pareti"] - 1) * w - w / 2          # superficie interna delle pareti
    lip_out, lip_in = off_int - p["lip_clr"], off_int - p["lip_clr"] - p["lip_t"]
    pt, lh, r_o = p["plate_t"], p["lip_h"], p["apertura_r"]
    angoli = [45 + 90 * k for k in range(4)]

    # --- piano: lastra + labbro + colletto attorno all'apertura + 4 guide ---
    piano = prisma([poly(w / 2, a)]) ^ lastra(-pt, 0)
    labbro = prisma([poly(lip_out, a), poly(lip_in, a)[::-1]]) ^ lastra(-pt - lh, -pt / 2)
    # corridoi delle code: finestre nella base e tagli nel labbro, sulle diagonali
    corr = M()
    for ang in angoli:
        corr += _box(M, 100, 260, -p["finestra_w"] / 2, p["finestra_w"] / 2,
                     -p["finestra_prof"], -pt - 0.01).rotate([0, 0, ang])
    corr = corr.transform(Rt)
    labbro = labbro - corr
    g_pezzo, g_vuoto = guida(M, p)
    z_fondo = -p["sede"] - p["bar_h"] - p["clr"] - p["parete_guida"]
    colletto = (M.cylinder(-z_fondo, r_o + p["colletto_t"], r_o + p["colletto_t"], 240)
                - M.cylinder(-z_fondo + 2, r_o, r_o, 240).translate([0, 0, -1])).translate([0, 0, z_fondo])
    guide, vuoti = M(), M()
    for ang in angoli:
        guide += g_pezzo.rotate([0, 0, ang])
        vuoti += g_vuoto.rotate([0, 0, ang])
    foro = M.cylinder(200, r_o, r_o, 240).translate([0, 0, -100])
    pezzo = piano + labbro + ((colletto + guide) - vuoti).transform(Rt) - foro.transform(Rt)

    # --- base (anteprima e riserva per Cura): pareti + fondo + canale, tagliate dal piano ---
    K = int(p["fascia"] / w)
    base = prisma([poly(w / 2, a), poly(off_int, a)[::-1]], 0, 300) ^ lastra(-500, -pt)
    base += prisma([poly(w / 2, a), poly(-K * w - w / 2, 0)[::-1]], 0, Z_PRIMO + (p["strati_fondo"] - 1) * H_STRATO)
    base += prisma([poly(-(K - 2) * w + w / 2, 0), poly(-K * w - w / 2, 0)[::-1]], 0.1, p["h_zav"] - 0.1)  # canale: 3 linee
    base = base - corr

    # --- barrette: un solo tipo ---
    serie = set_barrette(p)
    Ox, Oy = poly(w / 2, a).T                                   # spigolo esterno sulla diagonale
    ang_pt = np.degrees(np.arctan2(Oy / math.cos(al), Ox))
    vicini = np.abs(((ang_pt - 45 + 180) % 360) - 180) < 3
    r_ang = float(np.max(np.hypot(Ox[vicini], Oy[vicini] / math.cos(al))))
    tongue_c = r_o + 4 + p["ling_l"] / 2
    barre = []
    for L, R_hi, R_lo in serie:
        # tacche dove passa la linguetta in tutta la corsa, ogni tacca_p mm
        x0, x1 = tongue_c - R_hi + p["shelf"] - 3, tongue_c - R_lo + p["shelf"] + 3
        tacche = np.arange(x0, min(x1, L - 2), p["tacca_p"])
        barre.append(barretta(M, p, L, tacche))

    def posa(b, R, serie_i):     # barretta della serie con il dito al raggio R, nelle 4 guide
        L = serie[serie_i][0]
        out = M()
        for ang in angoli:
            out += b.translate([R - p["shelf"], 0, -p["sede"]]).rotate([0, 0, ang])
        return out.transform(Rt)

    # controlli
    def interf(x, y):
        return (x ^ y).volume()
    print(f"  piano: volume {pezzo.volume()/1000:.0f} cm3, interferenza con la base {interf(pezzo, base):.1f} mm3")
    L, R_hi, R_lo = serie[0]
    for R in (R_hi, R_lo):
        b4 = posa(barre[0], R, 0)
        print(f"  barretta {L:.0f} mm con ciotola Ø{2*R:.0f}: coda a {R - p['shelf'] + L:.0f} mm dal centro "
              f"(spigolo dell'angolo a {r_ang:.0f}: sporge {max(0, R - p['shelf'] + L - r_ang):.0f} mm), "
              f"interferenza con base {interf(b4, base):.1f} mm3, con labbro {interf(b4, labbro):.1f} mm3")

    # --- file ---
    file = {}
    file["piano_v6.stl"] = _tm(a_stampa(pezzo))
    for i, b in enumerate(barre):
        bb = b.translate([0, 0, p["bar_h"]])              # faccia inferiore sul piatto
        piatto = M()
        for k in range(4):
            piatto += bb.translate([-b.bounding_box()[3] / 2, -15 + 10 * k, 0])
        file["barrette_x4.stl"] = _tm(piatto)
    # provino: un tratto di piano con una guida + una barretta della serie A
    finestra = _box(M, r_o - 8, r_o + p["guida_l"] + 4, -16, 16, -60, 10).rotate([0, 0, 45]).transform(Rt)
    prov = a_stampa(pezzo ^ finestra)
    bx = prov.bounding_box()
    prov = prov.translate([-(bx[0] + bx[3]) / 2, -(bx[1] + bx[4]) / 2, 0])
    bA = barre[0].translate([0, 0, p["bar_h"]])
    bA = bA.translate([-serie[0][0] / 2, (bx[4] - bx[1]) / 2 + 10, 0])
    file["provino_guida.stl"] = _tm(prov + bA)
    # assemblati per le anteprime (coordinate d'uso)
    file["assemblato_piano.stl"] = _tm(pezzo)
    file["assemblato_base.stl"] = _tm(base)
    file["assemblato_barrette_D150.stl"] = _tm(posa(barre[0], 75, 0))
    file["assemblato_barrette_D70.stl"] = _tm(posa(barre[0], 35, 0))
    for D in (150, 70):
        cio = (M.cylinder(45, D / 2, D / 2 + 12, 120) - M.cylinder(45, D / 2 - 2, D / 2 + 10, 120).translate([0, 0, 2]))
        file[f"assemblato_ciotola_D{D}.stl"] = _tm(cio.translate([0, 0, -p["sede"]]).transform(Rt))
    return file


def main():
    OUT.mkdir(exist_ok=True)
    quali = sys.argv[1:] or ["pezzi"]
    if "provino_inclinato" in quali:          # variante non planare (non usata per la v6)
        genera_base(PROVINO, "provino_inclinato")
    if "base_nonplanare" in quali:
        genera_base(P, "base_v6_nonplanare")
    if "pezzi" in quali:
        file = solidi(P)
        file["base_v6.stl"] = file["assemblato_base.stl"]   # la base si stampa così: fondo sul piatto
        for nome, t in file.items():
            t.export(OUT / nome)
            if not nome.startswith("assemblato"):
                print(f"[ok] {OUT / nome}  ingombro {np.round(t.extents, 1)} mm, watertight {t.is_watertight}")


if __name__ == "__main__":
    main()
