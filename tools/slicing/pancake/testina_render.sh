#!/usr/bin/env bash
# Render PNG e file .blend per controllare la testina ricavata dal CAD.
# Uso (da qualsiasi cartella):  tools/slicing/pancake/testina_render.sh
# Prima rigenera la testina (testina_v2.py), poi apre Blender in background e scrive in
# tools/slicing/pancake/testina/: render/*.png (tavole: solo CAD | CAD + scatole) e ender3-v2-cad.blend
# (con la stampante intera in una collezione nascosta). RENDER=cycles per render piu' belli ma lenti.
set -euo pipefail
QUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "$QUI/../../.." && pwd)"
"$REPO/.venv/bin/python" "$QUI/testina_v2.py"
GLB="$REPO/CALIBRATION/MODELLO STAMPANTE/Ender3-V2_punta_origine.glb"
[ -f "$GLB" ] || "$REPO/.venv/bin/python" "$QUI/stampante_glb.py"
blender -b --factory-startup --python "$QUI/testina_blender.py" -- "$QUI/testina" ender3-v2-cad "$GLB" 2>&1 \
  | grep -E "^salvato:|Error|Traceback" || true
"$REPO/.venv/bin/python" "$QUI/testina_tavole.py" "$QUI/testina/render"
