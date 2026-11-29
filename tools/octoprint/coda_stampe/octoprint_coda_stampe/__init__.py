"""Coda stampe: plugin per OctoPrint 2.x.

- Coda con priorità dei G-code caricati: la scheda "Coda" propone la prossima stampa adatta
  (priorità, ore a disposizione, filamento rimasto, colore montato). Le stampe partono solo a mano.
- Bobina: grammi rimasti, stimati dai G-code. A ogni stampa finita si scalano i grammi del file;
  se la stampa è annullata, solo la parte fatta. Al cambio bobina quella smontata va nel magazzino
  con i suoi grammi, e si rimonta scegliendola dalla lista.
- Pulizia: elenca i G-code vecchi e già stampati che non sono in coda, per liberare la SD.

Il lato server tiene solo i dati (coda, catalogo grammi/tempi, bobina) in un JSON nella cartella
dati del plugin. Selezione/avvio delle stampe ed eliminazione dei file li fa la pagina, con il
client JavaScript di OctoPrint (OctoPrint.files.*): le stesse chiamate dell'interfaccia standard.
"""
import json
import math
import os
import re
import threading
import time
import uuid

import octoprint.plugin

DENSITA = {"PLA": 1.24, "PETG": 1.27, "ABS": 1.04, "TPU": 1.21}   # g/cm3
SEZ_FIL = math.pi * 0.875 ** 2        # mm2, filamento da 1,75
_E = re.compile(r"E(-?[\d.]+)")
_XY = re.compile(r"[XY]-?[\d.]")


def stima_gcode(percorso, materiale):
    """Grammi depositati e secondi (ultimo ;TIME_ELAPSED di Cura) letti dal G-code.
    Stesso calcolo di tools/octoprint/carica.py (lato PC): l'estrusione lungo i percorsi più
    quella da fermo che non recupera una ritrazione; le ritrazioni non contano."""
    rel, e, tot, tempo, retratto = False, 0.0, 0.0, 0.0, 0.0
    with open(percorso, errors="replace") as f:
        for riga in f:
            if riga.startswith(";TIME_ELAPSED:"):
                try:
                    tempo = float(riga.split(":")[1])
                except ValueError:
                    pass
                continue
            c = riga.split(";")[0].strip()
            if not c:
                continue
            if c.startswith("M83"):
                rel = True
            elif c.startswith("M82"):
                rel = False
            elif c.startswith("G92"):
                m = _E.search(c)
                if m:
                    e = float(m.group(1))
            elif c.startswith(("G1", "G0")):
                m = _E.search(c)
                if m:
                    v = float(m.group(1))
                    d = v if rel else v - e
                    if not rel:
                        e = v
                    if d < 0:
                        retratto -= d
                    elif _XY.search(c):
                        tot += d
                    else:
                        recupero = min(d, retratto)
                        retratto -= recupero
                        tot += d - recupero
    grammi = tot * SEZ_FIL / 1000 * DENSITA.get(str(materiale).upper(), 1.24)
    return round(grammi, 1), tempo


class CodaStampePlugin(octoprint.plugin.StartupPlugin,
                       octoprint.plugin.SettingsPlugin,
                       octoprint.plugin.TemplatePlugin,
                       octoprint.plugin.AssetPlugin,
                       octoprint.plugin.SimpleApiPlugin,
                       octoprint.plugin.EventHandlerPlugin):

    def __init__(self):
        self._lock = threading.Lock()
        self._dati = None

    # ------------------------------------------------------------------ dati
    def _file_dati(self):
        return os.path.join(self.get_plugin_data_folder(), "dati.json")

    def _carica(self):
        try:
            with open(self._file_dati(), encoding="utf-8") as f:
                d = json.load(f)
        except (OSError, ValueError):
            d = {}
        d.setdefault("coda", [])
        d.setdefault("catalogo", {})       # path -> {grammi, tempo_s}
        d.setdefault("bobina", {"materiale": "PLA", "colore": "", "rimasti_g": 1000.0, "registro": []})
        d.setdefault("magazzino", [])      # bobine smontate: [{id, materiale, colore, rimasti_g, smontata}]
        return d

    def _salva(self):
        tmp = self._file_dati() + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self._dati, f, ensure_ascii=False, indent=1)
        os.replace(tmp, self._file_dati())

    def on_after_startup(self):
        with self._lock:
            self._dati = self._carica()
        self._logger.info("Coda stampe: %d in coda, bobina %.0f g",
                          len(self._dati["coda"]), self._dati["bobina"]["rimasti_g"])

    # ------------------------------------------------------------------ impostazioni
    def get_settings_defaults(self):
        return {"margine_g": 40, "giorni_pulizia": 14, "tolleranza_tempo": 1.1}

    # ------------------------------------------------------------------ interfaccia
    def get_template_configs(self):
        return [{"type": "tab", "name": "Coda", "custom_bindings": True}]

    def is_template_autoescaped(self):
        return True                        # il template non ha variabili Jinja: tutto passa da knockout

    def get_assets(self):
        return {"js": ["js/coda_stampe.js"], "css": ["css/coda_stampe.css"]}

    # ------------------------------------------------------------------ API
    def get_api_commands(self):
        return {
            "aggiungi": ["path"],          # + priorita, grammi, tempo_s, materiale, colore, note
            "modifica": ["id"],            # + campi da cambiare
            "togli": ["id"],
            "catalogo": ["voci"],          # [{path, grammi, tempo_s}] dalla lista file della pagina
            "bobina": [],                  # materiale, colore, rimasti_g (correzione di quella montata)
            "cambia": [],                  # id (rimonta dal magazzino) oppure materiale, colore, rimasti_g (nuova)
            "togli_bobina": ["id"],        # bobina del magazzino finita o buttata
            "scala": ["grammi"],           # correzione manuale (es. stampa fallita a metà)
        }

    def is_api_protected(self):
        return True                        # solo utenti autenticati (o API key)

    def on_api_get(self, request):
        import flask
        with self._lock:
            return flask.jsonify({**self._dati, "impostazioni": {
                k: self._settings.get([k]) for k in self.get_settings_defaults()}})

    def on_api_command(self, command, data):
        import flask
        with self._lock:
            d = self._dati
            if command == "aggiungi":
                voce = {
                    "id": uuid.uuid4().hex[:8],
                    "path": data["path"],
                    "priorita": int(data.get("priorita", 3)),
                    "grammi": float(data.get("grammi") or 0),
                    "tempo_s": float(data.get("tempo_s") or 0),
                    "materiale": data.get("materiale", "PLA"),
                    "colore": data.get("colore", ""),
                    "note": data.get("note", ""),
                    "aggiunto": time.time(),
                }
                d["coda"] = [v for v in d["coda"] if v["path"] != voce["path"]] + [voce]
                if voce["grammi"]:
                    d["catalogo"][voce["path"]] = {"grammi": voce["grammi"], "tempo_s": voce["tempo_s"]}
            elif command == "modifica":
                for v in d["coda"]:
                    if v["id"] == data["id"]:
                        for k in ("priorita", "grammi", "tempo_s", "materiale", "colore", "note"):
                            if k in data:
                                v[k] = int(data[k]) if k == "priorita" else data[k]
            elif command == "togli":
                d["coda"] = [v for v in d["coda"] if v["id"] != data["id"]]
            elif command == "catalogo":
                for voce in data["voci"]:
                    if voce.get("grammi"):
                        d["catalogo"].setdefault(voce["path"], {})
                        d["catalogo"][voce["path"]].update(grammi=float(voce["grammi"]),
                                                           tempo_s=float(voce.get("tempo_s") or 0))
            elif command == "bobina":
                b = d["bobina"]
                for k in ("materiale", "colore"):
                    if k in data:
                        b[k] = data[k]
                if "rimasti_g" in data:
                    b["rimasti_g"] = float(data["rimasti_g"])
                    b["registro"].append({"quando": time.time(), "cosa": "impostata", "grammi": b["rimasti_g"]})
            elif command == "cambia":
                self._cambia(d, data)
            elif command == "togli_bobina":
                d["magazzino"] = [m for m in d["magazzino"] if m["id"] != data["id"]]
            elif command == "scala":
                self._scala(float(data["grammi"]), data.get("cosa", "correzione manuale"))
            self._salva()
            return flask.jsonify(ok=True)

    def _cambia(self, d, data):
        """Smonta la bobina attuale (nel magazzino, se ne resta abbastanza) e monta quella scelta."""
        import flask
        if data.get("id"):
            nuova = next((m for m in d["magazzino"] if m["id"] == data["id"]), None)
            if nuova is None:
                flask.abort(404, "bobina non trovata nel magazzino")
            d["magazzino"] = [m for m in d["magazzino"] if m["id"] != data["id"]]
        else:
            nuova = {"materiale": str(data.get("materiale") or "PLA").strip(),
                     "colore": str(data.get("colore") or "").strip(),
                     "rimasti_g": float(data.get("rimasti_g") or 1000)}
        b = d["bobina"]
        nome = lambda x: (x["materiale"] + " " + x["colore"]).strip()
        if b["rimasti_g"] >= 5:            # sotto i 5 g è finita: non la teniamo
            d["magazzino"].append({"id": uuid.uuid4().hex[:8], "materiale": b["materiale"],
                                   "colore": b["colore"], "rimasti_g": b["rimasti_g"],
                                   "smontata": time.time()})
        b["registro"].append({"quando": time.time(), "cosa": f"smontata {nome(b)}", "grammi": b["rimasti_g"]})
        b.update(materiale=nuova["materiale"], colore=nuova["colore"], rimasti_g=float(nuova["rimasti_g"]))
        b["registro"].append({"quando": time.time(), "cosa": f"montata {nome(b)}", "grammi": b["rimasti_g"]})
        b["registro"] = b["registro"][-200:]

    # ------------------------------------------------------------------ eventi
    def _scala(self, grammi, cosa):
        b = self._dati["bobina"]
        b["rimasti_g"] = round(b["rimasti_g"] - grammi, 1)
        b["registro"].append({"quando": time.time(), "cosa": cosa, "grammi": -round(grammi, 1)})
        b["registro"] = b["registro"][-200:]

    def _grammi_noti(self, path):
        info = self._dati["catalogo"].get(path) or next(
            (v for v in self._dati["coda"] if v["path"] == path), None)
        return float(info.get("grammi") or 0) if info else 0.0

    def _assicura_catalogo(self, path):
        """Stampe avviate fuori dalla coda (dall'interfaccia di OctoPrint): se il file non ha
        grammi nel catalogo li calcola dal G-code sul disco, così a fine stampa si scalano lo stesso.
        L'analisi di OctoPrint non basta: all'avvio della stampa viene interrotta."""
        with self._lock:
            if self._grammi_noti(path):
                return
            materiale = self._dati["bobina"]["materiale"]
        try:
            percorso = self._file_manager.path_on_disk("local", path)
            grammi, tempo = stima_gcode(percorso, materiale)
        except Exception:
            self._logger.exception("Coda stampe: grammi di %s non calcolabili", path)
            return
        with self._lock:
            if not self._grammi_noti(path) and grammi:
                self._dati["catalogo"][path] = {"grammi": grammi, "tempo_s": tempo}
                self._salva()
                self._logger.info("Coda stampe: %s fuori catalogo, calcolati %.1f g dal G-code", path, grammi)

    def on_event(self, event, payload):
        if event not in ("PrintStarted", "PrintDone", "PrintFailed", "PrintCancelled") or self._dati is None:
            return
        if payload.get("origin") not in (None, "local"):
            return                         # stampe dalla SD della stampante: non le conosciamo
        path = payload.get("path", "")
        if event == "PrintStarted":        # calcolo in un thread: non frena l'avvio della stampa
            threading.Thread(target=self._assicura_catalogo, args=(path,), daemon=True).start()
            return
        threading.Thread(target=self._fine_stampa, args=(event, payload, path), daemon=True).start()

    def _fine_stampa(self, event, payload, path):
        self._assicura_catalogo(path)      # di solito già fatto all'avvio; serve se OctoPrint è ripartito
        with self._lock:
            grammi = self._grammi_noti(path)
            if event == "PrintDone":
                quota = 1.0
            elif event == "PrintCancelled":
                # quota fatta: posizione nel file / dimensione (preciso); in mancanza la
                # percentuale intera del payload (OctoPrint 2.0: int(progress * 100))
                pos, size = payload.get("fileposition"), payload.get("size")
                if pos is not None and size:
                    quota = min(1.0, float(pos) / float(size))
                else:
                    quota = float(payload.get("progress") or 0) / 100.0
            else:                          # PrintFailed: arriva anche dopo un annullamento
                quota = None
            if quota is not None and grammi:
                self._scala(grammi * quota, f"{os.path.basename(path)} "
                            f"({'finita' if event == 'PrintDone' else f'annullata al {quota:.0%}'})")
            if event == "PrintDone":
                self._dati["coda"] = [v for v in self._dati["coda"] if v["path"] != path]
            self._salva()
        self._plugin_manager.send_plugin_message(self._identifier, {"aggiorna": True})


__plugin_name__ = "Coda stampe"
__plugin_version__ = "0.2.2"
__plugin_description__ = "Coda con priorità, contatore della bobina e pulizia dei G-code vecchi"
__plugin_pythoncompat__ = ">=3.9,<4"
__plugin_implementation__ = CodaStampePlugin()
