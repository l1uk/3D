# Stampe da fare: priorità

Aggiornato al 2026-11-28 (bomboniera: prova 2 della panchina; i piatti di produzione si riaffettano dopo). Stampante: Ender 3 V2, ugello **0,4** montato salvo dove indicato.
Tempi e grammi ricalcolati dai G-code (l'intestazione `;TIME:` di CuraEngine da riga di comando è
un segnaposto: per tutti dice 111 min). Il tempo reale dei pezzi grandi di solito è un po' più lungo.
PLA alla bobina nuova: 205 °C. Tutti i G-code della lista sono affettati a 205 (bomboniere riaffettate il 27/11).

Segna `[x]` quando una stampa è fatta e aggiungi l'esito in una riga.

## Priorità alta: sbloccano altro o hanno una scadenza
| Fatto | Stampa | Tempo | PLA | Perché ora |
|---|---|---|---|---|
| [x] | `BOMBONIERA/gcode/panchina_x1_PLA.gcode` prova 1 (ugello 0,4) | 4 h 37 | 45 g | 28/11: schienale toccava la seduta (accorciato a mano), brim difficile da togliere, fermo dei Manneken troppo avanti, scritte troppo piccole. Tutto corretto nel modello |
| [ ] | `BOMBONIERA/gcode/panchina_x1_PLA.gcode` **prova 2** (ugello 0,4, notte) | 4 h 38 | 42 g | Senza brim; schienale 2 mm sopra la seduta, fianchi dx/sx con rilievo, waffle e 12 stelle UE sullo schienale, "BRUXELLES · 2026". Guardare: volute, incastri, foro del cavo col telefono, scritta e stelle. Se va bene è la panchina n. 1 |

## Notte del 28/11
| Fatto | Stampa | Tempo | PLA | Note |
|---|---|---|---|---|
| [x] | `CUBI_NATALE/gcode/piatto_struttura_PLA.gcode` (PLA bianco) | 8 h 16 | 69 g | Kit, pezzi bianchi definitivi (fori 5,3): 8 cubi, 2 travi da 3, 2 listelli da 7, 2 da 5, 2 piastre 5×2, **più il calibro delle costoline**. Senza brim |

**Bomboniere ferme:** gli STL sono stati cambiati il 28/11 (dopo la panchina di prova) e i G-code in `BOMBONIERA/gcode/`
sono ancora del 27/11: non stamparli finché non vengono riaffettati.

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

## Bomboniere: obiettivo 5 panchine prima di Natale, 10 se c'è tempo
Una panchina = 2 fianchi + 1 seduta + 1 schienale + 1 coppia di Manneken (ugello 0,2).
Si parte solo se la `panchina_x1` di prova va bene. Piatti lunghi: **di notte**.

**Tappa A: 5 panchine** (con la panchina di prova). ~25 h 30 oltre alla prova; avanzano 4 sedute e 2 schienali per la tappa B.
| Fatto | Stampa | Tempo | PLA | Dà |
|---|---|---|---|---|
| [ ] | `BOMBONIERA/gcode/sedute_x8_PLA.gcode` | 9 h 21 | 84 g | 8 sedute |
| [ ] | `BOMBONIERA/gcode/schienali_x6_PLA.gcode` | 8 h 11 | 95 g | 6 schienali |
| [ ] | `BOMBONIERA/gcode/fianchi_x4_PLA.gcode` | 4 h 14 | 38 g | 4 fianchi (2 panchine) |
| [ ] | `BOMBONIERA/gcode/fianchi_x4_PLA.gcode` (2ª volta) | 4 h 14 | 38 g | 4 fianchi |

**Tappa B: da 5 a 10 panchine.** ~21 h.
| Fatto | Stampa | Tempo | PLA | Dà |
|---|---|---|---|---|
| [ ] | `BOMBONIERA/gcode/schienali_x6_PLA.gcode` (2ª volta) | 8 h 11 | 95 g | 6 schienali |
| [ ] | `BOMBONIERA/gcode/fianchi_x4_PLA.gcode` (3ª volta) | 4 h 14 | 38 g | 4 fianchi |
| [ ] | `BOMBONIERA/gcode/fianchi_x4_PLA.gcode` (4ª volta) | 4 h 14 | 38 g | 4 fianchi |
| [ ] | `BOMBONIERA/gcode/panchina_x1_PLA.gcode` (2ª volta) | 4 h 37 | 45 g | 1 panchina intera |

Totale 10 panchine: 20 fianchi, 10 sedute, 14 schienali (4 di scorta), ~52 h e ~620 g di PLA, più i Manneken.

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
- Prove (calibro, panchina di prova): ~5 h 30.
- Bomboniere: tappa A ~25 h 30, tappa B ~21 h, più i Manneken con l'ugello 0,2 (tempo da calcolare).
- Kit: ~40 h.
- Totale ~95 h più i Manneken: circa una stampa lunga a notte (bomboniere) e una o due corte di giorno (kit)
  per 3 settimane. Fattibile, con poco margine per gli errori: per questo la tappa B viene dopo il kit.

## Fatto
- [x] Calibro delle costoline (29/11): **0,5** (tiene l'asta nuova, la vecchia entra a mano) → applicato a tutti i fori a D.
- [x] `CUBI_NATALE/gcode/piatto_argano_PLA.gcode` (28/11): aste nuove scorrono libere nei fori a D (0,65), le vecchie meno → costoline da schiacciare.
- [x] `CUBI_NATALE/gcode/calibro_fori_PLA.gcode`: tondi → Ø 5,3; fori a D → gioco 0,65 (27/11).
- [x] Supporto ciotole v6 (piano e base).
- [x] `CALIBRATION/gcode/A_primo_strato_e_temperature.gcode` (bobina PLA nuova).

## Da chiarire
- Tempo del piatto dei Manneken a 0,2: si saprà col profilo per l'ugello 0,2.
