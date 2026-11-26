#!/usr/bin/env python3
"""Esporta il CAD della Ender 3 V2 (STEP) in GLB per Blender, con l'origine sulla punta dell'ugello.

Uso (dalla radice del repo):
  .venv/bin/python tools/slicing/pancake/stampante_glb.py ["CALIBRATION/MODELLO STAMPANTE/Ender3-V2.step"] [uscita.glb]

- Ogni parte dello STEP diventa un oggetto col suo nome (nel GLB: nodo = nome della parte).
- Coordinate spostate in modo che la PUNTA dell'ugello (punto piu' basso di "Nozzle_Hotend_Brass") sia
  in (0, 0, 0): cosi' le misure lette in Blender sono gia' "distanza dalla punta", come nel JSON della testina.
- Assi girati come quelli della stampante: X a destra, Y verso il retro, Z in alto (ricavati da ugello,
  dissipatore, motore Y e tendicinghia Y; nello STEP l'alto e' Y, come in Fusion 360). Aperto in Blender
  (File > Import > glTF) si legge direttamente X/Y/Z della stampante, in mm dalla punta.
- Lettura con OCP/XCAF; le trasformazioni si applicano ai vertici gia' triangolati (spostare le forme
  con moved() esaurisce la RAM su questo file).
"""
import os, sys, time
import numpy as np
import trimesh
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TDF import TDF_LabelSequence, TDF_Label
from OCP.TDataStd import TDataStd_Name
from OCP.TopLoc import TopLoc_Location
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRep import BRep_Tool
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
from OCP.TopoDS import TopoDS

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
STEP = sys.argv[1] if len(sys.argv) > 1 else os.path.join(REPO, "CALIBRATION", "MODELLO STAMPANTE", "Ender3-V2.step")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(STEP), "Ender3-V2_punta_origine.glb")


def nome(lab):
    a = TDataStd_Name()
    return a.Get().ToExtString() if lab.FindAttribute(TDataStd_Name.GetID_s(), a) else "senza_nome"


def triangola(shape, tol):
    """Triangoli della forma nelle sue coordinate locali (senza la posizione dell'assieme)."""
    BRepMesh_IncrementalMesh(shape, tol, False, 0.5, True)
    V, F, n = [], [], 0
    ex = TopExp_Explorer(shape, TopAbs_FACE)
    while ex.More():
        f = TopoDS.Face_s(ex.Current()); loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(f, loc)
        if tri is not None:
            tr = loc.Transformation()
            pts = [tri.Node(i).Transformed(tr) for i in range(1, tri.NbNodes() + 1)]
            V.extend((p.X(), p.Y(), p.Z()) for p in pts)
            rev = f.Orientation() == TopAbs_REVERSED
            for i in range(1, tri.NbTriangles() + 1):
                a, b, c = tri.Triangle(i).Get()
                F.append((n + a - 1, n + c - 1, n + b - 1) if rev else (n + a - 1, n + b - 1, n + c - 1))
            n += len(pts)
        ex.Next()
    return np.array(V, float).reshape(-1, 3), np.array(F, int).reshape(-1, 3)


def matrice(loc):
    t = loc.Transformation(); m = np.eye(4)
    for i in range(3):
        for j in range(4):
            m[i, j] = t.Value(i + 1, j + 1)
    return m


def leggi_stampante(step=STEP):
    """Legge lo STEP. Restituisce (parti, info): ogni parte e' un dict con nome, gruppo (sottoassieme),
    V (vertici in mm negli assi della stampante, origine sulla punta dell'ugello) e F (triangoli)."""
    t0 = time.time()
    doc = TDocStd_Document(TCollection_ExtendedString("doc"))
    r = STEPCAFControl_Reader(); r.SetNameMode(True)
    if r.ReadFile(step) != 1:
        sys.exit(f"non riesco a leggere {step}")
    r.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    print(f"STEP letto in {time.time() - t0:.0f} s")

    parti, cache = [], {}

    def visita(l, loc, gruppi):
        lab = l
        if st.IsReference_s(l):
            lab = TDF_Label(); st.GetReferredShape_s(l, lab); loc = loc.Multiplied(st.GetLocation_s(l))
        if st.IsAssembly_s(lab):
            ch = TDF_LabelSequence(); st.GetComponents_s(lab, ch)
            for i in range(1, ch.Length() + 1):
                visita(ch.Value(i), loc, gruppi + [nome(lab)])
            return
        chiave = lab.Tag()
        if chiave not in cache:          # parti ripetute (viti, rotelle): triangolate una volta sola
            cache[chiave] = triangola(st.GetShape_s(lab), 0.05 if "Nozzle" in nome(lab) else 0.2)
        V, F = cache[chiave]
        if len(F):
            M = matrice(loc)
            parti.append({"nome": nome(lab), "gruppi": gruppi, "V": V @ M[:3, :3].T + M[:3, 3], "F": F})

    radici = TDF_LabelSequence(); st.GetFreeShapes(radici)
    for i in range(1, radici.Length() + 1):
        visita(radici.Value(i), TopLoc_Location(), [])
    print(f"{len(parti)} parti triangolate in {time.time() - t0:.0f} s")

    def tutte(prefisso):
        W = [q["V"] for q in parti if q["nome"].startswith(prefisso)]
        if not W:
            sys.exit(f"parte {prefisso} non trovata nello STEP: serve per punta e assi")
        return np.vstack(W)
    V = tutte("Nozzle_Hotend")
    # asse verticale = asse piu' lungo dell'ugello (in questo STEP e' Y, stile Fusion 360); il dissipatore sta sopra
    ax = int(np.argmax(V.max(0) - V.min(0)))
    verso = 1 if tutte("Heatsink_Hotend")[:, ax].mean() > V[:, ax].mean() else -1
    h = V[:, ax] * verso
    punta = V[h < h.min() + 0.3].mean(0); punta[ax] = V[h.argmin(), ax]
    # Assi della stampante: X a destra, Y verso il retro, Z in alto (come nel JSON della testina).
    # Retro = verso dal tendicinghia Y (davanti) al motore Y (dietro); destra = Y x Z.
    z = np.eye(3)[ax] * verso
    dietro = tutte("Housing_Drive_Y").mean(0) - tutte("Tension_adjust-Y").mean(0)
    dietro -= z * (dietro @ z)
    k = int(np.argmax(np.abs(dietro))); dietro = np.eye(3)[k] * np.sign(dietro[k])
    x = np.cross(dietro, z)
    R = np.vstack([x, dietro, z])                    # righe = assi stampante espressi nello STEP
    if abs(np.linalg.det(R) - 1) > 1e-6:
        sys.exit("assi non ortogonali: orientamento dello STEP inatteso")
    for q in parti:
        q["V"] = (q["V"] - punta) @ R.T
    info = {"punta_step": punta, "asse_alto_step": "XYZ"[ax] + ("+" if verso > 0 else "-"), "R": R}
    print(f"alto nello STEP = {info['asse_alto_step']}, punta ugello nello STEP = {np.round(punta, 3)}; "
          f"assi stampante nello STEP: X={x} Y={dietro} Z={z}")
    return parti, info


def main():
    t0 = time.time()
    parti, info = leggi_stampante(STEP)
    scena = trimesh.Scene()
    visti = {}
    # glTF ha Y in alto: (x, y, z)_gltf = (X, Z, -Y) della stampante; Blender all'import torna a X, Y, Z
    G = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]])
    for q in parti:
        n = q["nome"]; visti[n] = visti.get(n, 0) + 1
        nn = n if visti[n] == 1 else f"{n}.{visti[n]:03d}"
        scena.add_geometry(trimesh.Trimesh(q["V"] @ G.T, q["F"], process=False), node_name=nn, geom_name=nn)
    scena.export(OUT)
    print(f"[ok] {OUT} ({os.path.getsize(OUT) / 1e6:.1f} MB) in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
