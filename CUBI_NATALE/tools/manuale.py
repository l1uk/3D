"""Immagini del manuale: monta un modello PASSO PER PASSO coi pezzi veri di kit.py
e prepara i render Blender (sfondo trasparente) per il LaTeX in manuale/.

  .venv/bin/python CUBI_NATALE/tools/manuale.py argano [--render]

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


MODELLI = {"argano": argano}

# Tutti i pezzi del kit (catalogo "I pezzi" del manuale): nome file icona -> funzione
ICONE_KIT = {
    "cubo": lambda: K["blocco"](),
    "trave3": lambda: K["blocco"](1, 1, 3),
    "listello5": lambda: K["listello"](5),
    "listello7": lambda: K["listello"](7),
    "piastra": lambda: K["piastra"](5, 5),
    "clip": lambda: K["perno"](),
    "asta": lambda: K["asse"](),
    "ingr10": lambda: K["ingranaggio"](10, K["X_CORR"])[0],
    "ingr30": lambda: K["ingranaggio"](30, -K["X_CORR"])[0],
    "manovella": lambda: K["manovella"](),
    "puleggia": lambda: K["rocchetto"](),
    "gancio": lambda: K["gancio"](),
    "cucchiaio": lambda: K["cucchiaio"](),
}
BIANCHI = ("cubo", "trave3", "listello5", "listello7", "piastra")


def icone_kit(render):
    ic = QUI / "manuale" / "img" / "pezzi"
    jobs = []
    for k, fn in ICONE_KIT.items():
        stile = A.BIANCO if k in BIANCHI else A.NERO
        jobs.append(scrivi_render(k, ic, [(k, fn(), stile)], [-30, 30], ris=(700, 520), campioni=40))
    return jobs


# =====================================================================
# Costruzione dei passi e render
# =====================================================================
def controlla_finito(pezzi):
    solidi = [(n, f) for n, f, *_ in pezzi if not n.startswith("spago")]
    ko = 0
    for i, (a, fa) in enumerate(solidi):
        for b, fb in solidi[i + 1:]:
            r = fa & fb
            v = r.volume if r is not None else 0
            # le aste attraversano i mozzi: lì il contatto è voluto solo se il volume è ~0
            if v > 1e-3:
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
    pezzi, icone, viste = MODELLI[modello]()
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
