# Bomboniera panchina porta-telefono: stato delle misure
Aggiornato al 2026-11-19, versione modello `v2_assemblato_telefono`. Sorgente: `panchina.py`
(+ `manneken_dati.py`). Il design è il v7 OpenSCAD (`reference/v7_openscad/`) portato in
build123d senza cambiarlo: stesse quote, stessi incastri.

## Sistemato
| Cosa | Prima | Ora | Fonte |
|---|---|---|---|
| `clearance` (linguette seduta/schienale nei fianchi) | 0,15 mm (ipotesi) | **0,55 mm** | provino `test_giunti_v2` in PLA, ugello 0.4: la linguetta entra tra i fori da 0,50 e 0,60 (stampato il 19/11) |
| Provino giunti | 0 ... 0,30 mm: nessuna linguetta entrava | 0,20 ... 0,80 mm | v1 troppo stretto: la linguetta stampata è spessa 3,28 mm (16 strati) e i fori vengono piccoli |
| Manneken | non manifold (2 tasche di incisione si toccavano in un vertice) | manifold | tasche separate di 0,04 mm (`mp_sep`) |
| Contorni | 0,004 mm di tolleranza, build agentcad ~30 min | `tol_contorni = 0,01` mm, ~4 min | Manneken da 3100 a 840 facce, volume invariato |
| Piatti larghi (`panchina_x1`, `fianchi_x4`) | brim 6 mm: uscivano dal piatto (X fino a 220) | brim 1 mm: X 3,6 ... 216,4 | G-code verificato |

Quote funzionali (tutte uguali alla v7, lette da `panchina.py`): inclinazione telefono 65°,
seduta 6° all'indietro, pannelli 3,2 mm, luce tra i fianchi 92 mm, seduta a 46,05 mm dal tavolo,
cavo USB-C dritto 55 mm (piega a 4 mm dal tavolo), appoggio posteriore `u_coda` = 90 mm.
Forza di un dito che ribalta la panchina (in alto sullo schermo): 0,80 N per il telefono più
critico (175 mm, 170 g), da 0,99 a 1,01 N per gli altri; un tap normale è ~0,5 N.

## Cosa manca (in ordine di priorità)
1. **Giochi del tenone dei Manneken** (`gioco_manneken`, ora 0,55 **provvisorio** = `clearance`).
   Si tara stampando `stl/test/test_tenone_ugello02.stl` con l'ugello 0.2 (layer 0.08) e
   provando i 3 tenoni nelle fessure della striscia del provino già stampato (0,10 ... 0,50 mm).
   Se nessun tenone entra neanche nella fessura da 0,50 serve una striscia più larga.
   Serve anche un profilo di slicing per l'ugello 0.2: `tools/slicing/profili/` ha solo PLA e
   ABS da 0.4.
2. **Valore esatto della clearance**: il provino dice "tra 0,50 e 0,60". 0,55 è il punto di
   mezzo, scelto senza altri dati. Se l'incastro balla o è duro si cambia solo `clearance`.
3. **Misure col calibro** del provino stampato (spessore e larghezza della linguetta, fori da
   0,50 e 0,60): dicono di quanto sbaglia la stampante in X/Y e in Z, e servono anche per gli altri
   progetti.
4. **Prova completa su macchina**: una `panchina_x1` più una coppia di Manneken. Verificare fermo
   anti-scivolamento, passaggio del cavo USB-C e stabilità al tocco sullo schermo: oggi sono
   calcolati e controllati al computer, non provati.
5. **Dettagli dei Manneken a 0.2**: incisioni (0,5 mm di profondità) e zampillo da 1 mm sono una
   stima di stampabilità. Se vengono impastati, alzare `mp_soglia` o la `prof_dettagli`.

## Da verificare con una stampa di prova
- Incastri: tenuta a pressione senza colla. L'obiettivo è zero colla; se serve, solo una goccia
  sui Manneken.
- Sbalzi: nessuno oltre 55° (verificato), ma il fermo dei Manneken è in verticale sulla seduta:
  si incolla o si incastra e va guardato dal vivo.
- Pareti sottili note, **già presenti nella v7**: nella seduta tra il foro del cavo e la fessura
  della terza doga resta una costola di 0,36 mm; nello schienale le lettere incise della targa
  hanno tratti sotto 0,84 mm. Cura le può stampare come singola linea o ignorare.

## File aggiornati
- Sorgente: `panchina.py`, `manneken_dati.py`; strumenti: `tools/esporta_tutto.sh`,
  `tools/verifica_assieme.py`
- Viewer per la revisione: `v2_assemblato_telefono/viewer.html`
- STL: `stl/pezzi/` (fianco, seduta, schienale, manneken_coppia), `stl/piatti/` (panchina_x1,
  fianchi_x4, sedute_x8, schienali_x6, manneken_x10_coppie), `stl/test/` (test_giunti,
  test_tenone). Esportati con `clearance = gioco_manneken = 0,55`, tranne `test_giunti`, che è
  quello già stampato.
- G-code PLA 0.4 (`gcode/`, profilo `pla.json`, **205 °C** per la bobina nuova dal 27/11): `test_giunti_pla_v2` 1h09m 9,4 g;
  `panchina_x1_PLA` 4h37m 44,5 g; `fianchi_x4_PLA` 4h14m 37,6 g; `sedute_x8_PLA` 9h21m 84,2 g;
  `schienali_x6_PLA` 8h11m 94,8 g. Non esiste ancora il G-code dei Manneken (0.2).
- `gcode/test_giunti_pla.gcode` e `stampa/test_giunti_pla.json` sono il provino v1, troppo
  stretto: non stamparlo.
- Riferimento: `reference/v7_openscad/` (sorgente OpenSCAD, STL, render); esplorazione ferro
  battuto in `archivio/ferro_v8/`.
