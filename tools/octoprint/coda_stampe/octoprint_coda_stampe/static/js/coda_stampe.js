/* Coda stampe: scheda "Coda" di OctoPrint. Dati (coda, catalogo, bobina) dal plugin;
 * lista file, selezione/avvio ed eliminazione con il client JS standard (OctoPrint.files.*). */
$(function () {
    var PLUGIN = "coda_stampe";
    var DENSITA = { PLA: 1.24, PETG: 1.27, ABS: 1.04, TPU: 1.21 };
    var SEZ_FIL = Math.PI * 0.875 * 0.875;   // mm2, filamento da 1,75

    function ore(s) {
        if (!s) return "? h";
        var h = Math.floor(s / 3600), m = Math.round((s % 3600) / 60);
        return h + " h " + (m < 10 ? "0" : "") + m;
    }
    function dimensione(b) {
        b = b || 0;
        return b < 1e6 ? Math.max(1, Math.round(b / 1e3)) + " kB" : (b / 1e6).toFixed(1).replace(".", ",") + " MB";
    }
    function grammiDaAnalisi(an, materiale) {
        // 2.0 documenta filament.tool0.{length,volume}; l'esempio REST mostra filament.{length,volume}
        if (!an || !an.filament) return 0;
        var f = an.filament.tool0 || an.filament;
        var d = DENSITA[(materiale || "PLA").toUpperCase()] || 1.24;
        if (f.volume) return f.volume * d;
        if (f.length) return f.length * SEZ_FIL / 1000 * d;
        return 0;
    }
    function raccogliFile(risposta) {
        // accetta le forme pre-2.0 ({files:[...]}) e 2.0 (per storage): cerca le voci "machinecode"
        var out = [];
        (function giro(x) {
            if (!x || typeof x !== "object") return;
            if (Array.isArray(x)) { x.forEach(giro); return; }
            if (x.type === "machinecode" && x.path) { out.push(x); return; }
            if (x.children) giro(x.children);
            if (x.files) giro(x.files);
            if (!x.files && !x.children) { Object.keys(x).forEach(function (k) { if (typeof x[k] === "object") giro(x[k]); }); }
        })(risposta);
        var visti = {};
        return out.filter(function (f) { if (visti[f.path]) return false; visti[f.path] = 1; return true; });
    }
    function spazio(risposta) {
        var free = risposta.free, total = risposta.total;
        if (free === undefined && risposta.local) { free = risposta.local.free; total = risposta.local.total; }
        if (free === undefined) return "";
        var gb = function (b) { return (b / 1e9).toFixed(1).replace(".", ",") + " GB"; };
        return gb(free) + " liberi su " + gb(total);
    }

    function CodaStampeViewModel(parameters) {
        var self = this;
        self.printerState = parameters[0];

        self.dati = ko.observable({ coda: [], catalogo: {}, bobina: { materiale: "PLA", colore: "", rimasti_g: 0 }, magazzino: [], impostazioni: {} });
        self.file = ko.observableArray([]);
        self.spazioTesto = ko.observable("");
        self.ore = ko.observable("");
        self.giorni = ko.observable(14);

        // ---------------- bobina
        self.bobinaAperta = ko.observable(false);
        self.bMateriale = ko.observable(); self.bColore = ko.observable(); self.bGrammi = ko.observable();
        self.bobinaTesto = ko.pureComputed(function () {
            var b = self.dati().bobina;
            return b.materiale + (b.colore ? " " + b.colore : "") + ": ~" + Math.round(b.rimasti_g) + " g (stima dai G-code)";
        });
        self.apriBobina = function () {
            var b = self.dati().bobina;
            self.bMateriale(b.materiale); self.bColore(b.colore); self.bGrammi(Math.round(b.rimasti_g));
            self.bobinaAperta(true);
        };
        self.salvaBobina = function () {
            OctoPrint.simpleApiCommand(PLUGIN, "bobina", {
                materiale: self.bMateriale(), colore: self.bColore(), rimasti_g: parseFloat(self.bGrammi())
            }).done(function () { self.bobinaAperta(false); self.aggiorna(); });
        };

        // ---------------- cambio bobina e magazzino
        function nomeBobina(b) { return (b.materiale + " " + (b.colore || "")).trim(); }
        self.cambioAperto = ko.observable(false);
        self.nMateriale = ko.observable("PLA"); self.nColore = ko.observable(""); self.nGrammi = ko.observable(1000);
        self.apriCambio = function () { self.bobinaAperta(false); self.cambioAperto(true); };
        self.cambioTesto = ko.pureComputed(function () {
            var b = self.dati().bobina;
            return b.rimasti_g >= 5
                ? "La bobina montata (" + nomeBobina(b) + ", ~" + Math.round(b.rimasti_g) + " g) va nel magazzino con i suoi grammi."
                : "La bobina montata è finita: non va nel magazzino.";
        });
        self.magazzino = ko.pureComputed(function () {
            return (self.dati().magazzino || []).map(function (m) {
                return $.extend({}, m, { testo: nomeBobina(m) + ": ~" + Math.round(m.rimasti_g) + " g (smontata il " +
                    new Date(m.smontata * 1000).toLocaleDateString("it-IT") + ")" });
            });
        });
        function cambia(dati, testo) {
            if (self.printerState.isPrinting() || self.printerState.isPaused()) {
                if (!window.confirm("C'è una stampa in corso: i grammi a fine stampa saranno tolti dalla bobina nuova. Continuo?")) return;
            }
            OctoPrint.simpleApiCommand(PLUGIN, "cambia", dati).done(function () {
                self.cambioAperto(false); self.avvisa(testo); self.aggiorna();
            });
        }
        self.monta = function (m) { cambia({ id: m.id }, "Montata " + nomeBobina(m)); };
        self.montaNuova = function () {
            var g = parseFloat(self.nGrammi());
            if (!(g > 0)) return;
            cambia({ materiale: self.nMateriale(), colore: self.nColore(), rimasti_g: g },
                   "Montata nuova " + nomeBobina({ materiale: self.nMateriale(), colore: self.nColore() }));
        };
        self.butta = function (m) {
            if (!window.confirm("Tolgo " + nomeBobina(m) + " (~" + Math.round(m.rimasti_g) + " g) dal magazzino?")) return;
            OctoPrint.simpleApiCommand(PLUGIN, "togli_bobina", { id: m.id }).done(self.aggiorna);
        };

        // ---------------- stato stampante
        self.stampanteLibera = ko.pureComputed(function () {
            var p = self.printerState;
            return p.isOperational() && !p.isPrinting() && !p.isPaused();
        });

        // ---------------- coda
        function infoFile(path) { return ko.utils.arrayFirst(self.file(), function (f) { return f.path === path; }); }
        self.codaOrdinata = ko.pureComputed(function () {
            var d = self.dati(), b = d.bobina, imp = d.impostazioni || {};
            var margine = imp.margine_g !== undefined ? imp.margine_g : 40;
            var toll = imp.tolleranza_tempo || 1.1;
            var oreMax = parseFloat(self.ore());
            return d.coda.slice().sort(function (a, c) {
                return (c.priorita - a.priorita) || (a.aggiunto - c.aggiunto);
            }).map(function (v) {
                var f = infoFile(v.path), cat = d.catalogo[v.path] || {};
                var g = v.grammi || cat.grammi || (f ? grammiDaAnalisi(f.gcodeAnalysis, v.materiale) : 0);
                var t = v.tempo_s || cat.tempo_s || (f && f.gcodeAnalysis ? f.gcodeAnalysis.estimatedPrintTime : 0);
                var motivo = "";
                if (!f) motivo = "il file non è più su OctoPrint";
                else if (oreMax > 0 && t && t * toll > oreMax * 3600) motivo = "troppo lunga (" + ore(t) + ")";
                else if (g && g > b.rimasti_g - margine) motivo = "filamento insufficiente (" + Math.round(g) + " g, ne restano ~" + Math.round(b.rimasti_g) + ")";
                else if (v.colore && b.colore && v.colore.toLowerCase() !== b.colore.toLowerCase()) motivo = "vuole " + v.colore + ", montato " + b.colore;
                else if (v.materiale && b.materiale && v.materiale.toUpperCase() !== b.materiale.toUpperCase()) motivo = "vuole " + v.materiale + ", montato " + b.materiale;
                var voce = $.extend({}, v, {
                    nomeBreve: v.path.split("/").pop(),
                    dettagli: ore(t) + " · ~" + Math.round(g) + " g · " + (v.materiale || "") + (v.colore ? " " + v.colore : "") + (v.note ? " · " + v.note : ""),
                    motivo: motivo,
                    prioritaScelta: ko.observable(v.priorita)
                });
                voce.prioritaScelta.subscribe(function (p) {
                    OctoPrint.simpleApiCommand(PLUGIN, "modifica", { id: v.id, priorita: p }).done(function () {
                        self.avvisa("Priorità di " + voce.nomeBreve + ": " + p + " (la coda si riordina)");
                        self.aggiorna();
                    });
                });
                return voce;
            });
        });
        self.avviso = ko.observable("");
        var timerAvviso = null;
        self.avvisa = function (t) {
            self.avviso(t);
            clearTimeout(timerAvviso);
            timerAvviso = setTimeout(function () { self.avviso(""); }, 4000);
        };
        self.prossima = ko.pureComputed(function () {
            return ko.utils.arrayFirst(self.codaOrdinata(), function (v) { return !v.motivo; });
        });
        self.codaRiassunto = ko.pureComputed(function () {
            var c = self.codaOrdinata(), s = 0, g = 0;
            c.forEach(function (v) { var cat = self.dati().catalogo[v.path] || {}; s += v.tempo_s || cat.tempo_s || 0; g += v.grammi || cat.grammi || 0; });
            return c.length ? c.length + " stampe, ~" + ore(s) + ", ~" + Math.round(g) + " g" : "vuota";
        });

        self.avvia = function (v) {
            if (!self.stampanteLibera()) return;
            if (!window.confirm("Il piatto è libero e pulito?\nAvvio " + v.nomeBreve)) return;
            OctoPrint.files.select("local", v.path, true);
        };
        self.togli = function (v) {
            OctoPrint.simpleApiCommand(PLUGIN, "togli", { id: v.id }).done(self.aggiorna);
        };

        self.fileFuoriCoda = ko.pureComputed(function () {
            var inCoda = {};
            self.dati().coda.forEach(function (v) { inCoda[v.path] = 1; });
            return self.file().filter(function (f) { return !inCoda[f.path]; }).map(function (f) {
                return { path: f.path, nome: f.path, f: f };
            });
        });
        self.daAggiungere = ko.observable();
        self.prioritaNuova = ko.observable(3);
        self.coloreNuovo = ko.observable("");
        self.aggiungi = function () {
            var s = self.daAggiungere(); if (!s) return;
            var an = s.f.gcodeAnalysis || {};
            OctoPrint.simpleApiCommand(PLUGIN, "aggiungi", {
                path: s.path, priorita: self.prioritaNuova(), colore: self.coloreNuovo(),
                materiale: self.dati().bobina.materiale,
                grammi: grammiDaAnalisi(an, self.dati().bobina.materiale), tempo_s: an.estimatedPrintTime || 0
            }).done(function () { self.daAggiungere(undefined); self.aggiorna(); });
        };

        // ---------------- pulizia
        // Tutti i G-code fuori coda più vecchi di N giorni, in tre gruppi: stampati (data dell'ultima
        // stampa riuscita, spuntati di partenza), solo falliti (ultimo tentativo) e mai stampati
        // (data di caricamento). Dal più grande, a pagine.
        var PER_PAGINA = 15;
        self.filtroPulizia = ko.observable("tutti");
        self.paginaPulizia = ko.observable(0);
        self.tuttiPulizia = ko.observableArray([]);
        function calcolaPulizia() {
            var inCoda = {}, limite = Date.now() / 1000 - (parseFloat(self.giorni()) || 0) * 86400;
            var scelti = {};                       // le spunte sopravvivono al ricalcolo
            self.tuttiPulizia().forEach(function (c) { scelti[c.path] = c.scelto(); });
            self.dati().coda.forEach(function (v) { inCoda[v.path] = 1; });
            var lista = [];
            self.file().forEach(function (f) {
                if (inCoda[f.path]) return;
                var st = f.prints || f.print || {}, ok = st.success || 0, ko_ = st.failure || 0;
                var gruppo, quando, testo;
                if (ok > 0) {
                    gruppo = "stampati"; quando = st.last && st.last.date;
                    testo = ok === 1 ? "stampato 1 volta" : "stampato " + ok + " volte";
                    if (ko_) testo += " (" + ko_ + " fallite)";
                    testo += ", l'ultima il ";
                } else if (ko_ > 0) {
                    gruppo = "falliti"; quando = st.last && st.last.date;
                    testo = "mai riuscito (" + ko_ + (ko_ === 1 ? " tentativo" : " tentativi") + "), l'ultimo il ";
                } else {
                    gruppo = "mai"; quando = f.date;
                    testo = "mai stampato, caricato il ";
                }
                if (!quando || quando >= limite) return;
                lista.push({ path: f.path, size: f.size || 0, gruppo: gruppo,
                             scelto: ko.observable(f.path in scelti ? scelti[f.path] : gruppo === "stampati"),
                             testo: f.path + " · " + dimensione(f.size) + " · " + testo +
                                    new Date(quando * 1000).toLocaleDateString("it-IT") });
            });
            lista.sort(function (a, b) { return b.size - a.size; });
            self.tuttiPulizia(lista);
        }
        self.filtratiPulizia = ko.pureComputed(function () {
            var g = self.filtroPulizia();
            return self.tuttiPulizia().filter(function (c) { return g === "tutti" || c.gruppo === g; });
        });
        self.filtroPulizia.subscribe(function () { self.paginaPulizia(0); });
        self.pagineTot = ko.pureComputed(function () { return Math.max(1, Math.ceil(self.filtratiPulizia().length / PER_PAGINA)); });
        self.candidatiPulizia = ko.pureComputed(function () {
            var p = Math.min(self.paginaPulizia(), self.pagineTot() - 1);
            return self.filtratiPulizia().slice(p * PER_PAGINA, (p + 1) * PER_PAGINA);
        });
        self.paginaTesto = ko.pureComputed(function () {
            return "pagina " + (Math.min(self.paginaPulizia(), self.pagineTot() - 1) + 1) + " di " + self.pagineTot() +
                   " · " + self.filtratiPulizia().length + " file";
        });
        self.paginaPrima = function () { self.paginaPulizia(Math.max(0, self.paginaPulizia() - 1)); };
        self.paginaDopo = function () { self.paginaPulizia(Math.min(self.pagineTot() - 1, self.paginaPulizia() + 1)); };
        self.spuntaTutti = function (v) { self.filtratiPulizia().forEach(function (c) { c.scelto(v); }); };
        self.conteggiPulizia = ko.pureComputed(function () {
            var n = { stampati: 0, falliti: 0, mai: 0 };
            self.tuttiPulizia().forEach(function (c) { n[c.gruppo]++; });
            return [{ v: "tutti", t: "tutti (" + self.tuttiPulizia().length + ")" },
                    { v: "stampati", t: "stampati (" + n.stampati + ")" },
                    { v: "falliti", t: "mai riusciti (" + n.falliti + ")" },
                    { v: "mai", t: "mai stampati (" + n.mai + ")" }];
        });
        self.giorni.subscribe(calcolaPulizia);
        function selezionati() { return self.tuttiPulizia().filter(function (c) { return c.scelto(); }); }
        self.eliminaTesto = ko.pureComputed(function () {
            var sel = selezionati();
            var tot = sel.reduce(function (s, c) { return s + c.size; }, 0);
            return "Elimina " + sel.length + " file (" + dimensione(tot) + ")";
        });
        self.eliminando = ko.observable(false);
        self.elimina = function () {
            var sel = selezionati();
            if (!sel.length || self.eliminando() ||
                !window.confirm("Elimino " + sel.length + " G-code dalla SD del Raspberry?")) return;
            // uno alla volta; ogni file eliminato sparisce subito dalla lista, a fine giro si ricarica tutto
            self.eliminando(true);
            var falliti = [];
            (function prossimo(i) {
                if (i >= sel.length) {
                    self.eliminando(false);
                    self.avvisa(falliti.length ? "Non eliminati: " + falliti.join(", ") : "Eliminati " + sel.length + " file");
                    self.aggiorna();
                    return;
                }
                var c = sel[i];
                OctoPrint.files.delete("local", c.path).done(function () {
                    self.file.remove(function (f) { return f.path === c.path; });
                    self.tuttiPulizia.remove(c);
                }).fail(function () { falliti.push(c.path.split("/").pop()); })
                  .always(function () { prossimo(i + 1); });
            })(0);
        };

        // ---------------- caricamento dati
        // Più aggiornamenti ravvicinati (un evento UpdatedFiles per ogni file eliminato) possono
        // rispondere in ordine sparso: vale solo la risposta dell'ultima richiesta.
        var giroAggiorna = 0, timerAggiorna = null;
        self.aggiorna = function () {
            clearTimeout(timerAggiorna);
            timerAggiorna = setTimeout(aggiornaOra, 300);
        };
        function aggiornaOra() {
            if (self.eliminando()) return;         // ci pensa la fine dell'eliminazione
            var giro = ++giroAggiorna;
            OctoPrint.simpleApiGet(PLUGIN, { cache: false }).done(function (d) {
                if (giro !== giroAggiorna) return;
                self.dati(d);
                if (d.impostazioni && d.impostazioni.giorni_pulizia !== undefined && self.giorni() === 14) self.giorni(d.impostazioni.giorni_pulizia);
                OctoPrint.files.list(true, false, { cache: false }).done(function (r) {
                    if (giro !== giroAggiorna) return;
                    var lista = raccogliFile(r);
                    self.file(lista);
                    self.spazioTesto(spazio(r));
                    // catalogo dei grammi/tempi: serve al plugin per scalare la bobina anche per file fuori coda
                    var voci = lista.filter(function (f) { return f.gcodeAnalysis; }).map(function (f) {
                        return { path: f.path, grammi: grammiDaAnalisi(f.gcodeAnalysis, d.bobina.materiale),
                                 tempo_s: f.gcodeAnalysis.estimatedPrintTime || 0 };
                    }).filter(function (v) { return v.grammi > 0 && !(d.catalogo[v.path] && d.catalogo[v.path].grammi); });
                    if (voci.length) OctoPrint.simpleApiCommand(PLUGIN, "catalogo", { voci: voci });
                    calcolaPulizia();
                });
            });
        }
        self.onStartupComplete = self.aggiorna;
        self.onTabChange = function (next) { if (next === "#tab_plugin_coda_stampe") self.aggiorna(); };
        self.onDataUpdaterPluginMessage = function (plugin) { if (plugin === PLUGIN) self.aggiorna(); };
        self.onEventUpdatedFiles = self.aggiorna;
    }

    OCTOPRINT_VIEWMODELS.push({
        construct: CodaStampeViewModel,
        dependencies: ["printerStateViewModel"],
        elements: ["#coda-stampe"]
    });
});
