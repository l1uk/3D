#!/usr/bin/env python3
"""Slicing con CuraEngine 5.12 da riga di comando, con le formule dei profili Cura calcolate.

Uso (dalla radice del repo, col Python del venv: serve trimesh per la centratura):
  .venv/bin/python tools/slicing/cura_slice.py PROGETTO/stampa/pezzo.json
Scorciatoia per un singolo STL: tools/slicing/affetta.sh pla|abs|petg pezzo.stl [chiave=valore ...]

Configurazione JSON (i percorsi relativi sono rispetto al file JSON):
{
  "profile": "profili/pla.json",          # impostazioni di base (stampante + materiale)
  "global":  { "chiave": valore },        # override per questo pezzo
  "meshes":  [ {"file": "pezzo.stl", "settings": {...}} ],   # settings = impostazioni per mesh (es. cutting_mesh)
  "center":  true,                        # (default true) centra TUTTE le mesh insieme sull'origine
  (nel profilo o in "global") "z_offset_materiale": 0.04   # mm in più rispetto all'offset del firmware
  "output":  "pezzo.gcode"
}
Percorsi di CuraEngine (in ordine): campo "engine"/"resources" nel JSON, variabili d'ambiente
CURAENGINE e CURA_RESOURCES, poi i default di questa macchina:
  motore:  ~/.local/bin/curaengine   (script che avvia ~/.local/opt/curaengine/CuraEngine col loader di sistema e
           le librerie estratte dall'AppImage: il binario lanciato direttamente NON parte)
  risorse: ~/.local/opt/curaengine/resources   (definitions/, extruders/)
"""
import json, math, os, subprocess, sys, tempfile

cfg_path = os.path.abspath(sys.argv[1])
base = os.path.dirname(cfg_path)
cfg = json.load(open(cfg_path))
rel = lambda p: p if os.path.isabs(p) else os.path.normpath(os.path.join(base, p))

def merge_profile(c, where):
    if "profile" not in c:
        return c
    pp = c["profile"] if os.path.isabs(c["profile"]) else os.path.normpath(os.path.join(where, c["profile"]))
    if not os.path.exists(pp):   # profili cercati anche accanto a questo script
        pp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "profili", os.path.basename(c["profile"]))
    prof = json.load(open(pp))
    c["global"] = {**prof, **c.get("global", {})}
    return c
cfg = merge_profile(cfg, base)

home = os.path.expanduser("~")
ENGINE = cfg.get("engine") or os.environ.get("CURAENGINE") or f"{home}/.local/bin/curaengine"
RES = cfg.get("resources") or os.environ.get("CURA_RESOURCES") or f"{home}/.local/opt/curaengine/resources"
for _p, _cosa in ((ENGINE, "motore (CURAENGINE)"), (f"{RES}/definitions", "risorse (CURA_RESOURCES)")):
    if not os.path.exists(_p):
        sys.exit(f"CuraEngine: {_cosa} non trovato in {_p}. Vedi GUIDA_AI_3D.md, sezione 'Installazione da zero'.")
MACHINE = cfg.get("machine", "creality_ender3")            # in Cura 5.12 NON esiste creality_ender3v2
EXTRUDER = cfg.get("extruder", "creality_base_extruder_0")

def load_def(path):
    d = json.load(open(path))
    chain = []
    if "inherits" in d:
        sub = "definitions" if os.path.exists(f"{RES}/definitions/{d['inherits']}.def.json") else "extruders"
        chain = load_def(f"{RES}/{sub}/{d['inherits']}.def.json")
    return chain + [d]

SETTINGS = {}
def walk(tree):
    for k, s in tree.items():
        if "type" in s and s["type"] != "category":
            SETTINGS[k] = {f: s[f] for f in ("default_value", "value", "type") if f in s}
            SETTINGS[k]["per_mesh"] = s.get("settable_per_mesh", True)
        if "children" in s:
            walk(s["children"])

chain = load_def(f"{RES}/definitions/{MACHINE}.def.json") + load_def(f"{RES}/extruders/{EXTRUDER}.def.json")
for d in chain:
    if "settings" in d:
        walk(d["settings"])
for d in chain:
    for k, o in d.get("overrides", {}).items():
        SETTINGS.setdefault(k, {"type": "str"})
        if "value" in o:
            SETTINGS[k]["value"] = o["value"]
        if "default_value" in o:
            SETTINGS[k]["default_value"] = o["default_value"]
            if "value" not in o:
                SETTINGS[k].pop("value", None)

def resolve(user):
    """Calcola tutte le impostazioni: valori utente fissi, il resto dalle formule 'value' dei profili."""
    cache, stack, err = {}, set(), {}
    def get(k):
        if k in cache: return cache[k]
        if k in user:
            cache[k] = user[k]; return user[k]
        s = SETTINGS[k]
        v = s.get("default_value")
        if "value" in s and k not in stack:
            stack.add(k)
            try:
                v = eval(str(s["value"]), {"__builtins__": __builtins__}, Env())
            except Exception as e:
                err[k] = repr(e)
            stack.discard(k)
        cache[k] = v
        return v
    fns = {"math": math, "extruderValue": lambda e, k: get(k), "extruderValues": lambda k: [get(k)],
           "resolveOrValue": lambda k: get(k), "defaultExtruderPosition": lambda: "0",
           "anyExtruderWithMaterial": lambda *a: "0", "anyExtruderNrWithOrDefault": lambda *a: "0",
           "valueFromContainer": lambda *a: get(a[-1]) if a else None,
           "extruderValueFromContainer": lambda e, k, *a: get(k)}
    class Env(dict):
        def __missing__(self, k):
            return fns[k] if k in fns else get(k)
    return {k: get(k) for k in SETTINGS}, err

def fmt(v):
    if isinstance(v, bool): return "true" if v else "false"
    if isinstance(v, (list, dict)): return json.dumps(v)
    return str(v)

glob, err = resolve(cfg["global"])
if err:
    print(f"[avviso] {len(err)} formule non calcolate (uso default_value): {', '.join(list(err)[:10])}")

# centratura: CuraEngine CLI considera l'origine delle mesh = centro del piatto
meshes = [dict(m, file=rel(m["file"])) for m in cfg["meshes"]]
if cfg.get("center", True):
    import trimesh, numpy as np
    loaded = [trimesh.load(m["file"]) for m in meshes]
    b = np.vstack([t.bounds for t in loaded])
    off = -np.array([(b[:, 0].min() + b[:, 0].max()) / 2, (b[:, 1].min() + b[:, 1].max()) / 2, b[:, 2].min()])
    tmp = tempfile.mkdtemp(prefix="slice_")
    for m, t in zip(meshes, loaded):
        t.apply_translation(off)
        m["file"] = os.path.join(tmp, os.path.basename(m["file"]))
        t.export(m["file"])

cmd = [ENGINE, "slice", "-j", f"{RES}/definitions/fdmprinter.def.json"]
for scope in ("global", "extruder"):           # stesse impostazioni a livello globale E di estrusore (-e0)
    if scope == "extruder":
        cmd += ["-e0"]
    for k, v in glob.items():
        cmd += ["-s", f"{k}={fmt(v)}"]
for m in meshes:
    cmd += ["-l", m["file"]]
    if m.get("settings"):
        res, _ = resolve({**cfg["global"], **m["settings"]})
        own = {k: v for k, v in res.items() if SETTINGS[k].get("per_mesh", True) and v != glob[k]}
        own.update(m["settings"])
        for k, v in own.items():
            cmd += ["-s", f"{k}={fmt(v)}"]
out = rel(cfg["output"])
cmd += ["-o", out]

env = dict(os.environ, CURA_ENGINE_SEARCH_PATH=f"{RES}/definitions:{RES}/extruders")
r = subprocess.run(cmd, env=env, capture_output=True, text=True)
if r.returncode != 0:
    print(r.stderr[-3000:]); sys.exit(r.returncode)

g = open(out).read()
# Offset Z del MATERIALE (es. PETG meno schiacciato del PLA) senza toccare il firmware:
# dopo il primo G28 si sale a Z5 e con G92 si dichiara Z = 5 - off. Da lì ogni quota comandata
# risulta fisicamente più alta di "off" mm (anche le linee di spurgo). Vale fino al prossimo G28
# (nessuna modifica permanente: niente M206/M851/M500). off > 0 = ugello più lontano dal piatto.
off = float(cfg["global"].get("z_offset_materiale", 0) or 0)
if off:
    assert -0.3 <= off <= 0.3, f"z_offset_materiale {off} fuori da ±0,3 mm: controlla il valore"
    righe = g.split("\n")
    i = next(n for n, l in enumerate(righe) if l.split(";")[0].strip().startswith("G28"))
    righe[i + 1:i + 1] = [f"G1 Z5 F600 ; z_offset_materiale {off:+.2f} mm (dal profilo, non dal firmware)",
                          f"G92 Z{5 - off:.3f} ; da qui ogni Z comandata e' {off:+.2f} mm piu' in alto"]
    g = "\n".join(righe)
# Filo ritirato nello start G-code (es. "G1 E28" dopo lo spurgo a E30, poi G92 E0): Cura non lo sa e al
# primo punto ripristina solo la sua ritrazione, quindi i primi ~2 mm di filo del primo strato non uscivano
# (la prima linea veniva "disegnata" a vuoto). Si somma quanto è rimasto ritirato a ogni G92 E0 dello
# start G-code e, dopo l'ultimo G92 prima del primo strato, si dichiara E negativo: così il ripristino di
# Cura al primo punto rimette anche quei mm.
righe = g.split("\n")
fine = next(n for n, l in enumerate(righe) if l.startswith(";LAYER:0"))
e = emax = ritirato = 0.0
ultimo_g92 = None
for n in range(fine):
    cmd = righe[n].split(";")[0].split()
    if not cmd:
        continue
    if cmd[0] == "G92" and any(c.startswith("E") for c in cmd):
        ritirato += max(emax - e, 0.0)
        e = emax = float(next(c for c in cmd if c.startswith("E"))[1:])
        ultimo_g92 = n
    elif cmd[0] in ("G0", "G1"):
        for c in cmd[1:]:
            if c.startswith("E"):
                e = float(c[1:]); emax = max(emax, e)
if ritirato > 0.01 and ultimo_g92 is not None:
    assert ritirato <= 5, f"filo ritirato nello start G-code {ritirato:.2f} mm: troppo, controlla lo start G-code"
    righe.insert(ultimo_g92 + 1, f"G92 E-{ritirato:.2f} ; filo ritirato nello start G-code: il primo ripristino di Cura lo rimette")
    g = "\n".join(righe)
for a, b2 in {"{machine_depth}": str(glob["machine_depth"]), "{machine_width}": str(glob["machine_width"]),
              **cfg.get("replace_in_gcode", {})}.items():
    g = g.replace(a, b2)
open(out, "w").write(g)
el = [l for l in g.splitlines()[-400:] if l.startswith(";TIME_ELAPSED:")]
print(f"[ok] {out}")
if el:
    s = float(el[-1].split(":")[1]); print(f"     tempo stimato {int(s // 3600)} h {int(s % 3600 // 60)} min")
if "{" in g:
    print("[ATTENZIONE] nel G-code ci sono ancora segnaposto {…} non risolti")
