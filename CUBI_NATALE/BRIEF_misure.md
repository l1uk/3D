# CUBI_NATALE: stato delle misure

Aggiornato al 2026-11-25, versione modello `v3_piatto_test_v2`. Sorgente: `kit.py`; assiemi e render: `tools/assiemi.py` (argano, gru, catapulta, catalogo) → `png/<nome>/`.

Kit di costruzione a pezzi base (listelli, cubi, piastre, perni, assi, ingranaggi) con cui si montano modelli meccanici
(gru, catapulta, ponte levatoio, mulino…) e infine la "parete delle macchine" con le biglie. Ispirazione voxel generica.

## Sistema (scelte fatte)
| Cosa | Valore | Perché |
|---|---|---|
| Griglia | 15 mm | Ingranaggi m 1,5 cadono sulla griglia: z1+z2 = 20·n |
| Spessore unico | 5 mm (parete dei cubi, listelli, piastre) | Un solo tipo di perno unisce qualsiasi coppia di pezzi |
| Cubi | cavi, parete 5, foro Ø5,2 su ogni faccia, svasatura Ø6,4×0,8 all'interno | La cresta del perno scatta lì; i perni non sporgono nella cavità |
| Listelli, piastre | pieni, 5 mm, fori svasati su entrambe le facce | Reversibili: nessun lato giusto |
| Perno | lungo 10 (a filo), gambo Ø4,9, cresta 5,4/5,5/5,6 negli ultimi 0,8 mm | Stampato sdraiato sui piatti, i bracci flettono nel piano degli strati |
| Asse | doppio piatto Ø4,8 / 3,8 | Gira nei fori (gioco 0,4), blocca i mozzi (gioco 0,2) |
| Ingranaggi | m 1,5, α 20°, 10 denti x=+0,3 e 30 denti x=−0,3, spessore 6 | 10+30 a 30 mm = 1:3. Verificato al CAD: 0 interferenza, gioco 0,14 |
| Speciali | manovella, rocchetto, gancio, cucchiaio (stampato in piedi) | |

Modelli montati al CAD senza interferenze: argano, gru (5 perni), catapulta (12 perni). Distinte stampate da `assiemi.py`.

Catapulta con fermo regolabile: spalle = 2 piastre 5×2 in piedi, fulcro nel foro 1 del braccio (listello 7), elastico
dal foro 0 a un paletto nella piastra base (spostabile = potenza). Fermo = asse in uno dei 3 fori (calcolati, verificati al CAD):
pallonetto (dy −15, dz +15) lancio ~73°; gittata (0, +15) ~42°; teso (0, +30) ~19°. Stime: 1–1,5 m con elastico
corto, 2–3 m con corsa lunga e 2 elastici (da provare). Proiettili leggeri, non biglie di vetro.

## Materiali e colori
PLA bianco = struttura (cubi, travi); nero = meccanica (perni, assi, ingranaggi, manovella), in ABS nero se il PLA non regge.
Niente cambi filamento a metà stampa: un colore per pezzo.
Dal 28/11 **tutti i prototipi in PLA bianco**; PETG solo se serve davvero o alla fine per i colori.

## Esito del primo piatto di test (2026-11-26)
- Le aste NON entrano nei fori a D di ingranaggi, rocchetto e manovella: gioco 0,2 troppo stretto (fori verticali
  stampati più piccoli, asta sdraiata più grossa). → calibro `gcode/calibro_fori_PLA.gcode` (gioco 0,3–0,7 a D,
  tacche 1–5 davanti; tondi 5,2/5,4/5,6, tacche 1–3 dietro). Poi si aggiorna GIOCO_DD (e D_FORO se serve).
- Clip in PLA poco flessibili: vanno stampate in PETG.
- La proprietaria preferisce stampare **senza brim**: affettare i pezzi del kit con `adhesion_type=skirt`.

## Calibro fori (2026-11-27) → valori adottati
- Fori tondi: 5,2 stretto, 5,4 un po' largo → **D_FORO 5,3**. Clip spostate di +0,1 (gambo 5,0, creste 5,5/5,6/5,7)
  per mantenere lo stesso gioco e lo stesso scatto.
- Fori a D: 0,6 non entra (da tutte e due le facce), 0,7 troppo largo → **GIOCO_DD 0,65** + smusso d'imbocco 0,5
  a 45° su entrambe le facce dei mozzi (`foro_mozzo`).
- Verifica: `gcode/piatto_argano_PLA.gcode` (ingranaggi 10/30, manovella, rocchetto, 2 aste; 1 h 38, 15 g, senza brim).

## Piatto argano (28/11) → costoline nei fori a D
- Con GIOCO_DD 0,65 le aste nuove scorrono libere (trascinano, ma non tengono in asse); le vecchie meno: le aste variano
  di ~0,1 tra una stampa e l'altra. Soluzione: foro largo + 2 costoline triangolari da schiacciare (NERV_DD) sulle facce
  piatte. Calibro `gcode/calibro_nervature_PLA.gcode` (0,3/0,4/0,5).

## Costoline tarate (29/11)
- Calibro: 0,5 → `NERV_DD = 0,5` in tutti i fori a D (ingranaggi, manovella, puleggia, croce, ruote, vite).
- In coda: `gcode/piatto_meccanismi_PLA.gcode` (tutti i pezzi neri + 12 clip di prova) e `gcode/piatto_piastra_PLA.gcode`.

## Manuale (LaTeX, `manuale/`)
- `latexmk -lualatex manuale.tex` in `manuale/`; immagini da `tools/manuale.py <modello> --render`
  (pezzi veri, passi "esplosi" con frecce, sfondo trasparente, icone dei pezzi).
- **Regola di progetto trovata col manuale (28/11):** la manovella ha il manico a ~33 mm dall'asta: l'asta della
  manovella deve stare ad almeno ~37 mm da terra e lontano da spago/gancio. `manuale.py` controlla il giro completo
  (ogni 30°). Argano rifatto così (3 cubi: colonna cubo+cubo+trave, manovella davanti, puleggia dietro sopra il piede).
  **La gru dei render (`assiemi.py gru`) ha ancora il difetto** (asta a 27,5 mm sulla piastra): da rifare prima del suo capitolo.

## Notte 28–29/11: idee e capitoli
Vedi `IDEE.md`: manuale con argano, gru (rifatta), mulino (croce, pezzo nuovo), catapulta (in griglia), "Inventa tu".
Vite senza fine disegnata e verificata al CAD, da provare in stampa (`gcode/piatto_novita_PLA.gcode`).

## Cosa manca
1. Esito del piatto di test: quale variante di dente scatta bene (1, 2 o 3 puntini).
2. Decidere il modello principale del manuale (ascensore della miniera o mulino) e i pezzi del catalogo.
3. Blocco motore (motoriduttore TT + 2×AA): misure dal pezzo reale.

## Da verificare con la stampa di prova (`gcode/piatto_test_PLA.gcode`, ~3 h 55, 33 g PLA, 205 °C)
- Perni: si infilano a mano? Scattano? Si tolgono senza rompersi? In PLA i bracci sono al limite (interferenza 0,1–0,2 per braccio, deformazione ~3%): se si rompono → ABS nero o cresta più bassa.
- Listello da 5: perno listello-cubo e listello-listello, scatto nella svasatura.
- Asse nel foro del cubo: gira libero senza ballare troppo?
- Ingranaggi, manovella, rocchetto: forzamento sull'asse (non devono slittare), argano 1:3 con trave da 3.
- Fori orizzontali dei cubi: rotondi o schiacciati in cima?

## File aggiornati
- `piatto_test.stl`, `finale/piatto_test.{step,glb,png}`, `gcode/piatto_test_PLA.{gcode,png}`
