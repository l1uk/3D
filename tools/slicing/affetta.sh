#!/usr/bin/env bash
# Affetta uno o piu' STL per la Ender 3 V2 con i profili del repo e controlla il G-code.
#
# Uso (da qualsiasi cartella):
#   tools/slicing/affetta.sh pla|abs|petg pezzo.stl [altro.stl ...] [--supporti] [chiave=valore ...]
# es.:
#   tools/slicing/affetta.sh pla PULSANTE/tasto_clacson_specchiato.stl --supporti
#   tools/slicing/affetta.sh abs paletta.stl brim_width=8 infill_sparse_density=30
#
# Per ogni STL scrive accanto: NOME_PLA.gcode (o _ABS) e NOME_PLA.png (anteprima strati 0,28 e 1,0).
# Profilo: tools/slicing/profili/<materiale>.json; motore: tools/slicing/cura_slice.py.
# --supporti = supporti dal piatto solo sotto le superfici quasi orizzontali (angolo 80).
# Per pezzi con piu' mesh (es. cutting mesh) scrivere un JSON in PROGETTO/stampa/ e usare
# direttamente cura_slice.py (vedi GUIDA_AI_3D.md, sezione 4).
set -euo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PY="$REPO/.venv/bin/python"
[ $# -ge 2 ] || { sed -n '2,13p' "$0"; exit 1; }
MAT="$1"; shift
[ -f "$REPO/tools/slicing/profili/$MAT.json" ] || { echo "Materiale sconosciuto: $MAT (pla|abs|petg)"; exit 1; }

STL=(); OVR=(); SUP=0
for a in "$@"; do
  case "$a" in
    --supporti) SUP=1 ;;
    *=*) OVR+=("$a") ;;
    *) STL+=("$(realpath "$a")") ;;
  esac
done

for f in "${STL[@]}"; do
  base="${f%.*}_${MAT^^}"
  cfg="$(mktemp --suffix=.json)"
  "$PY" - "$cfg" "$REPO/tools/slicing/profili/$MAT.json" "$f" "$base.gcode" "$SUP" "${OVR[@]}" <<'PY'
import json, sys
cfg, prof, stl, out, sup, *ovr = sys.argv[1:]
g = {}
if sup == "1":
    g.update(support_enable=True, support_type="buildplate", support_angle=80)
for kv in ovr:
    k, v = kv.split("=", 1)
    try: g[k] = json.loads(v)
    except json.JSONDecodeError: g[k] = v
json.dump({"profile": prof, "global": g, "meshes": [{"file": stl}], "output": out}, open(cfg, "w"))
PY
  "$PY" "$REPO/tools/slicing/cura_slice.py" "$cfg"
  rm -f "$cfg"
  "$PY" "$REPO/tools/slicing/gcode_check.py" "$base.gcode" "$base.png" 0.28,1.0
  # controlli obbligatori (GUIDA_AI_3D.md, sezione 4): esito automatico
  "$PY" - "$base.gcode" "$REPO/tools/slicing/profili/$MAT.json" "$MAT" "${OVR[@]}" <<'PY'
import json, math, re, sys
gc, prof, mat, *ovr = sys.argv[1:]
p = json.load(open(prof))
for kv in ovr:
    k, v = kv.split("=", 1)
    try: p[k] = json.loads(v)
    except json.JSONDecodeError: p[k] = v
righe = open(gc).read().splitlines()
ko = []
cmd = [l.split(";")[0].split() for l in righe if l[:4] in ("M104", "M109", "M140", "M190", "M106")]
ugello = {float(c[1][1:]) for c in cmd if c[0] in ("M104", "M109") and len(c) > 1 and c[1][0] == "S"} - {0}
piatto = {float(c[1][1:]) for c in cmd if c[0] in ("M140", "M190") and len(c) > 1 and c[1][0] == "S"} - {0}
if ugello != {float(p["material_print_temperature"])}: ko.append(f"ugello {sorted(ugello)} invece di {p['material_print_temperature']}")
if piatto != {float(p["material_bed_temperature"])}: ko.append(f"piatto {sorted(piatto)} invece di {p['material_bed_temperature']}")
if mat == "abs" and any(c[0] == "M106" and c[1:] not in ([], ["S0"]) and c[1] != "S0" for c in cmd):
    ko.append("ventola accesa in ABS (M106 diverso da S0)")
if any("{" in l.split(";")[0] for l in righe): ko.append("segnaposto {...} rimasti nel G-code")
off = float(p.get("z_offset_materiale", 0) or 0)
g92 = [l for l in righe if l.startswith("G92 Z")]
if off and (len(g92) != 1 or abs(float(g92[0].split()[1][1:]) - (5 - off)) > 1e-3):
    ko.append(f"offset Z del materiale ({off:+.2f}) non applicato correttamente")
elif off:
    print(f"[OK] offset Z del materiale {off:+.2f} mm nello start G-code")
# sezione della linea al primo strato (pareti), attesa = line_width * fattore * layer_height_0
att = p.get("line_width", 0.42) * p.get("initial_layer_line_width_factor", 100) / 100 * p.get("layer_height_0", 0.2)
x = y = e = 0.0; rel = False; aree = []; xs = []; strato0 = False; tipo = ""
af = math.pi * (1.75 / 2) ** 2          # filamento REALE caricato (non quello del profilo)
for l in righe:
    if l.startswith(";LAYER:"): strato0 = l == ";LAYER:0"
    if l.startswith(";TYPE:"): tipo = l[6:]
    c = l.split(";")[0].split()
    if not c: continue
    if c[0] == "M83": rel = True
    if c[0] == "M82": rel = False
    if c[0] == "G92":
        for w in c[1:]:
            if w[0] == "E": e = float(w[1:])
    if c[0] in ("G0", "G1"):
        v = {w[0]: float(w[1:]) for w in c[1:] if re.match(r"[XYZE]-?[\d.]", w)}
        nx, ny = v.get("X", x), v.get("Y", y)
        if "E" in v:
            de = v["E"] if rel else v["E"] - e
            e = e + de if rel else v["E"]
            L = math.hypot(nx - x, ny - y)
            if de > 0 and L > 0.5 and strato0 and tipo.startswith("WALL"): aree.append(de * af / L)
            if de > 0 and nx > 1.0: xs.append(nx)      # x <= 1: linee di spurgo
        x, y = nx, ny
if aree:
    a = sorted(aree)[len(aree) // 2]
    stato = "OK" if abs(a / att - 1) < 0.15 else "ATTENZIONE"
    print(f"[{stato}] sezione linea primo strato {a:.3f} mm2 (attesa {att:.3f})")
    if stato != "OK": ko.append("sezione del primo strato fuori tolleranza (diametro filamento?)")
if xs and (min(xs) < 3 or max(xs) > 217): ko.append(f"pezzo/brim fuori da X 3..217 ({min(xs):.1f}..{max(xs):.1f})")
print("[OK] controlli superati" if not ko else "[ATTENZIONE] " + "; ".join(ko))
print("     guarda comunque l'anteprima:", gc[:-6] + ".png")
PY
done
