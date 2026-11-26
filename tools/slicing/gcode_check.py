"""Controlli e anteprima strati di un G-code Cura.
Uso: .venv/bin/python tools/slicing/gcode_check.py file.gcode out.png z1,z2,...  [xmin,xmax,ymin,ymax]
(serve matplotlib: usare il Python del venv, non python3 di sistema)
"""
import sys, re, math, collections
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

path, png, zs = sys.argv[1], sys.argv[2], [float(z) for z in sys.argv[3].split(",")]
win = [float(v) for v in sys.argv[4].split(",")] if len(sys.argv) > 4 else None
x = y = z = e = 0.0; rel_e = False; typ = "?"; fil_d = 1.75
segs = collections.defaultdict(list)   # z -> [(x0,y0,x1,y1,type,area)]
temps, beds, fans = set(), set(), []
xs, ys = [], []; total_e = 0.0; lh = 0.2
for line in open(path):
    if line.startswith(";TYPE:"): typ = line[6:].strip()
    if line.startswith(";LAYER_COUNT"): pass
    c = line.split(";")[0].split()
    if not c: continue
    g = c[0]; p = {w[0]: float(w[1:]) for w in c[1:] if len(w) > 1 and re.match(r"[A-Z]-?[\d.]", w)}
    if g in ("M104", "M109") and "S" in p: temps.add(p["S"])
    if g in ("M140", "M190") and "S" in p: beds.add(p["S"])
    if g == "M106": fans.append(p.get("S", 255))
    if g == "M83": rel_e = True
    if g == "M82": rel_e = False
    if g == "G92" and "E" in p: e = p["E"]
    if g in ("G0", "G1"):
        nx, ny, nz = p.get("X", x), p.get("Y", y), p.get("Z", z)
        if "E" in p:
            de = p["E"] if rel_e else p["E"] - e
            e = e + de if rel_e else p["E"]
            L = math.hypot(nx - x, ny - y)
            if de > 0 and L > 0:
                total_e += de
                area = de * math.pi * (fil_d / 2) ** 2 / L
                segs[round(nz, 2)].append((x, y, nx, ny, typ, area))
                xs += [nx]; ys += [ny]
        x, y, z = nx, ny, nz

print("ugello:", sorted(temps), " piatto:", sorted(beds), " M106:", sorted(set(fans)))
print(f"X {min(xs):.1f}-{max(xs):.1f}  Y {min(ys):.1f}-{max(ys):.1f}  strati: {len(segs)}")
vol = total_e * math.pi * (fil_d / 2) ** 2
print(f"filamento: {total_e/1000:.2f} m  ~{vol/1000*1.24:.1f} g in PLA / ~{vol/1000*1.04:.1f} g in ABS / ~{vol/1000*1.27:.1f} g in PETG")
for zz in sorted(segs)[:3]:
    a = sorted(s[5] for s in segs[zz] if s[4] in ("WALL-OUTER", "WALL-INNER"))
    if a: print(f"z={zz}: sezione linea parete mediana {a[len(a)//2]:.3f} mm2")

col = {"WALL-OUTER": "red", "WALL-INNER": "green", "SKIN": "gold", "FILL": "blue", "SKIRT": "gray"}
n = len(zs); fig, axs = plt.subplots(1, n, figsize=(6 * n, 5.5))
axs = [axs] if n == 1 else axs
for ax, zq in zip(axs, zs):
    zz = min(segs, key=lambda k: abs(k - zq))
    for x0, y0, x1, y1, t, a in segs[zz]:
        ax.plot([x0, x1], [y0, y1], color=col.get(t, "purple"), lw=0.6)
    ax.set_title(f"strato z={zz}"); ax.set_aspect("equal")
    if win: ax.set_xlim(win[0], win[1]); ax.set_ylim(win[2], win[3])
plt.tight_layout(); plt.savefig(png, dpi=80)
