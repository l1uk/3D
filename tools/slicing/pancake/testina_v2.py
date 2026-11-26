#!/usr/bin/env python3
"""Testina della Ender 3 V2 per PancakeSlicer (schema orca.head_envelope.v1), ricavata dal CAD.

Uso (dalla radice del repo):
  .venv/bin/python tools/slicing/pancake/testina_v2.py
Scrive in tools/slicing/pancake/testina/:
  ender3-v2-cad.json         la testina (scatole in mm, origine sulla punta, +X destra, +Y retro, +Z alto)
  ender3-v2-cad_scatole.glb  le scatole come oggetti 3D (si aprono in Blender insieme al CAD)
  ender3-v2-cad_testa.glb    il CAD delle parti che si muovono con la testa, stessi assi
Per controllare: tools/slicing/pancake/testina_render.sh (render PNG + file .blend gia' pronto).

Metodo: si prendono le parti del sottoassieme "Sub_Assy_Hotend-X Axis" (hotend, carrello, carter, ventole)
e, per fasce di quota sopra la punta, l'impronta in pianta di tutto cio' che sta in quella fascia
(sezioni piene ogni 0,25 mm + proiezione dei triangoli), rasterizzata a 0,5 mm, allargata di un pixel
(per stare dalla parte della sicurezza) e coperta con pochi rettangoli (ingombro pieno almeno all'85%, altrimenti diviso). Ogni rettangolo = una scatola.
La trave X diventa una scatola "infinite_x" (la testa ci scorre lungo). Le quote vengono dal CAD della
community, NON da misure: e' marcata "calibrated": false finche' la proprietaria non la conferma.
"""
import json, os, sys
import numpy as np
import trimesh
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stampante_glb import leggi_stampante, STEP  # noqa: E402

QUI = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(QUI, "testina")
ID = "ender3-v2-cad"
RES = 0.5                                     # mm per pixel
LIM = 80.0                                    # mezza finestra in pianta, mm
# fasce di quota sopra la punta: fitte vicino all'ugello, dove si decide il non planare
FASCE = [0, .25, .5, .75, 1, 1.25, 1.5, 1.75, 2, 2.5, 3, 3.5, 4, 5, 6, 7, 8, 10, 12, 15, 20, 25, 30, 40, 50, 60, 72]


def categoria(q):
    n = q["nome"]
    if n.startswith("Nozzle_Hotend"):
        return "nozzle"
    if n.startswith(("Block_Hotend", "HW_SetScrew")) or (n.startswith("HW_Screw_M3_x_0,5_x_16")):
        return "block"
    if "SUB_ASSY_Enclosure_Fans" in q["gruppi"] or "FD1240" in " ".join(q["gruppi"]) + n:
        return "duct"
    return "altro"


def impronta(mesh, z0, z1):
    """Pixel occupati in pianta dalla parte della mesh compresa tra z0 e z1."""
    n = int(2 * LIM / RES)
    img = Image.new("1", (n, n), 0)
    d = ImageDraw.Draw(img)
    px = lambda P: [((x + LIM) / RES, (y + LIM) / RES) for x, y in P]
    # 1) sezioni piene (l'interno dei solidi, anche dove nella fascia non ci sono facce)
    for z in np.unique(np.r_[np.arange(z0 + 0.01, z1, 0.25), z1 - 0.01]):
        s = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        if s is None:
            continue
        p2, T = s.to_2D(to_2D=np.eye(4))
        for poly in p2.polygons_full:
            strato = Image.new("1", (n, n), 0); ds = ImageDraw.Draw(strato)
            ds.polygon(px(poly.exterior.coords), fill=1)
            for h in poly.interiors:
                ds.polygon(px(h.coords), fill=0)
            img.paste(1, mask=strato)
        for e in p2.discrete:                 # anelli non chiusi: almeno il contorno
            d.line(px(e), fill=1, width=1)
    # 2) triangoli che cadono nella fascia, proiettati (pareti sottili, facce orizzontali)
    V, F = mesh.vertices, mesh.faces
    zt = V[F][:, :, 2]
    sel = (zt.max(1) >= z0) & (zt.min(1) <= z1)
    for tri in V[F[sel]]:
        P = taglia(taglia(list(tri), z0, +1), z1, -1)    # solo il pezzo di triangolo dentro la fascia
        if len(P) >= 2:
            d.polygon(px([p[:2] for p in P]), fill=1, outline=1)
    return np.array(img, bool)


def taglia(P, z, verso):
    """Sutherland-Hodgman: tiene la parte del poligono con verso*(Z - z) >= 0."""
    out = []
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        da, db = verso * (a[2] - z), verso * (b[2] - z)
        if da >= 0:
            out.append(a)
        if (da >= 0) != (db >= 0):
            out.append(a + (b - a) * (da / (da - db)))
    return out


def rettangoli(m, pieno=0.85, minimo=36):
    """Copre la maschera con pochi rettangoli: per ogni pezzo connesso, il suo ingombro se e' pieno almeno
    all'85%, altrimenti lo divide a meta' sul lato lungo e ripete. Copre sempre tutti i pixel (conservativo)."""
    out = []

    def copri(sub, r0, c0):
        rr, cc = np.where(sub)
        if not len(rr):
            return
        a0, a1, b0, b1 = rr.min(), rr.max() + 1, cc.min(), cc.max() + 1
        blocco = sub[a0:a1, b0:b1]
        if blocco.mean() >= pieno or blocco.size <= minimo:
            out.append((r0 + a0, r0 + a1, c0 + b0, c0 + b1)); return
        if a1 - a0 >= b1 - b0:
            k = (a1 - a0) // 2
            copri(blocco[:k], r0 + a0, c0 + b0); copri(blocco[k:], r0 + a0 + k, c0 + b0)
        else:
            k = (b1 - b0) // 2
            copri(blocco[:, :k], r0 + a0, c0 + b0); copri(blocco[:, k:], r0 + a0, c0 + b0 + k)

    etich, n = ndimage.label(m)
    for i, sl in enumerate(ndimage.find_objects(etich), 1):
        copri(etich[sl] == i, sl[0].start, sl[1].start)
    return out                                 # (riga0, riga1, col0, col1), estremi esclusi


def main():
    parti, info = leggi_stampante(STEP)
    testa = [q for q in parti if "Sub_Assy_Hotend-X Axis" in q["gruppi"]]
    trave = [q for q in parti if q["nome"].startswith("Extrusion_X-Axis")]
    if not testa or not trave:
        sys.exit("sottoassieme della testa o trave X non trovati nello STEP")
    gruppi = {}
    for q in testa:
        gruppi.setdefault(categoria(q), []).append(trimesh.Trimesh(q["V"], q["F"]))
    mesh = {k: trimesh.util.concatenate(v) for k, v in gruppi.items()}
    for m in mesh.values():
        m.merge_vertices()
    scatole = []
    for z0, z1 in zip(FASCE[:-1], FASCE[1:]):
        for cat in ("nozzle", "block", "duct", "altro"):
            if cat not in mesh:
                continue
            m = impronta(mesh[cat], z0, z1)
            if not m.any():
                continue
            if cat != "nozzle":
                m = ndimage.binary_dilation(m)            # un pixel in piu': dalla parte della sicurezza
                m = ndimage.binary_closing(m, iterations=2)
            for r0, r1, c0, c1 in rettangoli(m):
                # immagine: colonna -> X, riga -> Y
                b = {"name": f"{cat} z{z0:g}-{z1:g}",
                     "min": [round(c0 * RES - LIM, 2), round(r0 * RES - LIM, 2), z0],
                     "max": [round(c1 * RES - LIM, 2), round(r1 * RES - LIM, 2), z1]}
                if cat in ("nozzle", "block", "duct"):
                    b[cat] = True
                scatole.append(b)
    T = trave[0]["V"]
    scatole.append({"name": "x_gantry (trave X 20x20)", "min": [0.0, round(T[:, 1].min(), 2), round(T[:, 2].min(), 2)],
                    "max": [0.0, round(T[:, 1].max(), 2), round(T[:, 2].max(), 2)], "infinite_x": True})
    ugello = mesh["nozzle"].vertices
    testina = {
        "schema": "orca.head_envelope.v1", "id": ID,
        "name": "Creality Ender-3 V2 (stock, dal CAD della community, NON verificata)",
        "provenance": ("Ricavata in automatico da CALIBRATION/MODELLO STAMPANTE/Ender3-V2.step (CAD della community, "
                       "Autodesk, 2022) con tools/slicing/pancake/testina_v2.py: impronta per fasce di quota del "
                       "sottoassieme Sub_Assy_Hotend-X Axis (hotend MK8, carrello, carter, ventole), raster 0,5 mm "
                       "allargato di un pixel. Trave X dalla parte Extrusion_X-Axis. Riferimento: punta ugello, "
                       "+X destra, +Y retro, +Z alto, mm. Non calibrata: quote da confermare con misure reali "
                       "(nel CAD il blocco riscaldante e' 7,5 mm sopra la punta, sospetto)."),
        "calibrated": False,
        "nozzle": {"tip_flat_radius": 0.5, "allowance_radius": 0.75, "allowance_height": 0.1},
        "margin": 0.3, "lateral_margin": 0.3,
        "boxes": scatole,
    }
    os.makedirs(DEST, exist_ok=True)
    json.dump(testina, open(os.path.join(DEST, f"{ID}.json"), "w"), indent=1)
    # GLB: scatole e CAD della testa, stessi assi; glTF ha Y in alto: (X, Z, -Y)
    G = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
    colori = {"nozzle": [255, 200, 0, 160], "block": [255, 60, 60, 120], "duct": [60, 140, 255, 90],
              "altro": [120, 220, 120, 90], "gantry": [180, 180, 180, 90]}
    sc = trimesh.Scene()
    for i, b in enumerate(scatole):
        lo, hi = np.array(b["min"], float), np.array(b["max"], float)
        if b.get("infinite_x"):
            lo[0], hi[0] = -150, 150
        box = trimesh.creation.box(bounds=[lo, hi]); box.vertices = box.vertices @ G.T
        cat = next((k for k in ("nozzle", "block", "duct") if b.get(k)), "gantry" if b.get("infinite_x") else "altro")
        box.visual.face_colors = colori[cat]
        sc.add_geometry(box, node_name=f"{i:04d} {b['name']}", geom_name=f"{i:04d} {b['name']}")
    sc.export(os.path.join(DEST, f"{ID}_scatole.glb"))
    sc = trimesh.Scene()
    visti = {}
    for q in testa + trave:
        n = q["nome"]; visti[n] = visti.get(n, 0) + 1
        nn = n if visti[n] == 1 else f"{n}.{visti[n]:03d}"
        sc.add_geometry(trimesh.Trimesh(q["V"] @ G.T, q["F"], process=False), node_name=nn, geom_name=nn)
    sc.export(os.path.join(DEST, f"{ID}_testa.glb"))
    conta = {k: sum(1 for b in scatole if b.get(k)) for k in ("nozzle", "block", "duct")}
    print(f"[ok] {len(scatole)} scatole ({conta}, trave X infinita) -> {DEST}/{ID}.json")
    print(f"     ugello: altezza {ugello[:, 2].max():.1f} mm, diametro max {2 * np.abs(ugello[:, :2]).max():.1f} mm")
    for cat, m in mesh.items():
        print(f"     {cat:6s}: parte piu' bassa a {m.vertices[:, 2].min():5.2f} mm sopra la punta")


if __name__ == "__main__":
    main()
