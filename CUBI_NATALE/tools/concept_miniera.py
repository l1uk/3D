"""Concept "La miniera" (1/12): carichi da muovere per dare uno scopo ai modelli.
Blocchi di minerale (cubi pieni da 15 con un motivo a quadretti inciso) e un secchio col manico.
Solo render di concept: i pezzi NON sono ancora in kit.py.

  .venv/bin/python CUBI_NATALE/tools/concept_miniera.py [--render]
Immagini in CUBI_NATALE/manuale/img/concept/.
"""
import sys
from pathlib import Path

from build123d import *

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assiemi as A          # noqa: E402
import manuale as M          # noqa: E402

P = A.P
ROVERE = {"colore": "#b5865a", "ruvidita": 0.6}

# motivi a quadretti (celle 3 mm su una griglia 5×5 della faccia da 15): (colonna, riga)
MOTIVI = {
    "carbone": [(0, 0), (1, 3), (3, 1), (3, 4), (4, 2)],          # macchie sparse
    "ferro":   [(0, 1), (1, 1), (2, 3), (3, 3), (4, 0), (1, 4)],   # coppie
    "oro":     [(1, 1), (2, 2), (3, 3), (3, 1), (1, 3)],           # a X: si riconosce al tatto
}


def minerale(tipo):
    """Cubo pieno da 15, spigoli smussati, motivo inciso (0,6) su 5 facce: si riconosce anche al tatto."""
    b = chamfer(Box(P, P, P).edges(), 0.8)
    passo, lato, prof = 2.6, 2.0, 0.6     # quadretti da 2, passo 2,6: restano 1,5 mm dal bordo (smusso 0,8)
    tasselli = [Box(lato, lato, 2 * prof).translate(
        ((c - 2) * passo, (r - 2) * passo, P / 2)) for c, r in MOTIVI[tipo]]
    stampo = Compound(children=tasselli)
    for rot in ((0, 0, 0), (90, 0, 0), (-90, 0, 0), (0, 90, 0), (0, -90, 0)):   # sopra + 4 fianchi
        b -= stampo.rotate(Axis.X, rot[0]).rotate(Axis.Y, rot[1])
    return b.translate((0, 0, P / 2))


def secchio():
    """Secchio 38×38×22, pareti 1,6: ci stanno 4 blocchi (2×2). Manico ad arco per il gancio."""
    L, H, s = 38.0, 22.0, 1.6
    v = chamfer(Box(L, L, H, align=(Align.CENTER, Align.CENTER, Align.MIN)).edges().group_by(Axis.Z)[0], 1)
    v -= Box(L - 2 * s, L - 2 * s, H, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((0, 0, s))
    ro, ri = L / 2, L / 2 - 2.6
    arco = (Cylinder(ro, 3) - Cylinder(ri, 3)).rotate(Axis.X, 90) & Box(2 * ro, 3, ro,
                                                                       align=(Align.CENTER, Align.CENTER, Align.MIN))
    return v + arco.translate((0, 0, H - 1))


def scena_argano():
    """L'argano del manuale con il secchio pieno di minerali accanto, pronto da agganciare."""
    pezzi, _, _ = M.argano()
    ogg = [(n, f, s) for n, f, s, *_ in pezzi]
    x0, y0 = 58, 42                      # dietro a destra: lontano dal giro della manovella
    ogg.append(("secchio", secchio().translate((x0, y0, 0)), A.NERO))
    pieni = [("carbone", A.NERO), ("ferro", A.BIANCO), ("oro", ROVERE), ("carbone", A.NERO)]
    for k, (t, st) in enumerate(pieni):
        dx, dy = (k % 2 - 0.5) * 15.5, (k // 2 - 0.5) * 15.5
        ogg.append((f"min_{k}", minerale(t).translate((x0 + dx, y0 + dy, 1.6)), st))
    sparsi = [("oro", ROVERE, 62, 5, 20), ("ferro", A.BIANCO, 85, 12, -10), ("carbone", A.NERO, 92, 40, 35)]
    for k, (t, st, x, y, a) in enumerate(sparsi):
        ogg.append((f"sparso_{k}", minerale(t).rotate(Axis.Z, a).translate((x, y, 0)), st))
    return ogg


def scena_carichi():
    """I tre minerali e il secchio, da vicino."""
    return [("carbone", minerale("carbone").translate((-22, 0, 0)), A.NERO),
            ("ferro", minerale("ferro").translate((0, 0, 0)), A.BIANCO),
            ("oro", minerale("oro").translate((22, 0, 0)), ROVERE),
            ("secchio", secchio().translate((0, 40, 0)), A.NERO)]


if __name__ == "__main__":
    out = A.QUI / "manuale" / "img" / "concept"
    out.mkdir(parents=True, exist_ok=True)
    jobs = [M.scrivi_render("carichi", out, scena_carichi(), [-30, 32], ris=(1200, 900)),
            M.scrivi_render("argano_secchio", out, scena_argano(), [50, 24], ris=(1400, 1050), campioni=64)]
    M.esegui(jobs, "--render" in sys.argv)
