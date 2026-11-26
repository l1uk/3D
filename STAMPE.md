# Stampe da fare: priorità

Aggiornato al 2026-11-26. Stampante: Ender 3 V2, ugello **0,4** montato salvo dove indicato.
Tempi e grammi ricalcolati dai G-code (l'intestazione `;TIME:` di CuraEngine da riga di comando è
un segnaposto: per tutti dice 111 min). Il tempo reale dei pezzi grandi di solito è un po' più lungo.
PLA alla bobina nuova: 205 °C (vedi `tools/slicing/` e la nota in `GUIDA_AI_3D.md`).

Segna `[x]` quando una stampa è fatta e aggiungi l'esito in una riga.

## Priorità alta: sbloccano altro o hanno una scadenza
| Fatto | Stampa | Tempo | PLA | Perché ora |
|---|---|---|---|---|
| [ ] | `CUBI_NATALE/gcode/calibro_fori_PLA.gcode` | 0 h 44 | 7 g | Senza il calibro non si stampano i pezzi del kit. **Scadenza Natale** |
| [ ] | `CALIBRATION/gcode/A_primo_strato_e_temperature.gcode` | breve (scritto a mano) | 3 g | Bobina nuova: prima delle stampe lunghe, se non già fatto |
| [ ] | `ciotola supporto/v6/base_v6_PLA.gcode` (solo su disco, 50 MB: fuori da git) | ~8 h 30 | ~115 g | Completa il supporto ciotole (se il piano è già stampato). **Di notte** |
| [ ] | `BOMBONIERA/gcode/panchina_x1_PLA.gcode` (ugello 0,4) | 4 h 37 | 45 g | Prova di incastri, cavo USB-C e stabilità **prima** della produzione |

## Ugello 0,2: un solo cambio per tutte queste
Prima serve il profilo di slicing per lo 0,2 (non esiste ancora in `tools/slicing/profili/`).
| Fatto | Stampa | Tempo | PLA | Note |
|---|---|---|---|---|
| [ ] | `BOMBONIERA/stl/test/test_tenone_ugello02.stl` | da affettare | pochi g | Tara `gioco_manneken` (ora 0,55 provvisorio) |
| [ ] | `BOMBONIERA/stl/piatti/manneken_x10_coppie_ugello02.stl` | da affettare | — | Dopo il tenone; layer 0,08 |

## Priorità media: dopo le prove
| Fatto | Stampa | Tempo | PLA | Condizione |
|---|---|---|---|---|
| [ ] | `BOMBONIERA/gcode/sedute_x8_PLA.gcode` | 9 h 21 | 84 g | Solo se la panchina va bene. Di notte |
| [ ] | `BOMBONIERA/gcode/schienali_x6_PLA.gcode` | 8 h 11 | 95 g | Come sopra. Di notte |
| [ ] | `BOMBONIERA/gcode/fianchi_x4_PLA.gcode` | 4 h 14 | 38 g | Come sopra |
| [ ] | CUBI_NATALE: perni in **PETG** | da preparare | — | Quando arriva la bobina PETG nera; prima una torre di retrazione |
| [ ] | CUBI_NATALE: produzione dei pezzi del kit | ~35–40 h in tutto | ~400 g (stima) | Dopo calibro e perni; piatti da organizzare a dicembre |

## Bassa priorità: riempitivi
| Fatto | Stampa | Tempo | PLA |
|---|---|---|---|
| [ ] | `PULSANTE/gcode/tasto_clacson_specchiato_PLA.gcode` | 0 h 48 | 7 g |
| [ ] | `TOOTHPASTE SQUEEZER/LUKE3D/` Handle + Shaft + Ratchet `- v2_PLA.gcode` | 0 h 50 in tutto | 8 g |
| [ ] | `GCODE_SPERIMENTALE/gcode/*` (6 esperimenti non planari) | pochi minuti l'uno | <1 g l'uno |

**Non mandare alla Ender** `PULSANTE/gcode/*_P1S_ABS.gcode`: sono solo stime per una Bambu P1S.

## Conto delle ore
- Priorità alta: ~14 h (8,5 di notte per la base).
- Bomboniere (sedute, schienali, fianchi): ~22 h, cioè 2–3 notti e un pomeriggio.
- Kit di Natale: ~40 h entro il 25/12. Bomboniere e kit si contendono le notti di dicembre.

## Da chiarire
- Il piano del supporto ciotole è già stampato?
- Pulsante e spremi-dentifricio sono già stampati?
- Data delle bomboniere: se è prima di Natale passano davanti al kit.
