# Coda stampe per OctoPrint 2.x

Plugin che aggiunge la scheda **Coda** a OctoPrint (anche dal telefono, via Tailscale):
- **coda con priorità**: propone la prossima stampa adatta a priorità, **ore a disposizione**,
  filamento rimasto e colore montato. Parte solo quando premi "avvia" (chiede conferma del piatto libero);
- **bobina**: grammi rimasti stimati dai G-code. A ogni stampa finita scala i grammi del file; se la
  annulli, solo la parte fatta (posizione nel file). I grammi non vedono spurghi e stampe fallite: il
  margine (40 g) serve a questo. Correggibile a mano dalla scheda;
- **pulizia della SD**: elenca i G-code già stampati da più di N giorni e non in coda, dal più
  grande; elimina quelli spuntati dopo conferma. Mostra lo spazio libero.

Provato su OctoPrint 2.0.1 (ambiente di prova con stampante virtuale): il plugin si carica, la
scheda e il JavaScript arrivano alla pagina, API, stampa finita (−5 g, tolta dalla coda) e annullata
(scala la quota fatta). La pagina nel browser va ancora provata dal vivo.

## Installazione sul Raspberry
1. `tools/octoprint/crea_zip.sh` → `tools/octoprint/dist/OctoPrint-CodaStampe-<versione>.zip`.
2. OctoPrint → Impostazioni → Plugin Manager → **Get More** → "... from an uploaded file": carica lo
   zip, poi riavvia OctoPrint quando lo chiede.
3. Scheda **Coda** → Bobina → modifica: materiale, colore, grammi rimasti (stima al 26/11/2026:
   ~785 g di PLA bianco, dopo piano + barrette).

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
