#!/usr/bin/env bash
# Genera lo STEP con agentcad ed esporta uno STL stampabile (watertight).
# Uso, dalla radice del repo:
#   bash tools/esporta_stl.sh CARTELLA_PROGETTO SCRIPT.py NOME_STL [LABEL] [PARAMETRI]
# PARAMETRI = "chiave=valore,chiave=valore" passati a agentcad run --params (varianti del pezzo).
# Crea: NOME_STL.stl (riparato, watertight) nel progetto; finale/NOME_STL.{step,glb,png}.
# es. (PULSANTE ha due varianti, ognuna col suo nome):
#   bash tools/esporta_stl.sh PULSANTE tasto.py tasto_clacson_specchiato finale specchiato=True
#   bash tools/esporta_stl.sh PULSANTE tasto.py tasto_clacson finale_orig specchiato=False
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
PROJ="$1"; SCRIPT="$2"; NOME="$3"; LABEL="${4:-finale}"; PARAMS="${5:-}"
VENV="$REPO/.venv/bin"
cd "$REPO/$PROJ"
ARGS=(run "$SCRIPT" --label "$LABEL" --no-view); [ -n "$PARAMS" ] && ARGS+=(--params "$PARAMS")
RIS=$("$VENV/agentcad" "${ARGS[@]}" 2>/dev/null) || true   # l'esito lo valuta il controllo sotto
# cartella della versione: da outputs.step della risposta JSON (non indovinata con ls)
DIR=$(printf '%s' "$RIS" | "$VENV/python" -c '
import json, sys, os
d = json.load(sys.stdin); m = d.get("metrics") or {}
if d.get("status") != "success" or not (d.get("outputs") or {}).get("step"):
    sys.exit("agentcad run fallito: " + str(d.get("error") or d.get("status")))
if m.get("is_valid") is not True:
    sys.exit("geometria non valida (metrics.is_valid != true): vedi validation nella risposta di agentcad")
# solo il NOME della cartella di versione: col daemon di agentcad 0.7.1 il percorso assoluto
# riportato può puntare al progetto dove il daemon è stato avviato (difetto noto)
v = os.path.basename(os.path.dirname(d["outputs"]["step"]))
if not os.path.isfile(os.path.join(v, "output.step")):
    sys.exit("cartella di versione non trovata nel progetto: " + v)
print(v)')
"$VENV/agentcad" export "$DIR/output.step" --format stl,glb >/dev/null
mkdir -p finale && cp "$DIR/output.step" "finale/$NOME.step"
[ -f "$DIR/output.glb" ] && cp "$DIR/output.glb" "finale/$NOME.glb"
[ -f "$DIR/preview.png" ] && cp "$DIR/preview.png" "finale/$NOME.png"
"$VENV/python" - "$DIR/output.stl" "$NOME.stl" <<'PY'
import sys, trimesh
m = trimesh.load(sys.argv[1])
m.merge_vertices(); m.update_faces(m.nondegenerate_faces()); m.update_faces(m.unique_faces())
m.remove_unreferenced_vertices(); m.fix_normals()
assert m.is_watertight, "STL non watertight dopo la riparazione"
m.export(sys.argv[2])
print(f"OK  {sys.argv[2]}  volume {m.volume/1000:.3f} cm3  ingombro {m.extents.round(2).tolist()} mm")
PY
echo "Versione: $DIR  ->  viewer: $DIR/viewer.html  (live: agentcad viewer open)"
