# PancakeSlicer in locale (sperimentale)

[PancakeSlicer](https://github.com/ZimengXiong/PancakeSlicer) è un OrcaSlicer con strati non planari
(curved tops, slant, conformal…), con interfaccia web e motore in un container Docker. Qui gira **solo in
locale** e si usa da riga di comando con `tools/slicing/pancake_slice.py`, accanto ad `affetta.sh`.
Il flusso normale resta `affetta.sh` + CuraEngine (GUIDA_AI_3D.md, sezione 4): Pancake serve per provare
il non planare e per confronti.

Licenza AGPL-3.0: lo usiamo così com'è e lo chiamiamo via API, senza modificarne il codice.

## Versione fissata
| | |
|---|---|
| Immagine | `zimengxiong/pancakeslicer@sha256:8c0537c72e27590fa9148c331e5d9619111e189e0fa5436060fb9d3959052460` (v0.5.6, creata il 24/11/2026) |
| Sorgente corrispondente | commit `5b25f00a12e806c74212ef2ad079e9cb0c3136ea` (etichetta `org.opencontainers.image.revision` dell'immagine), clonato in `~/.local/opt/pancakeslicer/src` |
| Motore | OrcaSlicer 2.5.0-dev, build `nonplanar-80e0f8e` |

L'API **non è documentata** e cambia di continuo (decine di commit al giorno). Il client è scritto per questa
immagine; se si aggiorna, il client potrebbe non funzionare più (dà un errore che lo dice).

### Aggiornare (scelta esplicita)
1. `docker pull zimengxiong/pancakeslicer:latest`, poi
   `docker inspect --format '{{index .RepoDigests 0}} {{index .Config.Labels "org.opencontainers.image.revision"}}' zimengxiong/pancakeslicer:latest`.
2. Metti il nuovo digest in `docker-compose.yml` e in `API_SCRITTA_PER` di `pancake_slice.py`; porta il sorgente
   allo stesso commit (`git fetch --depth 1 origin <commit> && git checkout <commit>`) per leggerne il codice.
3. Rifai le prove qui sotto ("Prove fatte") e aggiorna questa pagina.

## Avvio e arresto
```bash
docker compose -f tools/slicing/pancake/docker-compose.yml up -d     # avvio (resta acceso anche dopo il riavvio del PC)
curl -s 127.0.0.1:6868/api/healthz                                    # "status":"ok"
docker compose -f tools/slicing/pancake/docker-compose.yml down      # arresto; profili e lavori restano nel volume
```
Interfaccia web: http://127.0.0.1:6868 (per le modifiche chiede il token).

Impostazioni di sicurezza in `docker-compose.yml`: porta legata solo a `127.0.0.1`, `ORCA_WEB_PRINTER_NETWORK: "off"`
(niente scoperta né invio alle stampanti), token obbligatorio per le modifiche, `cap_drop: ALL`,
`no-new-privileges`, 8 GB di RAM al massimo, un job alla volta. Le letture (GET) non chiedono il token: va bene
finché la porta resta su localhost.

## Token
Sta in `tools/slicing/pancake/.env` (**non versionato**, in `.gitignore`):
```bash
(umask 077; echo "PANCAKE_TOKEN=$(openssl rand -hex 24)" > tools/slicing/pancake/.env)
```
Il compose lo passa al container come `ORCA_WEB_BEARER_TOKEN`; il client lo legge da `PANCAKE_TOKEN` o dallo stesso
file. Se lo cambi, rifai `up -d`.

## Uso del client
```bash
.venv/bin/python tools/slicing/pancake_slice.py pla PROGETTO/pezzo.stl [--supporti] [chiave=valore ...]
.venv/bin/python tools/slicing/pancake_slice.py pla pezzo.stl material_print_temperature=205     # bobina PLA attuale
.venv/bin/python tools/slicing/pancake_slice.py pla pezzo.stl --modo nonplanar_top --out prova_curva.gcode
```
- Scrive accanto allo STL `NOME_PLA_pancake.gcode` (o `_ABS`) e `NOME_PLA_pancake.png`, poi fa gli stessi controlli
  di `affetta.sh` e stampa `[OK]` o `[ATTENZIONE]`. Stampa anche tempo, grammi e quante estrusioni hanno la Z
  che cambia lungo il movimento (0 = tutto piatto).
- **Valori:** presi da `tools/slicing/profili/<materiale>.json` e tradotti in chiavi Orca (`orca_da_profilo`).
  Gli override sono **chiavi Orca** (es. `sparse_infill_density=30%`, `wall_loops=4`); fanno eccezione le
  temperature, che si danno con le chiavi Cura come per `affetta.sh` (`material_print_temperature=205` vale
  anche per il primo strato). Una chiave che Orca non conosce dà errore.
- `--supporti` = supporti normali solo dal piatto, soglia 10° dall'orizzontale (= `support_angle=80` di Cura).
  **Da verificare** che dia gli stessi supporti di Cura; il brim di Orca gira attorno al pezzo, non ai supporti.
- `--modo`: `nonplanar_mode` di Orca. Default `off`. Valori: `nonplanar_top` (curved tops), `slant`,
  `conformal_layers`, `smooth_morph`, `auto`… Con un modo non piatto il client imposta la testina generica e
  `nonplanar_collision_check=block`.
- Uno STL per job; più STL danno G-code separati (come `affetta.sh`).
- La prima volta il client crea nella libreria del server la stampante "Ender-3 V2 (repo 3D)" (profilo
  `Creality Ender-3 V2 0.4 nozzle`), i filamenti "PLA/ABS (repo 3D)" e il processo "Repo 3D (flat)" (copia del
  master piatto "Draft"); poi li ritrova per id. Non manda nulla alla stampante.

### Come il client parla con l'API (per chi deve adattarlo)
1. `PUT /api/library` (una volta): crea i record. Corpo `{operationId, expectedRevision, document}` con il
   documento intero letto da `GET /api/library`.
2. `PUT /api/blobs/<sha256>`: carica lo STL (corpo grezzo).
3. `POST /api/jobs` multipart, campi `library`, `files`, `output=gcode`, `filename`, header `Idempotency-Key`.
   Esempio minimo di `library` (gli id sono record della libreria; i valori in `project` sovrascrivono i profili):
   ```json
   {"printer": "profile:repo-ender3v2", "print": "profile:repo-flat", "filaments": ["profile:repo-pla"],
    "slots": ["slot:repo-1"], "layerHeight": 0.2,
    "project": {"machine": {"retraction_length": ["5"]},
                "process": {"wall_loops": "3", "nonplanar_mode": "off"},
                "filaments": [{"nozzle_temperature": ["205"], "filament_diameter": ["1.75"]}]}}
   ```
   `files` = `[{"name": "pezzo.stl", "sha256": "<sha256>"}]`. La sezione di ogni chiave
   (`machine`/`process`/`filament`) è il campo `profile` di `GET /api/options`. Lo slot deve contenere il
   filamento del job, altrimenti 422 `resolve_failed`.
4. `GET /api/jobs/<id>` finché `lifecycle_state` è `done` (o `failed` con `error`), poi `GET /api/jobs/<id>/download`.

## Differenze da Cura da sapere (verificate sul G-code)
- **Riscaldamento:** se lo start G-code non contiene `M109`, Orca scrive solo `M104` (senza attesa) e lo spurgo
  partirebbe con l'ugello freddo. Il client mette `M140/M104/M190/M109` in testa allo start G-code, e il controllo
  segnala qualsiasi estrusione prima di un `M109`.
- **Estrusione relativa:** Orca lavora in `M83` (e rifiuta l'assoluto col suo `G92 E0` a ogni strato). Lo start
  G-code del repo usa E assoluti, quindi il client lo esegue in `M82` e poi torna in `M83`.
- **Sezione del primo strato ~0,124 mm²** invece di 0,141: Orca calcola la linea con i bordi arrotondati,
  (w − h)·h + π·h²/4, Cura come rettangolo w·h. Stessa larghezza (0,504), circa il 12% di plastica in meno sul
  primo strato. Il controllo usa il valore atteso di Orca. **Non provato in stampa**: se il primo strato viene
  magro, alzare `initial_layer_line_width` o il flusso del primo strato.
- Orca scrive in testa `M201/M203/M204/M205` dal profilo Creality (accelerazioni 500, jerk 8): cambiano i limiti
  della stampante per quella stampa.
- I commenti sono quelli di Orca (`;TYPE:Outer wall`, `;LAYER_CHANGE`): per `gcode_check.py` il client crea una
  copia temporanea con i nomi di Cura.

## Limiti noti
- **API non documentata** e interna all'interfaccia web: può cambiare a ogni versione.
- **Manca il modello della testina Ender 3 V2** (`nonplanar_head`): il non planare usa `generic-conservative`,
  una piramide a gradini che **non è la V2**. Lontano dall'ugello è più permissiva della V2 reale (dal CAD il
  carter è a ~1,6 mm sopra la punta a ~20 mm di distanza e il convogliatore a ~1,9 mm a ~14 mm; la piramide
  generica tra 1,5 e 2 mm di quota arriva solo a 7,5–9,3 mm dall'ugello), quindi
  "0 collisioni" con la testina generica **non garantisce** niente sulla V2. Il modello si fa quando ci sono le
  misure reali.
- **Non planare = sperimentale:** stampare solo con la stampante sotto controllo, dopo aver guardato il G-code
  in un visualizzatore 3D, e partendo da pezzi con dislivelli piccoli.
- Le stime di tempo di Orca e di CuraEngine non sono confrontabili tra loro (calcoli e supporti diversi).

## Prove fatte (25/11/2026, con la versione fissata sopra)
Pezzo: `PULSANTE/tasto_clacson_specchiato.stl`, PLA a 205/60, `--supporti` (come `PULSANTE/stampa/`).

| | Cura (`affetta.sh`) | Pancake flat | Pancake curved tops |
|---|---|---|---|
| Esito controlli | [OK] | [OK] | [OK] |
| Tempo stimato | 1 h 51 min | 39 min | 45 min |
| Filamento | ~6,9 g (2,31 m) | 6,0 g (2,02 m) | 6,9 g (2,33 m) |
| Sezione primo strato | 0,141 mm² | 0,122 mm² | 0,122 mm² |
| Estrusioni con Z variabile | — | 0 / 29 140 | 2 616 / 32 140 |
| Z massima | 18,68 | 18,68 | 18,68 |

Curved tops (testina generica, angolo massimo `nonplanar_curved_max_angle` = 30°, default): 10 superfici curve
su 11, `nonplanar_hits = 0`, `nonplanar_grazes = 0`, nessun avviso. **Da non stampare** (testina non della V2).
`docker compose down` / `up`: il client riparte senza interventi e dà lo stesso G-code. ABS: controlli [OK],
nessun `M106` acceso.

## Testina Ender 3 V2 dal CAD (in attesa di conferma)
Il CAD della stampante è in `CALIBRATION/MODELLO STAMPANTE/` (`Ender3-V2.step`, `.f3d` solo per Fusion 360).
```bash
tools/slicing/pancake/testina_render.sh       # testina dal CAD + render di controllo + file .blend (~1 min)
.venv/bin/python tools/slicing/pancake/stampante_glb.py   # solo la stampante intera in GLB per Blender
```
- `testina_v2.py` ricava le scatole (`testina/ender3-v2-cad.json`) dal sottoassieme della testa: impronta per fasce
  di quota, raster 0,5 mm allargato di un pixel; trave X come scatola `infinite_x`.
- `testina/render/*.png`: per ogni vista solo CAD | CAD + scatole, con assi e scala. `testina/ender3-v2-cad.blend`:
  apribile in Blender (unità in mm, origine sulla punta, X destra, Y retro, Z alto; la stampante intera è nella
  collezione nascosta "Stampante intera").
- **Non è ancora usata da `pancake_slice.py`**: va prima confermata guardando i render e con le misure reali.
