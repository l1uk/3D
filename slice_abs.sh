#!/usr/bin/env bash
# Slicing ABS per la Creality Ender 3 V2 con CuraEngine 5.12 (profilo provato sulla paletta SCOOP).
#
# Uso:
#   ./slice_abs.sh pezzo.stl [altro.stl ...]          -> pezzo.gcode accanto a ogni STL
#   ./slice_abs.sh pezzo.stl brim_width=6 speed_print=40   (chiave=valore: sovrascrive il profilo)
#
# Profilo: layer 0.2, 3 pareti, 4 strati sopra/sotto, grid 20% (distanza linee 4),
# ugello 245, piatto 100, ventola spenta (anche sui ponti), brim 13, niente supporti,
# velocita' 50 (pareti 25, primo strato 20), retrazione 5 mm a 45 mm/s, pezzo centrato su 220x220.
#
# Correzioni gia' incluse (non rifarle):
#  - start G-code preso dalla configurazione di Cura (spurgo + ritiro + wipe personalizzati);
#  - end G-code con Y220 al posto del segnaposto {machine_depth} (da CLI non viene sostituito);
#  - bridge_fan_speed=0, altrimenti la ventola parte sui ponti anche con cool_fan_enabled=false;
#  - diametro filamento 1.75 passato all'estrusore (in tools/slice_stima.py): senza, il motore
#    usa 2.85 e sotto-estrude al 38%. Lo script controlla la sezione estrusa del primo strato.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[ $# -ge 1 ] || { sed -n '2,8p' "$0"; exit 1; }

exec "$ROOT/.venv/bin/python" - "$ROOT" "$@" <<'PY'
import configparser, glob, math, os, re, sys
from collections import Counter
from pathlib import Path

root, argomenti = sys.argv[1], sys.argv[2:]
sys.path.insert(0, os.path.join(root, "tools"))
import slice_stima as s

DENSITA_ABS = 1.04
END = """G91 ;Relative positioning
G1 E-2 F2700 ;Retract a bit
G1 E-2 Z0.2 F2400 ;Retract and raise Z
G1 X5 Y5 F3000 ;Wipe out
G1 Z10 ;Raise Z more
G90 ;Absolute positioning

G1 X0 Y220 ;Present print
M106 S0 ;Turn-off fan
M104 S0 ;Turn-off hotend
M140 S0 ;Turn-off bed

M84 X Y E ;Disable all steppers but Z
"""

profilo = dict(
    layer_height=0.2, layer_height_0=0.2, wall_line_count=3,
    top_layers=4, bottom_layers=4, initial_bottom_layers=4,
    infill_pattern="grid", infill_sparse_density=20, infill_line_distance=4,
    material_print_temperature=245, material_print_temperature_layer_0=245,
    material_initial_print_temperature=245, material_final_print_temperature=245,
    material_bed_temperature=100, material_bed_temperature_layer_0=100,
    cool_fan_enabled=False, cool_fan_speed=0, cool_fan_speed_min=0, cool_fan_speed_max=0,
    cool_fan_speed_0=0, bridge_fan_speed=0, bridge_fan_speed_2=0, bridge_fan_speed_3=0,
    support_fan_enable=False,
    adhesion_type="brim", brim_width=13, support_enable=False,
    speed_print=50, speed_wall_0=25,
    retraction_enable=True, retraction_amount=5, retraction_speed=45,
    retraction_retract_speed=45, retraction_prime_speed=45,
    center_object=True, mesh_position_x=0, mesh_position_y=0,
    machine_end_gcode=END,
)

# Start G-code personalizzato dalla configurazione di Cura (se manca resta quello della definizione)
cfg = glob.glob(os.path.expanduser(
    "~/.local/share/cura/*/definition_changes/Creality*Ender-3*_settings.inst.cfg"))
if cfg:
    cp = configparser.RawConfigParser()
    cp.read(sorted(cfg)[-1])
    start = cp.get("values", "machine_start_gcode", fallback=None)
    if start:
        profilo["machine_start_gcode"] = "\n".join(l.strip() for l in start.splitlines())
if "machine_start_gcode" not in profilo:
    print("ATTENZIONE: start G-code di Cura non trovato, uso quello standard Ender 3")

stl = [a for a in argomenti if "=" not in a]
profilo.update(s.leggi_extra([a for a in argomenti if "=" in a]))
if not stl:
    sys.exit("nessun file STL indicato")
impost = s.impostazioni_complete(profilo)
attesa = impost["line_width"] * impost["layer_height_0"]      # sezione linea primo strato, mm2
area_filo = math.pi * (impost["material_diameter"] / 2) ** 2


def controlla(gcode):
    """Controlli sul G-code: temperature, ventola, coordinate, segnaposto, sezione estrusa."""
    righe = Path(gcode).read_text(errors="ignore").splitlines()
    problemi = []
    cmd = Counter(l.split(";")[0].strip() for l in righe if l.startswith(("M104", "M109", "M140", "M190", "M106")))
    tu, tp = int(impost["material_print_temperature"]), int(impost["material_bed_temperature"])
    for c in (f"M104 S{tu}", f"M109 S{tu}", f"M140 S{tp}", f"M190 S{tp}"):
        if c not in cmd:
            problemi.append(f"manca {c}")
    altri = [c for c in cmd if c[:4] in ("M104", "M109", "M140", "M190") and not c.endswith((f"S{tu}", f"S{tp}", "S0"))]
    if altri:
        problemi.append(f"temperature inattese: {altri}")
    if not impost["cool_fan_enabled"] and any(c.startswith("M106") and c != "M106 S0" for c in cmd):
        problemi.append("ventola attiva (M106)")
    if any("{" in l.split(";")[0] for l in righe):
        problemi.append("segnaposto {...} non risolto")
    xs, ys, lung, estr = [], [], 0.0, 0.0
    x = y = None
    e = 0.0
    strato0 = False
    for l in righe:
        if l.startswith(";LAYER:"):
            strato0 = l == ";LAYER:0"
        c = l.split(";")[0]
        if c.startswith("G92"):
            m = re.search(r"E(-?[\d.]+)", c)
            e = float(m.group(1)) if m else e
        if not c.startswith(("G0 ", "G1 ")):
            continue
        d = {k[0]: float(k[1:]) for k in c.split()[1:] if k[0] in "XYE"}
        nx, ny = d.get("X", x), d.get("Y", y)
        if "X" in d: xs.append(d["X"])
        if "Y" in d: ys.append(d["Y"])
        if "E" in d:
            if strato0 and x is not None and (nx, ny) != (x, y) and d["E"] > e:
                lung += math.hypot(nx - x, ny - y)
                estr += d["E"] - e
            e = d["E"]
        x, y = nx, ny
    if min(xs) < 0 or min(ys) < 0 or max(xs) > impost["machine_width"] or max(ys) > impost["machine_depth"]:
        problemi.append(f"coordinate fuori piatto: X {min(xs)}..{max(xs)} Y {min(ys)}..{max(ys)}")
    sezione = estr * area_filo / lung if lung else 0
    if not 0.85 * attesa <= sezione <= 1.6 * attesa:
        problemi.append(f"estrusione primo strato {sezione:.3f} mm2, attesa circa {attesa:.3f}")
    return problemi, sezione


errore = False
for f in stl:
    f = Path(f).resolve()
    out = f.with_suffix(".gcode")
    try:
        r = s.affetta(f, impost, str(out), DENSITA_ABS)
    except Exception as ex:
        print(f"{f.name}: ERRORE {ex}")
        errore = True
        continue
    problemi, sezione = controlla(out)
    print(f"{out}: {r['tempo']}, {r['filamento_m']} m = {r['filamento_g']} g, {r['layer']} layer, "
          f"primo strato {sezione:.3f} mm2")
    for p in problemi:
        print(f"  PROBLEMA: {p}")
        errore = True
    if not problemi:
        print("  controlli ok: temperature, ventola, coordinate, estrusione")
sys.exit(1 if errore else 0)
PY
