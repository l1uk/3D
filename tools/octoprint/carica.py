"""Carica G-code su OctoPrint e li mette nella coda del plugin "Coda stampe".

Uso (dalla radice del repo):
  .venv/bin/python tools/octoprint/carica.py PEZZO_PLA.gcode [altri.gcode] [--priorita 1-5]
        [--colore bianco] [--materiale PLA] [--note "testo"] [--cartella NOME] [--senza-coda]
  .venv/bin/python tools/octoprint/carica.py --stato      # coda e bobina come le vede il Raspberry

Configurazione in .env nella radice del repo (escluso da git):
  OCTOPRINT_URL=http://<indirizzo-tailscale-del-pi>
  OCTOPRINT_API_KEY=<application key "coda-pc">

Grammi e tempo vengono dal G-code stesso (estrusione totale e ;TIME_ELAPSED di Cura), così la coda
li conosce anche prima che OctoPrint finisca la sua analisi. Il file va nella cartella di OctoPrint
che ha il nome del progetto (la cartella del repo che lo contiene), per non mescolare file omonimi.
"""
import argparse
import math
import os
import pathlib
import re
import sys

import requests

RADICE = pathlib.Path(__file__).resolve().parents[2]
DENSITA = {"PLA": 1.24, "PETG": 1.27, "ABS": 1.04, "TPU": 1.21}
SEZ_FIL = math.pi * 0.875 ** 2        # mm2, filamento da 1,75


def config():
    env = {}
    f = RADICE / ".env"
    if f.exists():
        for riga in f.read_text().splitlines():
            if "=" in riga and not riga.lstrip().startswith("#"):
                k, v = riga.split("=", 1)
                env[k.strip()] = v.strip().strip('"')
    for k in ("OCTOPRINT_URL", "OCTOPRINT_API_KEY"):   # le variabili d'ambiente hanno la precedenza
        if os.environ.get(k):
            env[k] = os.environ[k]
    if not env.get("OCTOPRINT_URL") or not env.get("OCTOPRINT_API_KEY"):
        sys.exit(f"Mancano OCTOPRINT_URL e/o OCTOPRINT_API_KEY in {f}")
    return env["OCTOPRINT_URL"].rstrip("/"), {"X-Api-Key": env["OCTOPRINT_API_KEY"]}


def stima(gcode, materiale):
    """Grammi di plastica depositata e secondi (ultimo ;TIME_ELAPSED di Cura).
    Conta l'estrusione lungo i percorsi e quella da fermo che non è il recupero di una ritrazione
    (le gocce dei G-code sperimentali). Le ritrazioni non contano: nei G-code di Cura sono più
    delle riprese, e la somma netta sottostimerebbe di metri."""
    rel, e, tot, tempo, retratto = False, 0.0, 0.0, 0.0, 0.0
    with open(gcode, errors="replace") as f:
        for riga in f:
            if riga.startswith(";TIME_ELAPSED:"):
                tempo = float(riga.split(":")[1])
                continue
            c = riga.split(";")[0].strip()
            if not c:
                continue
            if c.startswith("M83"):
                rel = True
            elif c.startswith("M82"):
                rel = False
            elif c.startswith("G92"):
                m = re.search(r"E(-?[\d.]+)", c)
                if m:
                    e = float(m.group(1))
            elif c.startswith(("G1", "G0")):
                m = re.search(r"E(-?[\d.]+)", c)
                if m:
                    v = float(m.group(1))
                    d = v if rel else v - e
                    if not rel:
                        e = v
                    if d < 0:
                        retratto -= d                     # ritrazione: il filo torna indietro
                    elif re.search(r"[XY]-?[\d.]", c):
                        tot += d                          # estrusione lungo un percorso
                    else:
                        recupero = min(d, retratto)       # da fermo: prima recupera la ritrazione,
                        retratto -= recupero              # il resto è plastica depositata (gocce)
                        tot += d - recupero
    grammi = tot * SEZ_FIL / 1000 * DENSITA.get(materiale.upper(), 1.24)
    return round(grammi, 1), tempo


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gcode", nargs="*")
    ap.add_argument("--priorita", type=int, default=3, choices=range(1, 6))
    ap.add_argument("--colore", default="")
    ap.add_argument("--materiale", default="PLA")
    ap.add_argument("--note", default="")
    ap.add_argument("--cartella", help="cartella su OctoPrint (default: nome del progetto)")
    ap.add_argument("--senza-coda", action="store_true", help="carica soltanto")
    ap.add_argument("--stato", action="store_true")
    a = ap.parse_args()
    url, h = config()

    if a.stato:
        d = requests.get(f"{url}/api/plugin/coda_stampe", headers=h, timeout=20).json()
        b = d["bobina"]
        print(f"Bobina: {b['materiale']} {b['colore']} ~{b['rimasti_g']:.0f} g")
        for v in sorted(d["coda"], key=lambda v: (-v["priorita"], v["aggiunto"])):
            print(f"  [{v['priorita']}] {v['path']}  {v['tempo_s']/3600:.1f} h  {v['grammi']:.0f} g  {v['colore']}")
        return

    for g in map(pathlib.Path, a.gcode):
        g = g.resolve()
        try:
            cartella = a.cartella or g.relative_to(RADICE).parts[0]
        except ValueError:
            cartella = a.cartella or ""
        grammi, tempo = stima(g, a.materiale)
        if cartella:   # crea la cartella se manca (409 = esiste già)
            requests.post(f"{url}/api/files/local", headers=h, timeout=20,
                          data={"foldername": cartella})
        with open(g, "rb") as f:
            r = requests.post(f"{url}/api/files/local", headers={**h, "X-OctoPrint-Api-Version": "2.0.0"},
                              files={"file": (g.name, f)}, data={"path": cartella, "select": "false"},
                              timeout=600)
        if r.status_code not in (200, 201):
            sys.exit(f"Caricamento di {g.name} fallito: {r.status_code} {r.text[:300]}")
        path = r.json()["file"]["path"]
        print(f"[ok] caricato {path}  (~{grammi:.0f} g, {tempo/3600:.1f} h)")
        if not a.senza_coda:
            r = requests.post(f"{url}/api/plugin/coda_stampe", headers=h, timeout=20, json={
                "command": "aggiungi", "path": path, "priorita": a.priorita, "grammi": grammi,
                "tempo_s": tempo, "materiale": a.materiale, "colore": a.colore, "note": a.note})
            r.raise_for_status()
            print(f"     in coda con priorità {a.priorita}")


if __name__ == "__main__":
    main()
