#!/usr/bin/env bash
# Interferenze dell'assemblato v7: ogni pezzo e' esportato nella posizione montata
# e check_stampa.py --interf misura il volume di intersezione per ogni coppia.
# Oltre ai pezzi stampati ci sono due ingombri fantasma: il telefono piu' spesso
# (spessore_max_tel) e il cavo con l'overmold. Volume ~0 = nessuna collisione.
# Uso:   tools/verifica_assieme.sh        (da qualsiasi cartella)
# Esce con 1 se una coppia interferisce oltre 0.01 mm3.
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT=$(cd ../../.. && pwd)
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
PEZZI=(seduta schienale fianco_sx fianco_dx manneken_sx manneken_dx telefono cavo)
for p in "${PEZZI[@]}"; do
    openscad -q -o "$T/$p.stl" -D "modalita=\"asm_$p\"" phone_holder_v7_horta.scad
done
cd "$T"
"$ROOT/.venv/bin/python" "$ROOT/tools/check_stampa.py" --no-pareti --interf \
    "${PEZZI[@]/%/.stl}" | sed -n '/== Interferenze/,$p'
