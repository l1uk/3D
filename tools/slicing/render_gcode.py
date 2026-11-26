# Anteprima 3D di un G-code (percorsi colorati per tipo).
# Uso: .venv/bin/python tools/slicing/render_gcode.py file.gcode out.png   (serve matplotlib: Python del venv)
import sys, re, math, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Line3DCollection
path, png = sys.argv[1], sys.argv[2]
x=y=z=e=0.0; typ=""; segs=[]; zs=[]
for line in open(path):
    if line.startswith(";TYPE:"): typ=line[6:].strip()
    if not line.startswith("G1"): 
        if line.startswith("G0"):
            for w in line.split(";")[0].split()[1:]:
                if w[0]=="X": x=float(w[1:])
                elif w[0]=="Y": y=float(w[1:])
                elif w[0]=="Z": z=float(w[1:])
        if line.startswith("G92"): e=0.0
        continue
    p={w[0]:float(w[1:]) for w in line.split(";")[0].split()[1:]}
    nx,ny,nz=p.get("X",x),p.get("Y",y),p.get("Z",z)
    if "E" in p:
        if p["E"]>e and (nx!=x or ny!=y) and typ not in ("SKIRT","") : segs.append(((x,y,z),(nx,ny,nz)))
        e=p["E"]
    x,y,z=nx,ny,nz
S=np.array(segs); print(len(S))
zc=S[:,:,2].mean(1); col=plt.cm.copper(0.25+0.6*zc/zc.max())
fig=plt.figure(figsize=(16,8))
for i,(el,az) in enumerate([(35,-60),(28,150)]):
    ax=fig.add_subplot(1,2,i+1,projection="3d")
    ax.add_collection(Line3DCollection(S,colors=col,linewidths=0.35))
    ax.set_xlim(20,200); ax.set_ylim(20,200); ax.set_zlim(0,90); ax.set_box_aspect((180,180,90))
    ax.view_init(el,az); ax.set_axis_off()
plt.tight_layout(); plt.savefig(png,dpi=110,facecolor="white")
