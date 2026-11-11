# Copritasto clacson: stato delle misure

Aggiornato al 2026-11-11, versione modello `v39_linguette_49` (specchiata) /
`v40_linguette_49_orig` (originale). Sorgente: `tasto.py`.

## Sistemato

| Cosa | Prima | Ora | Fonte |
|---|---|---|---|
| Linguette, larghezza in alto | 4,3 (cifra letta male) | **4,9** | PDF, confermato a voce |
| Linguette, forma del dente | invito curvo | **parete verticale 1,18 + smusso dritto**, base 2,13 | dettaglio nel PDF |
| Altezza da terra, testata alta | 18,9–19,0 | **18,72** (obiettivo 18,71) | `schema.png` |
| Altezza da terra, testata bassa | 15,9–16,1 | **15,65** (obiettivo 15,61) | `schema.png` |
| Raccordo tetto/testata sul lato corto alto | spigolo vivo | **arrotondato, R 4** (la testata bassa resta viva) | `schema.png` e schizzo vecchio |

Note:
- Le altezze sono misurate dalla punta dei piedini, con gambe lunghe 9.
- Per ottenere 18,71 il bordo davanti della testata alta è tornato a 10,07, quasi il 10,08 dello
  schizzo vecchio: quella quota era presa prima del raccordo.
- Il guscio è spesso almeno 1,23 mm ovunque, 1,78 nella testata arrotondata.
- Le linguette restano invariate per: lunghezza 9, spessore 2,12, larghezza in fondo 3,17,
  larghezza col dente 3,11, dente alto 2,54.

## Cosa manca

### 1. Pianta: forma del contorno visto dall'alto (priorità alta)

Le due "diagonali" di `schema.png` sono aperture del calibro sugli spigoli:

- **41,17** (basso-sinistra ↔ alto-destra): è l'apertura massima, quindi è affidabile. Il modello fa
  **40,74**, cioè 0,4 mm in meno: probabilmente quei due angoli sono meno arrotondati di quanto stimato.
- **32,18** (alto-sinistra ↔ basso-destra): non è l'apertura massima. Sul modello quella coppia di
  spigoli va da 29,2 a 39,6 a seconda dell'inclinazione del calibro. Ruotando di circa 10° il
  modello dà 32,13, quindi la misura non lo contraddice, ma non basta per correggerlo.

I raggi dei 4 angoli sono ancora **stime** (7,0 / 6,6 / 6,5 / 9,2 mm).

**Serve, in ordine di preferenza:**
1. Il pezzo capovolto sullo **scanner piano**, oppure una foto **perpendicolare dall'alto** con un
   righello appoggiato accanto, alla stessa altezza del bordo. Ne ricalco il contorno.
2. In alternativa, i **raggi dei 4 angoli** (con un calibro raggi o una sagoma), oppure per ogni
   angolo la distanza tra i due punti dove il dritto diventa curvo.

### 2. Linguette: larghezza in fondo (da confermare)

Il PDF dice **3,17** e il modello ha 3,17. Il pezzo stampato misura 3,2, coerente con la stampa.
Se sul pezzo **originale** quella larghezza è **sotto i 3 mm**, serve il valore esatto. Va misurato
sul fondo della gamba, appena sopra il dente, sul lato largo.

### 3. Da verificare con una stampa di prova

- **Spessore della gamba (2,12) e sporgenza del dente (0,99):** decidono quanto forte fa lo scatto.
  Se entra troppo duro o non tiene, si regola di 0,1–0,2 mm.
- **Raggio della testata alta (R 4):** ricavato dallo schizzo, non misurato. Se l'originale è più o
  meno tondo, basta il raggio o una foto di lato.

## File aggiornati

- `tasto_clacson.stl`, `tasto_clacson_specchiato.stl`: entrambi chiusi e senza buchi.
- `gcode/*_P1S_ABS.gcode`: rigenerati, 0h 21m e 4,5 g. Servono solo come stima: per la P1S usare
  Bambu Studio.
- **Non aggiornati:** i render del portfolio in `png/` e `PULSANTE.zip`, che mostrano ancora la
  versione precedente.
