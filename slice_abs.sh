#!/usr/bin/env bash
# Slicing ABS per la Ender 3 V2: scorciatoia storica, ora delega a tools/slicing/affetta.sh
# (unica fonte del profilo: tools/slicing/profili/abs.json -> 240 / 100 C, ventola spenta anche
# sui ponti, retrazione 4,5 mm a 40 mm/s, brim 13, primo strato 0,28).
#
# Uso:
#   ./slice_abs.sh pezzo.stl [altro.stl ...] [--supporti] [chiave=valore ...]
#   -> pezzo_ABS.gcode e pezzo_ABS.png accanto a ogni STL, con i controlli automatici.
# Per il PLA: tools/slicing/affetta.sh pla pezzo.stl
exec "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/tools/slicing/affetta.sh" abs "$@"
