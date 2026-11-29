# Officina Morgan: idee e stato (brainstorming del 28–29/11/2026)

Tutto in `kit.py` (pezzi), `tools/manuale.py` (montaggi, controlli, render), `manuale/` (LaTeX).
Regole verificate a ogni modello: nessuna interferenza; la manovella fa il giro completo senza toccare
niente (tavolo compreso); i bracci mobili arrivano dove devono senza urtare.

## Modelli nel manuale (Parte 2 "Costruisci")
| Modello | Meccanismo / cosa insegna | Pezzi particolari | Stato |
|---|---|---|---|
| 1. Argano | riduzione 1:3 + leva della manovella (×18 in tutto) | — | completo, 8 passi, 4 esperimenti |
| 2. Gru | argano + braccio girevole + contrappeso (peso × distanza) | piastra 5×5 | completo, 7 passi, 3 esperimenti |
| 3. Mulino a manovella | moltiplica 1:3, perché le pale piatte non fanno vento | **croce** (nuova) | completo, 5 passi, 4 esperimenti |
| 4. Catapulta | energia elastica, leva, angolo di lancio (fermo regolabile a 73°/42°/19°) | cucchiaio, piastre 5×2 | completo, 7 passi, 4 esperimenti + tabella |
| 5. Macchinina a elastico | energia arrotolata nell'elastico, attrito delle gomme, carico | **ruota** Ø28 (nuova) | completo, 4 passi, 4 esperimenti |
| "Inventa tu" | 8 schede-idea senza istruzioni + pagina a quadretti da 15 mm | — | completo |

## Pezzi nuovi di stanotte
- **Croce** (`parte=croce`): 5 quadretti, foro a D al centro (gira con l'asta), 4 fori tondi a 15 mm. Fa girare
  i pezzi bianchi: pale, eliche, sbarre, ruote panoramiche. Usata nel mulino.
- **Vite senza fine** (`parte=vite`): m 1,5, Ø primitivo 15, lunga 14 (3 passi). Ingrana col 30 denti a **30 mm**
  (in griglia), angolo d'elica 5,7° → **autobloccante**. Al CAD: 0 interferenza su un giro intero (gioco 0,3).
  **Da stampare in piedi e provare**: fianchi del filetto a ~20° dall'orizzontale, sbalzo di 3,4 mm.
  **29/11: provata in PETG, ingrana** (anche col pignone da 10, a mano); colature e barbette troppo piccole per
  dar fastidio → **entra nel kit** (2 viti nel piatto `piatto_kit_petg`) e nel manuale. Modelli candidati:
  - **Ascensore della miniera** (vite + 30 = 1:30): il carico resta su quando molli la manovella. Esperimento:
    stesso peso con l'argano 1:3 (scende da solo) e con la vite (resta fermo).
  - **Ponte levatoio**: piastra incernierata su una clip (qui la rotazione della clip serve) tirata da uno spago
    che si avvolge sull'asta del 30: si ferma a qualsiasi altezza.
  - **Giostra o ruota panoramica lenta** (vite + 10 = 1:10, interasse 15 mm = un quadretto: da provare montata
    nei cubi, col 10 corretto l'interasse ideale è 15,45).
- **Ruota** (`parte=ruota`): Ø28 (due ruote a 30 mm con 2 mm d'aria; Ø40 si toccavano), foro a D con costoline,
  gola per un elastico-gomma, 5 fori di alleggerimento. Usata nella macchinina.
- `gcode/piatto_novita_PLA.gcode`: croce, 2 viti, 2 listelli da 5, 4 ruote (3 h 26, 28 g).

## Da fare prima di altri modelli
1. **Costoline dei fori a D**: esito del calibro (nel piatto della notte) → `NERV_DD` → ristampare ingranaggi,
   manovella, puleggia (e la croce, che ha lo stesso foro).
2. **Clip in PLA**: se scattano male, ammorbidirle nel disegno (fessura più lunga o cresta più bassa).
3. **Vite**: provare la stampa. Se il filetto viene bene → modello "ponte levatoio" o "argano che non torna
   indietro" (vedi sotto). Se cola → angolo dei fianchi più ripido sulla vite (verificare di nuovo
   l'ingranamento al CAD) o vite stampata in due metà.

## Idee per altri modelli, in ordine di fattibilità
| Idea | Pezzi nuovi | Note tecniche | Fatica |
|---|---|---|---|
| **Contagiri 1:9** | 1 ingranaggio piccolo + 1 grande in più | coppie 10+30 in cascata (asta intermedia con grande+piccolo); i 3 assi a 30 mm non possono stare su una sola trave da 3 → telaio a L | bassa |
| **Passaggio a livello** | — | croce + listello sull'asta del 30 denti; scheda in "Inventa tu" | bassa |
| **Carrucola / paranco** | 1–2 pulegge in più | la puleggia su un'asta libera nei fori tondi fa da carrucola; paranco con 2 pulegge = forza ×2 | bassa |
| **Ponte levatoio / argano autobloccante** | vite | serve una "gabbia": vite su un'asta lungo X tra due supporti con una cella libera, ingranaggio su un'asta lungo Y tra altri due supporti, 30 mm più su. La punta della vite (r 9) sporge 1,5 mm nelle celle vicine: i supporti dell'ingranaggio non possono stare nelle colonne accanto alla vite → serve un ponte di listelli sopra | media |
| **Martello del fabbro / pistone** | camma (disco eccentrico con foro a D) | la camma su un'asta alza un listello incernierato; giro di manovella = un colpo | media |
| **Porta scorrevole / gru che trasla** | cremagliera (listello dentato m 1,5) | il piccolo da 10 sulla cremagliera: 1 giro = 47 mm | media |
| **Trapano / frullino a 90°** | coppia di ingranaggi conici | cambia l'asse di 90°; conici m 1,5 stampabili piatti | media-alta |
| **Blocco motore** | scatola per motoriduttore TT + portapile 2×AA | uscita con foro a D compatibile con l'asta | media (da comprare il motore) |
| **Parete delle biglie** | canali, imbuto, scambio, ascensore a palette | il gran finale pensato all'inizio; tanti pezzi e tante ore: dopo Natale | alta |

## Motori termici (idee del 28/11, tutte dopo Natale)
Limiti: il PLA si ammorbidisce a ~55–60 °C, quindi niente fiamme o acqua bollente vicino ai pezzi in PLA. Un motore
termico vero dà pochi milliwatt: muove il suo volano, non gli ingranaggi del kit. Per Natale al massimo una scheda
"come funziona un motore" in "Inventa tu".

| Idea | Termico? | Pezzi nuovi / da comprare | Note tecniche | Fatica |
|---|---|---|---|---|
| **Motore "a vista" (pistone, biella, manovella)** | modello del meccanismo, a manovella | cilindro (pezzo nuovo: la cavità del cubo è solo 5 mm), pistone, ingranaggi da **20 e 40 denti** per l'albero a camme, camme, valvole (listelli) | biella = listello; il 4 tempi vuole l'albero a camme a 1:2: 20+40 → interasse 45 mm, in griglia (z1+z2 = 60). Riusa la camma del "martello del fabbro". Si vedono i 4 tempi girando piano | media |
| **Ruota a elastici scaldata** | sì (gli elastici scaldati si accorciano) | mozzo con ganci per i raggi di elastico, supporto della lampada | il mozzo è montato fuori centro: col calore da un lato gli elastici da quella parte si accorciano, il baricentro si sposta e la ruota gira da sola. Lampada a incandescenza o IR, il mozzo in PLA lontano dal calore. **Da provare prima** con elastici veri | media |
| **Barchetta pop-pop (toc-toc)** | sì, vapore | scafo stampato; caldaia in lamierino o tubetto di rame (Ø 3–4); lumino | la caldaia e la fiamma stanno lontane dal PLA (o il supporto del lumino in metallo). Serve un adulto e una vasca d'acqua | media |
| **Stirling a bassa ΔT (tazza d'acqua calda)** | sì | 2 dischi di alluminio, siringa di vetro o membrana di lattice per il pistone di potenza, cuscinetti piccoli | il corpo in ABS o PETG, non in PLA (acqua a 70–80 °C); il pistone stampato non tiene l'aria, da qui siringa o membrana. Il volano stampato va bene, uscita col foro a D solo da vedere | alta |
| **Pistoni a siringhe** (non termico, alternativa facile) | no, idraulica | siringhe da 10–20 ml, tubetto, supporti a clip per le siringhe | bracci, pinze, ponte che si alza: "la forza che si sente in mano". Supporti con fori in griglia da 15 | bassa |

Ordine consigliato: motore a vista (primo aggiornamento, nessun rischio, insegna davvero come funziona un motore)
→ ruota a elastici (esperimento termico vero e semplice) → Stirling solo se si comprano i pezzi.

## Ampliare il progetto (idee del 29/11)
Prima si chiudono le prove (clip, aste, puleggia) e la produzione del kit: è il regalo. Poi, nell'ordine sotto.

### Laboratorio degli ingranaggi (candidato per Natale: ~2 h di stampa)
Un capitolo di esperimenti più che un modello: con pochi pezzi in più si capiscono rapporti, verso e forza.
Ingranaggi m 1,5 in griglia: interasse = 0,75 × (z1 + z2), deve essere un multiplo di 15.
| Esperimento | Cosa si scopre | Pezzi in più |
|---|---|---|
| **Conta i giri** | 1 giro del grande = 3 del piccolo; la riduzione rallenta e dà forza | una **freccia in rilievo** su ogni ingranaggio (modifica al modello, nessun pezzo nuovo) |
| **Il folle** | 3 ingranaggi in fila: il terzo gira come il primo; il folle cambia il verso, non il rapporto | +1 ingranaggio (folle su un'asta libera nei fori tondi) |
| **Cascata 1:9 (contagiri)** | 10→30, poi sulla stessa asta un 10 che muove un altro 30: 3 × 3 = 9 | +1 da 10 e +1 da 30. Due ingranaggi bloccati sulla stessa asta (fori a D). Assi a L, non in fila su una trave da 3: verificare al CAD che il 30 del terzo asse non tocchi il secondo |
| **Il forzuto** | con la cascata e l'argano si solleva un libro o una bottiglietta d'acqua "con un dito"; si misura quanto peso tiene ogni rapporto | nessuno oltre alla cascata |
| **Stessa velocità** | 20+20 a 30 mm: 1:1, verso opposto. Con il 30+30 a 45 mm idem, più grande | coppia da 20 (opzionale) |
| **Cinghia** | puleggia piccola (gola Ø10) + puleggia grande Ø40 con un elastico come cinghia: 1:4 senza denti; con la cinghia incrociata si inverte il verso; se si sforza, slitta (frizione di sicurezza) | 1 puleggia grande |
Altri rapporti in griglia: 10+50 a 45 mm (1:5), 20+40 a 45 mm (1:2, serve anche al motore a 4 tempi).
Costo: 2 ingranaggi, 1 puleggia grande, frecce sugli ingranaggi = un piatto da ~2 h, più un capitolo del manuale.

### a) Il cantiere: un paesaggio dove i modelli lavorano (Natale se avanzano notti, ~3–5 h)
- **Carichi da spostare**: casse con maniglia per il gancio, barili, bancali, travi con anello. Pochi grammi l'uno.
- **Missioni nel manuale**: "porta 5 casse sul tetto con la gru", "tira su il secchio dal pozzo con l'argano",
  "abbatti il castello con la catapulta" (torre di cubetti leggeri), "la macchinina porta un carico sulla rampa".
- **Casa costruita col kit**: muri di piastre e cubi, porta che gira su un'asta (già possibile), tetto alzato
  con l'argano. Pezzi nuovi: **connettore a 45°** (tetti, rampe) e **piastra-finestra**.
- **Terreno di cartone**, non stampato: tabellone con la griglia da 15 (la pagina a quadretti c'è già) e le zone
  cava / cantiere / pozzo / fiume. Una piastra 5×5 costa ~2 h e 19 g: un terreno stampato prende le notti di Natale.

### b) Meccanismi più intriganti (aggiornamenti dopo Natale)
| Meccanismo | Effetto | Serve | Fatica |
|---|---|---|---|
| **Perno girevole** | unisce due listelli lasciandoli ruotare (le clip li bloccano): abilita leveraggi, cerniere, gambe | pezzo nuovo, da tarare come le clip (stesso piatto di prova) | bassa |
| **Cricchetto** | "clic-clic", l'argano che non torna giù | ruota a dente di sega + nottolino con elastico; più sicuro della vite | bassa |
| **Camma e automa** | giri la manovella e una figurina salta, martella, annuisce | camme a disco col foro a D + listello-seguace ("martello del fabbro") | media |
| **Croce di Malta** | moto a scatti (proiettori, orologi) | 2 pezzi, interasse in griglia (30 o 45) | media |
| **Leveraggi** | pantografo, tergicristallo, biella-pistone | perno girevole + listelli | media |
| **Camminatore a gambe** (tipo Jansen) | una manovella e le gambe camminano | perno girevole + listelli fuori griglia (su misura) | alta |
| Motore a 4 tempi, contagiri, cremagliera, conici | vedi tabelle sopra | | |

## Possibile calendario (proposta)
- **Natale**: i 5 modelli del manuale + croce (già nel mulino). La vite solo se la prova va bene. Se resta
  tempo dopo la produzione: laboratorio degli ingranaggi, poi carichi del cantiere e missioni.
- **Primo aggiornamento**: perno girevole + cricchetto + camma/automa. Poi croce di Malta, leveraggi, camminatore.
- **Compleanno o "aggiornamenti"**: ogni nuovo meccanismo (ruote, camma, cremagliera, conici, motore) come
  "nuovo attrezzo per l'Officina", con il suo capitolo da aggiungere al manuale (stesso stile, stesso script).
