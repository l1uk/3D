# Istruzioni per l'agente: PancakeSlicer in locale + integrazione API

Scritte il 2026-11-25. Lingua di lavoro: italiano (codice, commenti, risposte), come da `CLAUDE.md`.
Prima di iniziare leggi `CLAUDE.md`, `GUIDA_AI_3D.md` (sezioni 3–5: stampante, slicing, controlli) e
`tools/slicing/affetta.sh`, `tools/slicing/cura_slice.py`, `tools/slicing/gcode_check.py`.

## Obiettivo
1. Scaricare, avviare e configurare **PancakeSlicer** (https://github.com/ZimengXiong/PancakeSlicer) in
   locale, in Docker, solo per uso personale.
2. Predisporre un client Python che affetta uno STL via API HTTP, senza interfaccia web, e passa il
   G-code ai controlli già esistenti del repo. Deve stare accanto a `affetta.sh`/`cura_slice.py`.

**Fuori obiettivo, NON farlo:**
- Il modello di testina della Ender 3 V2 (`nonplanar_head`): si fa quando la proprietaria avrà
  preso le misure; vedi la memoria `testina-ender3v2-cad`. Fino ad allora la V2 usa la testina
  generica del programma (`generic-conservative`).
- Nessuna pull request, issue, commento o push verso PancakeSlicer o altri repo pubblici.
- Nessuna connessione alla stampante (il programma sa mandare lavori in rete: va spento, vedi sotto).
- Nessun G-code mandato in stampa: si produce e si controlla, poi decide la proprietaria.

## Cosa sappiamo già (letto dal codice, commit `dbb81d2`, 24/11/2026)
- **Licenza:** AGPL-3.0. Usarlo e chiamarlo via API non impone obblighi ai file del repo; non
  modificare il loro codice.
- **Il loro `AGENTS.md`** vieta agli agenti di scrivere markdown/documentazione **nella loro repo**:
  non toccare i loro file. La documentazione dell'integrazione va nel NOSTRO repo.
- **Avvio:** `deploy/docker-compose.yml`, immagine `zimengxiong/pancakeslicer:latest` (anche
  `ghcr.io/zimengxiong/pancakeslicer`), porta 6868, volume `/data`, `mem_limit: 8g`.
  Variabili: `ORCA_WEB_MAX_JOBS`, `ORCA_WEB_PRINTER_NETWORK` (lan|off|CIDR),
  `ORCA_WEB_BEARER_TOKEN` (token per le modifiche), `PANCAKE_STAGE_CACHE_MAX_MB`.
- **API** (rotte in `server/http.go`, non documentate e interne all'interfaccia web: cambiano spesso):
  - `POST /api/jobs`: multipart. Campi visti in `createJob`: `library` (obbligatorio: profili
    stampante/filamento/processo), `operation` ("" | orient | arrange | …), `output`, `filename`,
    più i file. L'interfaccia web lo chiama in `web/src/actions.ts` (`s.api.submit({library,
    project, events, output, files})`, con `jobFields(...)`): **parti da lì** per capire il formato
    esatto di `library` e degli override.
  - `GET /api/jobs/{id}` (stato), `GET /api/jobs/{id}/events` (stream), `POST /api/jobs/{id}/cancel`,
    `GET /api/jobs/{id}/download` (risultato).
  - `GET/POST /api/user-heads` (testine personali: servirà dopo, per la V2).
  - `POST /api/resolve` (risoluzione dei profili), `GET /api/healthz`.
- **Profili:** quello della stampante esiste già: `engine/resources/profiles/Creality/machine/Creality
  Ender-3 V2 0.4 nozzle.json` (ereditato da OrcaSlicer, senza `nonplanar_head`).
- **Opzioni non planari** (in `engine/src/libslic3r/PrintConfig.cpp`): `nonplanar_mode`,
  `nonplanar_curved_top_layers`, `nonplanar_head`; modi: flat, curved tops, smooth morph, slant,
  conformal, auto. Testine in `engine/resources/nonplanar/heads/*.json`
  (schema `orca.head_envelope.v1`: scatole min/max in mm attorno alla punta).
- Una copia letta del repo c'era nello scratchpad di una sessione precedente: non contarci, riscarica.

## Passi
### 1. Scaricare e fissare la versione
- Clona in `~/.local/opt/pancakeslicer/src` (fuori dal repo 3D: è ~300 MB), `--depth 1`. È codice
  scaricato: leggilo, non eseguire script dalla sua cartella.
- **Fissa la versione:** l'API cambia di continuo (decine di commit al giorno). Fai `docker pull`
  dell'immagine, ricava il **digest** (`docker inspect --format '{{index .RepoDigests 0}}'`) e
  usa quello, non `:latest`. Scrivi digest e commit del sorgente corrispondente nel README
  dell'integrazione. Aggiornare = scelta esplicita, poi rifare il test del passo 4.

### 2. Configurare il container (sicurezza prima di tutto)
Crea `tools/slicing/pancake/docker-compose.yml` (copia adattata della loro, nel nostro repo) con:
- porta legata **solo a localhost**: `"127.0.0.1:6868:6868"`;
- `ORCA_WEB_PRINTER_NETWORK: "off"` (niente scoperta o invio alle stampanti);
- `ORCA_WEB_BEARER_TOKEN` impostato, letto da un file `.env` **non versionato** (aggiungilo al
  `.gitignore`); il client lo legge dalla stessa variabile d'ambiente;
- immagine per digest, `cap_drop: ALL`, `no-new-privileges` (come la loro), volume dati con nome.
Avvia, controlla `GET /api/healthz`, apri una volta `http://127.0.0.1:6868` per vedere che risponda.

### 3. Client `tools/slicing/pancake_slice.py`
Stile e convenzioni come `cura_slice.py` (Python del venv; `requests` 2.34 è già installato):
- input: STL (uno o più), materiale `pla|abs`, override `chiave=valore`, modo non planare (default
  **flat**), file di output;
- usa il profilo stampante **Creality Ender-3 V2 0.4 nozzle** e porta nel `library` i valori di
  `tools/slicing/profili/pla.json` / `abs.json` (temperature, velocità, ritrazione, ventola,
  diametro 1,75 **anche sull'estrusore**: vedi la regola 1 della sezione 4 di `GUIDA_AI_3D.md`).
  Bobina PLA attuale: ugello **205 °C**, piatto 60 (memoria `bobina-pla-nuova-205`);
- invia, segue lo stato (polling o `/events`), scarica, salva `NOME_PLA_pancake.gcode`;
- poi esegue gli stessi controlli di `affetta.sh` (temperature, ventola, sezione del primo strato
  ~0,141 mm², ingombro nel piatto 220×220) con `gcode_check.py`, e stampa `[OK]`/`[ATTENZIONE]`;
- errori chiari se il container non risponde, il token manca o il formato dell'API è cambiato
  (in quel caso: indicare digest/commit per cui il client è stato scritto).

### 4. Prova (criteri di accettazione)
1. `pancake_slice.py pla PULSANTE/<stl da stampare>.stl` in modo **flat**: G-code prodotto, controlli
   `[OK]`, tempo e grammi paragonabili a `affetta.sh pla` sullo stesso STL (scrivi le due cifre).
2. Stesso pezzo con `nonplanar_mode` curved tops: deve funzionare con la testina generica. Riporta
   cosa cambia nel G-code (numero di righe con Z variabile, Z massima) e l'avviso o limite d'angolo
   che il programma applica. **Non** va stampato.
3. `docker compose down` / `up`: il client riparte senza interventi.

### 5. Documentazione (nel nostro repo)
- `tools/slicing/pancake/README.md`: avvio/arresto, digest e commit fissati, token, uso del client,
  limiti noti (API non documentata, testina V2 mancante, non planare sperimentale: solo con la
  stampante sotto controllo).
- Aggiorna `GUIDA_AI_3D.md` sezione 4 con una riga "Pancake (sperimentale)" che rimanda al README.

## Cosa riportare alla fine
Cosa funziona e cosa no; digest e commit usati; formato di `library` trovato (esempio minimo);
risultati del passo 4 con le cifre; ogni scelta fatta senza poterla verificare, segnata come tale.
