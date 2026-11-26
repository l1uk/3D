# Copritasto clacson: stato delle misure

Aggiornato al 2026-11-18. Versioni del modello: `v46_parallelogramma2` (specchiata, quella da
stampare) e `v47_parallelogramma2_orig` (non specchiata). Sorgente: `tasto.py`
(`specchiato = True` / `False` sceglie la versione).

## Forma e misure del modello

| Cosa | Misura reale | Modello | Fonte |
|---|---|---|---|
| Lunghezza | 38,92 | 38,92 | schizzo PDF |
| Diagonale lunga (angoli acuti) | 41,17 | **41,36** | `schema.png` (la forma viene dalla foto, non è tarata su questo numero) |
| Diagonale corta (angoli ottusi) | 32,18 | da 30 a 36 secondo l'inclinazione del calibro | `schema.png` |
| Altezza da terra, testata alta | 18,71 | 18,70 | `schema.png` |
| Altezza da terra, testata bassa | 15,61 | 15,60 | `schema.png` |
| Linguette: larghezza in alto / in fondo | 4,9 / 3,17 | 4,9 / 3,17 | PDF |
| Linguette: lunghezza, spessore | 9 / 2,12 | 9 / 2,12 | PDF |
| Dente: sporgenza, altezza, parete verticale | 0,99 / 2,54 / 1,18 | uguali, con smusso dritto sotto | PDF |

### Pianta: parallelogramma

Il contorno è estratto dalla foto dall'alto dell'originale (`auto1.pdf`, pag. 1: pezzo nero su
fondo chiaro) e adattato a un quadrilatero con quattro raccordi, con un errore medio di circa
0,15 mm. È scalato sulla lunghezza di 38,92.

- I due lati corti sono **inclinati nello stesso verso**: testata alta circa 8°, testata bassa
  circa 18°.
- Angoli acuti r 6,1 e 7,1; angoli ottusi molto arrotondati, r 10,8 e 11,5.
- In `comparison.jpg` i lati sembrano dritti perché la foto è scattata di sbieco: per la forma fa
  fede la foto del PDF.
- Le lunghezze dei tratti dritti del vecchio schizzo (25,32 / 23,36 / 10,78) **non** tornano con
  questa forma e non sono più usate.

### Tetto, decori, guscio

- Il tetto è una falda inclinata trasversalmente: davanti alta, dietro bassa con raccordo ampio.
- La testata alta è arrotondata (R 4). Le sezioni del tetto sono parallele alla testata alta
  inclinata, così il raccordo la segue.
- 13 fossette profonde 0,7 e trombetta con manico incisa 0,45: posizioni rilevate dalla foto.
- Il guscio è spesso almeno 1,21 mm ovunque; sotto le fossette restano almeno 0,9 mm.

## Cosa resta da verificare

1. **Stampa di prova (la cosa più importante).** Controllare che le linguette entrino nella sede e
   tengano. Se lo scatto è troppo duro o non tiene, si regolano spessore della gamba (2,12) e
   sporgenza del dente (0,99) di 0,1–0,2 mm.
2. **Angoli in pianta.** La foto del PDF è a bassa risoluzione: gli angoli possono avere qualche
   decimo di errore. Se la stampa non combacia col pezzo originale, basta una foto **dritta
   dall'alto**, col pezzo sul tavolo e un righello accanto, per affinarli.
3. **Linguette, larghezza in fondo.** Il modello ha 3,17 come il PDF. Se sull'originale è sotto i
   3 mm, serve il valore esatto.

## File

- `tasto_clacson_specchiato.stl`: la versione da stampare. `tasto_clacson.stl` è quella non
  specchiata. Entrambi chiusi e senza buchi, generati con `tools/esporta_stl.sh`.
- `finale/`: STEP, GLB e anteprima (`.png`) di ciascuna variante.
- `stampa/tasto_clacson_specchiato_PLA.json` → `gcode/tasto_clacson_specchiato_PLA.gcode`: **G-code per
  la Ender 3 V2 in PLA** (215/60, clip in giù, supporti dal piatto solo sotto le superfici quasi
  orizzontali), 0h 48m. Anteprima degli strati in `gcode/tasto_clacson_specchiato_PLA.png`.
- `gcode/*_P1S_ABS.gcode`: solo stima per Bambu P1S in ABS. **Non mandarli alla stampante**: manca lo
  start G-code Bambu. Per la P1S usare Bambu Studio o OrcaSlicer.
- `reference/`: foto e schizzi usati per il modello.
