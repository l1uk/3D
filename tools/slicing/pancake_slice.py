#!/usr/bin/env python3
"""Slicing con PancakeSlicer (OrcaSlicer + non planare) via API HTTP, senza interfaccia web. SPERIMENTALE.

Uso (dalla radice del repo, col Python del venv):
  .venv/bin/python tools/slicing/pancake_slice.py pla|abs pezzo.stl [altro.stl ...] [--supporti]
        [--modo off|nonplanar_top|...] [--out FILE.gcode] [chiave=valore ...]
es.:
  .venv/bin/python tools/slicing/pancake_slice.py pla PULSANTE/tasto_clacson_specchiato.stl --supporti
  .venv/bin/python tools/slicing/pancake_slice.py pla pezzo.stl --modo nonplanar_top nonplanar_curved_max_angle=20

Per ogni STL scrive accanto NOME_PLA_pancake.gcode (o _ABS) e NOME_PLA_pancake.png (anteprima strati
0,28 e 1,0), poi fa gli stessi controlli di affetta.sh e stampa [OK] / [ATTENZIONE].
- Container: tools/slicing/pancake/docker-compose.yml (vedi tools/slicing/pancake/README.md).
- Token: variabile PANCAKE_TOKEN, altrimenti letta da tools/slicing/pancake/.env.
- Indirizzo: variabile PANCAKE_URL (default http://127.0.0.1:6868).
- Valori di stampa: tradotti da tools/slicing/profili/<materiale>.json (chiavi Cura) in chiavi Orca
  (tabella CURA_A_ORCA qui sotto). Gli override chiave=valore sono chiavi ORCA (es. nozzle_temperature=205,
  sparse_infill_density=30%); le temperature si possono dare anche con le chiavi Cura del profilo.
- --modo: nonplanar_mode di Orca. Default "off" (strati piatti). "nonplanar_top" = curved tops.
  Il non planare usa la testina generica del programma (manca il modello della testina Ender 3 V2).
- Uno STL per job (come affetta.sh); piu' STL = piu' G-code separati.
L'API di PancakeSlicer non e' documentata e cambia spesso: il client e' scritto per l'immagine e il
commit indicati in API_SCRITTA_PER. Non manda nulla alla stampante.
"""
import hashlib, json, math, os, re, subprocess, sys, tempfile, time, uuid

import requests

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PY = os.path.join(REPO, ".venv", "bin", "python")
API_SCRITTA_PER = ("immagine zimengxiong/pancakeslicer@sha256:8c0537c72e27590fa9148c331e5d9619111e189e0fa5436060fb9d3959052460 "
                   "(v0.5.6, sorgente 5b25f00a12e806c74212ef2ad079e9cb0c3136ea)")
URL = os.environ.get("PANCAKE_URL", "http://127.0.0.1:6868").rstrip("/")

# Record nella libreria del server (creati da questo client se mancano). Id fissi: il client li ritrova.
STAMPANTE = {"id": "profile:repo-ender3v2", "name": "Ender-3 V2 (repo 3D)", "revision": 0, "vendor": "Creality",
             "model": "Creality Ender-3 V2", "nozzles": [{"variant": "Creality Ender-3 V2 0.4 nozzle", "diameter": 0.4}],
             "swap": "manual", "slots": [{"id": "slot:repo-1", "filament": "profile:repo-pla"}]}
FILAMENTI = {"pla": {"id": "profile:repo-pla", "name": "PLA (repo 3D)", "revision": 0, "product": "Generic PLA"},
             "abs": {"id": "profile:repo-abs", "name": "ABS (repo 3D)", "revision": 0, "product": "Generic ABS"}}
PROCESSO_BASE = "profile:starter-draft"          # master piatto (nonplanar off) del loro catalogo
PROCESSO_ID = "profile:repo-flat"
TESTINA = "generic-conservative"                  # engine/resources/nonplanar/heads/generic-conservative.json


class ErroreAPI(SystemExit):
    pass


def esci(msg):
    raise ErroreAPI(f"[ERRORE] {msg}")


def formato_cambiato(cosa, r=None):
    dett = f" (HTTP {r.status_code}: {r.text[:400]})" if r is not None else ""
    esci(f"formato dell'API diverso dall'atteso: {cosa}{dett}\n"
         f"        Il client e' scritto per {API_SCRITTA_PER}.\n"
         f"        Controlla il digest in tools/slicing/pancake/docker-compose.yml o adatta il client.")


def token():
    t = os.environ.get("PANCAKE_TOKEN")
    env = os.path.join(REPO, "tools", "slicing", "pancake", ".env")
    if not t and os.path.exists(env):
        for riga in open(env):
            if riga.startswith("PANCAKE_TOKEN="):
                t = riga.split("=", 1)[1].strip()
    if not t:
        esci("token mancante: imposta PANCAKE_TOKEN o crea tools/slicing/pancake/.env (vedi README)")
    return t


S = requests.Session()


def api(metodo, percorso, ok=(200,), **kw):
    try:
        r = S.request(metodo, URL + percorso, timeout=kw.pop("timeout", 60), **kw)
    except requests.ConnectionError:
        esci(f"PancakeSlicer non risponde su {URL}. Avvialo con:\n"
             f"        docker compose -f tools/slicing/pancake/docker-compose.yml up -d")
    if r.status_code == 401:
        esci("token rifiutato (401): PANCAKE_TOKEN diverso da quello del container? (tools/slicing/pancake/.env)")
    if r.status_code not in ok:
        return formato_cambiato(f"{metodo} {percorso}", r)
    return r


# ---------------------------------------------------------------- profili: Cura -> Orca
def orca_da_profilo(p, mat):
    """Traduce i valori di profili/<mat>.json (chiavi Cura) nelle chiavi Orca: macchina, processo, filamento."""
    lw = p["line_width"]
    t, t0 = p["material_print_temperature"], p.get("material_print_temperature_layer_0", p["material_print_temperature"])
    b, b0 = p["material_bed_temperature"], p.get("material_bed_temperature_layer_0", p["material_bed_temperature"])
    # Riscaldamento esplicito come in Cura (M140, M104, M190, M109) PRIMA dello spurgo: senza M109 nello start
    # G-code Orca mette solo "M104" senza attesa e le linee di spurgo partirebbero con l'ugello freddo.
    # Lo start G-code del repo usa E ASSOLUTI (E15, E30, poi E28 = ritiro di 2 mm): lo si esegue in M82 e
    # poi si torna in relativo (M83), che e' il modo di Orca (con E assoluto Orca rifiuta il G92 E0 per strato).
    start = ("M140 S[bed_temperature_initial_layer_single]\nM104 S[nozzle_temperature_initial_layer]\n"
             "M190 S[bed_temperature_initial_layer_single]\nM109 S[nozzle_temperature_initial_layer]\n"
             "M82 ; lo start G-code del repo usa E assoluti\n" + p["machine_start_gcode"]
             + "\nG92 E0\nM83 ; da qui estrusione relativa (Orca)")
    macchina = {
        "machine_start_gcode": start,
        "use_relative_e_distances": "1",
        "printable_area": f"0x0,{p['machine_width']}x0,{p['machine_width']}x{p['machine_depth']},0x{p['machine_depth']}",
        "retraction_length": [str(p["retraction_amount"])],
        "retraction_speed": [str(p["retraction_speed"])],
        "deretraction_speed": [str(p["retraction_speed"])],
    }
    ventola = mat == "pla" and p.get("cool_fan_enabled", True)
    fil = {
        "filament_diameter": [str(p["material_diameter"])],
        "nozzle_temperature": [str(t)], "nozzle_temperature_initial_layer": [str(t0)],
        "fan_min_speed": [str(p.get("cool_fan_speed_min", 0) if ventola else 0)],
        "fan_max_speed": [str(p.get("cool_fan_speed_max", 0) if ventola else 0)],
        "overhang_fan_speed": [str(p.get("bridge_fan_speed", 0) if ventola else 0)],
        "enable_overhang_bridge_fan": ["1" if ventola else "0"],
        "close_fan_the_first_x_layers": [str(max(1, p.get("cool_fan_full_layer", 3) - 2) if ventola else 1)],
        "full_fan_speed_layer": [str(p.get("cool_fan_full_layer", 3))],
        "additional_cooling_fan_speed": ["0"],
    }
    for piatto in ("cool_plate", "eng_plate", "hot_plate", "textured_plate", "supertack_plate", "textured_cool_plate"):
        fil[f"{piatto}_temp"] = [str(b)]
        fil[f"{piatto}_temp_initial_layer"] = [str(b0)]
    if mat == "abs":                                       # velocita' derivate come in Cura (pareti = meta')
        v = p["speed_print"]
        vel = dict(sparse=v, solid=v, wall_x=v / 2, wall_0=v / 2, top=v / 2)
    else:
        vel = dict(sparse=p["speed_infill"], solid=p["speed_topbottom"], wall_x=p["speed_wall_x"],
                   wall_0=p["speed_wall_0"], top=p["speed_topbottom"])
    proc = {
        "layer_height": str(p["layer_height"]),
        "initial_layer_print_height": str(p["layer_height_0"]),
        "line_width": str(lw), "outer_wall_line_width": str(lw), "inner_wall_line_width": str(lw),
        "sparse_infill_line_width": str(lw), "internal_solid_infill_line_width": str(lw),
        "top_surface_line_width": str(lw), "support_line_width": str(lw),
        "initial_layer_line_width": str(round(lw * p.get("initial_layer_line_width_factor", 100) / 100, 3)),
        "wall_loops": str(p["wall_line_count"]),
        "top_shell_layers": str(p["top_layers"]), "bottom_shell_layers": str(p["bottom_layers"]),
        "sparse_infill_pattern": p["infill_pattern"], "sparse_infill_density": f"{p['infill_sparse_density']}%",
        "elefant_foot_compensation": str(-p.get("xy_offset_layer_0", 0)),
        "sparse_infill_speed": str(vel["sparse"]), "internal_solid_infill_speed": str(vel["solid"]),
        "inner_wall_speed": str(vel["wall_x"]), "outer_wall_speed": str(vel["wall_0"]),
        "top_surface_speed": str(vel["top"]),
        "initial_layer_speed": str(p["speed_layer_0"]), "initial_layer_infill_speed": str(p["speed_print_layer_0"]),
        "travel_speed": str(p["speed_travel"]) if "speed_travel" in p else "150",
        "brim_type": "outer_only" if p.get("adhesion_type") == "brim" else "no_brim",
        "brim_width": str(p.get("brim_width", 0)), "skirt_loops": "0",
        "enable_support": "1" if p.get("support_enable") else "0",
        "nonplanar_mode": "off",
    }
    return {**macchina, **proc, **fil}


# temperature: le chiavi Cura del profilo accettate anche come override (comodo per la bobina a 205)
CURA_TEMP = {"material_print_temperature", "material_print_temperature_layer_0", "material_initial_print_temperature",
             "material_final_print_temperature", "material_bed_temperature", "material_bed_temperature_layer_0"}


def valore(v):
    try:
        return json.loads(v)
    except json.JSONDecodeError:
        return v


def smista(valori, opzioni):
    """Mette ogni chiave Orca nella sua sezione (machine/process/filament) secondo /api/options."""
    sez = {"machine": {}, "process": {}, "filament": {}}
    for k, v in valori.items():
        o = opzioni.get(k)
        if o is None:
            esci(f"chiave sconosciuta per Orca: {k} (formato cambiato o refuso? le chiavi Cura valgono solo per le temperature)")
        dove = o.get("profile")
        if dove not in sez:
            formato_cambiato(f"/api/options: sezione '{dove}' inattesa per {k}")
        if dove == "filament" and not isinstance(v, list):
            v = [str(v)]
        elif not isinstance(v, (list, str)):
            v = str(v)
        sez[dove][k] = v
    return sez


# ---------------------------------------------------------------- libreria del server
def prepara_libreria(mat):
    lib = api("GET", "/api/library").json()
    doc = lib.get("document")
    if not isinstance(doc, dict) or "revision" not in doc or "printers" not in doc:
        formato_cambiato("GET /api/library senza document.revision/printers")
    ids = lambda k: {r["id"] for r in doc.get(k, []) if not r.get("archived")}
    manca = []
    if STAMPANTE["id"] not in ids("printers"):
        doc["printers"] = [r for r in doc["printers"] if r["id"] != STAMPANTE["id"]] + [STAMPANTE]; manca.append("stampante")
    for f in FILAMENTI.values():
        if f["id"] not in ids("filaments"):
            doc["filaments"] = [r for r in doc["filaments"] if r["id"] != f["id"]] + [f]; manca.append(f["name"])
    if PROCESSO_ID not in ids("processes"):
        masters = {m["id"]: m for m in api("GET", "/api/print-catalog").json()}
        if PROCESSO_BASE not in masters:
            formato_cambiato(f"profilo master {PROCESSO_BASE} non trovato in /api/print-catalog")
        proc = dict(masters[PROCESSO_BASE]["record"], id=PROCESSO_ID, name="Repo 3D (flat)", revision=0)
        doc["processes"] = [r for r in doc["processes"] if r["id"] != PROCESSO_ID] + [proc]; manca.append("processo")
    # lo slot della stampante deve contenere il filamento del job (come cambiare bobina nell'interfaccia)
    for r in doc["printers"]:
        if r["id"] == STAMPANTE["id"] and r.get("slots") and r["slots"][0].get("filament") != FILAMENTI[mat]["id"]:
            r["slots"][0]["filament"] = FILAMENTI[mat]["id"]; manca.append(f"slot -> {mat.upper()}")
    if manca:
        api("PUT", "/api/library", json={"operationId": "repo3d-" + uuid.uuid4().hex,
                                         "expectedRevision": doc["revision"], "document": doc})
        print(f"[libreria] aggiornata sul server: {', '.join(manca)}")


def carica_blob(path):
    dati = open(path, "rb").read()
    h = hashlib.sha256(dati).hexdigest()
    api("PUT", f"/api/blobs/{h}", ok=(200, 201), data=dati, timeout=300,
        headers={"Content-Type": "application/octet-stream"})
    return h


def affetta(stl, mat, sez, out):
    nome = os.path.basename(stl)
    h = carica_blob(stl)
    fil = FILAMENTI[mat]["id"]
    library = {"printer": STAMPANTE["id"], "print": PROCESSO_ID, "filaments": [fil],
               "slots": [STAMPANTE["slots"][0]["id"]], "layerHeight": float(sez["process"]["layer_height"]),
               "project": {"machine": sez["machine"], "process": sez["process"], "filaments": [sez["filament"]]}}
    campi = {"library": json.dumps(library), "files": json.dumps([{"name": nome, "sha256": h}]),
             "output": "gcode", "filename": os.path.splitext(os.path.basename(out))[0]}
    r = api("POST", "/api/jobs", ok=(202, 400, 409, 422), files={k: (None, v) for k, v in campi.items()},
            headers={"Idempotency-Key": uuid.uuid4().hex})
    if r.status_code != 202:
        corpo = r.json() if r.headers.get("Content-Type", "").startswith("application/json") else {}
        if r.status_code in (400, 422) and corpo.get("code") not in (None, "", "http_invalid"):
            esci(f"job rifiutato ({r.status_code} {corpo.get('code')}): {corpo.get('error')}")
        formato_cambiato("POST /api/jobs", r)
    jid = r.json().get("id") or formato_cambiato("POST /api/jobs senza id", r)
    t0, ultimo = time.time(), ""
    while True:
        v = api("GET", f"/api/jobs/{jid}").json()
        stato = v.get("lifecycle_state") or v.get("state")
        if stato is None:
            formato_cambiato("GET /api/jobs/{id} senza state")
        riga = f"{stato} {v.get('stage') or ''} {int((v.get('progress') or 0) * 100) if (v.get('progress') or 0) <= 1 else int(v['progress'])}%"
        if riga != ultimo:
            print(f"     [{time.time() - t0:5.0f} s] {riga}", flush=True); ultimo = riga
        if stato == "done":
            break
        if stato in ("failed", "cancelled", "interrupted", "stale"):
            esci(f"slicing {stato}: {v.get('error_code', '')} {v.get('error', '')}")
        if time.time() - t0 > 1800:
            api("POST", f"/api/jobs/{jid}/cancel", ok=(200, 202, 204, 409))
            esci("slicing oltre 30 minuti: annullato")
        time.sleep(1)
    r = api("GET", f"/api/jobs/{jid}/download", timeout=600)
    open(out, "wb").write(r.content)
    return v


# ---------------------------------------------------------------- controlli (come affetta.sh)
TIPI = {"Outer wall": "WALL-OUTER", "Inner wall": "WALL-INNER", "Overhang wall": "WALL-OUTER",
        "Sparse infill": "FILL", "Internal solid infill": "SKIN", "Top surface": "SKIN", "Bottom surface": "SKIN",
        "Bridge": "SKIN", "Brim": "SKIRT", "Skirt": "SKIRT", "Support": "SUPPORT", "Support interface": "SUPPORT"}


def in_stile_cura(gc, dest):
    """Copia del G-code Orca con i commenti ;TYPE:/;LAYER: di Cura, per gcode_check.py e i controlli."""
    n, righe = 0, []
    for l in open(gc):
        if l.startswith(";LAYER_CHANGE"):
            righe.append(f";LAYER:{n}\n"); n += 1; continue
        if l.startswith(";TYPE:"):
            t = l[6:].strip(); l = f";TYPE:{TIPI.get(t, t.upper().replace(' ', '-'))}\n"
        righe.append(l)
    open(dest, "w").writelines(righe)


def controlli(gc, png, mat, temp_ugello, temp_piatto, att):
    tmp = tempfile.mktemp(suffix=".gcode")
    in_stile_cura(gc, tmp)
    subprocess.run([PY, os.path.join(REPO, "tools", "slicing", "gcode_check.py"), tmp, png, "0.28,1.0"], check=False)
    righe = open(tmp).read().splitlines(); os.remove(tmp)
    ko = []
    cmd = [l.split(";")[0].split() for l in righe if l[:4] in ("M104", "M109", "M140", "M190", "M106")]
    ugello = {float(c[1][1:]) for c in cmd if c[0] in ("M104", "M109") and len(c) > 1 and c[1][0] == "S"} - {0}
    piatto = {float(c[1][1:]) for c in cmd if c[0] in ("M140", "M190") and len(c) > 1 and c[1][0] == "S"} - {0}
    if ugello != {float(temp_ugello)}: ko.append(f"ugello {sorted(ugello)} invece di {temp_ugello}")
    if piatto != {float(temp_piatto)}: ko.append(f"piatto {sorted(piatto)} invece di {temp_piatto}")
    if mat == "abs" and any(c[0] == "M106" and c[1:] and c[1] != "S0" for c in cmd):
        ko.append("ventola accesa in ABS (M106 diverso da S0)")
    if any("{" in l.split(";")[0] for l in righe): ko.append("segnaposto {...} rimasti nel G-code")
    x = y = z = e = 0.0; rel = False; aree = []; xs = []; zs = []; strato0 = False; tipo = ""
    ventola = 0.0; fan0 = False; caldo = False; freddo = False
    af = math.pi * (1.75 / 2) ** 2
    for l in righe:
        if l.startswith(";LAYER:"): strato0 = l == ";LAYER:0"
        if l.startswith(";TYPE:"): tipo = l[6:]
        c = l.split(";")[0].split()
        if not c: continue
        if c[0] == "M83": rel = True
        if c[0] == "M82": rel = False
        if c[0] == "M106": ventola = next((float(w[1:]) for w in c[1:] if w[0] == "S"), 255.0)
        if c[0] == "M107": ventola = 0.0
        if c[0] == "M109" and len(c) > 1 and c[1][0] == "S" and float(c[1][1:]) > 150: caldo = True
        if c[0] == "G92":
            for w in c[1:]:
                if w[0] == "E": e = float(w[1:])
        if c[0] in ("G0", "G1", "G2", "G3"):
            v = {w[0]: float(w[1:]) for w in c[1:] if re.match(r"[XYZE]-?[\d.]", w)}
            nx, ny, nz = v.get("X", x), v.get("Y", y), v.get("Z", z)
            if "E" in v:
                de = v["E"] if rel else v["E"] - e
                e = e + de if rel else v["E"]
                L = math.hypot(nx - x, ny - y)
                if de > 0 and not caldo: freddo = True
                if de > 0 and strato0 and ventola > 0: fan0 = True
                if de > 0 and L > 0.5 and strato0 and tipo.startswith("WALL"): aree.append(de * af / L)
                if de > 0 and nx > 1.0: xs.append(nx); zs.append(nz)
            x, y, z = nx, ny, nz
    if freddo: ko.append("estrusione prima di un M109 (ugello non in temperatura durante lo spurgo?)")
    if mat == "pla" and fan0: ko.append("ventola accesa durante il primo strato")
    if aree:
        a = sorted(aree)[len(aree) // 2]
        stato = "OK" if abs(a / att - 1) < 0.15 else "ATTENZIONE"
        print(f"[{stato}] sezione linea primo strato {a:.3f} mm2 (attesa {att:.3f})")
        if stato != "OK": ko.append("sezione del primo strato fuori tolleranza (diametro filamento?)")
    else:
        ko.append("nessuna parete trovata al primo strato (formato dei commenti cambiato?)")
    if xs and (min(xs) < 3 or max(xs) > 217): ko.append(f"pezzo/brim fuori da X 3..217 ({min(xs):.1f}..{max(xs):.1f})")
    print("[OK] controlli superati" if not ko else "[ATTENZIONE] " + "; ".join(ko))
    print("     guarda comunque l'anteprima:", png)
    return not ko


def riassunto(gc):
    """Tempo, filamento e quante estrusioni hanno Z che cambia lungo il movimento (non planare)."""
    testo = open(gc).read()
    tempo = re.search(r"; estimated printing time \(normal mode\) = (.+)", testo)
    grammi = re.search(r"; (?:total )?filament used \[g\] = ([\d.]+)", testo)
    z = 0.0; zmax = 0.0; zvar = 0; estr = 0
    for l in testo.splitlines():
        c = l.split(";")[0].split()
        if not c or c[0] not in ("G1", "G2", "G3"): continue
        v = {w[0]: w[1:] for w in c[1:]}
        nz = float(v["Z"]) if "Z" in v else z
        if "E" in v and float(v["E"]) > 0 and ("X" in v or "Y" in v):
            estr += 1; zmax = max(zmax, nz)
            if abs(nz - z) > 1e-6: zvar += 1
        z = nz
    return {"tempo": tempo.group(1).strip() if tempo else "?", "grammi": grammi.group(1) if grammi else "?",
            "estrusioni": estr, "estrusioni_con_z_variabile": zvar, "z_max_estrusa": zmax}


def main(argv):
    if len(argv) < 2 or argv[0] not in ("pla", "abs"):
        print(__doc__.split("\n\n")[0] + "\n" + __doc__.split("\n\n")[1]); return 1
    mat, resto = argv[0], argv[1:]
    stl, ovr, sup, modo, out = [], {}, False, "off", None
    it = iter(resto)
    for a in it:
        if a == "--supporti": sup = True
        elif a == "--modo": modo = next(it)
        elif a == "--out": out = next(it)
        elif "=" in a and not os.path.exists(a):
            k, v = a.split("=", 1); ovr[k] = valore(v)
        else: stl.append(os.path.realpath(a))
    if out and len(stl) > 1:
        esci("--out vale solo con un STL")
    S.headers["Authorization"] = "Bearer " + token()
    salute = api("GET", "/api/healthz").json()
    if salute.get("status") != "ok":
        esci(f"il container risponde ma non e' pronto: {salute.get('reason') or salute}")
    p = json.load(open(os.path.join(REPO, "tools", "slicing", "profili", f"{mat}.json")))
    # temperature con chiavi Cura: come per affetta.sh; ugello/piatto valgono anche per il primo strato
    # se il primo strato non e' dato a parte (es. material_print_temperature=205 per la bobina nuova)
    cura = {k: ovr.pop(k) for k in list(ovr) if k in CURA_TEMP}
    p.update(cura)
    if "material_print_temperature" in cura and "material_print_temperature_layer_0" not in cura:
        p["material_print_temperature_layer_0"] = cura["material_print_temperature"]
    if "material_bed_temperature" in cura and "material_bed_temperature_layer_0" not in cura:
        p["material_bed_temperature_layer_0"] = cura["material_bed_temperature"]
    valori = orca_da_profilo(p, mat)
    if sup:   # come --supporti di affetta.sh: Cura support_angle 80 (dalla verticale) = Orca 10 (dall'orizzontale)
        valori.update(enable_support="1", support_type="normal(auto)", support_on_build_plate_only="1",
                      support_threshold_angle="10")
    valori["nonplanar_mode"] = modo
    if modo != "off":
        # manca il modello della testina Ender 3 V2: si usa quella generica del programma (piramide a 15°,
        # NON e' la V2) e si blocca l'export se il programma vede una collisione con quella
        valori.update(nonplanar_head=TESTINA, nonplanar_collision_check="block")
    valori.update(ovr)
    opzioni = api("GET", "/api/options").json()
    if not isinstance(opzioni, dict) or not isinstance(opzioni.get("options"), dict):
        formato_cambiato("GET /api/options senza 'options'")
    sez = smista(valori, opzioni["options"])
    macchina, proc, fil = sez["machine"], sez["process"], sez["filament"]
    prepara_libreria(mat)
    tu = float(fil["nozzle_temperature"][0]); tp = float(fil["hot_plate_temp"][0])
    if float(fil["nozzle_temperature_initial_layer"][0]) != tu or float(fil["hot_plate_temp_initial_layer"][0]) != tp:
        print("[avviso] temperature del primo strato diverse: il controllo accetta solo quelle degli strati successivi")
    # sezione attesa col modello di Orca (linea con bordi arrotondati): (w - h)*h + pi*h^2/4.
    # Con w = 0,504 e h = 0,28 fa 0,124 mm2, non 0,141 come in Cura (w*h): stessa larghezza, ~12% di plastica in meno.
    w0, h0 = float(proc["initial_layer_line_width"]), float(proc["initial_layer_print_height"])
    att = (w0 - h0) * h0 + math.pi * h0 ** 2 / 4
    tutto_ok = True
    for f in stl:
        dest = out or f"{os.path.splitext(f)[0]}_{mat.upper()}_pancake.gcode"
        corto = lambda q: os.path.relpath(q, REPO) if q.startswith(REPO + os.sep) else q
        print(f"[pancake] {corto(f)} -> {corto(dest)}  (materiale {mat}, nonplanar_mode={modo})")
        affetta(f, mat, sez, dest)
        r = riassunto(dest)
        print(f"[ok] {dest}\n     tempo stimato {r['tempo']}, filamento {r['grammi']} g, "
              f"estrusioni con Z variabile {r['estrusioni_con_z_variabile']}/{r['estrusioni']}, Z max {r['z_max_estrusa']:.2f}")
        tutto_ok &= controlli(dest, dest[:-6] + ".png", mat, tu, tp, att)
    return 0 if tutto_ok else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
