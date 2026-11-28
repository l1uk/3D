# Stampe da fare: priorità

Aggiornato al 2026-11-28 sera (bomboniera: prova 2 riuscita, serie di 8 panchine; fianchi con le spirali nuove in preparazione). Stampante: Ender 3 V2, ugello **0,4** montato salvo dove indicato.
Tempi e grammi ricalcolati dai G-code (l'intestazione `;TIME:` di CuraEngine da riga di comando è
un segnaposto: per tutti dice 111 min). Il tempo reale dei pezzi grandi di solito è un po' più lungo.
PLA alla bobina nuova: 205 °C. Tutti i G-code della lista sono affettati a 205 (bomboniere riaffettate il 27/11).

Segna `[x]` quando una stampa è fatta e aggiungi l'esito in una riga.

## Priorità alta: sbloccano altro o hanno una scadenza
| Fatto | Stampa | Tempo | PLA | Perché ora |
|---|---|---|---|---|
| [x] | `BOMBONIERA/gcode/panchina_x1_PLA.gcode` prova 1 (ugello 0,4) | 4 h 37 | 45 g | 28/11: schienale toccava la seduta (accorciato a mano), brim difficile da togliere, fermo dei Manneken troppo avanti, scritte troppo piccole. Tutto corretto nel modello |
| [x] | `BOMBONIERA/gcode/panchina_x1_PLA.gcode` **prova 2** (ugello 0,4) | 4 h 38 | 42 g | 28/11: riuscita (incastri, scritta, waffle, stelle). Spirali a scalini irregolari e riccioli bitorzoluti in cima, qualche filo: modello corretto (salita a gradini uguali, strati da 0,12 per i fianchi). Seduta e schienale sono della panchina n. 1 |
| [ ] | `BOMBONIERA/gcode/prova_manneken_ugello04_PLA.gcode` (coda, priorità 5) | 0 h 10 | 1 g | Coppia di Manneken **con lo 0,4**, solo funzionale: tenone nella fessura, telefono con cover appoggiato a Manneken e schienale, presa sopra il foro. Se va bene si stampano le sedute |
| [ ] | `BOMBONIERA/gcode/prova_fianco_dx_PLA.gcode` (di giorno) | ~1 h 30 | ~9 g | Fianco destro con le spirali nuove (strati 0,12, primo 0,2). Se va bene si stampano i fianchi |

## Notte del 28/11
| Fatto | Stampa | Tempo | PLA | Note |
|---|---|---|---|---|
| [x] | `CUBI_NATALE/gcode/piatto_struttura_PLA.gcode` (PLA bianco) | 8 h 16 | 69 g | Kit, pezzi bianchi definitivi (fori 5,3): 8 cubi, 2 travi da 3, 2 listelli da 7, 2 da 5, 2 piastre 5×2, **più il calibro delle costoline**. Senza brim |

**Bomboniere:** i G-code dei fianchi in `BOMBONIERA/gcode/` sono in rifacimento (spirali nuove, 0,12): usare
solo quelli elencati qui sotto come pronti.

## Kit: in coda su OctoPrint (29/11)
| Fatto | Stampa | Tempo | PLA | Note |
|---|---|---|---|---|
| [ ] | `CUBI_NATALE/gcode/piatto_meccanismi_PLA.gcode` (coda, priorità 4) | 4 h 59 | 41 g | Pezzi neri con **costoline 0,5**: ingranaggi 10 e 30, manovella, puleggia, gancio, cucchiaio, **croce**, 4 **ruote**, 2 **viti senza fine** (prova di stampa del filetto) + **12 clip** (4 per variante, puntini 1–3) da provare nei cubi nuovi |
| [ ] | `CUBI_NATALE/gcode/piatto_piastra_PLA.gcode` (coda, priorità 3) | 1 h 53 | 19 g | Piastra 5×5 per gru e catapulta |

`piatto_novita_PLA.gcode` e `piatto_argano_PLA.gcode` sono superati (costoline 0,4 o nessuna): non stamparli.

## Ugello 0,2: un solo cambio per tutte queste
Prima serve il profilo di slicing per lo 0,2 (non esiste ancora in `tools/slicing/profili/`).
| Fatto | Stampa | Tempo | PLA | Note |
|---|---|---|---|---|
| [ ] | `BOMBONIERA/stl/test/test_tenone_ugello02.stl` | da affettare | pochi g | Tara `gioco_manneken` (ora 0,55 provvisorio) |
| [ ] | `BOMBONIERA/stl/piatti/manneken_x10_coppie_ugello02.stl` | da affettare | — | Dopo il tenone; layer 0,08 |

## Bomboniere: 8 panchine (decise il 28/11)
Una panchina = fianco destro + fianco sinistro + 1 seduta + 1 schienale + 1 coppia di Manneken (ugello 0,2).
Seduta e schienale della prova 2 sono buoni (panchina n. 1); i suoi fianchi hanno le spirali vecchie,
quindi si stampano 8 fianchi per lato. Piatti lunghi: **di notte**. Fianchi: strato 0,12 (primo 0,2).
| Fatto | Stampa | Tempo | PLA | Dà |
|---|---|---|---|---|
| [ ] | `BOMBONIERA/gcode/sedute_x8_PLA.gcode` (coda, priorità 4, **notte 28/11**) | 8 h 50 | 80 g | 8 sedute (7 + 1 di scorta). Solo dopo l'ok della prova Manneken |
| [ ] | `BOMBONIERA/gcode/schienali_x6_PLA.gcode` | da riaffettare (stelle) | ~95 g | 6 schienali |
| [ ] | `BOMBONIERA/gcode/schienale_x1_PLA.gcode` | ~1 h 20 | ~16 g | il 7° schienale |
| [ ] | `BOMBONIERA/gcode/fianchi_dx_x4_PLA.gcode` | ~5 h 40 | ~35 g | 4 fianchi destri |
| [ ] | `BOMBONIERA/gcode/fianchi_dx_x4_PLA.gcode` (2ª volta) | ~5 h 40 | ~35 g | 4 fianchi destri |
| [ ] | `BOMBONIERA/gcode/fianchi_sx_x4_PLA.gcode` | ~5 h 40 | ~35 g | 4 fianchi sinistri |
| [ ] | `BOMBONIERA/gcode/fianchi_sx_x4_PLA.gcode` (2ª volta) | ~5 h 40 | ~35 g | 4 fianchi sinistri |

Totale ~42 h e ~370 g di PLA, più i Manneken (8 coppie, ugello 0,2): i tempi dei fianchi e degli
schienali si confermano quando sono riaffettati.

## Kit di Natale (CUBI_NATALE)
| Fatto | Stampa | Tempo | Condizione |
|---|---|---|---|
| [ ] | Clip (perni) | da preparare | Per ora in PLA (prototipi); PETG solo se serve o alla fine, per i colori |
| [ ] | Produzione dei pezzi del kit | ~35–40 h in tutto, ~400 g (stima) | Dopo calibro e perni; piatti corti da fare **di giorno** |

## Bassa priorità: riempitivi
| Fatto | Stampa | Tempo | PLA |
|---|---|---|---|
| [ ] | `TOOTHPASTE SQUEEZER/LUKE3D/` Handle + Shaft + Ratchet `- v2_PLA.gcode` | 0 h 50 in tutto | 8 g |
| [ ] | `GCODE_SPERIMENTALE/gcode/*` (6 esperimenti non planari) | pochi minuti l'uno | <1 g l'uno |

PULSANTE non va stampato qui (lo stampa qualcun altro). **Non mandare alla Ender**
`PULSANTE/gcode/*_P1S_ABS.gcode`: sono solo stime per una Bambu P1S.

## Conto delle ore fino a Natale (29 notti dal 26/11)
- Prove bomboniera rimaste: Manneken 0,4 (10 min) e fianco nuovo (~1 h 30).
- Bomboniere: 8 panchine ~42 h, più i Manneken con l'ugello 0,2 (tempo da calcolare).
- Kit: ~40 h.
- Totale ~87 h più i Manneken: circa una stampa lunga a notte (bomboniere) e una o due corte di giorno (kit)
  per 3 settimane. Fattibile, con poco margine per gli errori: per questo la tappa B viene dopo il kit.

## Fatto
- [x] Calibro delle costoline (29/11): **0,5** (tiene l'asta nuova, la vecchia entra a mano) → applicato a tutti i fori a D.
- [x] `CUBI_NATALE/gcode/piatto_argano_PLA.gcode` (28/11): aste nuove scorrono libere nei fori a D (0,65), le vecchie meno → costoline da schiacciare.
- [x] `CUBI_NATALE/gcode/calibro_fori_PLA.gcode`: tondi → Ø 5,3; fori a D → gioco 0,65 (27/11).
- [x] Supporto ciotole v6 (piano e base).
- [x] `CALIBRATION/gcode/A_primo_strato_e_temperature.gcode` (bobina PLA nuova).

## Da chiarire
- Tempo del piatto dei Manneken a 0,2: si saprà col profilo per l'ugello 0,2.
