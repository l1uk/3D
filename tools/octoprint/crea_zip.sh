#!/usr/bin/env bash
# Crea lo zip del plugin "Coda stampe" da installare con il Plugin Manager di OctoPrint
# (Impostazioni -> Plugin Manager -> Get More -> ... from an uploaded file).
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
V=$(grep -m1 '^version' coda_stampe/pyproject.toml | cut -d'"' -f2)
mkdir -p dist
rm -f "dist/OctoPrint-CodaStampe-$V.zip"
(cd coda_stampe && zip -qr "../dist/OctoPrint-CodaStampe-$V.zip" . -x '*__pycache__*' '*.egg-info*' 'build/*')
echo "dist/OctoPrint-CodaStampe-$V.zip"
