#!/usr/bin/env python3
"""Compone i render grezzi di Blender in tavole da controllare: per ogni vista, CAD a sinistra e CAD +
scatole a destra, con titolo, frecce degli assi della stampante e barra di scala.
Uso: .venv/bin/python tools/slicing/pancake/testina_tavole.py tools/slicing/pancake/testina/render
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

D = sys.argv[1]
G = os.path.join(D, "grezzi")
meta = json.load(open(os.path.join(G, "viste.json")))
TITOLI = {"davanti": "Da davanti (dal lato del display), testa intera",
          "lato_destro": "Dal lato destro, testa intera",
          "iso": "Vista d'insieme",
          "da_sotto": "Da sotto (come la vede il pezzo dal piatto)",
          "zoom_davanti": "Zoom sulla punta, da davanti",
          "zoom_lato": "Zoom sulla punta, dal lato destro"}
NOMI = {"X": "X+ destra", "Y": "Y+ retro", "Z": "Z+ alto"}
COL = {"X": (220, 40, 40), "Y": (40, 160, 40), "Z": (40, 80, 230)}
try:
    F = ImageFont.truetype("DejaVuSans.ttf", 26); FB = ImageFont.truetype("DejaVuSans-Bold.ttf", 30)
except OSError:
    F = FB = ImageFont.load_default()
for nome, m in meta.items():
    a = Image.open(os.path.join(G, f"{nome}_cad.png")).convert("RGB")
    b = Image.open(os.path.join(G, f"{nome}_scatole.png")).convert("RGB")
    w, h = a.size
    t = Image.new("RGB", (2 * w + 20, h + 70), "white")
    t.paste(a, (0, 70)); t.paste(b, (w + 20, 70))
    d = ImageDraw.Draw(t)
    d.text((10, 8), TITOLI.get(nome, nome), fill="black", font=FB)
    d.text((10, 42), "solo CAD", fill=(80, 80, 80), font=F)
    d.text((w + 30, 42), "CAD + scatole (giallo ugello, rosso blocco, blu carter/ventole, verde carrello, grigio trave X)",
           fill=(80, 80, 80), font=F)
    mmpx = w / m["larghezza_mm"]
    for ox in (0, w + 20):
        px = lambda uv: (ox + uv[0] * w, 70 + (1 - uv[1]) * h)
        p0 = px(m["punta"])
        d.ellipse([p0[0] - 6, p0[1] - 6, p0[0] + 6, p0[1] + 6], outline="black", width=3)
        # frecce degli assi in un angolo, nella direzione in cui gli assi appaiono in questa vista
        base = (ox + 130, 70 + h - 110)
        for k, uv in m["assi"].items():
            dx, dy = uv[0] - m["punta"][0], -(uv[1] - m["punta"][1])
            n = (dx * dx + dy * dy) ** 0.5
            if n * w < 2:                       # asse perpendicolare alla vista: scritto in alto
                d.text((ox + 10, 78), f"{NOMI[k]}: perpendicolare a questa vista", fill=COL[k], font=F); continue
            fine = (base[0] + dx / n * 70, base[1] + dy / n * 70)
            d.line([base, fine], fill=COL[k], width=5)
            d.text((fine[0] + 4, fine[1] - 14), NOMI[k], fill=COL[k], font=F)
        x1 = ox + w - 40; y1 = 70 + h - 40
        d.line([(x1 - 10 * mmpx, y1), (x1, y1)], fill="black", width=6)
        d.text((x1 - 10 * mmpx, y1 - 36), "10 mm", fill="black", font=F)
    t.save(os.path.join(D, f"{nome}.png"))
    print("tavola:", os.path.join(D, f"{nome}.png"))
