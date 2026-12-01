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
  di ~0,1 tra una stampa e l'altra. Soluzione: foro largo + costoline triangolari da schiacciare (NERV_DD; in realtà una sola, sulla faccia −Y: vedi 29/11) sulle facce
  piatte. Calibro `gcode/calibro_nervature_PLA.gcode` (0,3/0,4/0,5).

## Costoline tarate (29/11)
- Calibro: 0,5 → `NERV_DD = 0,5` in tutti i fori a D (ingranaggi, manovella, puleggia, croce, ruote, vite).
- Stampati (28–29/11): `gcode/piatto_meccanismi_PLA.gcode` (tutti i pezzi neri + 12 clip di prova) e `gcode/piatto_piastra_PLA.gcode`. Esito delle clip e della vite da annotare.

## Prove coi pezzi del piatto meccanismi (29/11)
- **Clip nuove (gambo 5,0, creste 5,5–5,7): nessuna entra**, in nessun foro (nemmeno due listelli, fori
  verticali). Le vecchie (4,9 / 5,4–5,6) entrano solo con molta forza. Causa: tarate sul foro nominale; un foro
  verticale da 5,3 esce reale ~5,05 (dal calibro: 5,2 già stretto per l'asta da 4,8). I puntini da 0,7 non si
  sono stampati: d'ora in poi le varianti si segnano con un cartellino a tacche.
- **Aste: girano dure nei fori tondi dei cubi** (fori orizzontali), bene nei listelli. Il foro stampato di
  lato si abbassa in cima: il calibro misurava solo fori verticali. Da decidere: fori a goccia sui fianchi dei
  cubi (per i cubi nuovi) o ripassare a mano quelli stampati con una punta da 5,5.
- **Puleggia (foro a D lungo 19): troppo dura** anche con l'asta buona; quella vecchia senza costoline era dura
  solo con un'asta più grossa. → `LUNG_NERV_DD = 6`: nei mozzi più alti di 6 (puleggia, vite, manovella) la
  costolina sta solo nel tratto centrale di 6 mm, come sul calibro.
- Scoperto al CAD: le costoline erano **una sola** (faccia piatta −Y), non due: quella su +Y veniva estrusa verso il
  basso, fuori dal mozzo. Tutti i pezzi stampati e il calibro che ha dato 0,5 sono così: si tiene una costolina.
- Calibro clip in PETG nero: `gcode/piatto_petg_PETG.gcode` (gambo 4,7, creste 5,1/5,2/5,3 = 1/2/3 tacche, 4 per
  variante, + 6 aste; 47 min, in stampa il 29/11). Puleggia corretta a parte: `gcode/prova_puleggia_PETG.gcode` (26 min).

## Prova clip PETG, giro 1 (29/11, `gcode/piatto_petg_PETG.gcode`)
- Gambo 4,7: creste 5,1 e 5,2 troppo lente, **5,3 va** ma "affonda" nei cubi (si lascia spingere oltre lo scatto) e
  due cubi uniti ruotano molto (gioco del gambo). Una clip sola resta comunque una cerniera: giunti rigidi = 2 clip.
- Aste PETG 4,8 / 3,8: un po' lente → da allargare di poco.
- Vite senza fine: filetto abbastanza buono (qualche colatura e grana); è entrata nell'asta solo limandola (stesso
  difetto della puleggia: costolina su 14 mm). Ingranamento col 30 da provare a mano.
- Giro 2: `gcode/piatto_petg_2_PETG.gcode`: clip gambo 4,8, creste 5,3/5,4/5,5 (cartellini 1–3); aste 4,9/3,9 e
  5,0/4,0 (1–2 tacche incise vicino a una punta); puleggia con costolina corta; 2 viti in PETG con la costolina
  corta, gioco del filetto 0,3 e 0,5 (1–2 tacche radiali sulla faccia di sopra). In PLA (gioco 0,3) ingrana ma
  s'impunta sulle barbette.

## Prova clip PETG, giro 2 (29/11, `gcode/piatto_petg_2_PETG.gcode`) → valori adottati
- Clip: **variante II** (gambo 4,8, cresta 5,4) ha il gioco giusto → `D_PERNO = 4.8`, `D_DENTE = 5.4`.
  Resta il difetto: una volta dentro **affonda** (la clip è liscia, lunga 10 mm, e il cubo è cavo: si lascia
  spingere tutta in un cubo). Serve un fermo a metà clip (collarino) → vedi proposta in chat del 29/11 sera.
- Aste: 4,9 / 3,9 (1 tacca) tengono bene nei fori a D ma **faticano a girare nei cubi**. Nel foro a D il tondo non
  tocca (foro 5,45): la presa la danno solo i piatti → si separano le due misure: `D_ASSE = 4.85` (gira nei
  cubi, via di mezzo tra 4,8 e 4,9), `PIATTI_ASSE = 3.9` (presa nei mozzi).
- Viti senza fine: in PETG le imperfezioni sono minori ma non sparite; **ingranano** (provata a mano col pignone).
  Va meglio la **gioco 0,5** (2 tacche) → default di `vite()`.

## Piatto di produzione PETG (30/11, `gcode/piatto_kit_petg_PETG.gcode`) → prova del collarino
- Fori a D in PETG (costolina 0,5, gioco 0,65 tarati sul PLA) + aste PETG 4,85/3,9: **ballano** (gioco di rotazione
  e su/giù invertendo il verso) su ingranaggi, ruote, croce; il 30 con la vite si muove un po' mentre gira.
  → `calibro_piatti()`: stringe solo le facce piatte (0,65/0,55/0,45/0,35, tacche 1–4).
  **Poi:** le aste II del giro 2 (5,0/4,0) tengono bene nei mozzi PETG nuovi (troppo grosse nei cubi): la presa
  la danno solo i piatti → `PIATTI_ASSE = 4.0` col tondo 4,85. Calibro tolto dalla prova, al suo posto 6 aste.
- Aste 4,85 nei cubi: alcuni fori stretti, altri giusti, anche sullo stesso cubo (sono i fori orizzontali,
  schiacciati in stampa) → fori laterali **a goccia** (`blocco(goccia=True)`).
- Ingranaggi fluidi, ma i cubi uniti ruotano: vanno tenuti a mano → **collarino** sulla clip (Ø6,2 × 1,2,
  tagliato dai piatti) e **sedi a croce** profonde 0,65 su tutte le facce esterne dei cubi: la clip non affonda
  e i cubi non ruotano (a scatti di 90°). Ø6,2 entra anche nella svasatura Ø6,4 di listelli e piastre
  (lì fa da battuta ma non blocca la rotazione).
- Prova: `gcode/prova_collare_petg_PETG.gcode` (8 clip + 6 aste 4,85/4,0) e `gcode/prova_collare_pla_PLA.gcode`
  (3 cubi, sede con gioco 0,2/0,35/0,5 = tacche 1–3).

## Prova del 1/12 (`gcode/prova_collare_petg_PETG.gcode`): aste 4,85/4,0 → **adottate**
- Negli ingranaggi PETG: entrano, appena morbide, ma girando non si muovono. Nei cubi vecchi e negli ingranaggi
  PLA: molto meglio delle precedenti. Le aste del `piatto_kit_petg` (piatti 3,9, anche le 4 lunghe) vanno
  sostituite → `gcode/piatto_aste_petg_PETG.gcode` (10 da 40 + 4 da 70).
- Clip col collarino (PETG): il collarino si ferma sulla faccia del cubo (non affonda più), lo scatto tiene.
  Da provare coi cubi con la sede a croce (`gcode/prova_collare_pla_PLA.gcode`): facce a contatto e rotazione.

## Piatto aste di produzione (1/12, `gcode/piatto_aste_petg_PETG.gcode`) → misure dei pezzi neri CHIUSE
- Vite con costolina **0,3** (1 tacca): l'asta 4,0 entra e tiene → `NERV_VITE = 0.3` (default).
- Aste lunghe 70 (4,85/4,0): tengono negli ingranaggi, girano nei cubi. Puleggia e manovella: ok con le aste nuove.

## Cubi di prova con la sede a croce (1/12) → `GIOCO_SEDE = 0.2`
- Coppia 1+2 (sedi 0,2 + 0,35): la clip col collarino entra, facce a contatto, ruotano appena e solo con forza →
  sede più stretta, 0,2. Piatto `gcode/piatto_struttura_2_PLA.gcode` (16 cubi + 4 travi + piastra 5×5).
- Da confermare: asta nei fori laterali a goccia; prova del braccio a sbalzo col secchio pieno.
- **Ma col test a mano i cubi girano lisci come prima**: il collarino TONDO (disco Ø6,2 tagliato dai piatti) sporge
  dalla croce solo 0,2 mm negli angoli interni, che in stampa vengono arrotondati → non blocca niente.
  → **collarino RETTANGOLARE** 6,2 × 3,8 a spigoli vivi (spigoli a 3,6 dal centro, bracci della croce larghi 4):
  al CAD tocca la sede da 2–3° in su. Non entra più nella sola svasatura tonda → sede a croce anche su listelli e
  piastre (`piastra(..., sede=)`): `gcode/piatto_listelli_2_PLA.gcode`. Prova: `gcode/prova_collare_2_petg_PETG.gcode`
  (6 clip, nei 3 cubi di prova già stampati).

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
