"""G-code sperimentale scritto direttamente in Python (senza slicer) per Ender 3 V2, PLA.

Scopo: usare gli ultimi metri di filamento per provare percorsi che uno slicer normale non fa:
  1. onde_z     tubo a parete singola (spirale tipo vase) in cui l'ugello sale e scende lungo il giro:
                le linee di strato diventano onde orizzontali.
  2. coste      tubo a parete singola con il raggio che ondeggia: coste verticali, ruotate
                lungo l'altezza (torsione) per farle diventare elicoidali.
  3. ondulato   piastrina con strati NON planari: il primo è piatto, i successivi seguono una
                sinusoide sempre più ampia, così il fondo resta piatto e il tetto è ondulato.
  4. uova       come ondulato, ma con onde incrociate in X e Y (cartone delle uova).
  5. sasso      come ondulato, ma con onde circolari dal centro (sasso nello stagno).
  6. pelliccia  piastrina con 100 palline estruse da ferme e tirate via senza estrudere: peli.

Sistema di riferimento: coordinate macchina della Ender 3 V2 (piatto 220 x 220, origine
nell'angolo anteriore sinistro); i pezzi sono centrati in (110, 110); Z = 0 è il piatto.

Estrusione: relativa (M83). Per ogni segmento E = larghezza x spessore locale x lunghezza 3D
/ sezione del filamento da 1,75 mm. Lo spessore locale è la distanza in Z dallo strato sotto
nello stesso punto: con gli strati non planari varia lungo il percorso e l'estrusione lo segue.

Uso (dalla radice del repo):
  .venv/bin/python GCODE_SPERIMENTALE/genera.py                 # tutti e tre
  .venv/bin/python GCODE_SPERIMENTALE/genera.py onde_z coste    # solo alcuni
Scrive GCODE_SPERIMENTALE/gcode/<nome>_PLA.gcode e <nome>_PLA.png (anteprima 3D),
e stampa metri di filamento, tempo indicativo e controlli.
"""
import math
import pathlib
import sys

CARTELLA = pathlib.Path(__file__).resolve().parent / "gcode"

# ===================== macchina e materiale (da tools/slicing/profili/pla.json) =====================
T_UGELLO = 205          # °C, bobina PLA nuova (fino al 25/11/2026 era 215 col profilo vecchio)
T_PIATTO = 60           # °C
FLUSSO = 1.05           # moltiplicatore che ha vinto nei test con la bobina nuova
FIL_D = 1.75            # mm, diametro filamento
SEZ_FIL = math.pi * (FIL_D / 2) ** 2
CX, CY = 110.0, 110.0   # centro del piatto
Z_PRIMO = 0.28          # mm, primo strato (come il profilo)
V_PRIMO = 15            # mm/s, primo strato
RITRAZIONE = 2.0        # mm, solo a fine stampa: i percorsi sono continui, senza spostamenti a vuoto

# ===================== parametri degli esperimenti =====================
ONDE_Z = dict(
    R=14.0,            # mm, raggio del tubo
    H=6.0,             # mm, altezza
    h=0.2,             # mm, avanzamento in Z per giro
    w=0.45,            # mm, larghezza della parete
    onde=4,            # onde per giro
    A_max=1.2,         # mm, ampiezza massima dell'onda in Z
    dA_giro=0.05,      # mm, aumento dell'ampiezza per giro (spessore locale 0,15-0,25)
    inizio_onde=1.0,   # mm, altezza a cui le onde iniziano a crescere (sotto: piatto)
    v=15,              # mm/s: giro di ~88 mm = ~6 s, il PLA ha il tempo di raffreddarsi
    passi_giro=180,    # punti per giro
    brim=4,            # anelli di brim al primo strato
)
COSTE = dict(
    R=14.0, H=7.0, h=0.2, w=0.45,
    coste=14,          # coste per giro
    a=1.0,             # mm, profondità delle coste (± sul raggio)
    torsione=120,      # gradi di rotazione delle coste dal fondo alla cima (0 = coste dritte)
    v=15, passi_giro=360, brim=4,
)
ONDULATO = dict(
    L=24.0,            # mm, lunghezza in X (direzione delle onde)
    B=12.0,            # mm, larghezza in Y
    h=0.2,             # mm, spessore nominale degli strati sopra il primo
    w=0.45,            # mm, passo tra le linee
    strati=6,          # strati sopra il primo
    lam=10.0,          # mm, lunghezza d'onda in X
    dA=0.1,            # mm, aumento dell'ampiezza per strato (spessore locale 0,1-0,3)
    v=12,              # mm/s: l'asse Z della Ender è lento, a velocità alte il firmware rallenta comunque
    passo=0.5,         # mm, discretizzazione lungo le linee
)
UOVA = dict(          # "cartone delle uova": onde incrociate sin(x)·sin(y), bozzi e conche a scacchiera
    L=20.0, B=20.0,    # mm
    h=0.2, w=0.45,
    strati=6,          # strati sopra il primo
    lam=10.0,          # mm, lunghezza d'onda in X e in Y: 2 x 2 celle
    dA=0.1,            # mm per strato: ampiezza finale ±0,6 mm, spessore locale 0,1-0,3
    v=12,              # mm/s
    passo=0.5,         # mm
)
SASSO = dict(         # "sasso nello stagno": onde circolari cos(2π r / λ) dal centro della piastrina
    L=20.0, B=20.0,    # mm
    h=0.2, w=0.45,
    strati=6,
    lam=8.0,           # mm, distanza tra le creste: ~2,5 anelli fino agli angoli
    dA=0.1,            # mm per strato: ±0,6 mm alla fine
    v=12, passo=0.5,
)


# ===================== scrittore di G-code =====================
class Gcode:
    def __init__(self, nome):
        self.nome = nome
        self.righe = []
        self.x = self.y = self.z = 0.0
        self.e = 0.0            # mm di filamento del pezzo (senza linea di spurgo)
        self.tempo = 0.0        # s, indicativo (senza accelerazioni né limiti dell'asse Z)
        self.segmenti = []      # (x0,y0,z0,x1,y1,z1) estrusi, per anteprima e controlli
        self.spessori = []
        self.pendenze = []
        self.fili = []          # tiri senza estrusione (peli), solo per l'anteprima

    def r(self, s):
        self.righe.append(s)

    def vai(self, x, y, z, v=100):
        """Spostamento senza estrudere."""
        self.r(f"G0 F{v*60:.0f} X{x:.3f} Y{y:.3f} Z{z:.3f}")
        self.tempo += math.dist((self.x, self.y, self.z), (x, y, z)) / v
        self.x, self.y, self.z = x, y, z

    def salta(self, x, y, z):
        """Cambio strato con spostamento: ritrae, si alza sopra tutto, si sposta, riscende."""
        su = max(self.z, z) + 1.5
        self.r("G1 E-1.0 F2400")
        self.vai(self.x, self.y, su, 10)
        self.vai(x, y, su, 100)
        self.vai(x, y, z, 10)
        self.r("G1 E1.0 F2400")

    def estrudi(self, x, y, z, w, t, v):
        """Linea fino a (x,y,z), larga w e con spessore locale t."""
        L = math.dist((self.x, self.y, self.z), (x, y, z))
        if L < 1e-6:
            return
        de = FLUSSO * w * max(t, 0.0) * L / SEZ_FIL
        self.r(f"G1 F{v*60:.0f} X{x:.3f} Y{y:.3f} Z{z:.3f} E{de:.5f}")
        self.segmenti.append((self.x, self.y, self.z, x, y, z))
        self.spessori.append(t)
        Lxy = math.hypot(x - self.x, y - self.y)
        if Lxy > 1e-6:
            self.pendenze.append(abs(z - self.z) / Lxy)
        self.e += de
        self.tempo += L / v
        self.x, self.y, self.z = x, y, z

    def goccia(self, e, attesa_s, v_e=1.0):
        """Pallina: estrude e mm di filo da fermo (v_e mm/s di filo), poi aspetta che si attacchi."""
        self.r(f"G1 E{e:.4f} F{v_e*60:.0f} ; goccia")
        self.r(f"G4 P{attesa_s*1000:.0f}")
        self.e += e
        self.tempo += e / v_e + attesa_s

    def tira(self, x, y, z, v):
        """Si allontana senza estrudere: la goccia ancora fusa si allunga in un filo."""
        self.r(f"G1 F{v*60:.0f} X{x:.3f} Y{y:.3f} Z{z:.3f} ; tiro")
        self.fili.append((self.x, self.y, self.z, x, y, z))
        self.tempo += math.dist((self.x, self.y, self.z), (x, y, z)) / v
        self.x, self.y, self.z = x, y, z

    def ventola(self, on):
        self.r("M106 S255" if on else "M107")

    def inizio(self, x0, y0):
        self.righe += [
            f"; {self.nome}: G-code sperimentale generato da GCODE_SPERIMENTALE/genera.py",
            f"M140 S{T_PIATTO}", f"M104 S{T_UGELLO}",
            f"M190 S{T_PIATTO}", f"M109 S{T_UGELLO}",
            "M107",
            "G28 ; home",
            "G90",
            "M83 ; estrusione relativa",
            "G1 Z2.0 F3000",
            # linea di spurgo corta (2 x 80 mm, ~10 mm di filo invece dei ~30 del profilo):
            # col filamento contato non si spreca, ma l'ugello deve partire pieno
            "G1 X0.1 Y20 Z0.3 F5000",
            "G1 X0.1 Y100 Z0.3 F1500 E5",
            "G1 X0.4 Y100 Z0.3 F5000",
            "G1 X0.4 Y20 Z0.3 F1500 E5",
            f"G1 E-{RITRAZIONE} F2400",
            "G1 X5 Y20 Z0.3 F5000 ; wipe a terra",
            "G1 Z2.0 F3000",
        ]
        self.x, self.y, self.z = 5, 20, 2
        self.vai(x0, y0, 2.0, 100)
        self.vai(x0, y0, Z_PRIMO, 10)
        self.r(f"G1 E{RITRAZIONE} F2400 ; riprende la ritrazione")

    def fine(self):
        self.righe += [
            f"G1 E-{RITRAZIONE} F2400",
            "G91", "G1 Z10 F600", "G90",
            "G1 X0 Y220 F3000 ; presenta il pezzo",
            "M107", "M104 S0", "M140 S0",
            "M84 X Y E",
            "M82",
        ]


# ===================== esperimento 1 e 2: tubi a parete singola in spirale =====================
def tubo(g, p, raggio, dz):
    """Tubo in spirale continua.
    raggio(phi, z): raggio della parete all'angolo phi (rad) e altezza base z.
    dz(phi_tot): scostamento in Z dalla spirale base (onde non planari), phi_tot = angolo cumulato.
    """
    w, h, n = p["w"], p["h"], p["passi_giro"]
    giri = int(round((p["H"] - Z_PRIMO) / h))

    def punto(phi, z):
        r = raggio(phi, z)
        return CX + r * math.cos(phi), CY + r * math.sin(phi)

    # --- primo strato: brim dall'esterno verso la parete, tutto a Z_PRIMO ---
    for i in range(p["brim"], -1, -1):
        off = i * w
        x0, y0 = punto(0, Z_PRIMO)
        g.vai(x0 + off, y0, Z_PRIMO, 30) if i < p["brim"] else None
        for k in range(1, n + 1):
            phi = 2 * math.pi * k / n
            x, y = punto(phi, Z_PRIMO)
            ux, uy = math.cos(phi), math.sin(phi)
            g.estrudi(x + off * ux, y + off * uy, Z_PRIMO, w * 1.15, Z_PRIMO, V_PRIMO)
    g.ventola(True)

    # --- spirale: Z sale di h per giro, più l'onda dz ---
    def z_di(phi_tot):
        return Z_PRIMO + h * phi_tot / (2 * math.pi) + dz(phi_tot)

    for k in range(1, giri * n + 1):
        phi_tot = 2 * math.pi * k / n
        z = z_di(phi_tot)
        z_sotto = z_di(phi_tot - 2 * math.pi) if phi_tot >= 2 * math.pi else Z_PRIMO
        x, y = punto(phi_tot % (2 * math.pi), z)
        g.estrudi(x, y, z, w, z - z_sotto, p["v"])
    # ultimo giro senza salita (resta l'onda dz): chiude la spirale senza gradino
    z_fin = Z_PRIMO + h * giri
    for k in range(1, n + 1):
        phi_tot = giri * 2 * math.pi + 2 * math.pi * k / n
        z = z_fin + dz(phi_tot)
        x, y = punto(phi_tot % (2 * math.pi), z)
        g.estrudi(x, y, z, w, z - z_di(phi_tot - 2 * math.pi), p["v"] * 0.7)


def onde_z():
    p = ONDE_Z
    g = Gcode("onde_z")
    g.inizio(CX + p["R"] + p["brim"] * p["w"], CY)

    def dz(phi_tot):
        z_base = Z_PRIMO + p["h"] * phi_tot / (2 * math.pi)
        giri_onda = max(0.0, (z_base - p["inizio_onde"]) / p["h"])
        A = min(p["A_max"], giri_onda * p["dA_giro"])
        return A * math.sin(p["onde"] * phi_tot)   # onde intere per giro: fase costante tra i giri

    tubo(g, p, lambda phi, z: p["R"], dz)
    g.fine()
    return g


def coste():
    p = COSTE
    g = Gcode("coste")
    tors = math.radians(p["torsione"]) / p["H"]   # rad per mm

    def raggio(phi, z):
        return p["R"] + p["a"] * math.sin(p["coste"] * phi + tors * z)

    g.inizio(CX + raggio(0, Z_PRIMO) + p["brim"] * p["w"], CY)
    tubo(g, p, raggio, lambda phi_tot: 0.0)
    g.fine()
    return g


# ===================== esperimenti 3 e 4: piastrine non planari =====================
def piastra(nome, p, forma, chiudi=True):
    """Piastrina L x B: primo strato piatto, poi strati che seguono forma(x, y) in [-1, 1]
    (x, y relativi all'angolo della piastrina) con ampiezza n * dA, quindi fondo piatto e
    tetto sagomato. Strati alternati lungo X e lungo Y; l'ultimo corre lungo X."""
    g = Gcode(nome)
    x0, y0 = CX - p["L"] / 2, CY - p["B"] / 2
    w, ds = p["w"], p["passo"]

    def z_strato(n, x, y):
        """Quota della superficie dello strato n nel punto (x, y); n = 0: primo strato piatto."""
        if n == 0:
            return Z_PRIMO
        return Z_PRIMO + n * p["h"] + n * p["dA"] * forma(x - x0, y - y0)

    def linea(n, punti, wl, v):
        for x, y in punti:
            z = z_strato(n, x, y)
            g.estrudi(x, y, z, wl, z - (z_strato(n - 1, x, y) if n else 0.0), v)

    def campiona(a, b, L):
        k = max(1, int(round(L / ds)))
        return [a + (b - a) * i / k for i in range(k + 1)]

    g.inizio(x0, y0 + w / 2)
    for n in range(p["strati"] + 1):
        v = V_PRIMO if n == 0 else p["v"]
        wl = w * 1.15 if n == 0 else w
        if n == 1:
            g.ventola(True)
        lungo_x = (p["strati"] - n) % 2 == 0
        if lungo_x:
            fili = [y0 + w / 2 + j * w for j in range(int(p["B"] / w))]
            percorsi = [[(x, y) for x in campiona(x0, x0 + p["L"], p["L"])] for y in fili]
        else:
            fili = [x0 + w / 2 + i * w for i in range(int(p["L"] / w))]
            percorsi = [[(x, y) for y in campiona(y0, y0 + p["B"], p["B"])] for x in fili]
        for j, pts in enumerate(percorsi):
            if j % 2:
                pts.reverse()
            if j == 0:
                if n > 0:
                    x, y = pts[0]
                    g.salta(x, y, z_strato(n, x, y))
                linea(n, pts[1:], wl, v)
            else:
                linea(n, pts, wl, v)   # il primo punto è il passo dalla linea precedente
    if chiudi:
        g.fine()
    return g


def ondulato():
    p = ONDULATO
    return piastra("ondulato", p, lambda x, y: math.sin(2 * math.pi * x / p["lam"]))


def uova():
    p = UOVA
    return piastra("uova", p, lambda x, y: math.sin(2 * math.pi * x / p["lam"])
                   * math.sin(2 * math.pi * y / p["lam"]))


def sasso():
    p = SASSO
    return piastra("sasso", p, lambda x, y: math.cos(
        2 * math.pi * math.hypot(x - p["L"] / 2, y - p["B"] / 2) / p["lam"]))


# ===================== esperimento 6: pelliccia (palline + fili tirati) =====================
PELLICCIA = dict(
    L=20.0, B=20.0, h=0.2, w=0.45, strati=2, lam=10.0, dA=0.0, v=20, passo=0.5,  # base piatta 0,68 mm
    passo_peli=2.0,     # mm tra le radici dei peli (griglia 10 x 10)
    goccia=0.25,        # mm di filo per pallina (~0,6 mm3, Ø ~1 mm)
    attesa=0.3,         # s fermo dopo la goccia, perché si saldi alla base
    lungo=8.0,          # mm di tiro verso -Y
    alto=3.0,           # mm di salita durante il tiro (pelo più alto: il blocco, ~3,5 mm sopra la punta, lo tocca)
    v_tiro=15,          # mm/s: più lento = filo più grosso e corto, più veloce = più sottile
    dT=10,              # °C in più durante i peli: il PLA più caldo fila meglio
    ventola_peli=False, # ventola spenta: il filo resta fuso più a lungo e si allunga
)


def pelliccia():
    """Piastrina piatta, poi una griglia di palline: ognuna fatta da ferma con molto flusso e
    tirata via senza estrudere, così si allunga in un pelo inclinato verso -Y. Le file vanno da -Y
    a +Y: i peli finiscono sopra le file già fatte, mai dove l'ugello deve ancora scendere, e
    vicino all'ugello restano solo le radici, basse."""
    p = PELLICCIA
    g = piastra("pelliccia", p, lambda x, y: 0.0, chiudi=False)
    z_top = Z_PRIMO + p["strati"] * p["h"]
    g.r(f"M104 S{T_UGELLO + p['dT']}")
    g.r(f"M109 S{T_UGELLO + p['dT']} ; più caldo per filare")
    g.ventola(p["ventola_peli"])
    x0, y0 = CX - p["L"] / 2, CY - p["B"] / 2
    n_x, n_y = int(p["L"] / p["passo_peli"]), int(p["B"] / p["passo_peli"])
    sopra = z_top + p["alto"] + 1.5
    for j in range(n_y):
        y = y0 + p["passo_peli"] / 2 + j * p["passo_peli"]
        for i in reversed(range(n_x)):
            x = x0 + p["passo_peli"] / 2 + i * p["passo_peli"]
            g.vai(g.x, g.y, max(g.z, sopra), 10)
            g.vai(x, y, sopra, 100)
            g.vai(x, y, z_top + 0.3, 10)
            g.goccia(p["goccia"], p["attesa"])
            g.tira(x, y - p["lungo"], z_top + 0.3 + p["alto"], p["v_tiro"])
    g.fine()
    return g


# ===================== anteprima e controlli =====================
def anteprima(g, png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Line3DCollection

    seg = [((a, b, c), (d, e, f)) for a, b, c, d, e, f in g.segmenti]
    zs = [s[1][2] for s in seg]
    fig = plt.figure(figsize=(12, 5.5))
    ax = fig.add_subplot(1, 2, 1, projection="3d")
    lc = Line3DCollection(seg, linewidths=0.6, cmap="viridis")
    lc.set_array(zs)
    ax.add_collection(lc)
    if g.fili:
        ax.add_collection(Line3DCollection([((a, b, c), (d, e, f)) for a, b, c, d, e, f in g.fili],
                                           linewidths=0.8, colors="tab:red"))
        seg = seg + [((a, b, c), (d, e, f)) for a, b, c, d, e, f in g.fili]
        zs = [s[1][2] for s in seg]
    xs = [q for s in seg for q in (s[0][0], s[1][0])]
    ys = [q for s in seg for q in (s[0][1], s[1][1])]
    span = max(max(xs) - min(xs), max(ys) - min(ys)) / 2
    mx, my = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    ax.set_xlim(mx - span, mx + span); ax.set_ylim(my - span, my + span)
    ax.set_zlim(0, max(zs) * 1.05)
    ax.set_box_aspect((1, 1, max(max(zs) / (2 * span), 0.15)))
    ax.view_init(25, -60)
    ax.set_title(f"{g.nome}: percorso (colore = Z)")
    ax2 = fig.add_subplot(1, 2, 2)
    for (a, b) in seg[:: max(1, len(seg) // 20000)]:
        ax2.plot([a[0], b[0]], [a[2], b[2]], lw=0.3, color="tab:blue")
    ax2.set_aspect("equal"); ax2.set_xlabel("X (mm)"); ax2.set_ylabel("Z (mm)")
    ax2.set_title("vista laterale (X-Z)")
    fig.tight_layout()
    fig.savefig(png, dpi=110)
    plt.close(fig)


def controlli(g):
    ko = []
    xs = [q for s in g.segmenti for q in (s[0], s[3])]
    ys = [q for s in g.segmenti for q in (s[1], s[4])]
    zs = [q for s in g.segmenti for q in (s[2], s[5])]
    if min(xs) < 0 or max(xs) > 220 or min(ys) < 0 or max(ys) > 220:
        ko.append("fuori dal piatto")
    if min(zs) < Z_PRIMO - 1e-6:
        ko.append(f"Z minima {min(zs):.2f} sotto il primo strato")
    if min(g.spessori) < -1e-6:
        ko.append(f"spessore locale negativo ({min(g.spessori):.2f}): l'ugello entra nello strato sotto")
    if max(g.spessori) > 0.32:
        ko.append(f"spessore locale {max(g.spessori):.2f} mm: troppo per un ugello da 0,4")
    testo = "\n".join(g.righe)
    if f"M104 S{T_UGELLO}" not in testo or f"M140 S{T_PIATTO}" not in testo:
        ko.append("temperature diverse dal profilo")
    pend = math.degrees(math.atan(max(g.pendenze))) if g.pendenze else 0
    print(f"  X {min(xs):.1f}-{max(xs):.1f}  Y {min(ys):.1f}-{max(ys):.1f}  Z {min(zs):.2f}-{max(zs):.2f}")
    print(f"  spessore locale {min(g.spessori):.2f}-{max(g.spessori):.2f} mm, pendenza massima {pend:.0f}°")
    print("  [OK] controlli superati" if not ko else "  [ATTENZIONE] " + "; ".join(ko))
    return not ko


ESPERIMENTI = {"onde_z": onde_z, "coste": coste, "ondulato": ondulato, "uova": uova, "sasso": sasso,
               "pelliccia": pelliccia}

if __name__ == "__main__":
    nomi = sys.argv[1:] or list(ESPERIMENTI)
    CARTELLA.mkdir(exist_ok=True)
    totale = 0.0
    for nome in nomi:
        g = ESPERIMENTI[nome]()
        out = CARTELLA / f"{nome}_PLA.gcode"
        out.write_text("\n".join(g.righe) + "\n")
        anteprima(g, out.with_suffix(".png"))
        m = (g.e + 10) / 1000          # + ~10 mm della linea di spurgo
        totale += m
        print(f"[ok] {out}")
        print(f"  filamento {m:.2f} m (~{m * 1000 * SEZ_FIL * 1.24e-3:.1f} g), tempo ~{g.tempo / 60:.0f} min"
              f" (di più in realtà: l'asse Z della Ender è lento)")
        controlli(g)
    print(f"\nTotale: {totale:.2f} m di filamento")
