# Guida per agenti AI: progetti 3D di questo repo

Questa guida vale per i progetti del repo. La struttura e la modellazione (sezioni 1–2) riguardano i **progetti nuovi in build123d + agentcad**. I progetti OpenSCAD esistenti (PRACTICE MUTE, dosatore_lavastoviglie, BOMBONIERA v7…) si mantengono come descritto in `.kiro/steering/3d-printing.md`, sezione "OpenSCAD". Stampante, slicing e controlli (sezioni 3–5) valgono per tutti. La guida spiega come è organizzato un progetto, come si modella e si fa revisionare il pezzo, e come si arriva al G-code **senza aprire Cura**. Ogni regola nasce da un errore già successo davvero. Leggila tutta prima di iniziare.

Progetto di riferimento per tutto lo stack: **`PULSANTE/`** (copritasto clacson): sorgente, versioni, `finale/`, `stampa/`, `gcode/` e brief sono come descritti qui.

**Tutti i comandi Python vanno lanciati col Python del venv (`.venv/bin/python`), non con `python3` di sistema**: a quello mancano `trimesh`, `matplotlib`, `build123d`.

## 0. Installazione da zero (replicare lo stack su un'altra macchina)
Testato su Ubuntu 24.04, Python 3.12.
1. **Ambiente Python** (agentcad 0.7.1, build123d 0.10, trimesh, manifold3d, matplotlib; versioni fissate in `requirements-cad.txt`):
   ```bash
   uv venv --python 3.12 .venv
   uv pip install --python .venv/bin/python -r requirements-cad.txt
   ```
   (senza `uv`: `python3 -m venv .venv && .venv/bin/pip install -r requirements-cad.txt`). build123d resta a 0.10.x perché agentcad 0.7.1 richiede `build123d<0.11`.
2. **CuraEngine 5.12** (lo slicer senza interfaccia), estratto dall'AppImage di UltiMaker Cura 5.12:
   ```bash
   cd /tmp && ~/.local/bin/cura.AppImage --appimage-extract >/dev/null   # crea squashfs-root/
   mkdir -p ~/.local/opt/curaengine/lib
   cp squashfs-root/CuraEngine ~/.local/opt/curaengine/
   cp -r squashfs-root/share/cura/resources ~/.local/opt/curaengine/resources   # definitions/, extruders/
   cd squashfs-root && cp libArcus.so libcrypto.so.3 libpolyclipping.so.22 libssl.so.3 \
      libtbb.so.12 libtbbmalloc.so.2 libtbbmalloc_proxy.so.2 ~/.local/opt/curaengine/lib/
   rm -rf /tmp/squashfs-root      # il resto dell'AppImage (~1 GB estratto) non serve
   ```
   Il binario **non si lancia direttamente** (cerca un loader relativo): si avvia con lo script `~/.local/bin/curaengine`:
   ```bash
   #!/usr/bin/env bash
   O="$HOME/.local/opt/curaengine"
   exec /lib64/ld-linux-x86-64.so.2 --library-path "$O/lib:/usr/lib/x86_64-linux-gnu:/lib/x86_64-linux-gnu" "$O/CuraEngine" "$@"
   ```
   Il loader è quello **del sistema**: quello dell'AppImage (glibc 2.39) va in segfault con la glibc 2.43 di sistema (4/12/2026).
   `cura_slice.py` usa questi percorsi per default; altrove imposta `CURAENGINE` (lo script) e `CURA_RESOURCES` (la cartella `resources`). Se si aggiorna Cura, rifare l'estrazione.
3. **OpenSCAD nightly** (solo per i progetti `.scad`) e **Blender 4.0.2** (render del portfolio, forme scultoree): installazione e comandi in `.kiro/steering/3d-printing.md`.
4. **Viewer** `tools/viewer/viewer.html`: carica three.js da unpkg, quindi serve **internet** la prima volta che lo si apre.
5. **Agenti**: Kiro legge `.kiro/steering/*.md` (sempre inclusi); Claude Code legge `CLAUDE.md` nella radice, che rimanda a questa guida. Nei progetti agentcad, `AGENTS.md` è la guida di agentcad.

## 1. Struttura di un progetto
```
NOME_PROGETTO/
├── pezzo.py              # SORGENTE: script build123d parametrico, eseguito con agentcad
├── BRIEF_misure.md       # stato delle misure: sistemato / cosa manca / da verificare in stampa
├── AGENTS.md             # guida di agentcad (installata da `agentcad init`, non modificarla a mano)
├── agentcad.json         # stato di agentcad: versioni e versione corrente
├── .agentcad/            # storico interno di agentcad (creato da init/run)
├── .claude/skills/       # skill agentcad per Claude Code (creata da `agentcad init`)
├── reference/            # foto, schizzi quotati, PDF: le FONTI delle misure
├── v1_label/ … vN_label/ # una cartella per build agentcad: output.step, preview.png, viewer.html, meta.json
├── finale/               # versione consegnata: NOME.step, NOME.glb, NOME.png (anteprima), una terna per variante
├── NOME.stl              # STL stampabile (watertight), generato da tools/esporta_stl.sh
├── png/                  # render per documentazione / portfolio
├── stampa/               # JSON di slicing del pezzo (vedi sezione 4)
└── gcode/                # G-code generati + anteprima strati (.png)
```
In PULSANTE: `tasto.py`; varianti `tasto_clacson_specchiato` (quella da stampare) e `tasto_clacson`; `stampa/tasto_clacson_specchiato_PLA.json` → `gcode/tasto_clacson_specchiato_PLA.gcode`.
```
Un progetto nuovo si crea già così con:
```bash
bash tools/nuovo_progetto.sh NOME_CARTELLA nome_script
```
Copia `tools/template/pezzo.py` e `BRIEF_misure.md`, crea le cartelle e fa `agentcad init`. L'ambiente Python, con agentcad, build123d e trimesh, è in `.venv` nella radice del repo (`requirements-cad.txt`).

## 2. Come si modella (stack: build123d + agentcad)
Segui il flusso di `AGENTS.md` del progetto: **Inspect → Specify → Build → Validate → Deliver**. In pratica, come in `PULSANTE/tasto.py`:

1. **Fonti prima della geometria.** Leggi tutto quello che c'è in `reference/` e nel `BRIEF_misure.md`. Distingui le misure **esplicite** dalle **stime**: nel codice ogni stima porta il commento `# STIMA`, e nel brief va sotto "Cosa manca".
2. **Intestazione dello script**: scopo del pezzo e **sistema di riferimento** (cosa sono X, Y, Z e dove sta lo 0). Di norma Z = 0 è la faccia sul piatto di stampa; se conviene un altro zero, scrivilo. In PULSANTE Z = 0 è il bordo inferiore del guscio e le clip scendono fino a −9: il pezzo si stampa con le clip sul piatto (lo slicing lo appoggia comunque a z = 0).
3. **Parametri come variabili in cima al file**, con unità e fonte nel commento. Diventano regolabili con `agentcad run pezzo.py --params k=v`, e così si cambia una misura senza toccare la geometria.
4. **Una sezione per ogni elemento** (corpo, tetto, svuotamento, clip…), separata da righe `# =====`, con commenti in italiano che spiegano **perché** si fa così, non solo cosa. Esempio: in `tasto.py` lo svuotamento del guscio è fatto con una cavità copiata dal corpo, perché lo `shell` di OCC falliva sulla volta.
5. **Geometria robusta**: superfici fatte con loft di sezioni (archi e rette tangenti, non spline ondulate); raccordi solo dove non rompono lo shell; `assert` sui vincoli che non si devono violare (per esempio "la fossetta non deve sfondare il cielo"); un'opzione booleana per le varianti (per esempio `specchiato = True`).
6. **Build e revisione**:
   ```bash
   cd NOME_PROGETTO
   ../.venv/bin/agentcad run pezzo.py --label descrizione_breve --dry-run   # prima i numeri
   ../.venv/bin/agentcad run pezzo.py --label descrizione_breve             # versione vera
   ```
   Il primo comando avvia un "daemon" di agentcad che resta attivo. **Difetto noto di agentcad 0.7.1**: nella risposta JSON i percorsi assoluti (`outputs.step`, `viewer`…) possono puntare al progetto in cui il daemon è stato avviato. Fidati solo del **nome** della cartella di versione (`vN_label`) e cercala nel progetto corrente; i file vengono scritti nel posto giusto.
   Ogni build crea `vN_label/` con `preview.png` (4 viste: **guardala sempre**, le viste da sotto mostrano cose che dall'alto non si vedono) e **`viewer.html`**: il viewer 3D interattivo per la proprietaria. Il viewer **live** del progetto (`agentcad viewer open`) si aggiorna da solo a ogni build e confronta la versione precedente (A) con quella attuale (B). **Dai sempre alla proprietaria il link del viewer** e lasciale esplorare il pezzo prima di stampare.
7. **Validazione**: `metrics.is_valid` deve essere `true`; misura con `agentcad measure`, e confronta le versioni con `agentcad diff`. Aggiorna il `BRIEF_misure.md` con cosa è cambiato e cosa manca ancora.
8. **Consegna**: `bash tools/esporta_stl.sh NOME_PROGETTO pezzo.py nome_pezzo [label] [parametri]` crea `finale/nome_pezzo.{step,glb,png}` e lo STL riparato e watertight nella cartella del progetto; si ferma se la build fallisce o `is_valid` non è `true`. Per le varianti si passano i parametri e un nome diverso per ciascuna, altrimenti una sovrascrive l'altra. Esempio PULSANTE:
   ```bash
   bash tools/esporta_stl.sh PULSANTE tasto.py tasto_clacson_specchiato finale specchiato=True
   bash tools/esporta_stl.sh PULSANTE tasto.py tasto_clacson finale_orig specchiato=False
   ```

**Pezzi fatti da mesh** (per esempio modifiche di uno STL scaricato, come la paletta lettiera): si lavora in Python con `trimesh` + `manifold3d`. Agentcad lì non crea il viewer, quindi usa **`tools/viewer/viewer.html`** (serve internet: carica three.js da unpkg): aprilo nel browser e trascinaci sopra gli STL o i GLB. Ha il piatto 220×220, viste standard, wireframe e un piano di sezione. Si può anche aprire da URL: `python3 -m http.server` nella radice del repo, poi `http://localhost:8000/tools/viewer/viewer.html?f=../../PROGETTO/pezzo.stl` (si possono passare più `f=`, per esempio due pezzi da vedere montati).

### Regole di progettazione (preferenze della proprietaria)
- **Incastri invece di colla**: clip a scatto, pressione con gioco, baionette, viti stampate. La colla solo se un incastro non è possibile, spiegando il perché.
- Gioco nelle sedi 0,25–0,3 mm per lato, imbocco svasato. Clip e scatti: lo spessore della gamba e la sporgenza del dente decidono la forza. Lasciali come parametri, perché si tarano con una stampa di prova (±0,1–0,2 mm).
- **Pensa all'orientamento di stampa mentre disegni**: niente parti sospese; ponti al massimo di circa 15–20 mm; sedi stampate di lato con il tetto "a goccia"; bracci a scatto che partono dal piatto e si flettono nel piano degli strati; la faccia sul piatto piatta fino ai bordi.
- Prima di consegnare, controlla al computer gli accoppiamenti tra pezzi (interferenza 0, il dente blocca davvero lo sfilamento) e scrivi l'esito.

## 3. Stampante e ambiente
| | |
|---|---|
| Stampante | Creality Ender 3 V2, ugello 0,4 mm, Bowden, **senza sonda** |
| Firmware | Professional Firmware (mriscoc, comandi `C...`). Offset Z **senza `M851`**; mappa del piatto manuale 5×5, oggi **vuota e disattivata** (`M420 S0`) |
| Piatto utile | 220 × 220 mm. **Lamina in acciaio flessibile "A Plate"**, liscia (vuole colla stick); in arrivo una lamina PEI testurizzata |
| Materiale abituale | **PLA** (215 / 60 °C). ABS solo se serve (240 / 100 °C, con copertura) |
| Invio stampe | OctoPrint |
| Slicer grafico | UltiMaker Cura 5.12 (`~/.local/bin/cura.AppImage`), config in `~/.local/share/cura/5.12/`. Attenzione: il profilo salvato lì è ABS (245 °C, retrazione 3,5 mm): **i valori di riferimento sono quelli in `tools/slicing/profili/`** |
| CuraEngine | si lancia con **`~/.local/bin/curaengine`** (script); binario e librerie in `~/.local/opt/curaengine/`, risorse in **`~/.local/opt/curaengine/resources`**. Vedi sezione 0 |

## 4. Slicing da riga di comando
### Come si affetta
Un solo motore (`tools/slicing/cura_slice.py`) e **un solo profilo per materiale** (`tools/slicing/profili/pla.json`, `abs.json`): ogni valore di stampa si cambia lì, non negli script.

**Pezzo singolo** (scorciatoia, scrive `NOME_PLA.gcode` + `NOME_PLA.png` accanto allo STL e fa da sola i controlli obbligatori qui sotto):
```bash
tools/slicing/affetta.sh pla PROGETTO/pezzo.stl [--supporti] [chiave=valore ...]
tools/slicing/affetta.sh abs PROGETTO/pezzo.stl        # oppure ./slice_abs.sh pezzo.stl (stessa cosa)
```
**Pezzo con un suo JSON** (più mesh, cutting mesh, impostazioni da conservare nel progetto):
```bash
.venv/bin/python tools/slicing/cura_slice.py PROGETTO/stampa/pezzo.json
.venv/bin/python tools/slicing/gcode_check.py PROGETTO/gcode/pezzo.gcode PROGETTO/gcode/pezzo.png 0.28,1.0
```
- Il JSON sta in `PROGETTO/stampa/` e indica un **profilo** più gli override del pezzo; i percorsi sono relativi al JSON. Esempi in `tools/slicing/esempi/` e in `PULSANTE/stampa/`.
- `--supporti` = `support_enable=true`, `support_type=buildplate`, `support_angle=80` (regola 8).
- `tools/slice_stima.py` serve **solo per le stime** (tempo e grammi, anche col profilo `--profilo p1s_abs` per una Bambu Lab P1S): non usarlo per G-code da stampare.
- **Pancake (sperimentale):** OrcaSlicer con strati non planari, in Docker solo in locale, da riga di comando con `.venv/bin/python tools/slicing/pancake_slice.py pla pezzo.stl [--modo nonplanar_top]` (stessi profili e controlli, G-code `NOME_PLA_pancake.gcode`). Avvio, token, differenze da Cura e limiti (manca la testina della V2) in `tools/slicing/pancake/README.md`. Il flusso normale resta `affetta.sh`.

### Regole (ognuna è un errore già successo)
1. **Le impostazioni vanno date anche all'estrusore.** CuraEngine legge alcune impostazioni dall'estrusore (`-e0`) e non da quelle globali. Se `material_diameter=1.75` è passato solo come globale, usa il default 2,85 ed **estrude il 38% della plastica**: il primo strato non attacca a nessuna temperatura. `cura_slice.py` passa tutto due volte, globale e `-e0`.
2. **CuraEngine non calcola le formule dei profili** (`"value": ...`), legge solo i `default_value`. Impostazioni derivate come pareti, strati sopra/sotto, distanza delle linee di riempimento e velocità restano sbagliate se non le calcoli. `cura_slice.py` le calcola come fa Cura.
3. **La macchina è `creality_ender3`.** `creality_ender3v2.def.json` in Cura 5.12 non esiste. `machine_width` e `machine_depth` vanno messi a **220**: la definizione dice 235.
4. **Centratura:** CuraEngine considera le mesh centrate sull'origine e le sposta di metà piatto. Con mesh già in coordinate di piatto, il pezzo finisce fuori. `cura_slice.py` centra **tutte le mesh del pezzo insieme**, mantenendo il loro allineamento (`"center": true`).
5. **Primo strato uguale a Cura grafico: `layer_height_0 = 0.28`, `initial_layer_line_width_factor = 120`**, che danno circa 0,141 mm² per linea. Con 0,20 mm il primo strato perdona molto meno, e costringeva a ritoccare l'offset Z di decimi invece che di centesimi.
6. **Segnaposto nello start G-code:** `{machine_depth}` e `{machine_width}` da riga di comando non vengono sostituiti. `cura_slice.py` li sostituisce; controlla comunque che nel G-code non resti nessuna `{`.
7. **Ventola dei ponti:** con `cool_fan_enabled=false` Cura accende comunque la ventola sui ponti (`M106 S255`). Per l'ABS azzera anche `bridge_fan_speed`, `_2` e `_3` (già fatto in `abs.json`).
8. **Supporti:** con `support_enable=true` e angolo di default, Cura mette supporti anche sotto pareti inclinate a 55° che si stampano da sole, allungando la stampa di ore. Usa `support_type=buildplate` e `support_angle=80`: così supporta solo le superfici quasi orizzontali.
9. **Ingombro:** il pezzo con brim e dischetti deve stare tra circa **X 3 e 217**. Le linee di spurgo dello start G-code sono a X 0,1–0,4 e Y 20–200, quindi il brim non deve arrivarci.
10. **Lo start G-code è quello personalizzato** (in `profili/*.json`): due linee di spurgo a sinistra, ritiro di 2 mm, pulizia strisciando a terra e solo dopo risalita. Non sostituirlo con quello standard di Creality.
11. **Spostamenti a vuoto (dal 3/12/2026):** `retraction_combing = "infill"` e `retraction_combing_max_distance = 15` in tutti i profili. Con il default (`all`) Cura passava sopra i pezzi senza ritrarre anche per 15 cm: l'ugello sbavava, il movimento era a scatti (migliaia di tratti corti) e sui fianchi delle bomboniere il primo strato si arricciava. Ora fuori dal riempimento ritrae sempre: circa il 50% di ritrazioni in più, stampe un po' più corte.
12. **Filo ritirato nello start G-code (corretto il 3/12/2026):** lo start G-code ritira 2 mm dopo lo spurgo e azzera E; Cura non lo sa e al primo punto ripristina solo la sua ritrazione, quindi la prima linea del primo strato (~3 cm) veniva disegnata senza plastica. `cura_slice.py` ora somma il filo rimasto ritirato a ogni `G92 E0` dello start G-code e aggiunge `G92 E-2.00` prima del primo strato: controlla che la riga ci sia.

### Profili materiale (`tools/slicing/profili/`)
| | PLA (`pla.json`) | ABS (`abs.json`) | PETG (`petg.json`, **in prova**) |
|---|---|---|---|
| Ugello / piatto | **215 / 60 °C** (filamento 210–230) | **240 / 100 °C** (valore usato in stampa) | **230 / 70 °C** (bobina nera: 220–230 / 60–70); colla stick sulla lamina liscia, mai PEI liscio |
| Ventola | 0 sul primo strato, 100% dal 3° | sempre spenta, ponti compresi | 0 sul primo strato, 40% dal 3°, ponti 70% |
| Retrazione | 5 mm a 45 mm/s (standard Bowden) | **4,5 mm a 40 mm/s**: in prova, un po' sotto i 5/45 usati finora; se fa fili, tornare a 5/45 | 5 mm a 40 mm/s + **Z hop 0,2** (il PETG si attacca all'ugello); da tarare con una torre di retrazione |
| Velocità | riempimento 80, pareti interne 60, esterna 40, sopra/sotto 50, primo strato 18 | 50 (pareti derivate a 25), primo strato 18 | riempimento 60, pareti interne 40, esterna 30, sopra/sotto 40, primo strato 18 |
| Brim | 6 mm | 13 mm, con copertura (scatola) sopra la stampante | 6 mm |
- In ABS i pezzi lunghi si sollevano alle estremità: aggiungi **dischetti di 0,4 mm** ("mouse ears") nel modello, e fai la faccia sul piatto **piatta fino ai bordi** (niente raccordi in basso).
- La proprietaria vuole abbandonare l'ABS (emissioni in mansarda). Proponi **PLA o PETG** quando il pezzo lo permette.
- PETG: primo strato **meno schiacciato** del PLA, altrimenti l'ugello trascina e raccoglie bava. Lo fa il profilo, **non il firmware**: `"z_offset_materiale": 0.04` in `petg.json`. `cura_slice.py` aggiunge dopo il `G28` `G1 Z5` + `G92 Z4.96`, così ogni quota esce 0,04 mm più alta fino al prossimo `G28` (nulla di permanente, niente `M500`). L'offset del firmware resta quello tarato col PLA. Si regola per singola stampa con `affetta.sh petg pezzo.stl z_offset_materiale=0.06`; `affetta.sh` controlla che la riga ci sia. Bobina asciutta (essiccatore) prima delle stampe importanti.

### Controlli obbligatori prima di consegnare un G-code (G-code in `NOME_PROGETTO/gcode/`)
`affetta.sh` li verifica da solo e scrive `[OK]` o `[ATTENZIONE]` (la sezione del primo strato è calcolata col filamento reale da 1,75 mm, quindi scopre l'errore del diametro). Con `cura_slice.py` diretto, `gcode_check.py` stampa i valori; verificali tutti:
- [ ] temperature `M104/M109` e `M140/M190` uguali al profilo;
- [ ] ventola: per l'ABS nessun `M106` diverso da 0; per il PLA spenta sul primo strato;
- [ ] **sezione della linea al primo strato circa 0,141 mm²** (0,42 × 1,2 × 0,28). Se è molto più bassa, è il problema del diametro filamento;
- [ ] X/Y dentro il piatto e lontani dalle linee di spurgo;
- [ ] nessun segnaposto `{...}`;
- [ ] anteprima degli strati (`out.png`) guardata davvero: forma, supporti dove servono, nessun salto.

### Tecnica: "setaccio" fatto dal riempimento (cutting mesh)
Per fondi forati, griglie e setacci, conviene non disegnare i fori: si stampa il corpo **pieno** e si aggiunge una seconda mesh con `cutting_mesh=true`, che lo slicer ritaglia e riempie solo di infill. Esempio in `esempi/setaccio_cutting_mesh.json`.
- Nella cutting mesh: `wall_line_count=0`, `top_layers=0`, `bottom_layers=0`, `infill_overlap=30`. `infill_mesh` **non** va bene: sostituisce solo il riempimento e lascia gli strati pieni.
- `grid` dà fori quadrati a 45° (rombi); `lines` con `infill_angles=[90]` dà fessure. In Cura 0° significa linee lungo **Y**.
- Dimensione dei fori circa `infill_line_distance − 0,42 × infill_multiplier` (per esempio 7,5 e ×3 danno rombi da circa 6,2 mm).
- Risultato: retrazioni ridotte di 4 volte e stampa più veloce.

## 5. Offset Z e livellamento
- Offset tipico con il primo strato da 0,28: **circa -0,33**, con ritocchi da 0,01–0,03. Se servono decimi, c'è qualcosa che non va nello slicing o nella meccanica. Non compensare alla cieca.
- Test rapido: 5 quadrati 30 × 30 × 0,48 mm (4 angoli + centro) con lo stesso profilo del pezzo vero.
- Dopo un ritocco: `M503` per leggere, `M500` per salvare, **a stampa ferma**.
- Se mai si usa la mappa del piatto, va attivata nello start G-code dopo `G28` con `M420 S1 Z10`.
