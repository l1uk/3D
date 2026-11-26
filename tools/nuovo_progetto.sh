#!/usr/bin/env bash
# Crea un nuovo progetto con la struttura standard del repo.
# Uso: bash tools/nuovo_progetto.sh NOME_CARTELLA nome_script
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
P="$REPO/$1"; S="${2:-pezzo}"
[ -e "$P" ] && { echo "Esiste già: $P"; exit 1; }
mkdir -p "$P"/{reference,finale,png,gcode,stampa}
cp "$REPO/tools/template/pezzo.py" "$P/$S.py"
sed "s/pezzo.py/$S.py/" "$REPO/tools/template/BRIEF_misure.md" > "$P/BRIEF_misure.md"
cd "$P" && "$REPO/.venv/bin/agentcad" init --name "$S" >/dev/null && echo "Creato $P (agentcad init fatto, AGENTS.md installato)"
