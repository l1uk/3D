# Coda stampe per OctoPrint 2.x

Plugin che aggiunge la scheda **Coda** a OctoPrint (anche dal telefono, via Tailscale):
- **coda con priorità**: propone la prossima stampa adatta a priorità, **ore a disposizione**,
  filamento rimasto e colore montato. Parte solo quando premi "avvia" (chiede conferma del piatto libero);
- **bobina**: grammi rimasti stimati dai G-code. A ogni stampa finita scala i grammi del file; se la
  annulli, solo la parte fatta (posizione nel file). I grammi non vedono spurghi e stampe fallite: il
  margine (40 g) serve a questo. Correggibile a mano dalla scheda ("correggi"). Anche le stampe
  avviate **fuori dalla coda** (dall'interfaccia di OctoPrint) si scalano: se il file non ha grammi
  nel catalogo, il plugin li calcola dal G-code sul Raspberry all'avvio della stampa (dalla 0.2.2;
  prima scalava 0 g, perché OctoPrint interrompe la sua analisi quando la stampa parte);
- **cambio bobina** ("cambia bobina"): quella smontata va nel **magazzino** con i suoi grammi
  (sotto i 5 g si considera finita); si rimonta con "monta", oppure se ne monta una nuova
  (materiale, colore, grammi). "finita, togli" la elimina dal magazzino;
- **pulizia della SD**: tutti i G-code fuori coda più vecchi di N giorni, dal più grande, a pagine
  da 15, filtrabili in stampati (data dell'ultima stampa riuscita, spuntati di partenza), mai
  riusciti (solo tentativi falliti) e mai stampati (data di caricamento). Elimina gli spuntati uno
  alla volta dopo conferma, poi ricarica la lista. Mostra lo spazio libero.

Provato su OctoPrint 2.0.1 (ambiente di prova con stampante virtuale): il plugin si carica, la
scheda e il JavaScript arrivano alla pagina, API, stampa finita (−5 g, tolta dalla coda) e annullata
(scala la quota fatta). La pagina nel browser va ancora provata dal vivo.

## Installazione sul Raspberry
1. `tools/octoprint/crea_zip.sh` → `tools/octoprint/dist/OctoPrint-CodaStampe-<versione>.zip`.
2. OctoPrint → Impostazioni → Plugin Manager → **Get More** → "... from an uploaded file": carica lo
   zip, poi riavvia OctoPrint quando lo chiede.
3. Scheda **Coda** → Bobina → correggi: materiale, colore, grammi rimasti (impostata il 28/11/2026
   a 563 g di PLA bianco). Per aggiornare il plugin basta ricaricare lo zip nuovo allo stesso modo:
   i dati restano.

## Caricare G-code dal PC
`.env` nella radice del repo (escluso da git):
```
OCTOPRINT_URL=http://<indirizzo-tailscale-del-pi>
OCTOPRINT_API_KEY=<application key "coda-pc">
```
```bash
.venv/bin/python tools/octoprint/carica.py CUBI_NATALE/gcode/piatto_test_PLA.gcode --priorita 4 --colore bianco
.venv/bin/python tools/octoprint/carica.py --stato
```
Il file va nella cartella di OctoPrint col nome del progetto; grammi e tempo vengono dal G-code
(come `gcode_check.py`: plastica depositata, non le ritrazioni). Senza tempo nel G-code (quelli
scritti a mano) la scheda usa la stima di OctoPrint.

## File
- `coda_stampe/`: il plugin (`octoprint_coda_stampe/`: Python, template, JS, CSS; `pyproject.toml`).
- `carica.py`: caricamento + messa in coda dal PC. `crea_zip.sh`: pacchetto per il Plugin Manager.
- Dati sul Raspberry: `~/.octoprint/data/coda_stampe/dati.json` (coda, catalogo, bobina).
