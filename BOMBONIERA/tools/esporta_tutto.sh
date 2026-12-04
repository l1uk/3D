#!/usr/bin/env bash
# Esporta pezzi, piatti e provini della BOMBONIERA con tools/esporta_stl.sh del repo
# (agentcad -> STEP/GLB/anteprima in finale/, STL riparato e watertight) e li sposta in stl/.
# Uso, da qualsiasi cartella:   BOMBONIERA/tools/esporta_tutto.sh [parte ...]
#   senza argomenti esporta tutto; con argomenti solo le parti indicate (es. fianco seduta).
# Parametri extra (es. dopo la taratura):   PARAMS="clearance=0.3,gioco_manneken=0.3" ...
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$REPO"
export AGENTCAD_RUN_TIMEOUT_S=${AGENTCAD_RUN_TIMEOUT_S:-1500}
export AGENTCAD_VALIDATION_TIMEOUT_S=${AGENTCAD_VALIDATION_TIMEOUT_S:-900}
export AGENTCAD_MESH_VALIDATION_TIMEOUT_S=${AGENTCAD_MESH_VALIDATION_TIMEOUT_S:-300}
# parte | cartella in stl/ | nome file
ELENCO=(
  "fianco|pezzi|fianco_dx"
  "fianco_sx|pezzi|fianco_sx"
  "seduta|pezzi|seduta"
  "schienale|pezzi|schienale"
  "manneken|pezzi|manneken_coppia"
  "piatto_panchina_x1|piatti|panchina_x1_ugello04"
  "piatto_fianchi_x4|piatti|fianchi_dx_x4_ugello04"
  "piatto_fianchi_sx_x4|piatti|fianchi_sx_x4_ugello04"
  "piatto_sedute_x8|piatti|sedute_x8_ugello04"
  "piatto_sedute_x2|piatti|sedute_x2_ugello04"
  "piatto_schienali_x6|piatti|schienali_x6_ugello04"
  "piatto_manneken|piatti|manneken_x10_coppie_ugello02"
  "test_giunti|test|test_giunti_ugello04"
  "test_tenone|test|test_tenone_ugello02"
  "prova_tenoni|test|prova_tenoni_ugello04"
)
mkdir -p BOMBONIERA/stl/{pezzi,piatti,test}
for voce in "${ELENCO[@]}"; do
  IFS='|' read -r parte cart nome <<< "$voce"
  if [ "$#" -gt 0 ] && ! printf '%s\n' "$@" | grep -qx "$parte"; then continue; fi
  echo "=== $parte"
  if [ "$parte" = piatto_fianchi_sx_x4 ]; then   # specchio del piatto destro (vedi specchia_stl.py)
    .venv/bin/python BOMBONIERA/tools/specchia_stl.py BOMBONIERA/stl/piatti/fianchi_dx_x4_ugello04.stl \
      "BOMBONIERA/stl/$cart/$nome.stl"
    continue
  fi
  P="parte=$parte${PARAMS:+,$PARAMS}"
  bash tools/esporta_stl.sh BOMBONIERA panchina.py "$nome" "$parte" "$P" | tail -2
  mv "BOMBONIERA/$nome.stl" "BOMBONIERA/stl/$cart/$nome.stl"
done
echo "Fatto."
