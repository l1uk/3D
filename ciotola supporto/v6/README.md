# Supporto ciotole v6 "guscio" con barrette scorrevoli

L'aspetto della v3 (`../supporto_ciotole_gatto.scad`) con le barrette scorrevoli della v5
(`../supporto_anelli_new.scad`). Ogni ciotola appoggia sulle mensole delle barrette, sempre 10 mm
sotto il piano, qualunque sia il diametro. Gli STL si generano con `../supporto_v6_guscio.py`
(parametri in cima al file) e si affettano con Cura a 205 °C (bobina nuova):
```bash
.venv/bin/python "ciotola supporto/supporto_v6_guscio.py"
tools/slicing/affetta.sh pla "ciotola supporto/v6/base_v6.stl" material_print_temperature=205 \
  material_print_temperature_layer_0=205 material_initial_print_temperature=205 \
  material_final_print_temperature=205 brim_width=4       # piano_v6: brim_width=3
```

| Pezzo | G-code | Filamento | Tempo |
|---|---|---|---|
| provino guida (un tratto di piano con una guida + una barretta) | `provino_guida_PLA.gcode` | ~11 g | 1 h |
| base (fondo sul piatto) | `base_v6_PLA.gcode` | ~115 g | ~8,5 h |
| piano (faccia superiore sul piatto) | `piano_v6_PLA.gcode` | ~77 g | ~6 h |
| barrette ×4, un solo tipo da 86 mm: ciotole Ø56–153 | `barrette_x4_PLA.gcode` | ~13 g | 1,6 h |

Totale: ~205 g. La v3 con il coperchio arrivava a 436 g.

## Base
Pareti da 1,35 mm (3 linee) con coste verticali, fondo pieno largo 16 mm, canale per la zavorra
alto 14 mm (~140 cm³ di sabbia), 4 finestre in cima agli angoli per le code delle barrette.
Stampa normale: il bordo alto inclinato viene a scalini da 0,2 mm, nascosti sotto il piano.
Era stata provata anche una versione con strati non planari (argomento `base_nonplanare` dello
script): qui non conviene, perché il bordo non si vede, mentre costa 43 m di corsa dell'asse Z,
più tempo e il rischio che il blocco riscaldante tocchi il pezzo.

## Barrette
Le guide stanno sulle diagonali, dove tra l'apertura (Ø164) e le pareti c'è spazio. Con la ciotola
più piccola la coda resta 20 mm dentro la guida; con quella più grande la coda esce di ~20 mm dagli
angoli, attraverso le finestre della base.

Scatto: nel fianco di ogni guida c'è una linguetta a molla, attaccata solo al piano, con un dentino
da 0,6 mm (il controllo interferenze lo conta: ~1 mm³ per barretta, è voluto). Le barrette hanno
tacche ogni 3 mm sui due fianchi. Si infilano dall'esterno della guida (verso l'angolo) prima di
montare il piano sulla base; poi si regolano spingendole dall'apertura.

## Ordine
1. **Provino guida**: scorrimento e scatto. Se la barretta è dura, aumenta `clr`; se lo scatto non
   si sente o non tiene, aumenta `dente_r`. Rilancia lo script e riaffetta.
2. **Base**, **piano**, **barrette**.
3. Montaggio: zavorra nel canale sul fondo, barrette nelle guide, piano infilato nella base.

Anteprime: `render_v6_ciotola150.png` (code che escono dagli angoli), `render_v6_ciotola70.png`,
`render_v6_guide_sotto.png`.
