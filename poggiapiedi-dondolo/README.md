# Poggiapiedi a dondolo da scrivania

Poggiapiedi inclinato a dondolo, **un pezzo per piede**, stampabile su Ender 3 V2 (piatto 220 × 220).
Tutto si monta a incastro, senza colla. Due modalità: **dondolo libero**, oppure **fisso** a un angolo
scelto con una coppia di piedini (tallone + punte) che si incastrano sotto i fianchi.

![Dondolo](render/dondolo.png)

## Misure (per piede)

| | |
|---|---|
| Piano | 140 × 290 mm (pensato per scarpa 43) |
| Altezza | ~5 cm lato tallone, ~13 cm lato punte |
| Dondolo libero | da ~5° a ~25° |
| Con i piedini | fisso a 8°, 12°, 15°, 18° o 22° |

## Trovare l'angolo giusto

Sulla faccia esterna di ogni fianco è incisa una **scala dei gradi** (tacche da 6° a 24°, numeri su 8, 12, 15, 18, 22).
Mentre usi il dondolo, guarda quale tacca tocca il pavimento: è l'inclinazione del piano in quel momento.
Quando trovi l'angolo comodo, stampa i piedini di quell'angolo (o generali per un valore diverso, vedi sotto).

![Scala dei gradi](render/scala_gradi.png)

## Cartelle

- `normale/`: listelli piatti, stampa normale (strati piani).
- `non_planare/`: listelli **a conca** (4 mm) da finire con gli ultimi strati non planari. Gli altri pezzi sono identici a `normale/`.
- `*/piedini/`: coppie di piedini per bloccare l'angolo (`piedino_<angolo>gradi_tallone/punte.stl`).
- `*/test/`: pezzi di prova per tarare il gioco degli incastri (0,2 / 0,3 / 0,4 mm, inciso sul pezzo: valori per l'ugello 0,6).
- `sorgenti/`: modello OpenSCAD parametrico (`poggiapiedi_dondolo.scad`) e sezione illustrativa (`sezione_np.scad`).
- `render/`: immagini.

## Pezzi da stampare

| File | Per piede | Totale (2 piedi) | Orientamento |
|---|---|---|---|
| `fianco_anteriore.stl` | 2 | 4 | già in piano |
| `fianco_posteriore.stl` | 2 | 4 | già in piano |
| `listello.stl` (normale) | 9 | 18 | faccia d'appoggio sul piatto |
| `listello_conca.stl` (non planare) | 9 | 18 | faccia d'appoggio verso l'alto, scanalatura a V sotto (niente ponti) |
| `piedini/piedino_<N>gradi_tallone.stl` + `_punte.stl` | 1 coppia per angolo (opzionale) | 2 coppie per angolo | fondo piatto sul piatto, già orientati |

## Ordine consigliato

1. **Test del gioco**: stampa `test/test_coda_*` e `test/test_listello_*` nei tre giochi.
   Scegli il più piccolo che si monta a mano senza forzare.
   Se non è 0,2 mm, rigenera gli STL con `-D cl=<valore>`.
2. Versione non planare: stampa **un solo** `listello_conca.stl` come prova prima degli altri 17.
3. Fianchi e listelli, poi solo i piedini degli angoli che ti servono (non serve stamparli tutti).

## Stampa

**Modifiche del 2/12/2026** (rispetto al primo disegno): 9 listelli invece di 11 (spazi da ~10 mm);
scanalature antiscivolo spostate sulla faccia d'appoggio (prima erano tunnel chiusi dentro il listello);
listello a conca con scanalatura a V sotto; piedini svuotati (quello da 22° punte da 285 a 133 cm³);
prove del gioco 0,2 / 0,3 / 0,4 per l'ugello 0,6. Impostazioni di stampa con l'ugello 0,6 (PETG 235 °C,
linea 0,6, strati 0,3) in `stampa/piatto_test_giochi_ugello06_PETG.json`.

- Ugello: va bene **0,6 mm** (strato 0,3): più veloce e pareti più robuste. In quel caso stampa i test
  di incastro con lo stesso ugello (di solito serve un po' più gioco) e alza la temperatura di 5–10 °C.
- Materiale: **PETG** (niente PLA: sotto carico costante si deforma nel tempo).
- Fianchi: 3–4 perimetri, riempimento 25–30 %.
- Listelli: 3 perimetri, riempimento 20 %.
- Piedini: 3 perimetri, riempimento 10–15 %. La traversa è una vasca aperta in alto (pareti 4, fondo 3): il carico passa dalle scarpette sui fianchi.
- Sotto i fianchi e sotto i piedini: gomma o feltro adesivo (silenzio, niente graffi, niente scivolamenti).

## Montaggio

1. Unisci metà anteriore e posteriore di ogni fianco facendo scorrere la coda di rondine.
2. Incastra i listelli nelle tacche: le "gambe" abbracciano i due fianchi. Il listello centrale
   cade sul giunto e lo blocca.
3. Per bloccare l'angolo: inclina il dondolo e infila **entrambi** i piedini dello stesso angolo sotto i fianchi
   (uno lato tallone, uno lato punte). L'angolo è inciso sotto ogni piedino.

Perché due piedini e non uno: con un solo blocco l'appoggio a terra è corto e, se il peso del piede
cade fuori, il pezzo riprende a dondolare. Con la coppia l'appoggio copre quasi tutta la profondità.

## Rigenerare i file

```sh
openscad -D 'vista="fianco_ant"' -o fianco_anteriore.stl sorgenti/poggiapiedi_dondolo.scad
openscad -D 'vista="listello_conca"' -D conca=4 -o listello_conca.stl sorgenti/poggiapiedi_dondolo.scad
openscad -D 'vista="piedino_tallone"' -D ang_blocco=20 -o piedino_20gradi_tallone.stl sorgenti/poggiapiedi_dondolo.scad
openscad -D 'vista="piedino_punte"'   -D ang_blocco=20 -o piedino_20gradi_punte.stl   sorgenti/poggiapiedi_dondolo.scad
```

Viste disponibili: `libero`, `bloccato`, `esploso`, `fianco_ant`, `fianco_post`, `listello`,
`listello_conca`, `piedino_tallone`, `piedino_punte`, `test_coda`, `test_listello`.
Angoli possibili con i piedini: tra circa 5° e 25°.
Parametri principali in testa al file: `W`, `D`, `R` (quanto dondola), `a`, `zc` (altezza), `cl` (gioco), `conca`.

![Listelli non planari](render/listelli_non_planari.png)
