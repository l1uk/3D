#!/usr/bin/env python3
"""Interferenze dell'assemblato della BOMBONIERA (equivalente di verifica_assieme.sh della v7).

Costruisce panchina.py con parte="assemblato", esporta ogni pezzo nella posizione montata e
chiama tools/check_stampa.py --interf. Oltre ai pezzi stampati controlla due ingombri
fantasma: il telefono piu' spesso che deve entrare (spessore_max_tel, 76 x L_tel mm) e il
cavo USB-C con l'overmold, senza la parte che entra nel telefono.
Volume di intersezione ~0 = nessuna collisione. Esce con 1 se una coppia interferisce.

Uso, da qualsiasi cartella:   .venv/bin/python BOMBONIERA/tools/verifica_assieme.py [k=v ...]
(k=v sostituisce un parametro di panchina.py, es. clearance=0.3)
"""
import os
import re
import subprocess
import sys
import tempfile

PROGETTO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RADICE = os.path.dirname(PROGETTO)
os.chdir(PROGETTO)

from build123d import *  # noqa: E402,F401

REG = []


def show_object(obj, **kw):
    REG.append((obj, kw))


src = open("panchina.py").read()
for kv in sys.argv[1:]:
    k, v = kv.split("=", 1)
    src, n = re.subn(rf"^{k} = [^\s#]+", f"{k} = {v}", src, count=1, flags=re.M)
    if n != 1:
        sys.exit(f"parametro sconosciuto: {k}")
src = re.sub(r'^parte = "[a-z_0-9]+"', 'parte = "assemblato"', src, count=1, flags=re.M)
src = re.sub(r"^mostra_telefono = \w+", "mostra_telefono = False", src, count=1, flags=re.M)
ns = {**globals()}
exec(compile(src, "panchina.py", "exec"), ns)

pezzi = {k["id"]: o for o, k in REG}
tel = ns["schienale_loc"] * (Pos(-38, 0, 0) * Box(76, ns["L_tel"], ns["spessore_max_tel"], align=Align.MIN))
cavo = Pos(0, ns["inserzione"], ns["asse"]) * Rot(90, 0, 0) * Cylinder(
    2, ns["spazio_cavo"], align=(Align.CENTER, Align.CENTER, Align.MIN))
cavo = ns["schienale_loc"] * (cavo + Pos(-5.5, -20, ns["asse"] - 3) * Box(11, 20, 6, align=Align.MIN))
pezzi["telefono"] = tel
pezzi["cavo"] = cavo - tel          # il plug entra nel telefono: conta solo la parte fuori

with tempfile.TemporaryDirectory() as t:
    file = []
    for nome, solido in pezzi.items():
        f = os.path.join(t, nome + ".stl")
        export_stl(solido, f)
        file.append(f)
    r = subprocess.run([os.path.join(RADICE, ".venv/bin/python"), os.path.join(RADICE, "tools/check_stampa.py"),
                        "--no-pareti", "--interf", *file], capture_output=True, text=True)
righe = [l for l in r.stdout.splitlines() if "mm3" in l or "non calcolabile" in l]
cattive = [l for l in righe if " 0.0 mm3 ok" not in l]
print(f"{len(righe)} coppie controllate ({len(pezzi)} pezzi: {', '.join(pezzi)})")
print("\n".join(cattive) if cattive else "nessuna interferenza (contatti di faccia ~0 mm3 ignorati)")
sys.exit(1 if any("INTERFERENZA" in l or "non calcolabile" in l for l in righe) else 0)
