# Stampe da fare: priorità

Aggiornato al 2026-12-01: **scadenza di tutto domenica 13/12** (piano a giorni più sotto). Bobine: PETG nero montato (~870 g), PLA bianco ~430 g, PLA nero e rovere disponibili. Stampante: Ender 3 V2, ugello **0,4** montato salvo dove indicato.
Tempi e grammi ricalcolati dai G-code (l'intestazione `;TIME:` di CuraEngine da riga di comando è
un segnaposto: per tutti dice 111 min). Il tempo reale dei pezzi grandi di solito è un po' più lungo.
PLA alla bobina nuova: 205 °C; **PLA nero: 215 °C** (3/12: fianchi, Manneken e carbone riaffettati a 215). Dal 3/12 tutti i G-code in coda sono riaffettati con la ritrazione sugli spostamenti sopra il pezzo. Tutti i G-code della lista sono affettati a 205 (bomboniere riaffettate il 27/11).

Segna `[x]` quando una stampa è fatta e aggiungi l'esito in una riga.

## Priorità alta: sbloccano altro o hanno una scadenza
| Fatto | Stampa | Tempo | PLA | Perché ora |
|---|---|---|---|---|
| [x] | `BOMBONIERA/gcode/panchina_x1_PLA.gcode` prova 1 (ugello 0,4) | 4 h 37 | 45 g | 28/11: schienale toccava la seduta (accorciato a mano), brim difficile da togliere, fermo dei Manneken troppo avanti, scritte troppo piccole. Tutto corretto nel modello |
| [x] | `BOMBONIERA/gcode/panchina_x1_PLA.gcode` **prova 2** (ugello 0,4) | 4 h 38 | 42 g | 28/11: riuscita (incastri, scritta, waffle, stelle). Spirali a scalini irregolari e riccioli bitorzoluti in cima, qualche filo: modello corretto (salita a gradini uguali, strati da 0,12 per i fianchi). Seduta e schienale sono della panchina n. 1 |
| [x] | `BOMBONIERA/gcode/prova_manneken_ugello04_PLA.gcode` | 0 h 10 | 1 g | 28/11: telefono, fermo e presa ok; tenone (gioco 0,55) entra ed esce troppo facilmente |
| [x] | `BOMBONIERA/gcode/prova_tenoni_ugello04_PLA.gcode` | 0 h 16 | 1,5 g | 29/11: tenoni con gioco 0,35 / 0,25 / 0,15 (1/2/3 fori): entra solo **0,35** → `gioco_tenone = 0.35` |
| [x] | `BOMBONIERA/gcode/prova_fianco_dx_PLA.gcode` | 1 h 28 | 8 g | 29/11: fianco con le spirali nuove (strati 0,12) stampato; progetto dichiarato pronto |

## Notte del 28/11
| Fatto | Stampa | Tempo | PLA | Note |
|---|---|---|---|---|
| [x] | `CUBI_NATALE/gcode/piatto_struttura_PLA.gcode` (PLA bianco) | 8 h 16 | 69 g | Kit, pezzi bianchi definitivi (fori 5,3): 8 cubi, 2 travi da 3, 2 listelli da 7, 2 da 5, 2 piastre 5×2, **più il calibro delle costoline**. Senza brim |

## Kit: piatti di OctoPrint
| Fatto | Stampa | Tempo | PLA | Note |
|---|---|---|---|---|
| [x] | `CUBI_NATALE/gcode/piatto_meccanismi_PLA.gcode` | 4 h 59 | 41 g | Finito il 29/11 alle 04:59. Pezzi neri con **costoline 0,5**: ingranaggi 10 e 30, manovella, puleggia, gancio, cucchiaio, **croce**, 4 **ruote**, 2 **viti senza fine** (prova di stampa del filetto) + **12 clip** (4 per variante, puntini 1–3) da provare nei cubi nuovi. Esito da annotare |
| [x] | `CUBI_NATALE/gcode/piatto_piastra_PLA.gcode` | 1 h 53 | 19 g | Finito il 28/11 alle 22:55. Piastra 5×5 per gru e catapulta |
| [x] | `CUBI_NATALE/gcode/piatto_petg_PETG.gcode` (PETG nero, prova clip giro 1) | 0 h 47 | 6,5 g PETG | 29/11: va solo la cresta **5,3** (gambo 4,7), ma "affonda" nei cubi e i cubi uniti ruotano troppo; aste PETG 4,8 un po' lente |
| [x] | `CUBI_NATALE/gcode/piatto_petg_2_PETG.gcode` (**PETG nero**, prova clip giro 2) | 1 h 51 | 14 g PETG | 29/11: clip **II** (gambo 4,8, cresta 5,4) giusta ma affonda ancora nei cubi → collarino da disegnare; aste 4,9/3,9 tengono nei D ma faticano nei cubi → 4,85/3,9; viti migliori ma non perfette (in sospeso) |
| [x] | `CUBI_NATALE/gcode/piatto_kit_petg_PETG.gcode` (**PETG nero**, notte 29–30/11) | ~7 h | ~59 g PETG | 30/11: ingranaggi fluidi, vite ok; ma i fori a D in PETG **ballano** sulle aste 4,85/3,9 (ingranaggi, ruote, croce) → calibro; aste nei cubi: alcuni fori stretti, altri ok → fori a goccia; cubi che ruotano → collarino |
| [ ] | `CUBI_NATALE/gcode/prova_collare_petg_PETG.gcode` (coda, priorità 5, **PETG nero**) | ~0 h 45 | ~6 g PETG | 8 clip col collarino + 6 aste 4,85/4,0 (piatti più larghi: tengono nei mozzi PETG) |
| [ ] | `CUBI_NATALE/gcode/prova_collare_pla_PLA.gcode` (coda, priorità 5, **PLA bianco**) | ~1 h 50 | ~13 g | 3 cubi con sedi a croce (gioco 0,2/0,35/0,5 = tacche 1–3 sullo spigolo di sopra) e fori laterali a goccia + 3 minerali **ferro** |
| [x] | `CUBI_NATALE/gcode/piatto_aste_petg_PETG.gcode` (**PETG nero**) | ~1 h 50 | ~16 g | 1/12: aste 4,85/4,0 (10 da 40 + 4 da 70) ok ovunque; vite con costolina **0,3** ok |
| [ ] | `CUBI_NATALE/gcode/secchio_PETG.gcode` (coda, priorità 5, **PETG nero**) | ~1 h | ~10 g | Secchio col manico basso (sbarra 3 × 3): prova col gancio |
| [ ] | `CUBI_NATALE/gcode/tamburo_PETG.gcode` (coda, priorità 5, **PETG nero**) | ~0 h 50 | ~8 g | Tamburo Ø40 dell'ascensore |
| [ ] | `CUBI_NATALE/gcode/prova_collare_2_petg_PETG.gcode` (coda, priorità 5, **PETG nero**) | ~0 h 13 | ~1 g | 6 clip col collarino **rettangolare**: provarle nei 3 cubi di prova (non devono più ruotare) |
| [ ] | `CUBI_NATALE/gcode/piatto_struttura_2_PLA.gcode` (coda, priorità 3, **PLA bianco**, notte del 3/12) | ~10 h 25 | ~79 g | Struttura definitiva: 16 cubi + 4 travi + piastra 5×5, sedi a croce **0,2**, fori a goccia. Dopo la prova delle clip |
| [ ] | `CUBI_NATALE/gcode/piatto_listelli_2_PLA.gcode` (coda, priorità 3, **PLA bianco**) | ~6 h 10 | ~55 g | 4 listelli da 7, 4 da 5, 2 piastre 5×2 con la sede a croce (i vecchi non prendono il collarino rettangolare) |
| [ ] | `CUBI_NATALE/gcode/piatto_clip_petg_PETG.gcode` (coda, priorità 3, **PETG nero**) | ~1 h | ~5 g | 30 clip di produzione col collarino rettangolare. Dopo la prova |
| [ ] | `CUBI_NATALE/gcode/minerali_oro_PLA.gcode` (coda, priorità 4, **PLA rovere**) | ~0 h 45 | ~7 g | 3 minerali oro |
| [ ] | `CUBI_NATALE/gcode/minerali_carbone_PLA.gcode` (coda, priorità 3, **PLA nero**) | ~0 h 50 | ~7 g | 3 minerali carbone |

## Dosatore detersivo
| Fatto | Stampa | Tempo | Filamento | Note |
|---|---|---|---|---|
| [ ] | `dosatore_lavastoviglie/dosatore_progetto/gcode/stampati_finali/04-05_molla_v3_+_tappo_corpo_v4_orecchie_PETG.gcode` (coda, priorità 5, **PETG nero**) | 4 h 10 | ~34 g PETG | 30/11 primo tentativo (senza orecchie) fermato: molla staccata, spaghetti. Ora orecchie da tagliare e primo strato non ristretto. Molla v3 rastremata (2 mm fra le lamelle da premuta) + tappo v4 con cappuccio: si montano insieme. Esito da annotare |

`piatto_novita_PLA.gcode` e `piatto_argano_PLA.gcode` sono superati (costoline 0,4 o nessuna): non stamparli.

## Bomboniere: 8 panchine di serie (progetto pronto dal 29/11)
Una panchina = fianco destro + fianco sinistro + seduta + schienale + coppia di Manneken.
**Colori:** fianchi e Manneken in **PLA nero**, seduta e schienale in **PLA rovere** (oak). Un colore per
piatto, nessun cambio a metà stampa. Seduta e schienale della prova 2 (bianchi) e il primo piatto di
sedute bianche (fallito il 29/11 alle 00:17) non servono più.

**Bobine nuove: prima un controllo degli incastri.** I giochi (linguette 0,55, tenone 0,35) sono
tarati sul PLA bianco. Stampare per primi `schienale_x1` in rovere e un piatto `fianchi_dx_x4` in nero e
provare l'incastro della linguetta: se entra come nella prova 2, avanti con il resto.
| Fatto | Stampa | Colore | Tempo | PLA | Dà |
|---|---|---|---|---|---|
| [x] | `BOMBONIERA/gcode/schienale_x1_PLA.gcode` | rovere | 1 h 25 | 15 g | 1 schienale + prova incastro. 2/12: stampato |
| [x] | `BOMBONIERA/gcode/fianchi_dx_x4_PLA.gcode` | nero | 5 h 43 | 31 g | 4 fianchi destri. 2/12 primo tentativo fallito al primo strato (flusso fermo, film sul piatto): riaffettato col primo strato **0,28** (era 0,2). 3/12: stampato (OctoPrint) |
| [x] | `BOMBONIERA/gcode/fianchi_dx_x4_PLA.gcode` (2ª volta) | nero | 5 h 43 | 31 g | 4 fianchi destri. 3/12: stampato; fili sottili e grumi sui riccioli (foto in `BOMBONIERA/quality control/`): si tolgono con aria calda e taglierino |
| [x] | `BOMBONIERA/gcode/fianchi_sx_x4_PLA.gcode` | nero | 5 h 56 | 31 g | 4 fianchi sinistri. Stampato (OctoPrint) |
| [x] | `BOMBONIERA/gcode/fianchi_sx_x4_PLA.gcode` (2ª volta) | nero | 5 h 56 | 31 g | 4 fianchi sinistri. 4/12: stampato, stessi fili dei destri. Prova a mano durante la stampa: a **205 °C molti più fili che a 215** → il nero resta a 215 |
| [x] | `BOMBONIERA/gcode/sedute_x8_PLA.gcode` | rovere | 8 h 50 | 80 g | 8 sedute. 4/12: stampate; sopra si vedono le linee a spina di pesce e righe dell'ugello trascinato, "·" della scritta imperfetto |
| [ ] | `BOMBONIERA/gcode/sedute_x2_PLA.gcode` (ristampa) | rovere | 2 h 33 | 20 g | 2 sedute al posto delle 2 venute peggio intorno al punto. Punto della scritta ora tondo Ø1,8 (quello del font era un foro di 0,8 che faceva il grumo), stiratura + z-hop come gli schienali |
| [ ] | `BOMBONIERA/gcode/schienali_x6_PLA.gcode` | rovere | 10 h 16 | 90 g | 6 schienali (con il primo: 7, + 1 da fare o la scorta). 4/12: fermato all'1,5 % e riaffettato con **stiratura** dell'ultimo strato (40 mm/s, passo 0,15) e **z-hop** 0,2 per non avere la superficie delle sedute |
| [ ] | `BOMBONIERA/gcode/schienale_x1_PLA.gcode` (2ª volta) | rovere | 1 h 42 | 15 g | l'8° schienale. Riaffettato il 4/12 come il piatto da 6 (stiratura + z-hop) |
| [ ] | `BOMBONIERA/gcode/manneken_x10_coppie_ugello02_PLA.gcode` (**ugello 0,2**) | nero | 6 h 50 | 8 g | 10 coppie (8 + 2 di scorta). Profilo 0,2 nuovo, mai provato: guardare il primo strato |

Totale: nero ~133 g (fianchi 125 + Manneken 8), rovere ~200 g. Circa 44 h con l'ugello 0,4 più 6 h 50 con lo 0,2.

## Kit di Natale (CUBI_NATALE)
| Fatto | Stampa | Tempo | Condizione |
|---|---|---|---|
| [ ] | Clip (perni) | da preparare | Per ora in PLA (prototipi); PETG solo se serve o alla fine, per i colori |
| [ ] | Produzione dei pezzi del kit | ~35–40 h in tutto, ~400 g (stima) | Dopo calibro e perni; piatti corti da fare **di giorno** |

## Poggiapiedi a dondolo (poggiapiedi-dondolo)
| Fatto | Stampa | Tempo | Filamento | Note |
|---|---|---|---|---|
| [ ] | `poggiapiedi-dondolo/gcode/piatto_test_giochi_ugello06_PETG.gcode` (coda, priorità 1, **PETG nero**, **ugello 0,6**: dopo il 13/12) | 4 h 17 | ~79 g PETG | Prove del gioco (coda di rondine e listello), colonne da sinistra **0,2 / 0,3 / 0,4**. Scegliere il più piccolo che entra a mano, poi STL definitivi con `-D cl=...`. Poi 1 listello a conca non planare di prova |

## Bassa priorità: riempitivi
| Fatto | Stampa | Tempo | PLA |
|---|---|---|---|
| [ ] | `TOOTHPASTE SQUEEZER/LUKE3D/` Handle + Shaft + Ratchet `- v2_PLA.gcode` | 0 h 50 in tutto | 8 g |
| [ ] | `GCODE_SPERIMENTALE/gcode/*` (6 esperimenti non planari) | pochi minuti l'uno | <1 g l'uno |

PULSANTE non va stampato qui (lo stampa qualcun altro). **Non mandare alla Ender**
`PULSANTE/gcode/*_P1S_ABS.gcode`: sono solo stime per una Bambu P1S.

## Piano fino a domenica 13/12 (scadenza di TUTTO: kit + 8 bomboniere)
~70 h di stampa in 12 giorni: la stampante non resta mai ferma. Notti = bomboniere lunghe, giorni = kit.
| Giorno | Giorno | Notte |
|---|---|---|
| Mar 1 | aste PETG → secchio PETG → **cambio bianco**: prova cubi + ferro → **cambio rovere**: schienale ×1 (prova incastro) + minerali oro | sedute ×8 rovere |
| Mer 2 | **cambio nero**: minerali carbone | fianchi dx ×4 nero |
| Gio 3 | clip PETG di produzione (+ secchio di serie) | struttura bianca del kit (cubi, travi, piastra) |
| Ven 4 | fianchi sx ×4 nero | schienali ×6 rovere |
| Sab 5 | minerali di serie / ristampe kit | fianchi dx ×4 nero (2ª) |
| Dom 6 | schienale ×1 rovere (2ª) | fianchi sx ×4 nero (2ª) |
| Lun 7 | ristampe | Manneken **ugello 0,2** |
| Mar 8 – Gio 10 | margine | margine |
| Ven 11 | PDF finale del manuale | |
| Sab 12 | scatola, conta dei pezzi | |

## Fatto
- [x] Calibro delle costoline (29/11): **0,5** (tiene l'asta nuova, la vecchia entra a mano) → applicato a tutti i fori a D.
- [x] `CUBI_NATALE/gcode/piatto_argano_PLA.gcode` (28/11): aste nuove scorrono libere nei fori a D (0,65), le vecchie meno → costoline da schiacciare.
- [x] `CUBI_NATALE/gcode/calibro_fori_PLA.gcode`: tondi → Ø 5,3; fori a D → gioco 0,65 (27/11).
- [x] Supporto ciotole v6 (piano e base).
- [x] `CALIBRATION/gcode/A_primo_strato_e_temperature.gcode` (bobina PLA nuova).

## Da chiarire
- Tempo del piatto dei Manneken a 0,2: si saprà col profilo per l'ugello 0,2.
