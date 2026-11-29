# Bomboniera panchina porta-telefono: stato delle misure
Aggiornato al 2026-11-29 (prima versione: 2026-11-19, `v2_assemblato_telefono`). Sorgente: `panchina.py`
(+ `manneken_dati.py`). Il design è il v7 OpenSCAD (`reference/v7_openscad/`) portato in
build123d senza cambiarlo: stesse quote, stessi incastri.
Dal 2026-11-28 (dopo il provino `panchina_x1`) il design cambia in tre punti: vedi le ultime righe
della tabella.

## Sistemato
| Cosa | Prima | Ora | Fonte |
|---|---|---|---|
| `clearance` (linguette seduta/schienale nei fianchi) | 0,15 mm (ipotesi) | **0,55 mm** | provino `test_giunti_v2` in PLA, ugello 0.4: la linguetta entra tra i fori da 0,50 e 0,60 (stampato il 19/11) |
| Provino giunti | 0 ... 0,30 mm: nessuna linguetta entrava | 0,20 ... 0,80 mm | v1 troppo stretto: la linguetta stampata è spessa 3,28 mm (16 strati) e i fori vengono piccoli |
| Manneken | non manifold (2 tasche di incisione si toccavano in un vertice) | manifold | tasche separate di 0,04 mm (`mp_sep`) |
| Contorni | 0,004 mm di tolleranza, build agentcad ~30 min | `tol_contorni = 0,01` mm, ~4 min | Manneken da 3100 a 840 facce, volume invariato |
| Piatti larghi (`panchina_x1`, `fianchi_x4`) | brim 6 mm: uscivano dal piatto (X fino a 220) | brim 1 mm: X 3,6 ... 216,4 | G-code verificato |
| Brim (tutti i piatti PLA) | 1 o 3 mm, difficile da togliere | **nessuno** (`adhesion_type = none`) | provino 28/11: lastre piatte da 3,2 mm, non serve; la linea di spurgo è nello start G-code |
| Schienale sulla seduta | appoggiato a 0 mm (pezzi già tenuti dalle linguette: ogni errore diventa interferenza) | **`gioco_schienale = 2,0` mm** di aria (si vede, va bene) | provino 28/11: schienale da accorciare a mano |
| Fermo dei Manneken | per telefoni fino a 14,5 mm: con un telefono da 10 mm restavano 5 mm, il telefono si staccava dallo schienale e la presa finiva davanti al foro del cavo | **`spessore_max_tel = 12`**: telefono da 10 mm a 2,5 mm dal fermo, spina dentro il foro | provino 28/11, telefono di prova Xiaomi 12T Pro con cover |
| Fessura tra 3ª e 4ª doga e foro del cavo | doghe uguali; costola di 0,36 mm tra foro e fessura | fessura spostata indietro di 0,84 mm (1,2 mm di materiale dietro la fessura del tenone); il foro arriva a metà della fessura (costola tolta) | conseguenza del fermo spostato |
| Fianchi | squadrati, uno solo per entrambi i lati | barre tonde e volute che salgono (`rilievo`), fianco destro e sinistro specchiati: il rilievo sta sempre fuori | richiesta 28/11; volute stampate senza supporti, `cool_min_layer_time = 10` per le punte |
| Spirali dei fianchi | strati del modello da 0,2; ogni tratto di spirale con la sua altezza e la sua ellisse: contorni storti a ogni strato, gradini disuguali, riccioli bitorzoluti in cima (prova 2) | salita a gradini interi e uguali lungo la spirale, cappello arrotondato di altezza fissa che sale tutto, cima piana al 30 % (`cima_piatta`), via le parti sotto 0,8 mm in ogni strato (`larg_min_rilievo`), strati da **0,12** (`dz_rilievo`) allineati alla stampa (primo strato 0,2, `strato_0`) | foto della prova 2 (28/11); fianco singolo 1 h 04 -> 1 h 28, piatto da 4 4 h 16 -> ~5 h 40. Da confermare con `prova_fianco_dx` |
| Seduta e schienale | spigoli vivi | bordo di sopra smussato (`r_legno = 0,6`), linguette dritte | richiesta 28/11 |
| Scritte | targa piccola, impastata | "BRUXELLES · 2026" alta 4,2 mm sulla doga davanti della seduta; nello schienale waffle 4×4 (20,4 mm) a sinistra e 12 stelle europee (cerchio Ø18, stelle da 3,6 mm, 0,8 mm di profondità) a destra; tocco di laurea sul Manneken di sinistra (`tocco = "uno"`) | richiesta 28/11; stelle da verificare con la prova 2: se si impastano, `mostra_bandiera = False` (waffle torna al centro) o un altro simbolo |

Quote funzionali (tutte uguali alla v7, lette da `panchina.py`): inclinazione telefono 65°,
seduta 6° all'indietro, pannelli 3,2 mm, luce tra i fianchi 92 mm, seduta a 46,05 mm dal tavolo,
cavo USB-C dritto 55 mm (piega a 4 mm dal tavolo), appoggio posteriore `u_coda` = 90 mm.
Forza di un dito che ribalta la panchina (in alto sullo schermo): 0,80 N per il telefono più
critico (175 mm, 170 g), da 0,99 a 1,01 N per gli altri; un tap normale è ~0,5 N.

## Stato: PRONTO PER LA SERIE (29/11)
Prova 2 della panchina, Manneken di prova e fianco con le spirali nuove stampati e approvati.
Serie di 8 panchine: fianchi e Manneken in PLA nero, seduta e schienale in PLA rovere (`STAMPE.md`).

| Cosa | Valore | Fonte |
|---|---|---|
| Tenone dei Manneken | **`gioco_tenone = 0,35`**: il tenone cresce di 0,20 mm in larghezza e spessore; la fessura nella seduta resta con `gioco_manneken = 0,55` | 29/11, `prova_tenoni_ugello04` (0,35 / 0,25 / 0,15): entra solo 0,35; con 0,55 entrava e usciva da solo |
| Profilo ugello 0,2 | nel JSON del piatto (`stampa/manneken_x10_coppie_ugello02_PLA.json`): linea 0,22, strato 0,08 (primo 0,12), velocità dimezzate, senza brim | **mai provato**: guardare il primo strato |
| Piatto fianchi sinistri | specchio della mesh del piatto destro (`tools/specchia_stl.py`, chiamato da `esporta_tutto.sh`) | agentcad rifiuta il piatto costruito con 4 fianchi sinistri (invalid_geometry) |

Restano da verificare:
1. **Bobine nuove** (nero e rovere): i giochi sono tarati sul PLA bianco. Il primo schienale in rovere
   e il primo piatto di fianchi in nero servono anche da prova dell'incastro.
2. **Manneken con lo 0,2**: con lo 0,2 il tenone viene più preciso, quindi un po' più sottile che con
   lo 0,4: se balla, `gioco_tenone = 0.25` e si riesporta solo il piatto dei Manneken.
3. **Dettagli dei Manneken a 0,2**: incisioni da 0,5 mm e zampillo da 1 mm sono una stima.

## Da verificare con una stampa di prova
- Incastri: tenuta a pressione senza colla. L'obiettivo è zero colla; se serve, solo una goccia
  sui Manneken.
- Sbalzi: nessuno oltre 55° (verificato), ma il fermo dei Manneken è in verticale sulla seduta:
  si incolla o si incastra e va guardato dal vivo.
- Pareti sottili note, **già presenti nella v7**: (la costola di 0,36 mm nella seduta è stata
  tolta il 28/11); nello schienale le lettere incise della targa
  hanno tratti sotto 0,84 mm. Cura le può stampare come singola linea o ignorare.

## File aggiornati
- Sorgente: `panchina.py`, `manneken_dati.py`; strumenti: `tools/esporta_tutto.sh`,
  `tools/verifica_assieme.py`
- Viewer per la revisione: `v2_assemblato_telefono/viewer.html`
- STL: `stl/pezzi/` (fianco_dx, fianco_sx, seduta, schienale, manneken_coppia), `stl/piatti/` (panchina_x1,
  fianchi_dx_x4, fianchi_sx_x4, sedute_x8, schienali_x6, manneken_x10_coppie), `stl/test/` (test_giunti,
  test_tenone). Esportati con `clearance = gioco_manneken = 0,55`, tranne `test_giunti`, che è
  quello già stampato.
- G-code di serie (`gcode/`, profilo `pla.json`, **205 °C**, senza brim): `fianchi_dx_x4_PLA` 5h52m 31 g e
  `fianchi_sx_x4_PLA` 5h56m 31 g (strato 0,12, primo 0,2); `sedute_x8_PLA` 8h50m 80 g; `schienali_x6_PLA`
  8h31m 90 g; `schienale_x1_PLA` 1h25m 15 g; `manneken_x10_coppie_ugello02_PLA` (ugello 0,2).
  Prove: `panchina_x1_PLA` (prova 2), `prova_manneken_ugello04_PLA`, `prova_tenoni_ugello04_PLA`, `prova_fianco_dx_PLA`.
- Render a colori della panchina montata: `png/render_finale/` (Blender, `tools/harness/render_fissi.py`).
- `gcode/test_giunti_pla.gcode` e `stampa/test_giunti_pla.json` sono il provino v1, troppo
  stretto: non stamparlo.
- Riferimento: `reference/v7_openscad/` (sorgente OpenSCAD, STL, render); esplorazione ferro
  battuto in `archivio/ferro_v8/`.
