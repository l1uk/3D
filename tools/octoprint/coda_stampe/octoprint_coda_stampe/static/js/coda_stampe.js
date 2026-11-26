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

        self.dati = ko.observable({ coda: [], catalogo: {}, bobina: { materiale: "PLA", colore: "", rimasti_g: 0 }, impostazioni: {} });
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
        self.candidatiPulizia = ko.observableArray([]);
        function calcolaPulizia() {
            var inCoda = {}, limite = Date.now() / 1000 - (parseFloat(self.giorni()) || 0) * 86400;
            self.dati().coda.forEach(function (v) { inCoda[v.path] = 1; });
            var lista = self.file().filter(function (f) {
                var st = f.prints || f.print || {};
                var ultima = st.last ? st.last.date : null;
                return !inCoda[f.path] && st.success > 0 && ultima && ultima < limite;
            }).sort(function (a, b) { return (b.size || 0) - (a.size || 0); }).map(function (f) {
                var st = f.prints || f.print;
                var data = new Date(st.last.date * 1000).toLocaleDateString("it-IT");
                var volte = st.success === 1 ? "stampato 1 volta, il " : "stampato " + st.success + " volte, l'ultima il ";
                return { path: f.path, size: f.size || 0, scelto: ko.observable(true),
                         testo: f.path + " · " + dimensione(f.size) + " · " + volte + data };
            });
            self.candidatiPulizia(lista);
        }
        self.giorni.subscribe(calcolaPulizia);
        self.eliminaTesto = ko.pureComputed(function () {
            var sel = self.candidatiPulizia().filter(function (c) { return c.scelto(); });
            var tot = sel.reduce(function (s, c) { return s + c.size; }, 0);
            return "Elimina " + sel.length + " file (" + dimensione(tot) + ")";
        });
        self.elimina = function () {
            var sel = self.candidatiPulizia().filter(function (c) { return c.scelto(); });
            if (!sel.length || !window.confirm("Elimino " + sel.length + " G-code dalla SD del Raspberry?")) return;
            var resta = sel.length;
            sel.forEach(function (c) {
                OctoPrint.files.delete("local", c.path).always(function () { if (--resta === 0) self.aggiorna(); });
            });
        };

        // ---------------- caricamento dati
        self.aggiorna = function () {
            OctoPrint.simpleApiGet(PLUGIN).done(function (d) {
                self.dati(d);
                if (d.impostazioni && d.impostazioni.giorni_pulizia !== undefined && self.giorni() === 14) self.giorni(d.impostazioni.giorni_pulizia);
                OctoPrint.files.list(true, false).done(function (r) {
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
        };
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
