#!/usr/bin/env python3
"""Controlli post-slicing di un G-code (Ender-3 V2):
limiti X/Y, filamento, sezione linea del primo strato, temperature, ventola, segnaposto non risolti.
Uso: check_gcode.py file.gcode"""
import sys, math
f = sys.argv[1]
x = y = z = e = 0.0; absE = True
minx = miny = 1e9; maxx = maxy = -1e9; maxz = 0
etot = 0.0; layer = None; l0_len = 0; l0_e = 0; temps = []; fans = []; ph = []
for line in open(f):
    s = line.split(';')[0].strip()
    if line.startswith(';LAYER:'): layer = int(line[7:])
    if not s: continue
    c = s.split()
    if c[0] in ('M104', 'M109', 'M140', 'M190'): temps.append((layer, s))
    if c[0] in ('M106', 'M107'): fans.append((layer, s))
    if '{' in s: ph.append(s)
    if c[0] == 'M82': absE = True
    if c[0] == 'M83': absE = False
    if c[0] == 'G92':
        for t in c[1:]:
            if t[0] == 'E': e = float(t[1:])
    if c[0] in ('G0', 'G1'):
        nx, ny, nz, ne = x, y, z, None
        for t in c[1:]:
            if t[0] == 'X': nx = float(t[1:])
            elif t[0] == 'Y': ny = float(t[1:])
            elif t[0] == 'Z': nz = float(t[1:])
            elif t[0] == 'E': ne = float(t[1:])
        if ne is not None:
            de = ne - e if absE else ne
            moved = (nx != x or ny != y)          # esclude ritrazioni/riprese ferme
            if de > 0 and layer is not None and moved:
                etot += de
                minx = min(minx, nx, x); maxx = max(maxx, nx, x); miny = min(miny, ny, y); maxy = max(maxy, ny, y)
                d = math.hypot(nx - x, ny - y)
                if layer == 0 and d > 5: l0_len += d; l0_e += de
            e = ne if absE else e
        x, y, z = nx, ny, nz; maxz = max(maxz, z)
area = math.pi * 0.875**2
print(f"estrusione dentro il pezzo X {minx:.1f}..{maxx:.1f}  Y {miny:.1f}..{maxy:.1f}  Zmax {maxz:.2f}")
print(f"filamento: {etot/1000:.1f} m  ~{etot*area/1000*1.24:.0f} g PLA")
if l0_len: print(f"sezione linea primo strato: {l0_e*area/l0_len:.4f} mm²  (0,42x1,2xaltezza strato: 0,1008 a 0,2 mm)")
print("temperature:", temps[:6], "...", temps[-3:])
print("ventola:", fans[:5], "...", fans[-2:])
print("segnaposto:", ph[:5])
