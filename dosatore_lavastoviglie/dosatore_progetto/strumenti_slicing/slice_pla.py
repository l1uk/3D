#!/usr/bin/env python3
"""Slicing con CuraEngine 5.12 (Ender-3 V2) risolvendo le formule "value" delle definizioni.
Uso: slice_pla.py modello.stl uscita.gcode [--veloce] [--strato28] [chiave=valore ...]
Il modello deve essere già posizionato in coordinate del piatto (0..220) con z min = 0.
"""
import json, math, os, subprocess, sys, re

ROOT = "/home/claude/cura_dl/squashfs-root"
RES = f"{ROOT}/share/cura/resources"

def load(path):
    return json.load(open(path))

def flatten(settings, out):
    for k, v in settings.items():
        if v.get("type") != "category":
            out[k] = dict(v)
        if "children" in v:
            flatten(v["children"], out)

defs = {}
flatten(load(f"{RES}/definitions/fdmprinter.def.json")["settings"], defs)
flatten(load(f"{RES}/definitions/fdmextruder.def.json")["settings"], defs)
for f in ["definitions/creality_base.def.json", "definitions/creality_ender3.def.json",
          "extruders/creality_base_extruder_0.def.json"]:
    for k, v in load(f"{RES}/{f}").get("overrides", {}).items():
        d = defs.setdefault(k, {})
        if "default_value" in v and "value" not in v:
            d.pop("value", None)
        d.update(v)

# ---------------- profilo PLA di Les (Ender-3 V2) ----------------
user = {
    "machine_width": 220, "machine_depth": 220, "machine_height": 250,
    "machine_disallowed_areas": [],
    "material_diameter": 1.75,
    "layer_height": 0.2, "layer_height_0": 0.2,
    "line_width": 0.42, "initial_layer_line_width_factor": 120,
    "wall_line_count": 3, "top_layers": 5, "bottom_layers": 4,
    "infill_sparse_density": 15, "infill_pattern": "gyroid",
    "material_print_temperature": 215, "material_print_temperature_layer_0": 215,
    "material_initial_print_temperature": 215, "material_final_print_temperature": 215,
    "material_bed_temperature": 60, "material_bed_temperature_layer_0": 60,
    "cool_fan_enabled": True, "cool_fan_speed": 100, "cool_fan_speed_min": 100,
    "cool_fan_speed_max": 100, "cool_fan_full_layer": 3, "cool_min_layer_time": 8,
    "speed_print": 50, "speed_wall_0": 30, "speed_wall_x": 45, "speed_infill": 60,
    "speed_topbottom": 40, "speed_layer_0": 20, "speed_travel": 150, "speed_travel_layer_0": 100,
    "retraction_enable": True, "retraction_amount": 5, "retraction_speed": 45,
    "retraction_combing": "noskin",
    "adhesion_type": "brim", "brim_width": 8, "brim_line_count": 19,
    "support_enable": False,
    "z_seam_type": "sharpest_corner",
    "bridge_settings_enabled": True,
    # --- aggiornamenti 20-21/11 dai test ---
    "material_print_temperature": 210, "material_print_temperature_layer_0": 215,
    "material_initial_print_temperature": 210, "material_final_print_temperature": 210,
    "retraction_amount": 6, "retraction_speed": 45,
    "retraction_combing_max_distance": 10, "wall_0_wipe_dist": 0.2,
    # ponti: variante "C" del test di calibrazione
    "bridge_fan_speed": 100, "bridge_fan_speed_2": 100, "bridge_fan_speed_3": 100,
    "bridge_wall_speed": 35, "bridge_skin_speed": 35,
    "bridge_wall_material_flow": 100, "bridge_skin_material_flow": 100,
}
# profilo veloce (test velocità x temperatura 20/11): pareti ok fino a 130 mm/s, superfici piene peggiorano oltre ~70
VELOCE = {"speed_print": 80, "speed_wall_0": 45, "speed_wall_x": 80, "speed_infill": 110,
          "speed_topbottom": 60, "speed_travel": 180, "speed_layer_0": 25, "infill_pattern": "grid",
          "material_print_temperature": 215, "material_print_temperature_layer_0": 215,
          "material_initial_print_temperature": 215, "material_final_print_temperature": 215}
extra = sys.argv[3:]
if "--veloce" in extra: user.update(VELOCE)
if "--strato28" in extra: user.update({"layer_height": 0.28, "layer_height_0": 0.28})
for a in [a for a in extra if not a.startswith("--")]:
    k, v = a.split("=", 1)
    try: v = json.loads(v)
    except Exception: pass
    user[k] = v

cache = {}
def get(key):
    if key in cache: return cache[key]
    if key in user:
        val = user[key]
    else:
        d = defs.get(key)
        if d is None: raise KeyError(key)
        if "value" in d:
            v = d["value"]
            val = ev(v) if isinstance(v, str) else v
        else:
            val = d.get("default_value")
    cache[key] = val
    return val

class Ctx(dict):
    def __missing__(self, k):
        return get(k)

funcs = dict(math=math, max=max, min=min, round=round, sum=sum, len=len, any=any, all=all,
             map=map, int=int, float=float, str=str, abs=abs, list=list, tuple=tuple, sorted=sorted,
             extruderValue=lambda e, k: get(k), extruderValues=lambda k: [get(k)],
             resolveOrValue=get, defaultExtruderPosition=lambda: 0,
             anyExtruderWithMaterial=lambda k: 0, anyExtruderNrWithOrDefault=lambda k: 0,
             valueFromContainer=lambda k, i=0: get(k),
             extruderValueFromContainer=lambda e, k, i=0: get(k),
             True_=True)

def ev(expr):
    return eval(expr, {"__builtins__": {}}, Ctx(funcs))

def fmt(v):
    if isinstance(v, bool): return "true" if v else "false"
    if isinstance(v, (list, dict)): return json.dumps(v)
    return str(v)

vals = {}
for k in defs:
    try:
        vals[k] = get(k)
    except Exception as e:
        pass

def expand(g):
    return re.sub(r"\{(\w+)\}", lambda m: fmt(vals[m.group(1)]) if m.group(1) in vals else m.group(0), g)
for g in ("machine_start_gcode", "machine_end_gcode"):
    vals[g] = expand(vals[g])

args = []
for k, v in vals.items():
    if v is None: continue
    args += ["-s", f"{k}={fmt(v)}"]

cmd = ["/lib64/ld-linux-x86-64.so.2", f"{ROOT}/CuraEngine", "slice", "-j",
       f"{RES}/definitions/fdmprinter.def.json"] + args + ["-e0"] + args + \
      ["-l", sys.argv[1], "-o", sys.argv[2]]
env = dict(os.environ, LD_LIBRARY_PATH=ROOT)
r = subprocess.run(cmd, env=env, capture_output=True, text=True)
print(r.stderr[-1500:])
print("exit", r.returncode)
