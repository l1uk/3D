"""Immagini del manuale: monta un modello PASSO PER PASSO coi pezzi veri di kit.py
e prepara i render Blender (sfondo trasparente) per il LaTeX in manuale/.

  .venv/bin/python CUBI_NATALE/tools/manuale.py argano [--render]
  .venv/bin/python CUBI_NATALE/tools/manuale.py pezzi --render [vite asta70 ...]   (icone, tutte o solo alcune)

Per ogni modello si scrive una lista di pezzi: (nome, forma, stile, passo, direzione, distanza).
Nel render del passo N:
  - i pezzi dei passi < N sono già montati;
  - i pezzi del passo N sono "esplosi": spostati di `distanza` mm lungo `direzione`
    (da dove arrivano), con una freccia arancione verso il loro posto;
  - i pezzi dei passi > N non ci sono.
In più: il modello finito e un'icona per ogni tipo di pezzo (per la lista dei pezzi).
Controlla le interferenze del modello finito prima di renderizzare.
"""
import json
import subprocess
import sys
from pathlib import Path

from build123d import *

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assiemi as A                       # noqa: E402  (pezzi veri, helper di posa)

K, P = A.K, A.P
QUI = A.QUI
REPO = QUI.parent
BLENDER_SCRIPT = REPO / "tools" / "harness" / "render_fissi.py"
FRECCIA = {"colore": "#e67e22", "ruvidita": 0.6}


# =====================================================================
# Pezzi singoli nella posa "di montaggio"
# =====================================================================
def perno_x():
    """Clip con l'asse lungo X, centrata nell'origine."""
    return K["perno"]().translate((0, 0, -K["H_PIATTI"] / 2))


def freccia(a, b, r=0.9):
    """Freccia da a verso b (punta in b)."""
    a, b = Vector(*a), Vector(*b)
    d = b - a
    L = d.length
    punta = min(6.0, L * 0.4)
    asta = Cylinder(r, L - punta, align=(Align.CENTER, Align.CENTER, Align.MIN))
    testa = Cone(r * 2.6, 0, punta, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((0, 0, L - punta))
    return (asta + testa).moved(Location(Plane(origin=a, z_dir=d)))


# =====================================================================
# ARGANO: 3 cubi, trave da 3, 3 clip, 2 aste, ingranaggi 10 e 30,
# manovella, puleggia (rocchetto), spago, gancio. Riduzione 1:3.
# Colonna alta (cubo + cubo + trave in piedi): l'asta bassa sta a 37,5 mm da terra,
# così il manico della manovella (raggio ~33) passa sopra il tavolo.
# Manovella DAVANTI, puleggia e gancio DIETRO (sopra il cubo-piede): non si incrociano.
# =====================================================================
def argano():
    xc = P / 2
    z1, z2 = 2 * P + P / 2, 2 * P + 2.5 * P    # fori 1 e 3 della trave: 37,5 e 67,5
    g10 = K["ingranaggio"](10, K["X_CORR"])[0]
    g30 = K["ingranaggio"](30, -K["X_CORR"])[0].rotate(Axis.Z, 6)   # mezzo passo: ingrana
    ys = P + 0.5 + 7                           # spago a metà del nocciolo della puleggia
    xs = xc + 5.5                              # tangente al nocciolo (raggio 5)
    zg = 50                                    # occhiello del gancio (il gancio sta sopra il piede)
    B, N = A.BIANCO, A.NERO
    X, Y, Z = Vector(1, 0, 0), Vector(0, 1, 0), Vector(0, 0, 1)
    clip_y = perno_x().rotate(Axis.Z, 90)      # clip con l'asse lungo Y
    clip_z = perno_x().rotate(Axis.Y, 90)      # clip con l'asse lungo Z
    pezzi = [
        # nome, forma, stile, passo, direzione da cui arriva, distanza
        ("cubo_base", K["blocco"](), B, 1, None, 0),
        ("clip_1", clip_y.translate((xc, P, xc)), N, 1, Y, 14),
        ("cubo_piede", K["blocco"]().translate((0, P, 0)), B, 1, Y, 34),
        ("clip_2", clip_z.translate((xc, xc, P)), N, 2, Z, 14),
        ("cubo_alto", K["blocco"]().translate((0, 0, P)), B, 2, Z, 34),
        ("clip_3", clip_z.translate((xc, xc, 2 * P)), N, 3, Z, 14),
        ("trave", K["blocco"](1, 1, 3).translate((0, 0, 2 * P)), B, 3, Z, 36),
        ("asta_bassa", A.asse_y(40, -15.5, xc, z1), N, 4, -Y, 50),
        ("ingr_piccolo", g10.rotate(Axis.X, 90).translate((xc, -0.5, z1)), N, 4, -Y, 26),
        ("manovella", K["manovella"]().rotate(Axis.Z, 180).rotate(Axis.X, 90)
         .translate((xc, -7, z1)), N, 5, -Y, 26),
        ("asta_alta", A.asse_y(40, -7, xc, z2, giro=-6), N, 6, -Y, 52),
        ("ingr_grande", g30.rotate(Axis.X, 90).translate((xc, -0.5, z2)), N, 6, -Y, 26),
        ("puleggia", K["rocchetto"]().rotate(Axis.Z, -6).rotate(Axis.X, -90)
         .translate((xc, P + 0.5, z2)), N, 7, Y, 28),
        ("spago", A.filo((xs, ys, z2), (xs, ys, zg + 3.5)), A.SPAGO, 8, None, 0),
        ("gancio", K["gancio"]().rotate(Axis.X, 90).translate((xs, ys + 2.5, zg)), N, 8, -Z, 18),
    ]
    # la manovella deve fare il giro completo senza toccare niente (né il tavolo)
    asse_man = Axis((xc, 0, z1), (0, 1, 0))
    man = next(f for n, f, *_ in pezzi if n == "manovella")
    altri = [(n, f) for n, f, *_ in pezzi if n not in ("manovella", "asta_bassa", "ingr_piccolo")]
    ko = []
    for ang in range(0, 360, 30):
        m = man.rotate(asse_man, ang)
        if m.bounding_box().min.Z < 0.5:
            ko.append(f"{ang}°: tavolo")
        for n, f in altri:
            r = m & f
            if r is not None and r.volume > 1e-3:
                ko.append(f"{ang}°: {n}")
    print("giro della manovella:", "libero" if not ko else "URTA " + ", ".join(ko))
    icone = {
        "cubo": (lambda: K["blocco"](), "cubo"),
        "trave3": (lambda: K["blocco"](1, 1, 3), "trave da 3"),
        "clip": (lambda: K["perno"](), "clip"),
        "asta": (lambda: K["asse"](), "asta"),
        "ingr10": (lambda: K["ingranaggio"](10, K["X_CORR"])[0], "ingranaggio piccolo (10 denti)"),
        "ingr30": (lambda: K["ingranaggio"](30, -K["X_CORR"])[0], "ingranaggio grande (30 denti)"),
        "manovella": (lambda: K["manovella"](), "manovella"),
        "puleggia": (lambda: K["rocchetto"](), "puleggia"),
        "gancio": (lambda: K["gancio"](), "gancio"),
    }
    viste = {1: [-55, 28], 2: [-55, 25], 3: [-55, 22], 4: [-35, 18], 5: [-35, 15], 6: [-35, 12],
             7: [145, 15], 8: [145, 12], "finito": [-35, 15], "finito_retro": [145, 15]}
    return pezzi, icone, viste


# =====================================================================
# CATAPULTA con fermo regolabile: piastra 5x5, 2 piastre 5x2 in piedi (spalle),
# 4 cubi (squadrette), listello da 7 (braccio), cucchiaio, 3 aste, 10 clip, elastico.
# Fulcro nel foro (y 37,5; z 42,5) delle spalle e nel foro 1 del braccio.
# =====================================================================
def catapulta():
    from math import radians, sin as s_, cos as c_
    S = K["SPESS"]
    B, N = A.BIANCO, A.NERO
    X, Y, Z = Vector(1, 0, 0), Vector(0, 1, 0), Vector(0, 0, 1)
    # tutto in griglia: cubi nelle colonne 0 e 3 (x 0..15, 45..60), spalle sulle loro facce
    # interne (x 15..20 e 40..45); tra le spalle 20 mm per braccio (5) + cucchiaio (5) + aria
    xa, xb = P, 3 * P - S                       # spalle: x 15..20 e 40..45
    spalla = K["piastra"](5, 2).rotate(Axis.Y, -90)
    bb = spalla.bounding_box()
    sp_sx = spalla.translate((xa - bb.min.X, P - bb.min.Y, S - bb.min.Z))
    sp_dx = spalla.translate((xb - bb.min.X, P - bb.min.Y, S - bb.min.Z))
    piv = Vector(2 * P, 2.5 * P, S + 2.5 * P)    # fulcro: x 30 (centro tra le spalle), y 37,5, z 42,5
    (dy, dz), phi_f = A.FERMI["gittata"]
    t = radians(-15)                            # braccio carico
    u = Vector(0, -c_(t), s_(t)); w = Vector(0, s_(t), c_(t))
    braccio = A.metti(K["listello"](7), (1.5 * P, P / 2, S / 2), piv, u, X)
    foro5 = piv + u * (4 * P)
    cucch = A.metti(K["cucchiaio"](), (P / 2, S / 2, P / 2), (piv.X - S, foro5.Y, foro5.Z), u, w)
    centro = foro5 + u * (2 * P + 11 - P / 2) + w * (17.3 - P / 2)
    asta_x = lambda y, z: K["doppio_piatto"](40).rotate(Axis.Y, 90).translate((piv.X - 20, y, z))
    clip_z = perno_x().rotate(Axis.Y, 90)
    pezzi = [("piastra", K["piastra"](5, 5), B, 1, None, 0)]
    for nome, x in (("sx", 0), ("dx", 3 * P)):
        for j in (1, 2):
            c = (x + P / 2, j * P + P / 2)
            pezzi.append((f"clip_base_{nome}{j}", clip_z.translate((*c, S)), N, 1, Z, 14))
            pezzi.append((f"cubo_{nome}{j}", K["blocco"]().translate((x, j * P, S)), B, 1, Z, 34))
    for nome, xs, sp, d in (("sx", xa, sp_sx, X), ("dx", xb, sp_dx, -X)):
        for j in (1, 2):
            pezzi.append((f"clip_spalla_{nome}{j}", perno_x().translate((xs, j * P + P / 2, S + P / 2)),
                          N, 2, d, 12))
        pezzi.append((f"spalla_{nome}", sp, B, 2, Z, 40))     # dall'alto: in orizzontale si incrocerebbero
    pezzi += [
        ("braccio", braccio, B, 3, Z, 30),
        ("cucchiaio", cucch, N, 3, -X, 22),
    ]
    for k in (4, 5):                            # clip tra cucchiaio e braccio (fori 5 e 6)
        f = piv + u * ((k) * P)
        pezzi.append((f"clip_cucch{k}", perno_x().translate((piv.X - S / 2, f.Y, f.Z)), N, 3, -X, 12))
    pezzi += [
        ("fulcro", asta_x(piv.Y, piv.Z), N, 4, -X, 45),
        ("fermo", asta_x(piv.Y + dy, piv.Z + dz), N, 5, -X, 45),
        ("paletto", K["doppio_piatto"](40).translate((2.5 * P, 4.5 * P, 0)), N, 6, Z, 30),   # foro (2,4)
    ]
    foro0 = piv - u * P
    for dx in (-1.2, 1.2):
        pezzi.append((f"elastico{dx}", A.filo((piv.X + dx, foro0.Y, foro0.Z), (2.5 * P + dx, 4.5 * P, S + 6), 0.8),
                      A.ELASTICO, 6, None, 0))
    pezzi.append(("pallina", Sphere(8).translate((piv.X - S, centro.Y, centro.Z)), A.VETRO, 7, None, 0))
    # il braccio col cucchiaio deve girare dalla carica (-15°) a ogni fermo senza urtare
    asse_f = Axis(tuple(piv), (1, 0, 0))
    fissi = [(n, f) for n, f, *_ in pezzi if n.startswith(("piastra", "cubo", "spalla", "paletto", "clip_base", "clip_spalla"))]
    mob = braccio + cucch
    for nome, ((fy, fz), phi) in A.FERMI.items():
        fermo = asta_x(piv.Y + fy, piv.Z + fz)
        urti = []
        for ang in [k for k in range(0, int(phi + 15) + 1, 5)]:
            m = mob.rotate(asse_f, -ang)           # -ang attorno a +X: la punta (verso -Y) sale
            for n, f in fissi + [("fermo", fermo)]:
                r = m & f
                if r is not None and r.volume > 1e-3 and not (n == "fermo" and ang >= phi + 15 - 1):
                    urti.append(f"{ang - 15}°:{n}")
        print(f"fermo {nome}: corsa", "libera" if not urti else "URTA " + ", ".join(urti[:6]))
    viste = {1: [-40, 30], 2: [-40, 25], 3: [-60, 25], 4: [-60, 20], 5: [-60, 20], 6: [130, 25],
             7: [-50, 20], "finito": [-50, 20], "finito_retro": [130, 25]}
    # immagini per l'esperimento degli angoli: braccio contro ciascun fermo, visto di lato
    extra = {}
    base = [(n, f, st) for n, f, st, *_ in pezzi
            if not n.startswith(("braccio", "cucchiaio", "clip_cucch", "fermo", "elastico", "pallina"))]
    for nome, ((fy, fz), phi) in A.FERMI.items():
        rot = lambda f: f.rotate(asse_f, -(phi + 15))
        mobili = [("braccio", rot(braccio), B), ("cucchiaio", rot(cucch), N),
                  ("fermo", asta_x(piv.Y + fy, piv.Z + fz), N)]
        extra[f"fermo_{nome}"] = (base + mobili, [90, 2])
    return pezzi, {}, viste, extra


# =====================================================================
# GRU: piastra 5x5, colonna (cubo, cubo, trave da 3, cubo, cubo), argano 1:3 sulla trave
# (manovella e ingranaggi DAVANTI, puleggia DIETRO), braccio = listello da 7 tenuto in
# cima da UNA clip (si gira a mano, con attrito), cubo contrappeso, spago fino al gancio.
# Asta della manovella a 42,5 mm: il manico (raggio ~33) passa sopra la piastra.
# =====================================================================
def gru():
    S = K["SPESS"]
    B, N = A.BIANCO, A.NERO
    X, Y, Z = Vector(1, 0, 0), Vector(0, 1, 0), Vector(0, 0, 1)
    x0, y0 = 2 * P, 2 * P                       # colonna nella cella (2,2)
    xc, yc = x0 + P / 2, y0 + P / 2
    z1, z2 = S + 2 * P + P / 2, S + 2 * P + 2.5 * P     # fori 1 e 3 della trave: 42,5 e 72,5
    ztop = S + 7 * P                            # cima della colonna: 110
    g10 = K["ingranaggio"](10, K["X_CORR"])[0]
    g30 = K["ingranaggio"](30, -K["X_CORR"])[0].rotate(Axis.Z, 6)
    clip_z = perno_x().rotate(Axis.Y, 90)
    cubo = lambda k: K["blocco"]().translate((x0, y0, S + k * P))
    pezzi = [("piastra", K["piastra"](5, 5), B, 1, None, 0),
             ("clip_1", clip_z.translate((xc, yc, S)), N, 1, Z, 14),
             ("cubo_1", cubo(0), B, 1, Z, 34),
             ("clip_2", clip_z.translate((xc, yc, S + P)), N, 2, Z, 14),
             ("cubo_2", cubo(1), B, 2, Z, 34),
             ("clip_3", clip_z.translate((xc, yc, S + 2 * P)), N, 2, Z, 50),
             ("trave", K["blocco"](1, 1, 3).translate((x0, y0, S + 2 * P)), B, 2, Z, 70),
             ("asta_bassa", A.asse_y(40, y0 - 15.5, xc, z1), N, 3, -Y, 50),
             ("ingr_piccolo", g10.rotate(Axis.X, 90).translate((xc, y0 - 0.5, z1)), N, 3, -Y, 26),
             ("manovella", K["manovella"]().rotate(Axis.Z, 180).rotate(Axis.X, 90)
              .translate((xc, y0 - 7, z1)), N, 3, -Y, 40),
             ("asta_alta", A.asse_y(40, y0 - 7, xc, z2, giro=-6), N, 4, -Y, 52),
             ("ingr_grande", g30.rotate(Axis.X, 90).translate((xc, y0 - 0.5, z2)), N, 4, -Y, 26),
             ("puleggia", K["rocchetto"]().rotate(Axis.Z, -6).rotate(Axis.X, -90)
              .translate((xc, y0 + P + 0.5, z2)), N, 4, Y, 28),
             ("clip_4", clip_z.translate((xc, yc, S + 5 * P)), N, 5, Z, 14),
             ("cubo_3", cubo(5), B, 5, Z, 34),
             ("clip_5", clip_z.translate((xc, yc, S + 6 * P)), N, 5, Z, 50),
             ("cubo_4", cubo(6), B, 5, Z, 70)]
    # braccio: listello 7 lungo +Y sopra la colonna, foro 1 sulla colonna (y 37,5)
    braccio = K["listello"](7).rotate(Axis.Z, 90)
    bb = braccio.bounding_box()
    braccio = braccio.translate((x0 - bb.min.X, yc - 1.5 * P - bb.min.Y, ztop - bb.min.Z))
    pezzi += [("clip_braccio", clip_z.translate((xc, yc, ztop)), N, 6, Z, 14),
              ("braccio", braccio, B, 6, Z, 30),
              ("clip_contrappeso", clip_z.translate((xc, yc - P, ztop + S)), N, 6, Z, 40),
              ("contrappeso", K["blocco"]().translate((x0, yc - 1.5 * P, ztop + S)), B, 6, Z, 60)]
    # spago: su dalla puleggia (nocciolo r 5), sotto il braccio fino al foro di punta, giù al gancio
    xs, ys, yp, zg = xc + 5.5, y0 + P + 0.5 + 9.5, yc + 5 * P, 60
    zs = ztop - 0.6
    pezzi += [("spago_1", A.filo((xs, ys, z2), (xs, ys, zs)), A.SPAGO, 7, None, 0),
              ("spago_2", A.filo((xs, ys, zs), (xs, yp, zs)), A.SPAGO, 7, None, 0),
              ("spago_3", A.filo((xs, yp, zs), (xs, yp, zg + 3.5)), A.SPAGO, 7, None, 0),
              ("gancio", K["gancio"]().rotate(Axis.X, 90).translate((xs, yp + 2.5, zg)), N, 7, -Z, 18)]
    # giro completo della manovella
    asse_man = Axis((xc, 0, z1), (0, 1, 0))
    man = next(f for n, f, *_ in pezzi if n == "manovella")
    altri = [(n, f) for n, f, *_ in pezzi if n not in ("manovella", "asta_bassa", "ingr_piccolo")]
    ko = []
    for ang in range(0, 360, 30):
        m = man.rotate(asse_man, ang)
        if m.bounding_box().min.Z < 0.5:
            ko.append(f"{ang}°: tavolo")
        for n, f in altri:
            r = m & f
            if r is not None and r.volume > 1e-3:
                ko.append(f"{ang}°: {n}")
    print("giro della manovella:", "libero" if not ko else "URTA " + ", ".join(ko))
    viste = {1: [-40, 30], 2: [-40, 25], 3: [-35, 18], 4: [-35, 18], 5: [-40, 20], 6: [-40, 22],
             7: [140, 18], "finito": [-40, 18], "finito_retro": [140, 20]}
    return pezzi, {}, viste


# =====================================================================
# MULINO a manovella: è l'argano al contrario. Manovella sull'ingranaggio GRANDE (asta
# bassa), ingranaggio piccolo sull'asta alta, che porta dietro una girandola: croce + 2
# listelli da 5 (uno per faccia) = 4 pale. Un giro di manovella = 3 giri di pale.
# =====================================================================
def mulino():
    B, N = A.BIANCO, A.NERO
    X, Y, Z = Vector(1, 0, 0), Vector(0, 1, 0), Vector(0, 0, 1)
    xc = P / 2
    z1, z2 = 2 * P + P / 2, 2 * P + 2.5 * P            # 37,5 e 67,5
    clip_y = perno_x().rotate(Axis.Z, 90)
    clip_z = perno_x().rotate(Axis.Y, 90)
    # fase: grande (in basso) con un VANO in alto (90°), piccolo (in alto) girato di
    # mezzo passo (18°) con un DENTE in basso (270°)
    g30 = K["ingranaggio"](30, -K["X_CORR"])[0]
    g10 = K["ingranaggio"](10, K["X_CORR"])[0].rotate(Axis.Z, 18)
    # girandola in coordinate locali (asse = Z): croce z 0..5, listello A sotto lungo X,
    # listello B sopra lungo Y, 4 clip
    L5 = K["listello"](5)
    lA = L5.translate((-2.5 * P, -P / 2, -K["SPESS"]))
    lB = L5.rotate(Axis.Z, 90).translate((P / 2, -2.5 * P, K["SPESS"]))
    rotore = {"croce": (K["croce"](), N), "pala_A": (lA, B), "pala_B": (lB, B)}
    for i, (x, y, z) in enumerate(((P, 0, 0), (-P, 0, 0), (0, P, 5), (0, -P, 5))):
        rotore[f"clip_pala{i}"] = (clip_z.translate((x, y, z)), N)
    posa = lambda f: f.rotate(Axis.Z, -18).rotate(Axis.X, -90).translate((xc, P + 5.5, z2))
    pezzi = [
        ("cubo_base", K["blocco"](), B, 1, None, 0),
        ("clip_1", clip_y.translate((xc, P, xc)), N, 1, Y, 14),
        ("cubo_piede", K["blocco"]().translate((0, P, 0)), B, 1, Y, 34),
        ("clip_2", clip_z.translate((xc, xc, P)), N, 2, Z, 14),
        ("cubo_alto", K["blocco"]().translate((0, 0, P)), B, 2, Z, 34),
        ("clip_3", clip_z.translate((xc, xc, 2 * P)), N, 2, Z, 50),
        ("trave", K["blocco"](1, 1, 3).translate((0, 0, 2 * P)), B, 2, Z, 70),
        ("asta_bassa", A.asse_y(40, -25, xc, z1), N, 3, -Y, 50),     # dietro a filo della trave
        ("ingr_grande", g30.rotate(Axis.X, 90).translate((xc, -0.5, z1)), N, 3, -Y, 26),
        ("manovella", K["manovella"]().rotate(Axis.Z, 180).rotate(Axis.X, 90)
         .translate((xc, -7, z1)), N, 3, -Y, 40),
        ("asta_alta", A.asse_y(40, -7, xc, z2, giro=-18), N, 4, -Y, 52),
        ("ingr_piccolo", g10.rotate(Axis.X, 90).translate((xc, -0.5, z2)), N, 4, -Y, 26),
    ]
    for n, (f, st) in rotore.items():
        dist = {"croce": 30, "pala_A": 20, "pala_B": 50}.get(n, 40)
        pezzi.append((n, posa(f), st, 5, Y, dist))
    # giri completi: manovella e girandola
    def giro(nome_mob, asse, esclusi):
        mob = [f for n, f, *_ in pezzi if n in nome_mob]
        m0 = Compound(children=mob) if len(mob) > 1 else mob[0]
        altri = [(n, f) for n, f, *_ in pezzi if n not in nome_mob and n not in esclusi]
        ko = []
        for ang in range(0, 360, 20):
            m = m0.rotate(asse, ang)
            if m.bounding_box().min.Z < 0.5:
                ko.append(f"{ang}°:tavolo")
            for n, f in altri:
                r = m & f
                if r is not None and r.volume > 1e-3:
                    ko.append(f"{ang}°:{n}")
        return "libero" if not ko else "URTA " + ", ".join(ko[:6])
    print("giro della manovella:", giro({"manovella"}, Axis((xc, 0, z1), (0, 1, 0)), {"asta_bassa", "ingr_grande"}))
    print("giro della girandola:", giro(set(rotore), Axis((xc, 0, z2), (0, 1, 0)), {"asta_alta"}))
    viste = {1: [-55, 28], 2: [-55, 22], 3: [-35, 15], 4: [-35, 12], 5: [145, 15],
             "finito": [-35, 12], "finito_retro": [145, 15]}
    return pezzi, {}, viste


# =====================================================================
# MACCHININA A ELASTICO: trave da 3 sdraiata (telaio), 2 aste-assi nei quadretti 1 e 3,
# 4 ruote Ø40 (asse a 20 mm: le ruote toccano terra), cubo-cabina sul quadretto 1,
# asta-paletto nel quadretto 2. L'elastico entra dal foro in alto del quadretto 3 e
# si avvolge sull'asse posteriore DENTRO la trave.
# =====================================================================
def macchinina():
    B, N = A.BIANCO, A.NERO
    X, Y, Z = Vector(1, 0, 0), Vector(0, 1, 0), Vector(0, 0, 1)
    za = 14.0                                   # asse delle ruote = raggio ruota (Ø28)
    zt = za - P / 2                             # base della trave: 12,5
    xc = P / 2
    asta_x = lambda y: K["doppio_piatto"](40).rotate(Axis.Y, 90).translate((xc - 20, y, za))
    ruota = K["ruota"]().rotate(Axis.Y, 90)     # asse lungo X, da x 0 a 6
    clip_z = perno_x().rotate(Axis.Y, 90)
    pezzi = [("trave", K["blocco"](1, 3, 1).translate((0, 0, zt)), B, 1, None, 0),
             ("asse_davanti", asta_x(xc), N, 1, -X, 40),
             ("asse_dietro", asta_x(2.5 * P), N, 1, -X, 40)]
    for nome, y in (("davanti", xc), ("dietro", 2.5 * P)):
        pezzi.append((f"ruota_{nome}_sx", ruota.translate((-7, y, za)), N, 2, -X, 20))
        pezzi.append((f"ruota_{nome}_dx", ruota.translate((P + 1, y, za)), N, 2, X, 20))
    pezzi += [("clip_cabina", clip_z.translate((xc, xc, zt + P)), N, 3, Z, 14),
              ("cabina", K["blocco"]().translate((0, 0, zt + P)), B, 3, Z, 34),
              ("paletto", K["doppio_piatto"](40).translate((xc, 1.5 * P, zt)), N, 3, Z, 40)]
    for dx in (-1.0, 1.0):
        pezzi.append((f"elastico{dx}", A.filo((xc + dx, 1.5 * P + 1.5, zt + 38), (xc + dx, 2.5 * P, za + 2.5), 0.7),
                      A.ELASTICO, 4, None, 0))
    # le ruote girano libere (giro completo) e toccano terra
    for n, f, *_ in pezzi:
        if n.startswith("ruota"):
            bb = f.bounding_box()
            assert abs(bb.min.Z) < 0.05, f"{n} non tocca terra ({bb.min.Z:.2f})"
    print("ruote a terra: ok")
    viste = {1: [-50, 25], 2: [-50, 22], 3: [-50, 25], 4: [130, 30],
             "finito": [-50, 20], "finito_retro": [130, 25]}
    return pezzi, {}, viste


# =====================================================================
# ASCENSORE DELLA MINIERA (1/12): vite senza fine + ingranaggio grande = 1:30, autobloccante.
# Piastra 5x5; davanti due travi da 3 in piedi reggono l'asta lunga della vite (vite nel buco da
# 15 mm tra le travi, manovella a sinistra); dietro due colonne di 4 cubi e in cima una trave da 3
# coricata che regge l'asta lunga del 30 (a 30 mm sopra la vite, nello stesso piano) e, oltre il
# bordo della piastra, la puleggia: lo spago scende fuori dalla piastra, nel "pozzo" (giù dal tavolo).
# =====================================================================
def ascensore():
    S, H = K["SPESS"], K["H_PIATTI"]
    B, N = A.BIANCO, A.NERO
    X, Y, Z = Vector(1, 0, 0), Vector(0, 1, 0), Vector(0, 0, 1)
    G = 0.35                                        # gioco della sede (da confermare con la prova)
    cubo = lambda: K["blocco"](gioco_sede=G, goccia=True)
    trave_v = K["blocco"](1, 1, 3, gioco_sede=G, goccia=True)          # in piedi
    trave_o = K["blocco"](3, 1, 1, gioco_sede=G, goccia=True)          # coricata lungo X
    cx = K["perno"](collare=True).translate((0, 0, -H / 2))           # clip lungo X
    clip_y, clip_z = cx.rotate(Axis.Z, 90), cx.rotate(Axis.Y, 90)
    pia = K["piastra"](5, 5)
    bb = pia.bounding_box()
    pia = pia.translate(-bb.min)                                       # x, y 0..75, z 0..5
    xa, xb = P, 3 * P                                                  # colonne: x 15..30 e 45..60
    yv, yd = 2 * P, 3 * P                                              # travi davanti y 30..45, colonne dietro 45..60
    zv = S + 2.5 * P                                                   # asta della vite: z 42,5
    zg = zv + 2 * P                                                    # asta del 30: z 72,5 (30 mm sopra)
    xv = 2.5 * P                                                       # x 37,5: centro della vite e del 30
    yc = yv + P / 2                                                    # piano della vite e del 30: y 37,5

    def su_x(f, p_loc, p, verso=1):    # mozzo sull'asta lungo X (piatti del foro come l'asta)
        return A.metti(f, p_loc, p, x_dir=(0, 0, 1), z_dir=(verso, 0, 0))

    def su_y(f, p_loc, p):             # mozzo sull'asta lungo Y
        return A.metti(f, p_loc, p, x_dir=(1, 0, 0), z_dir=(0, 1, 0))

    asta_v = K["doppio_piatto"](K["L_ASSE_LUNGA"]).rotate(Axis.Y, 90).translate((3, yc, zv))   # x 3..73
    vite = su_x(K["vite"](), (0, 0, 7), (xv, yc, zv))
    man = A.metti(K["manovella"](), (0, 0, 0), (14, yc, zv), x_dir=(0, 0, 1), z_dir=(-1, 0, 0))
    asta_g = A.asse_y(K["L_ASSE_LUNGA"], yc - 3.5, xv, zg)                                     # y 34..104
    g30 = K["ingranaggio"](30, -K["X_CORR"])[0]
    # fase del 30 rispetto alla vite: quella con meno interferenza (passo dei denti 12°)
    asse_g = Axis((xv, yc, zg), (0, 1, 0))
    g30_0 = su_y(g30, (0, 0, 3), (xv, yc, zg))
    fasi = []
    for f in range(0, 12):
        r = g30_0.rotate(asse_g, f) & vite
        if isinstance(r, ShapeList):
            r = Compound(list(r)) if len(r) else None
        fasi.append((r.volume if r is not None else 0, f))
    print("interferenza vite/30 per fase:", " ".join(f"{f}°:{v:.1f}" for v, f in fasi))
    v_min, f_min = min(fasi)
    print(f"fase del 30: {f_min}°, interferenza con la vite {v_min:.3f} mm3")
    g30 = g30_0.rotate(asse_g, f_min)
    pul = su_y(K["tamburo"](), (0, 0, 0), (xv, 86, zg))                                       # y 86..102, Ø40
    # spago dal nocciolo (r 5) a y 96, gancio e secchio appeso fuori dalla piastra (y > 75)
    xs, ys = xv + 20.5, 97.0                    # spago tangente al tubo del tamburo (r 20)
    zgancio = 50.0                              # occhiello sotto il tubo del tamburo
    gancio = K["gancio"]().rotate(Axis.X, 90).translate((xs, ys + 2.5, zgancio))
    z0 = zgancio - 29 - (K["H_SECCHIO"] + K["ALTEZZA_MANICO"] - 3) + 0.6                                  # manico appoggiato in fondo all'uncino
    secchio = K["secchio"]().rotate(Axis.Z, 90).translate((xs, ys, z0))
    ROVERE = {"colore": "#b5865a", "ruvidita": 0.6}
    tavolo = Box(105, 90, 6, align=(Align.CENTER, Align.MAX, Align.MAX)).translate((37.5, 75, 0))   # bordo a y 75: il pozzo
    pezzi = [("tavolo", tavolo, {"colore": "#d9d4cc", "ruvidita": 0.8}, 1, None, 0),
             ("piastra", pia, B, 1, None, 0)]
    for i, x in enumerate((xa, xb)):
        c = (x + P / 2, yv + P / 2)
        pezzi += [(f"clip_trave{i}", clip_z.translate((*c, S)), N, 1, Z, 14),
                  (f"trave{i}", trave_v.translate((x, yv, S)), B, 1, Z, 36)]
    for i, x in enumerate((xa, xb)):
        c = (x + P / 2, yd + P / 2)
        for k in range(4):
            pezzi += [(f"clip_col{i}_{k}", clip_z.translate((*c, S + k * P)), N, 2, Z, 14),
                      (f"cubo_col{i}_{k}", cubo().translate((x, yd, S + k * P)), B, 2, Z, 34)]
        pezzi.append((f"clip_lega{i}", clip_y.translate((x + P / 2, yd, S + 1.5 * P)), N, 2, -Y, 14))
    for i, x in enumerate((xa, xb)):
        pezzi.append((f"clip_cima{i}", clip_z.translate((x + P / 2, yd + P / 2, S + 4 * P)), N, 3, Z, 14))
    pezzi.append(("trave_cima", trave_o.translate((xa, yd, S + 4 * P)), B, 3, Z, 36))
    pezzi += [("asta_vite", asta_v, N, 4, -X, 50),
              ("vite", vite, N, 4, Z, 30),
              ("manovella", man, N, 5, -X, 26),
              ("asta_30", asta_g, N, 6, Y, 50),
              ("ingr_grande", g30, N, 6, -Y, 26),
              ("tamburo", pul, N, 7, Y, 26),
              ("spago", A.filo((xs, ys, zg), (xs, ys, zgancio + 3.5)), A.SPAGO, 8, None, 0),
              ("gancio", gancio, N, 8, None, 0),
              ("secchio", secchio, N, 8, None, 0)]
    pieni = [("carbone", N), ("ferro", B), ("oro", ROVERE), ("carbone", N)]
    for k, (t, st) in enumerate(pieni):
        dx, dy = (k % 2 - 0.5) * 15.5, (k // 2 - 0.5) * 15.5
        pezzi.append((f"minerale_{k}", K["minerale"](t).translate((xs + dx, ys + dy, z0 + 1.6)), st, 8, None, 0))
    # la manovella deve fare il giro completo senza toccare niente
    asse_m = Axis((0, yc, zv), (1, 0, 0))
    altri = [(n, f) for n, f, *_ in pezzi if n not in ("manovella", "asta_vite", "vite", "tavolo")]
    ko = []
    for ang in range(0, 360, 30):
        m = man.rotate(asse_m, ang)
        for n, f in altri:
            r = m & f
            if r is not None and r.volume > 1e-3:
                ko.append(f"{ang}°: {n}")
    print("giro della manovella:", "libero" if not ko else "URTA " + ", ".join(ko))
    viste = {1: [-40, 28], 2: [-40, 25], 3: [-40, 25], 4: [-40, 20], 5: [-40, 18], 6: [-40, 18],
             7: [140, 18], 8: [140, 12], "finito": [-40, 16], "finito_retro": [140, 14]}
    return pezzi, {}, viste


MODELLI = {"ascensore": ascensore, "argano": argano, "catapulta": catapulta, "gru": gru, "mulino": mulino,
           "macchinina": macchinina}

# Tutti i pezzi del kit (catalogo "I pezzi" del manuale): nome file icona -> funzione
ICONE_KIT = {
    "cubo": lambda: K["blocco"](),
    "trave3": lambda: K["blocco"](1, 1, 3),
    "listello5": lambda: K["listello"](5),
    "listello7": lambda: K["listello"](7),
    "piastra": lambda: K["piastra"](5, 5),
    "piastra52": lambda: K["piastra"](5, 2),
    "clip": lambda: K["perno"](),
    "asta": lambda: K["asse"](),
    "asta70": lambda: K["asse"](K["L_ASSE_LUNGA"]),
    "ingr10": lambda: K["ingranaggio"](10, K["X_CORR"])[0],
    "ingr30": lambda: K["ingranaggio"](30, -K["X_CORR"])[0],
    "manovella": lambda: K["manovella"](),
    "puleggia": lambda: K["rocchetto"](),
    "gancio": lambda: K["gancio"](),
    "croce": lambda: K["croce"](),
    "ruota": lambda: K["ruota"](),
    "cucchiaio": lambda: K["cucchiaio"](),
    "vite": lambda: K["vite"](),
}
BIANCHI = ("cubo", "trave3", "listello5", "listello7", "piastra", "piastra52")


def icone_kit(render):
    ic = QUI / "manuale" / "img" / "pezzi"
    jobs = []
    scelte = [a for a in sys.argv[2:] if not a.startswith("--")]   # solo alcune icone, se indicate
    for k, fn in ICONE_KIT.items():
        if scelte and k not in scelte:
            continue
        stile = A.BIANCO if k in BIANCHI else A.NERO
        jobs.append(scrivi_render(k, ic, [(k, fn(), stile)], [-30, 30], ris=(700, 520), campioni=40))
    return jobs


# =====================================================================
# Costruzione dei passi e render
# =====================================================================
def controlla_finito(pezzi):
    solidi = [(n, f) for n, f, *_ in pezzi if not n.startswith(("spago", "elastico", "pallina"))]
    ko = 0
    for i, (a, fa) in enumerate(solidi):
        for b, fb in solidi[i + 1:]:
            r = fa & fb
            if isinstance(r, ShapeList):           # intersezione in più pezzi separati
                r = Compound(list(r)) if len(r) else None
            v = r.volume if r is not None else 0
            # le aste attraversano i mozzi: lì il contatto è voluto solo se il volume è ~0
            if v > 1e-3:
                # asta in un mozzo a D: le costoline stringono l'asta apposta (pochi centesimi di mm3)
                if (a.startswith(("asta", "asse", "fulcro", "fermo", "paletto")) or b.startswith(("asta", "asse", "fulcro", "fermo", "paletto"))) and v < 0.3:
                    continue
                print(f"[ATTENZIONE] interferenza {a} / {b}: {v:.3f} mm3"); ko += 1
    print("interferenze del modello finito:", "nessuna" if not ko else ko)


def scena_passo(pezzi, n):
    """Lista (nome, forma, stile) per il render del passo n."""
    out = []
    for nome, f, stile, passo, d, dist in pezzi:
        if passo < n:
            out.append((nome, f, stile))
        elif passo == n:
            if d is None or dist == 0:
                out.append((nome, f, stile))
                continue
            sp = d * dist
            fe = f.translate(sp)
            out.append((nome, fe, stile))
            # freccia nel varco tra la posizione esplosa e quella finale
            bb = f.bounding_box()
            meta = abs(bb.size.X * d.X) / 2 + abs(bb.size.Y * d.Y) / 2 + abs(bb.size.Z * d.Z) / 2
            c = bb.center()
            a, b = c + sp - d * (meta + 2), c + d * (meta + 2)
            if (a - b).dot(d) > 6:          # c'è spazio per una freccia
                out.append((f"freccia_{nome}", freccia(a, b), FRECCIA))
    return out


def scrivi_render(nome_img, cartella, oggetti, vista, ris=(1100, 850), campioni=48):
    st = cartella / "stl" / nome_img
    st.mkdir(parents=True, exist_ok=True)
    lista = []
    for n, f, stile in oggetti:
        p = st / f"{n}.stl"
        export_stl(f, str(p), tolerance=0.02, angular_tolerance=0.2)
        lista.append({"stl": str(p), **stile})
    cfg = {"pezzi": lista, "viste": {nome_img: vista}, "risoluzione": list(ris),
           "campioni": campioni, "out": str(cartella), "trasparente": True}
    j = st / "render.json"
    j.write_text(json.dumps(cfg, indent=1))
    return j


def main():
    modello = sys.argv[1] if len(sys.argv) > 1 else "argano"
    render = "--render" in sys.argv
    if modello == "pezzi":                      # solo le icone di tutto il kit
        esegui(icone_kit(render), render)
        return
    r = MODELLI[modello]()
    pezzi, icone, viste = r[:3]
    extra = r[3] if len(r) > 3 else {}
    controlla_finito(pezzi)
    cartella = QUI / "manuale" / "img" / modello
    cartella.mkdir(parents=True, exist_ok=True)
    jobs = []
    n_passi = max(p[3] for p in pezzi)
    for n in range(1, n_passi + 1):
        jobs.append(scrivi_render(f"passo_{n}", cartella, scena_passo(pezzi, n), viste[n]))
    finito = [(n, f, s) for n, f, s, *_ in pezzi]
    jobs.append(scrivi_render("finito", cartella, finito, viste["finito"], ris=(1400, 1100), campioni=64))
    jobs.append(scrivi_render("finito_retro", cartella, finito, viste["finito_retro"], ris=(1400, 1100), campioni=64))
    for nome, (oggetti, vista) in extra.items():
        jobs.append(scrivi_render(nome, cartella, oggetti, vista, ris=(900, 700), campioni=40))
    print(f"{n_passi} passi; config in {cartella}/stl/*/render.json (icone: manuale.py pezzi --render)")
    esegui(jobs, render)


def esegui(jobs, render):
    if render:
        for j in jobs:
            r = subprocess.run(["blender", "-b", "--factory-startup", "-P", str(BLENDER_SCRIPT), "--", str(j)],
                               capture_output=True, text=True)
            ok = "RENDER_OK" in r.stdout
            print(("ok   " if ok else "ERR  ") + j.parent.name)
            if not ok:
                print(r.stdout[-1500:], r.stderr[-1500:])


if __name__ == "__main__":
    main()
