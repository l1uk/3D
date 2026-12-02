// Poggiapiedi a dondolo con piedini di blocco — un pezzo per piede
// Tutto a incastro, niente colla. Unità: mm.
//
// vista = "libero" | "bloccato" | "esploso" | "fianco_ant" | "fianco_post" | "listello" | "listello_conca" | "piedino_tallone" | "piedino_punte"
//         | "test_coda" | "test_listello"
vista = "libero";
ang_blocco = 22;        // angolo del piano con i piedini (8, 12, 15, 18, 22)

// ---------- parametri ----------
W   = 140;     // larghezza esterna tra le facce dei fianchi
D   = 290;     // profondità (suola 43 con scarpe ≈ 300)
R   = 800;     // raggio base curva (più grande = dondola meno)
a   = 15;      // inclinazione del piano a riposo [°]
zc  = 80;      // altezza del piano al centro (bordo sup. fianco)
t   = 12;      // spessore fianchi
band = 14;     // spessore cornice dei fianchi
web  = 22;     // mezza larghezza del montante centrale pieno
n_l = 9;       // numero listelli (dispari: uno cade sul giunto); 9 = spazi da ~10 mm, meno materiale
sw  = 20;      // larghezza listello
st  = 8;       // spessore listello sopra il fianco
nd  = 4;       // profondità tacca nel fianco
leg = 6;       // gambe del listello che abbracciano il fianco
lip = 3;       // aletta esterna del listello
conca = 0;     // profondità conca del listello [mm] (0 = piatto; >0 = variante per stampa non planare)
cl  = 0.2;     // gioco incastri
b_t = 4;       // spessore minimo dei piedini sotto la curva
v_l = 12;      // larghezza della scanalatura a V sotto il listello a conca (alta v_l/2, lati a 45°)
p_par = 4;     // pareti della vasca nei piedini
p_fon = 3;     // fondo della vasca nei piedini
$fn = 96;

function top(u) = zc + (u - D/2) * tan(a);
function slat_u(i) = 15 + sw/2 + i * (D - 30 - sw) / (n_l - 1);

// ---------- profilo 2D fianco (u = profondità, v = altezza) ----------
module outer2d() {
    intersection() {
        translate([D/2, R]) circle(r = R, $fn = 720);
        polygon([[0, -1], [D, -1], [D, top(D)], [0, top(0)]]);
    }
}
module tacche2d() {
    for (i = [0:n_l-1]) let(u = slat_u(i))
        translate([u, top(u)]) rotate(a) translate([-(sw+cl)/2, -nd]) square([sw+cl, nd+10]);
}
module fianco2d() {
    difference() {
        outer2d();
        difference() {
            offset(r = -band) outer2d();
            translate([D/2 - web, -1]) square([2*web, 200]);
        }
        tacche2d();
    }
}
// coda di rondine sul giunto centrale
vc = 28;
module coda2d(o = 0) {
    offset(delta = o) polygon([[D/2 + 1, vc - 7], [D/2 - 14, vc - 11], [D/2 - 14, vc + 11], [D/2 + 1, vc + 7]]);
}
module fianco_ant2d() {
    difference() {
        intersection() { fianco2d(); translate([-1, -1]) square([D/2 + 1, 300]); }
        coda2d(cl);
    }
}
module fianco_post2d() {
    union() {
        intersection() { fianco2d(); translate([D/2, -1]) square([D, 300]); }
        intersection() { coda2d(); outer2d(); }
    }
}
// ---------- scala dei gradi incisa sui fianchi ----------
// La tacca che tocca il pavimento indica l'inclinazione del piano in quel momento.
scala_min = 6; scala_max = 24; scala_lab = [8, 12, 15, 18, 22];
inc = 0.6;     // profondità incisione
scala_txt = 6; // altezza numeri della scala (6 mm: leggibili anche con ugello 0,6)
function contatto(ang) = let(th = a - ang) [D/2 + R*sin(th), R - R*cos(th)];
module tacca2d(ang, specchia) {
    th = a - ang; p = contatto(ang);
    lungo = len(search(ang, scala_lab)) > 0;
    translate(p) rotate(th) {
        translate([-0.6, -1]) square([1.2, lungo ? 5.5 : 3.5]);
        // vicino al giunto centrale l'etichetta si sposta sulla metà posteriore per non essere tagliata
        if (lungo) translate([abs(p[0] - D/2) < 10 ? 12 : 0, 9.5]) mirror([specchia ? 1 : 0, 0])
            text(str(ang), size = scala_txt, halign = "center", valign = "center", font = "Liberation Sans:style=Bold");
    }
}
module scala2d(specchia) { for (g = [scala_min:scala_max]) tacca2d(g, specchia); }
module fianco3d(lato) {   // lato = "ant" | "post"; incisa su entrambe le facce (vale per fianco sinistro e destro)
    difference() {
        linear_extrude(t) if (lato == "ant") fianco_ant2d(); else fianco_post2d();
        translate([0, 0, t - inc]) linear_extrude(inc + 0.1) scala2d(false);   // faccia esterna del fianco destro
        translate([0, 0, -0.1])    linear_extrude(inc + 0.1) scala2d(true);    // faccia esterna del fianco sinistro
    }
}
module sul_fianco(x0) { translate([x0, 0, 0]) rotate([90, 0, 90]) children(); }
module estrudi(x0, th) { translate([x0, 0, 0]) rotate([90, 0, 90]) linear_extrude(th) children(); }

// ---------- listello ----------
module listello() {
    // locale: x lungo la larghezza, y lungo il piano, z=0 sul bordo del fianco (fondo tacca = -nd)
    difference() {
        translate([-lip, -sw/2, -nd - leg]) cube([W + 2*lip, sw, st + nd + leg]);
        // canali per i fianchi
        for (x0 = [-cl, W - t - cl]) translate([x0, -sw, -nd - leg - 1]) cube([t + 2*cl, 2*sw, leg + 1]);
        // svuoto tra le gambe interne (solo listello piatto: quello a conca ha fondo pieno, stampato dritto)
        if (conca == 0) translate([t + cl + 3, -sw, -nd - leg - 1]) cube([W - 2*t - 2*cl - 6, 2*sw, leg + 1]);
        // conca trasversale
        if (conca > 0) let(c = W/2 + lip, Rc = (c*c + conca*conca) / (2*conca))
            translate([W/2, 0, st - conca + Rc]) rotate([90, 0, 0]) cylinder(r = Rc, h = 2*sw, center = true, $fn = 720);
        // scalanatura a V sotto il listello a conca (stampato dritto): toglie materiale senza ponti
        if (conca > 0) translate([t + cl + 3, 0, -nd - leg - 0.01]) rotate([90, 0, 90])
            linear_extrude(W - 2*t - 2*cl - 6) polygon([[-v_l/2, 0], [v_l/2, 0], [0, v_l/2]]);
        // scanalature antiscivolo sulla faccia d'appoggio (1,2 mm); non sul listello a conca,
        // che ha la faccia liscia fatta dagli strati non planari
        if (conca == 0) for (y = [-5, 0, 5]) translate([-lip - 1, y - 1, st - 1.2]) cube([W + 2*lip + 2, 2, 2]);
    }
}
module listelli_montati() {
    for (i = [0:n_l-1]) let(u = slat_u(i))
        translate([0, u, top(u)]) rotate([a, 0, 0]) listello();
}

// ---------- piedini di blocco (coppia tallone + punte per ogni angolo) ----------
// Ogni coppia tiene il dondolo fermo all'angolo scelto: appoggio su quasi tutta la profondità.
function th_of(ang) = a - ang;                 // rotolamento necessario per avere il piano a "ang"
function P(th) = [D/2 + R*sin(th), R - R*cos(th)];
pw = 60;                                        // lunghezza di ogni piedino
function finestra(lato) = lato == "tallone" ? [6, 6 + pw] : [D - 6 - pw, D - 6];
module sopra_pavimento(th) {                    // semipiano sopra il pavimento (b_t sotto la tangente)
    translate(P(th)) rotate(th) translate([-1000, -b_t]) square([2000, 400]);
}
module piedino2d(th, lato, walls) {
    f = finestra(lato);
    intersection() {
        sopra_pavimento(th);
        translate([f[0], -100]) square([f[1] - f[0], 300]);
        difference() { translate([-50, -100]) square([D + 100, 300]);
                       translate([D/2, R]) circle(r = R - (walls ? 10 : 0), $fn = 720); }
    }
}
// vasca aperta in alto nella traversa: il carico passa dalle scarpette, la traversa le collega
module vasca2d(th, lato) {
    f = finestra(lato);
    intersection() {
        translate(P(th)) rotate(th) translate([-1000, -b_t + p_fon]) square([2000, 400]);
        translate([f[0] + p_par, -100]) square([f[1] - f[0] - 2*p_par, 300]);
    }
}
module piedino(ang, lato) {
    th = th_of(ang);
    difference() {
        union() {
            for (x0 = [-4, W - t - 4]) estrudi(x0, t + 8) piedino2d(th, lato, true);   // scarpette sui fianchi
            estrudi(0, W) piedino2d(th, lato, false);                                // traversa
        }
        estrudi(t + 4 + 2, W - 2*(t + 4 + 2)) vasca2d(th, lato);
        for (x0 = [-cl, W - t - cl]) estrudi(x0, t + 2*cl) offset(delta = cl) outer2d();
        // angolo inciso sotto (leggibile da sotto)
        f = finestra(lato);
        posa_inv(th) translate([W/2, (f[0] + f[1])/2, -0.01]) mirror([1, 0, 0])
            linear_extrude(0.6) text(str(ang), size = 9, halign = "center", valign = "center",
                                      font = "Liberation Sans:style=Bold");
    }
}
module coppia_piedini(ang) { piedino(ang, "tallone"); piedino(ang, "punte"); }

// ---------- assemblaggio ----------
module dondolo(esp = 0) {
    color("#8a5a3b") for (x0 = [0, W - t]) {
        sul_fianco(x0) translate([-esp, 0, 0]) fianco3d("ant");
        sul_fianco(x0) translate([ esp, 0, 0]) fianco3d("post");
    }
    color("#c08a58") translate([0, 0, 2.5*esp]) listelli_montati();
}
module posa_inv(th) {   // dal sistema "pavimento" a quello del dondolo
    p = P(th);
    translate([0, p[0], p[1]]) rotate([th, 0, 0]) translate([0, -p[0], -b_t]) children();
}
module posa(th) {   // fa rotolare il dondolo di th e lo appoggia sul tassello
    p = P(th);
    translate([0, p[0], b_t]) rotate([-th, 0, 0]) translate([0, -p[0], -p[1]]) children();
}

if (vista == "libero") dondolo();
if (vista == "bloccato") posa(th_of(ang_blocco)) { dondolo(); color("#4f7d6b") coppia_piedini(ang_blocco); }
if (vista == "esploso") { dondolo(25); color("#4f7d6b") translate([0, 0, -40]) coppia_piedini(ang_blocco); }

// ---------- stampe di test (piccole, per tarare il gioco cl) ----------
tw = 32;   // larghezza del tratto di fianco nel test
module etichetta() {
    linear_extrude(0.8) text(str(cl), size = 5, halign = "center", valign = "center",
                             font = "Liberation Sans:style=Bold");
}
module test_ant2d()  { intersection() { fianco_ant2d();  translate([D/2 - 24, vc - 17]) square([24, 34]); } }
module test_post2d() { intersection() { fianco_post2d(); translate([D/2 - 20, vc - 17]) square([20 + 18, 34]); } }
if (vista == "test_coda") {
    // metà anteriore e posteriore del giunto centrale, affiancate, con il gioco inciso sopra
    difference() {
        linear_extrude(t) test_ant2d();
        translate([D/2 - 19, vc, t - 0.6]) rotate(90) etichetta();
    }
    translate([0, 40, 0]) linear_extrude(t) test_post2d();
}
if (vista == "test_listello") {
    // tratto di listello che abbraccia un fianco + spezzone di fianco con una tacca
    rotate([180, 0, 0]) translate([0, 0, -st])
        intersection() { listello(); translate([-lip - 1, -sw, -50]) cube([t + 2*cl + 3 + 16 + lip, 2*sw, 100]); }
    u = slat_u(1);
    translate([0, 35, 0]) difference() {
        linear_extrude(t) intersection() {
            difference() { outer2d(); tacche2d(); }
            translate([u, top(u)]) rotate(a) translate([-22, -16]) square([44, 30]);
        }
        translate([u, top(u) - 10, t - 0.6]) rotate(a) etichetta();
    }
}

// pezzi singoli orientati per la stampa
if (vista == "fianco_ant")  fianco3d("ant");
if (vista == "fianco_post") fianco3d("post");
if (vista == "listello")    rotate([180, 0, 0]) translate([0, 0, -st]) listello();  // faccia sup. sul piatto
if (vista == "listello_conca") translate([0, 0, nd + leg]) listello();              // a faccia in su (usare con conca > 0)
if (vista == "piedino_tallone") posa(th_of(ang_blocco)) piedino(ang_blocco, "tallone");   // fondo sul piatto
if (vista == "piedino_punte")   posa(th_of(ang_blocco)) piedino(ang_blocco, "punte");
