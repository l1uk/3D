# Dosatore a pulsante per detersivo in polvere — Ender-3 V2, PLA

Premi il pulsante: la navetta porta la camera (21,25 ml) sopra l'uscita e la dose cade.
Rilasci: la molla stampata riporta la camera sotto il serbatoio, che la riempie.
Con il Persil universale (acqua media, Weingarten): 4 pressioni = 85 ml (4–5 kg), 6 pressioni ≈ 130 ml (6–7 kg).
Lavastoviglie: 1 pressione ≈ 21 ml.

## Pezzi della versione finale (cartella `stl/` e `gcode/stampati_finali/`)

| # | Pezzo | Note di stampa |
|---|---|---|
| 01 | Serbatoio (≈ 890 ml) | stampato **capovolto**, bocca larga sul piatto; attacco a baionetta (gira 60°) |
| 02 | Corpo | in piedi; tetto del canale a ponte (~47 mm) |
| 03 | Navetta v3 + pulsante | dimensionata sulle **misure reali** del corpo stampato (canale 46,0 × 34,5 mm) |
| 04 | Molla v2 (PLA, zig-zag) | 11 lamelle da 1,68 mm, precarico 8 mm; in piano |
| 05 | Tappo del corpo v3 | **in piedi** (come montato), così i bracci a scatto flettono lungo gli strati |
| 06 | Coperchio serbatoio v2 | gioco 0,5 mm per lato (il v1 era troppo stretto) |

### Molla v3 + tappo v4 (PETG, 30/11)
La molla v2 in PLA da premuta restava con 0,94 mm fra le lamelle (quasi a pacco); la curva a U arrivava a ~1,2 % di deformazione.
- **Molla v3** (`04_molla_v3.stl`, parte `spring3`): 11 lamelle **rastremate** (1,8 mm alle radici, 1,0 al centro, dove il momento
  è zero), U da 2,2 mm, libera 84 mm, a riposo 72,1 (precarico 11,9), premuta 48,9. Da premuta restano **2,0 mm** fra le lamelle;
  deformazione massima ~0,85 % (uniforme fra lamelle e U). Forza stimata in PETG: ~3,4 N a riposo, ~10 N premuto (v1 PLA: 1,5 N e funzionava).
  Stessa larghezza (38,5) e altezza (16): entra nella tasca della navetta v3 già stampata.
- **Tappo v4** (`05_tappo_corpo_v4.stl`, parte `cap4`): tappo v3 + finestra per la molla + **cappuccio** dietro, aperto sopra,
  che sporge 13 mm in più. La molla v3 è 16 mm più lunga e finisce lì: **va montata solo col tappo v4**.
  Barre di fine corsa e dentini identici al v3. Il tetto della finestra è un ponte di ~40 mm, 2 mm sopra la molla.
- G-code: `gcode/stampati_finali/04-05_molla_v3_+_tappo_corpo_v4_orecchie_PETG.gcode` (PETG 230/70, skirt, `xy_offset_layer_0=0`). Il primo tentativo senza orecchie si è staccato (centro lamella 1,0 mm, ridotto a ~0,8 dal restringimento del primo strato): ora la molla si stampa come `spring3_print`, con **orecchie** da 0,48 mm fuori dalle U e dietro le piastre di testa, da tagliare dopo la stampa. Il brim non va bene: riempirebbe gli spazi fra le lamelle.
- Verifiche al computer: nessuna interferenza a riposo e premuto (solo contatti: molla sul fondo del cappuccio, navetta sulle barre).

Montaggio: navetta nel corpo dal davanti (pulsante nel foro posteriore) → molla nella tasca della navetta →
tappo a scatto finché i dentini entrano nelle tasche sui fianchi → serbatoio a baionetta.
Funziona anche con la molla v1.

### G-code
- `gcode/stampati_finali/` — PLA 215 °C, profilo "veloce" tarato.
  **01, 02, 03 sono stati rigenerati il 30/11 con il profilo attuale**: non sono identici ai file stampati
  in origine (serbatoio ora a strato 0,28, più veloce). Il 04-05 mette molla e tappo sullo stesso piatto.
- `gcode/test_calibrazione/` — test fatti: torre temperatura, velocità × temperatura, calibrazione
  (ponti A–D × retrazione 4/6/7/8 × 230→200 °C), mini test ragnatele (23 min, da rifare con filamento nuovo/asciutto).
- `gcode/versioni_precedenti/` — tappi v1–v3 e molla v1 superati.

## Cosa abbiamo imparato su questa stampante/bobina
- Canali interni escono ~0,35 mm più stretti per lato; ponti lunghi (40+ mm) cedono ~1 mm → compensare nel modello.
- Gioco minimo da test linguetta: 0,5–0,6 mm totali; per parti che scorrono con polvere 0,35/lato.
- Velocità: pareti ok fino a 130 mm/s (≈15 mm³/s); superfici piene peggiorano sopra ~70 mm/s.
- Temperatura 200–230 °C: differenze quasi nulle → 215 °C.
- Ponti: varianti A–D simili → scelta C (35 mm/s, flusso 100 %, ventola 100 %).
- Ragnatele uguali a ogni temperatura e retrazione → con ogni probabilità **filamento umido/scadente**
  (l'ABS sulla stessa stampante non lo fa).
- Snap-fit: stampare i bracci in modo che flettano lungo gli strati, mai in piedi.
- Molle in PLA: deformazione ≤ ~1,6 %; serve precarico, altrimenti l'attrito vince.

## File sorgente (`modelli_scad/`, OpenSCAD)
- `dosatore_pulsante.scad` — **versione finale** (include `dosatore_v2.scad`). Parti: `housing`, `shuttle3`,
  `spring2`, `cap3`, `lid2`; vista `pb_assembly` con `press=0/1`. Misure reali del corpo in `tw_real`, `hs3`, ecc.
- `dosatore_v2.scad` — serbatoio, coperchio, baionetta comuni (+ versione a cassetto v2).
- `dosatore_rotante.scad` — alternativa a disco rotante (non stampata).
- `dosatore_cassetto_v1.scad` — prima versione a cassetto (serbatoio integrato).
- `test_*.scad`, `torre_temperatura.scad` — modelli dei test.

## Slicing (`strumenti_slicing/`)
- `slice_pla.py modello.stl uscita.gcode [--veloce] [--strato28] [chiave=valore ...]` — CuraEngine 5.12,
  definizione creality_ender3 con piatto 220×220, risolve le formule "value" delle definizioni.
  Modello centrato in (0,0) con z min = 0. Percorso di CuraEngine in `ROOT` all'inizio dello script.
- `check_gcode.py file.gcode` — controlli: limiti X/Y, filamento, sezione linea primo strato,
  temperature, ventola, segnaposto non risolti.
- Start G-code: quello standard Creality (non il tuo personalizzato con ritiro 2 mm + wipe).
