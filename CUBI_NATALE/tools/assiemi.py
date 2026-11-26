"""Assiemi del kit per i render: monta i pezzi VERI di kit.py e li esporta come STL
(uno per pezzo) + config JSON per tools/harness/render_fissi.py (Blender).

  .venv/bin/python CUBI_NATALE/tools/assiemi.py [argano|catalogo]

Colori: bianco = struttura (PLA bianco), nero = meccanica.
Controlla anche le interferenze tra i pezzi che non devono toccarsi.
"""
import json
import sys
from pathlib import Path

from build123d import *

QUI = Path(__file__).resolve().parent.parent
src = (QUI / "kit.py").read_text()
defs = src.split("\nif parte ==")[0]          # solo parametri e funzioni
K = {}
exec("from build123d import *\n" + defs, K)
P = K["P"]

BIANCO = {"colore": "#eeeeea", "ruvidita": 0.55}
NERO = {"colore": "#1c1c1e", "ruvidita": 0.45}


def asse_y(lung, y0, x, z, giro=0):
    """Asse a doppio piatto lungo +Y, da y0 a y0+lung, centrato in (x, z).
    giro = rotazione (gradi) dell'asse attorno a se stesso, come il mozzo montato."""
    a = K["doppio_piatto"](lung).rotate(Axis.Z, giro).rotate(Axis.X, -90)     # Z -> +Y
    return a.translate((x, y0, z))


def argano():
    """Pozzo con argano: colonna (cubo + trave da 3 in piedi) e cubo-piede.
    Pignone 10 + manovella sull'asse basso, 30 denti + rocchetto sull'asse alto:
    riduzione 1:3. Carico = un cubo appeso allo spago."""
    pz = {}
    pz["cubo_base"] = (K["blocco"](), BIANCO)
    pz["cubo_piede"] = (K["blocco"]().translate((-P, 0, 0)), BIANCO)
    pz["trave_colonna"] = (K["blocco"](1, 1, 3).translate((0, 0, P)), BIANCO)
    xc = P / 2
    z1, z2 = P + P / 2, P + 2.5 * P            # centri delle celle 1 e 3 della trave
    pz["asse_basso"] = (asse_y(40, -8, xc, z1), NERO)
    pz["asse_alto"] = (asse_y(40, -7, xc, z2, giro=-6), NERO)  # -6: il 30 denti è ribaltato (X +90)
    # fase: il pignone ha un VANO verso l'alto (denti a 0, 36, 72, 108°...),
    # il 30 denti girato di mezzo passo (6°) ha un DENTE verso il basso (270°)
    g10 = K["ingranaggio"](10, K["X_CORR"])[0]
    g30 = K["ingranaggio"](30, -K["X_CORR"])[0].rotate(Axis.Z, 6)
    # Z locale -> -Y: la faccia z=0 sta a y=-0,5, l'ingranaggio va verso -Y
    pz["ingr10"] = (g10.rotate(Axis.X, 90).translate((xc, -0.5, z1)), NERO)
    pz["ingr30"] = (g30.rotate(Axis.X, 90).translate((xc, -0.5, z2)), NERO)
    pz["manovella"] = (K["manovella"]().rotate(Axis.Z, 180).rotate(Axis.X, -90)
                       .translate((xc, P + 0.5, z1)), NERO)
    pz["rocchetto"] = (K["rocchetto"]().rotate(Axis.Z, -6).rotate(Axis.X, -90).translate((xc, P + 0.5, z2)), NERO)
    # spago che scende dal rocchetto (raggio del nocciolo 5) e secchiello appeso, già sollevato
    ys = P + 0.5 + 7
    xs = xc + 5.5
    pz["spago"] = (Cylinder(0.5, z2 - 39, align=(Align.CENTER, Align.CENTER, Align.MIN))
                   .translate((xs, ys, 39)), {"colore": "#b5651d", "ruvidita": 0.9})
    secchio = (Cylinder(6, 9, align=(Align.CENTER, Align.CENTER, Align.MIN))
               - Cylinder(4.8, 9, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((0, 0, 1.2)))
    pz["carico"] = (secchio.translate((xs, ys, 30)), BIANCO)
    # controlli: nessuna interferenza tra pezzi che non si devono toccare
    nomi = ["cubo_base", "cubo_piede", "trave_colonna", "ingr10", "ingr30", "manovella",
            "rocchetto", "carico"]
    for i, a in enumerate(nomi):
        for b in nomi[i + 1:]:
            r = pz[a][0] & pz[b][0]
            v = r.volume if r is not None else 0
            if v > 1e-3:
                print(f"[ATTENZIONE] interferenza {a} / {b}: {v:.3f} mm3")
    for asse, mozzi in (("asse_basso", ["ingr10", "manovella"]), ("asse_alto", ["ingr30", "rocchetto"])):
        for b in ["cubo_base", "trave_colonna", "cubo_piede"] + mozzi:
            v = (pz[asse][0] & pz[b][0]).volume
            if v > 1e-3:
                print(f"[ATTENZIONE] interferenza {asse} / {b}: {v:.3f} mm3")
    print("controllo interferenze fatto")
    viste = {"3q": [-35, 22], "3q_retro": [145, 22], "fronte": [0, 5], "lato": [90, 5]}
    return pz, viste


def metti(shape, p_loc, p_mondo, x_dir, z_dir):
    """Posa un pezzo: il punto locale p_loc va in p_mondo, X locale lungo x_dir,
    Z locale lungo z_dir (Y = Z x X)."""
    pl = Plane(origin=(0, 0, 0), x_dir=x_dir, z_dir=z_dir)
    s = shape.moved(Location(pl))
    v = pl.from_local_coords(Vector(*p_loc))
    return s.translate(Vector(*p_mondo) - v)


def filo(a, b, r=0.5):
    """Spago/elastico: cilindro tra i punti a e b."""
    a, b = Vector(*a), Vector(*b)
    d = b - a
    c = Cylinder(r, d.length, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return c.moved(Location(Plane(origin=a, z_dir=d)))


def controlla(pz, coppie):
    for a, b in coppie:
        r = pz[a][0] & pz[b][0]
        v = r.volume if r is not None else 0
        if v > 1e-3:
            print(f"[ATTENZIONE] interferenza {a} / {b}: {v:.3f} mm3")
    print("controllo interferenze fatto")


def tutte_le_coppie(pz, escludi=()):
    n = [k for k in pz if k not in escludi]
    return [(a, b) for i, a in enumerate(n) for b in n[i + 1:]]


SPAGO = {"colore": "#b5651d", "ruvidita": 0.9}
ELASTICO = {"colore": "#c0392b", "ruvidita": 0.7}
VETRO = {"colore": "#5dade2", "ruvidita": 0.05}


def gru():
    """Gru a bandiera: piastra 5x5, colonna (cubo + trave da 3 + 2 cubi),
    argano 1:3 sulla trave, braccio = listello da 7 girevole su un asse in cima,
    cubo di contrappeso, spago che passa sotto il braccio fino al gancio."""
    S = K["SPESS"]
    pz = {}
    pz["piastra"] = (K["piastra"](5, 5), BIANCO)
    x0, y0 = 2 * P, 2 * P                       # cella (2,2)
    xc, yc = x0 + P / 2, y0 + P / 2
    pz["cubo_1"] = (K["blocco"]().translate((x0, y0, S)), BIANCO)
    pz["trave_colonna"] = (K["blocco"](1, 1, 3).translate((x0, y0, S + P)), BIANCO)
    pz["cubo_2"] = (K["blocco"]().translate((x0, y0, S + 4 * P)), BIANCO)
    pz["cubo_3"] = (K["blocco"]().translate((x0, y0, S + 5 * P)), BIANCO)
    ztop = S + 6 * P
    z1, z2 = S + P + P / 2, S + P + 2.5 * P     # celle 1 e 3 della trave
    # argano (come in argano(), sulle facce della trave)
    pz["asse_basso"] = (asse_y(40, y0 - 8, xc, z1), NERO)
    pz["asse_alto"] = (asse_y(40, y0 - 7, xc, z2, giro=-6), NERO)
    g10 = K["ingranaggio"](10, K["X_CORR"])[0]
    g30 = K["ingranaggio"](30, -K["X_CORR"])[0].rotate(Axis.Z, 6)
    pz["ingr10"] = (g10.rotate(Axis.X, 90).translate((xc, y0 - 0.5, z1)), NERO)
    pz["ingr30"] = (g30.rotate(Axis.X, 90).translate((xc, y0 - 0.5, z2)), NERO)
    pz["manovella"] = (K["manovella"]().rotate(Axis.Z, 180).rotate(Axis.X, -90)
                       .translate((xc, y0 + P + 0.5, z1)), NERO)
    pz["rocchetto"] = (K["rocchetto"]().rotate(Axis.Z, -6).rotate(Axis.X, -90)
                       .translate((xc, y0 + P + 0.5, z2)), NERO)
    # braccio: listello 7 lungo +Y, foro 1 sull'asse della colonna
    pz["braccio"] = (K["listello"](7).rotate(Axis.Z, 90).translate((x0 + P, yc - 1.5 * P, ztop))
                     .translate((0, 0, 0)), BIANCO)
    bb = pz["braccio"][0].bounding_box()
    pz["braccio"] = (pz["braccio"][0].translate((x0 - bb.min.X, 0, 0)), BIANCO)
    pz["perno_braccio"] = (K["doppio_piatto"](24).translate((xc, yc, ztop - 16)), NERO)
    pz["contrappeso"] = (K["blocco"]().translate((x0, yc - 1.5 * P, ztop + S)), BIANCO)
    # spago: dal rocchetto su fino al braccio, sotto il braccio fino alla punta, giù al gancio
    xs = xc + 5.5
    ys = y0 + P + 0.5 + 9.5
    yp = yc + 5 * P                              # foro di punta (foro 6)
    zg = 38
    pz["spago_1"] = (filo((xs, ys, z2), (xs, ys, ztop - 0.6)), SPAGO)
    pz["spago_2"] = (filo((xs, ys, ztop - 0.6), (xs, yp, ztop - 0.6)), SPAGO)
    pz["spago_3"] = (filo((xs, yp, ztop - 0.6), (xs, yp, zg + 2)), SPAGO)
    pz["gancio"] = (K["gancio"]().rotate(Axis.X, 90).translate((xs, yp + 2.5, zg)), NERO)
    controlla(pz, tutte_le_coppie(pz, escludi=("spago_1", "spago_2", "spago_3",
                                               "asse_basso", "asse_alto", "perno_braccio")))
    distinta = {"piastra 5x5": 1, "cubo": 4, "trave da 3": 1, "listello da 7": 1,
                "asse 40": 2, "asse 25": 1, "ingranaggio 10": 1, "ingranaggio 30": 1,
                "manovella": 1, "rocchetto": 1, "gancio": 1, "perni": 5, "spago": "~40 cm"}
    viste = {"3q": [-40, 20], "3q_retro": [140, 22], "lato": [90, 5]}
    return pz, viste, distinta


FERMI = {  # foro del fermo rispetto al fulcro (dy, dz) -> angolo a cui si ferma il braccio
    "pallonetto": ((-P, P), 17.0),       # lancio a ~73° sull'orizzontale
    "gittata": ((0, P), 48.3),           # lancio a ~42°: va più lontano
    "teso": ((0, 2 * P), 70.6),          # lancio a ~19°: tiro radente
}


def catapulta(stato="carica", fermo="gittata"):
    """Catapulta a elastico con FERMO REGOLABILE.
    Spalle = 2 piastre 2x5 in piedi (griglia di fori), tenute da 4 cubi sulla
    piastra base. Fulcro: asse nel foro (y 37,5; z 42,5). Braccio: listello da 7
    di taglio, fulcro nel foro 1, cucchiaio sui fori 5-6. Elastico dal foro 0 a
    un paletto piantato nella piastra (spostandolo cambia la potenza).
    Il fermo è un asse infilato in uno dei fori FERMI delle spalle.
    stato = "carica" (braccio giù, -15°) oppure "fermo" (braccio contro il fermo)."""
    from math import radians, sin as s_, cos as c_
    S = K["SPESS"]
    pz = {}
    pz["piastra"] = (K["piastra"](5, 5), BIANCO)
    xa, xb = 2 * P - S, 3 * P                   # spalle: x 25..30 e 45..50
    spalla = K["piastra"](5, 2).rotate(Axis.Y, -90)          # 5 celle in altezza, 2 in Y, spessore lungo X
    for nome, x in (("sx", xa), ("dx", xb)):
        bb = spalla.bounding_box()
        pz[f"spalla_{nome}"] = (spalla.translate((x - bb.min.X, P - bb.min.Y, S - bb.min.Z)), BIANCO)
    for nome, x in (("sx", xa - P), ("dx", xb + S)):         # squadrette: 2 cubi per lato
        for j in (1, 2):
            pz[f"cubo_{nome}{j}"] = (K["blocco"]().translate((x, j * P, S)), BIANCO)
    piv = Vector(2.5 * P, 2.5 * P, S + 2.5 * P)              # fulcro: y 37,5, z 42,5
    pz["fulcro"] = (K["doppio_piatto"](32).rotate(Axis.Y, 90).translate((xa - 1, piv.Y, piv.Z)), NERO)
    (dy, dz), phi_f = FERMI[fermo]
    pz["fermo"] = (K["doppio_piatto"](32).rotate(Axis.Y, 90).translate((xa - 1, piv.Y + dy, piv.Z + dz)), NERO)
    t = radians(-15 if stato == "carica" else phi_f)
    u = Vector(0, -c_(t), s_(t))                # verso il cucchiaio
    w = Vector(0, s_(t), c_(t))                 # "su" del braccio
    X = Vector(1, 0, 0)
    pz["braccio"] = (metti(K["listello"](7), (1.5 * P, P / 2, S / 2), piv, u, X), BIANCO)
    foro5 = piv + u * (4 * P)
    pz["cucchiaio"] = (metti(K["cucchiaio"](), (P / 2, S / 2, P / 2),
                             (piv.X - S, foro5.Y, foro5.Z), u, w), NERO)
    if stato == "carica":
        centro = foro5 + u * (2 * P + 11 - P / 2) + w * (17.3 - P / 2)
        pz["pallina"] = (Sphere(8).translate((piv.X - S, centro.Y, centro.Z)), VETRO)
    # paletto dell'elastico nella cella (2,4) e elastico dal foro 0
    pz["paletto"] = (K["doppio_piatto"](22).translate((2.5 * P, 4.5 * P, 0)), NERO)
    foro0 = piv - u * P
    for dx in (-1.2, 1.2):
        pz[f"elastico{dx}"] = (filo((piv.X + dx, foro0.Y, foro0.Z), (2.5 * P + dx, 4.5 * P, S + 6), 0.8), ELASTICO)
    controlla(pz, tutte_le_coppie(pz, escludi=("fulcro", "fermo", "paletto", "elastico-1.2", "elastico1.2")))
    # il fermo deve TOCCARE il braccio solo in posizione "fermo", mai attraversarlo
    r = pz["braccio"][0] & K["doppio_piatto"](32).rotate(Axis.Y, 90).translate((xa - 1, piv.Y + dy, piv.Z + dz))
    print("fermo/braccio:", "interferenza %.2f mm3" % r.volume if r is not None and r.volume > 1e-3 else "ok",
          "| distanza %.2f mm" % pz["braccio"][0].distance_to(pz["fermo"][0]))
    distinta = {"piastra 5x5": 1, "piastra 2x5": 2, "cubo": 4, "listello da 7": 1, "asse 30": 2,
                "asse 25": 1, "cucchiaio": 1, "perni": 12, "elastico": 1, "pallina": 1}
    viste = {"3q": [-50, 20], "lato": [90, 3], "3q_retro": [130, 25]}
    return pz, viste, distinta

def catalogo():
    """I pezzi del piatto di test in fila, nei loro colori."""
    pz = {}
    x, y, riga = 0, 0, 0
    def metti(nome, s, stile, gap=8):
        nonlocal x, y, riga
        bb = s.bounding_box()
        if x + bb.size.X > 140:                 # a capo: catalogo su più righe
            x, y, riga = 0, y - riga - 10, 0
        pz[nome] = (s.translate((x - bb.min.X, y - bb.max.Y, -bb.min.Z)), stile)
        x += bb.size.X + gap
        riga = max(riga, bb.size.Y)
    metti("cubo", K["blocco"](), BIANCO)
    metti("trave3", K["blocco"](3), BIANCO)
    metti("ingr30", K["ingranaggio"](30, -K["X_CORR"])[0], NERO)
    metti("ingr10", K["ingranaggio"](10, K["X_CORR"])[0], NERO)
    metti("manovella", K["manovella"](), NERO)
    metti("rocchetto", K["rocchetto"](), NERO)
    metti("asse", K["asse"]().rotate(Axis.Z, 90), NERO)
    for i in range(3):
        metti(f"perno{i+1}", K["perno"](K["VARIANTI_DENTE"][i], i + 1).rotate(Axis.Z, 90), NERO, 4)
    viste = {"3q": [-25, 40]}
    return pz, viste


if __name__ == "__main__":
    nome = sys.argv[1] if len(sys.argv) > 1 else "argano"
    tab = {"argano": argano, "catalogo": catalogo, "gru": gru, "catapulta": catapulta}
    for f in FERMI:
        tab[f"catapulta_{f}"] = (lambda f=f: catapulta("fermo", f))
    r = tab[nome]()
    pz, viste = r[0], r[1]
    if len(r) > 2:
        print("DISTINTA:", ", ".join(f"{k} x{v}" for k, v in r[2].items()))
    out = QUI / "png" / nome
    (out / "stl").mkdir(parents=True, exist_ok=True)
    pezzi = []
    for n, (s, stile) in pz.items():
        f = out / "stl" / f"{n}.stl"
        export_stl(s, str(f), tolerance=0.02, angular_tolerance=0.2)
        pezzi.append({"stl": str(f), **stile})
    cfg = {"pezzi": pezzi, "viste": viste, "risoluzione": [1200, 900], "campioni": 64,
           "out": str(out)}
    (out / "render.json").write_text(json.dumps(cfg, indent=1))
    print(f"scritto {out}/render.json ({len(pezzi)} pezzi)")
