#!/usr/bin/env python3
"""Specchia uno STL in X (piatto dei fianchi sinistri = piatto dei destri visto allo specchio).

agentcad rifiuta il piatto costruito con 4 fianchi sinistri (invalid_geometry, 28/11), mentre il
fianco sinistro singolo e il piatto destro passano: si specchia la mesh del piatto destro, che e'
gia' stata validata. Controlla che il risultato sia chiuso e con volume positivo.

Uso:   .venv/bin/python BOMBONIERA/tools/specchia_stl.py ingresso.stl uscita.stl
"""
import sys

import numpy as np
import trimesh

m = trimesh.load(sys.argv[1])
T = np.eye(4)
T[0, 0] = -1
m.apply_transform(T)            # trimesh inverte anche l'ordine dei vertici: normali verso fuori
assert m.is_watertight and m.is_winding_consistent and m.volume > 0, "mesh specchiata non valida"
m.export(sys.argv[2])
print(f"OK  {sys.argv[2]}  volume {m.volume / 1000:.3f} cm3  (specchio di {sys.argv[1]})")
