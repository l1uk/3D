// =====================================================================
//  Dosatore A PULSANTE  —  v2 (molla stampata in PLA)
//  Premi: la navetta porta la camera sopra l'uscita e la dose cade
//         (fine corsa preciso sulle barre del tappo).
//  Rilasci: la molla a zig-zag riporta la camera sotto il serbatoio.
//  Pezzi: corpo, navetta (con pulsante), molla, tappo a scatto.
//  Serbatoio/coperchio/baionetta da dosatore_v2.scad. Niente colla.
// =====================================================================
include <dosatore_v2.scad>

part = "pb_assembly"; // parti finali: housing, shuttle3, cap4, spring3 (PETG), lid2 — [pb_assembly, pb_assembly4, spring3, cap4, plate_v4, housing, shuttle, spring, cap, cap2, lid2, plate_spring_cap]
press = 0;            // 0 = riposo, 1 = premuto

/* [Camera] */
V_ml   = 21.25;   // 4 pressioni = 85 ml
hs     = 35;      // altezza navetta = altezza camera
cy     = 36;      // larghezza camera
rc     = 4;
side   = 5;
c_pb   = 0.35;    // gioco navetta/canale per lato (scorrimento con polvere)

/* [Corpo] */
w_pb   = 3; fl_pb = 3; rf_pb = 3;
btn_w  = 30;      // larghezza pulsante (altezza = tutta la navetta)

/* [Molla a zig-zag (PLA)] */
s_t    = 1.3;     // spessore lamelle (3 linee)
s_h    = 16;      // altezza molla
s_eps  = 0.012;   // deformazione max ammessa nel PLA (1,2 %)
s_pre  = 3;       // precarico a riposo (mm)
s_end  = 2.5;     // piastrine di testa
bar_w  = 3.5;     // barre di fine corsa del tappo
s_pk   = 24;      // la molla rientra per 24 mm in una tasca nella navetta (corpo più corto)

/* [Tappo e coperchio] */
plug   = 3;
lid_c  = 0.5;     // gioco coperchio per lato (prima 0,3: troppo stretto)

// ---------------- geometria ----------------
cx   = (V_ml*1000/hs + (4 - PI)*rc*rc) / cy;
T    = cx + 6;
ix   = cx/2 - 1;
ox   = cx/2 + 0.5;
xb   = -ix - 2 - T;
xf   = T + ox + 2;
L_sh = xf - xb;
sw   = cy + 2*side;
tw   = sw + 2*c_pb;  th = hs + 2*c_pb;
bw   = tw + 2*w_pb;  bh = fl_pb + th + rf_pb;

// molla: larghezza disponibile tra le barre
s_W   = tw - 2*bar_w - 1.2;
function lb(p) = s_W - p - s_t;
function dbeam(p) = s_eps * lb(p)*lb(p) / (3*s_t);   // freccia ammessa per lamella (incastro-guida)
p1   = s_t + dbeam(7) + 1.5;
s_p  = s_t + dbeam(p1) + 1.5;                         // passo
s_Lb = lb(s_p);
s_d  = dbeam(s_p);
s_n  = ceil((T + s_pre) / s_d) + 1;                   // numero lamelle
s_L0 = (s_n - 1)*s_p + s_t + 2*s_end;                 // lunghezza libera
s_Lr = s_L0 - s_pre;                                  // a riposo
s_Lp = s_Lr - T;                                      // premuto
x_in_front = xf + s_Lr - s_pk;
s_bar      = s_Lp - s_pk;                          // lunghezza barre di fine corsa
x_cap      = x_in_front + plug;

echo(str("PULSANTE: camera ", cy, "x", cx, "x", hs, " = ", V_ml, " ml | corsa ", T,
         " | corpo ", x_cap + 3 - (xb - w_pb), " x ", max(bw, boss_d), " x ", bh + boss_h));
echo(str("MOLLA: ", s_n, " lamelle ", s_Lb, " x ", s_t, " x ", s_h, ", passo ", s_p,
         ", libera ", s_L0, ", riposo ", s_Lr, ", premuta ", s_Lp,
         ", solida ~", s_n*s_t + 2*s_end));

module rrect(x, y, r) { offset(r) square([x - 2*r, y - 2*r], center = true); }

module housing() {
    difference() {
        union() {
            translate([xb - w_pb, -bw/2, 0]) cube([x_cap - xb + w_pb, bw, bh]);
            translate([0, 0, bh - 0.01]) cylinder(d = boss_d, h = boss_h);
            if (boss_d > bw) translate([0, 0, bh - (boss_d - bw)/2])
                cylinder(d1 = bw, d2 = boss_d, h = (boss_d - bw)/2 + 0.01);
        }
        translate([xb, -tw/2, fl_pb]) cube([x_cap - xb + 1, tw, th]);
        // foro del pulsante: tutta l'altezza del canale; le spalle della navetta battono ai lati
        translate([xb - w_pb - 1, -(btn_w/2 + c_pb), fl_pb]) cube([w_pb + 2, btn_w + 2*c_pb, th]);
        hull() {
            translate([0, 0, bh - rf_pb - 0.5]) linear_extrude(0.01) rrect(2*ix, cy - 2, rc);
            translate([0, 0, bh + 0.01]) cylinder(d = neck_id, h = 0.01);
        }
        translate([0, 0, bh]) rotate([0, 0, sock_rot]) socket_cut();
        translate([T, 0, -0.01]) hull() {
            linear_extrude(0.01) rrect(2*ox + 2, cy + 2, rc);
            translate([0, 0, fl_pb + 0.5]) linear_extrude(0.01) rrect(2*ox, cy, rc);
        }
        // tasche per i dentini del tappo (non passanti)
        for (s = [-1, 1]) translate([x_cap - 16 - 0.3, s > 0 ? bw/2 - 1.3 : -bw/2 - 0.01, bh/2 - 5.3])
            cube([4.5, 1.31, 10.6]);
    }
}

module shuttle() {   // origine: retro della navetta (spalle), appoggiata sul piano
    btn_len = T + w_pb;   // a riposo sporge esattamente la corsa: premuto arriva a filo
    difference() {
        union() {
            translate([0, -sw/2, 0]) cube([L_sh, sw, hs]);
            translate([-btn_len, -btn_w/2, 0]) cube([btn_len + 0.01, btn_w, hs]);
        }
        translate([-xb, 0, -1]) linear_extrude(hs + 2) rrect(cx, cy, rc);
        // tasca della molla (aperta davanti e sotto)
        translate([L_sh - s_pk, -(s_Lb/2 + s_p/2 + s_t + 0.6), -1]) cube([s_pk + 1, s_Lb + s_p + 2*s_t + 1.2, s_h + 1 + 0.6]);
        // incavo per il pollice
        translate([-btn_len - 8, 0, hs/2]) scale([1, 1.2, 1.2]) sphere(r = 10);
        // smussi anti piede d'elefante sui bordi inferiori
        for (s = [-1, 1]) translate([L_sh/2 - btn_len/2, s*sw/2, 0]) rotate([45, 0, 0])
            cube([L_sh + btn_len + 2, 1.2, 1.2], center = true);
        translate([L_sh - 9, 0, hs - 0.6]) rotate([0, 0, 90]) linear_extrude(1)
            text(str(V_ml, " ml"), size = 5, halign = "center", valign = "center");
    }
}

module spring() {    // stampata in piano: zig-zag di lamelle lungo X, altezza s_h
    r_in = (s_p - s_t)/2;
    linear_extrude(s_h) {
        translate([0, -s_Lb/2]) square([s_end, s_Lb]);
        translate([s_L0 - s_end, -s_Lb/2]) square([s_end, s_Lb]);
        for (i = [0:s_n-1]) {
            x = s_end + i*s_p;
            translate([x, -s_Lb/2]) square([s_t, s_Lb]);
            if (i < s_n - 1) {
                up = (i % 2 == 0);
                translate([x + s_p/2 + s_t/2, up ? s_Lb/2 : -s_Lb/2]) intersection() {
                    difference() { circle(r = r_in + s_t, $fn = 48); circle(r = r_in, $fn = 48); }
                    translate([-s_p, up ? 0 : -s_p]) square([2*s_p, s_p]);
                }
            }
        }
    }
}

module cap() {   // origine: faccia esterna del tappo; bracci verso -X
    plate = 3; arm_t = 2; arm_l = 16;
    translate([0, -bw/2 - 0.2 - arm_t, 0]) cube([plate, bw + 0.4 + 2*arm_t, bh]);
    translate([-plug, -tw/2 + 0.3, fl_pb + 0.3]) cube([plug + 0.01, tw - 0.6, th - 0.6]);
    // barre di fine corsa lungo le pareti del canale
    for (s = [-1, 1]) translate([-(plug + s_bar), s > 0 ? tw/2 - 0.3 - bar_w : -tw/2 + 0.3, fl_pb + 0.3])
        cube([s_bar + 0.01, bar_w, th - 0.6]);
    for (s = [-1, 1]) {
        translate([-arm_l, s > 0 ? bw/2 + 0.2 : -bw/2 - 0.2 - arm_t, bh/2 - 5]) cube([arm_l + 0.01, arm_t, 10]);
        // dentino: rampa verso la punta, faccia di ritenuta verso il tappo
        translate([0, 0, bh/2 - 5]) hull() {
            translate([-arm_l, s > 0 ? bw/2 + 0.19 : -bw/2 - 0.21, 0]) cube([0.01, 0.02, 10]);
            translate([-arm_l + 2.5, s > 0 ? bw/2 + 0.2 - 1.2 : -bw/2 - 0.2, 0]) cube([1.5, 1.2, 10]);
        }
    }
}


// Tappo v2: si stampa IN PIEDI (come montato) partendo da z0, così i bracci
// flettono lungo gli strati e non si staccano. Giochi più larghi (test: 0,5-0,6 mm tot.).
// Compatibile con le tasche del corpo già stampato (z = bh/2 ± 5,3; x = -16,3..-11,8).
cap_c   = 0.4;    // gioco tassello/barre nel canale, per lato
arm_c   = 0.4;    // gioco bracci/fianchi esterni del corpo
module cap2() {
    plate = 3; arm_t = 2.4; arm_l = 16; barb = 1.4;
    z0 = fl_pb + cap_c;                    // tutto parte da qui -> appoggia sul piatto
    translate([0, -bw/2 - arm_c - arm_t, z0]) cube([plate, bw + 2*arm_c + 2*arm_t, bh - z0]);
    translate([-plug, -tw/2 + cap_c, z0]) cube([plug + 0.01, tw - 2*cap_c, th - 2*cap_c]);
    for (s = [-1, 1]) translate([-(plug + s_bar), s > 0 ? tw/2 - cap_c - bar_w : -tw/2 + cap_c, z0])
        cube([s_bar + 0.01, bar_w, th - 2*cap_c]);
    for (s = [-1, 1]) {
        translate([-arm_l, s > 0 ? bw/2 + arm_c : -bw/2 - arm_c - arm_t, z0])
            cube([arm_l + 0.01, arm_t, bh/2 + 5 - z0]);
        // dentino solo all'altezza delle tasche: rampa verso la punta, faccia di ritenuta a x = -12
        translate([0, 0, bh/2 - 5]) hull() {
            translate([-arm_l, s > 0 ? bw/2 + arm_c - 0.01 : -bw/2 - arm_c, 0]) cube([0.01, 0.01, 10]);
            translate([-arm_l + 2.5, s > 0 ? bw/2 + arm_c - barb : -bw/2 - arm_c, 0]) cube([1.5, barb, 10]);
        }
    }
}

// ===================== v3: adattati alle MISURE REALI del corpo stampato =====================
// Misure di Les (20/11): canale largo 46,0 (progetto 46,7); alto 34,5 all'imbocco (ponte ceduto, progetto 35,7);
// foro pulsante 31 in basso / 30 in alto (progetto 30,7). Posizione camera/ingresso/uscita invariata.
tw_real  = 46.0;
g_side   = 0.35;                       // gioco navetta per lato sul canale reale
sw3      = tw_real - 2*g_side;         // 45,3
hs3      = 33.8;                       // passa nel punto più basso (34,5 a metà canale) senza rifilare
cy3      = ((V_ml*1000/hs3) + (4 - PI)*rc*rc) / cx;   // camera un po' più larga: resta 21,25 ml
btn_w3   = 30 - 2*0.4;                 // 29,2 contro i 30 misurati in alto
module shuttle3() {
    btn_len = T + w_pb;
    difference() {
        union() {
            translate([0, -sw3/2, 0]) cube([L_sh, sw3, hs3]);
            translate([-btn_len, -btn_w3/2, 0]) cube([btn_len + 0.01, btn_w3, hs3]);
        }
        translate([-xb, 0, -1]) linear_extrude(hs3 + 2) rrect(cx, cy3, rc);
        translate([L_sh - s_pk, -(s_Lb/2 + s_p/2 + s_t + 0.6), -1]) cube([s_pk + 1, s_Lb + s_p + 2*s_t + 1.2, s_h + 1 + 0.6]);
        translate([-btn_len - 8, 0, hs3/2]) scale([1, 1.2, 1.2]) sphere(r = 10);
        for (s = [-1, 1]) translate([L_sh/2 - btn_len/2, s*sw3/2, 0]) rotate([45, 0, 0])
            cube([L_sh + btn_len + 2, 1.2, 1.2], center = true);
        translate([L_sh - 9, 0, hs3 - 0.6]) rotate([0, 0, 90]) linear_extrude(1)
            text("21 ml", size = 5, halign = "center", valign = "center");
    }
}
// tappo v3: tassello/barre sul canale reale (46,0), più bassi (30 mm) per non toccare il ponte ceduto,
// barre che lasciano libera la molla già stampata (larga 38,5)
cap3_c = 0.4;
cap3_h = 30;
bar3_in = s_Lb/2 + s_p/2 + s_t + 0.15;   // filo interno barre: oltre la molla
module cap3() {
    plate = 3; arm_t = 2.4; arm_l = 16; barb = 1.4;
    z0 = fl_pb + cap3_c;
    bw3 = tw_real/2 - cap3_c - bar3_in;    // larghezza barre
    translate([0, -bw/2 - arm_c - arm_t, z0]) cube([plate, bw + 2*arm_c + 2*arm_t, bh - z0]);
    translate([-plug, -tw_real/2 + cap3_c, z0]) cube([plug + 0.01, tw_real - 2*cap3_c, cap3_h]);
    for (s = [-1, 1]) translate([-(plug + s_bar), s > 0 ? bar3_in : -bar3_in - bw3, z0])
        cube([s_bar + 0.01, bw3, cap3_h]);
    for (s = [-1, 1]) {
        translate([-arm_l, s > 0 ? bw/2 + arm_c : -bw/2 - arm_c - arm_t, z0])
            cube([arm_l + 0.01, arm_t, bh/2 + 5 - z0]);
        translate([0, 0, bh/2 - 5]) hull() {
            translate([-arm_l, s > 0 ? bw/2 + arm_c - 0.01 : -bw/2 - arm_c, 0]) cube([0.01, 0.01, 10]);
            translate([-arm_l + 2.5, s > 0 ? bw/2 + arm_c - barb : -bw/2 - arm_c, 0]) cube([1.5, barb, 10]);
        }
    }
}
echo(str("V3: navetta ", sw3, " x ", hs3, ", pulsante ", btn_w3, " | barre tappo larghe ", tw_real/2 - cap3_c - bar3_in,
         " da y=", bar3_in, " | camera ", cy3, " x ", cx, " = ", (cx*cy3 - (4 - PI)*rc*rc)*hs3/1000, " ml"));


// ---------- Molla v2 (più forte), stesso ingombro: larga 38,5, a riposo s_Lr, premuta s_Lp ----------
// lamelle da 1,68 (4 linee), 11 lamelle, precarico 8 mm: ~5x la forza a riposo della v1
t2 = 1.68; n2 = 11; pre2 = 8;
L02 = s_Lr + pre2;
p2  = (L02 - t2 - 2*s_end) / (n2 - 1);
Lb2 = (s_Lb + s_p + s_t) - p2 - t2;              // stessa larghezza totale della v1
echo(str("MOLLA v2: ", n2, " lamelle ", Lb2, " x ", t2, " x ", s_h, ", passo ", p2, ", libera ", L02));
module spring2() {
    r_in = (p2 - t2)/2;
    linear_extrude(s_h) {
        translate([0, -Lb2/2]) square([s_end, Lb2]);
        translate([L02 - s_end, -Lb2/2]) square([s_end, Lb2]);
        for (i = [0:n2-1]) {
            x = s_end + i*p2;
            translate([x, -Lb2/2]) square([t2, Lb2]);
            if (i < n2 - 1) {
                up = (i % 2 == 0);
                translate([x + p2/2 + t2/2, up ? Lb2/2 : -Lb2/2]) intersection() {
                    difference() { circle(r = r_in + t2, $fn = 48); circle(r = r_in, $fn = 48); }
                    translate([-p2, up ? 0 : -p2]) square([2*p2, p2]);
                }
            }
        }
    }
}

// ---------- Molla v3 (PETG) + tappo v4 con cappuccio: più corsa elastica ----------
// La v2 da premuta restava con 0,94 mm fra le lamelle (quasi a pacco) e la U più sollecitata all'1,2 %.
// v3: molla più lunga di D3 mm, che finisce in un cappuccio dietro il tappo; lamelle rastremate
// (spesse alle radici, sottili al centro, dove il momento è zero) e U più spesse: deformazione
// uniforme ~0,85 % da premuta (PETG E~2 GPa), 2 mm fra le lamelle da premuta.
// Stesso ingombro in pianta (38,5) e altezza (16): entra nella tasca della navetta v3 e fra le barre del tappo.
D3   = 16;       // allungamento della molla dentro il cappuccio
m3   = 11;       // lamelle flessibili (le piastre di testa fanno da lamella rigida)
te3  = 1.8;      // spessore lamella alle radici
tm3  = 1.0;      // spessore lamella al centro
tu3  = 2.2;      // spessore delle U
e3   = 2.5;      // piastre di testa
L03  = 84;       // lunghezza libera
W3   = Lb2 + p2 + t2;                       // larghezza totale = v2 (38,5)
g3   = (L03 - 2*e3 - m3*te3) / (m3 + 1);    // spazio fra le lamelle a riposo libero
Lb3  = W3 - g3 - 2*tu3;                     // lamella fra i centri delle U
Lr3  = s_Lr + D3;  Lp3 = s_Lp + D3;         // montata a riposo / premuta
echo(str("MOLLA v3: ", m3, " lamelle ", Lb3, " x ", te3, "->", tm3, " x ", s_h, ", U ", tu3, ", spazio ", g3,
         " | libera ", L03, ", riposo ", Lr3, " (precarico ", L03 - Lr3, "), premuta ", Lp3,
         " | spazio da premuta ", (Lp3 - 2*e3 - m3*te3)/(m3 + 1), " | larga ", W3));
module spring3() {
    r_in = g3/2;
    function xc(i) = e3 + g3 + te3/2 + (i - 1)*(g3 + te3);       // asse lamella i (1..m3)
    function xu(k) = e3 + g3/2 + k*(g3 + te3);                   // centro U k (0..m3)
    linear_extrude(s_h) {
        translate([0, -Lb3/2]) square([e3, Lb3]);
        translate([L03 - e3, -Lb3/2]) square([e3, Lb3]);
        for (i = [1:m3]) {
            ys = [for (j = [-10:10]) j/10*Lb3/2];
            tt = [for (y = ys) tm3 + (te3 - tm3)*abs(y)/(Lb3/2)];
            polygon(concat([for (j = [0:20]) [xc(i) - tt[j]/2, ys[j]]],
                           [for (j = [20:-1:0]) [xc(i) + tt[j]/2, ys[j]]]));
        }
        for (k = [0:m3]) {
            up = (k % 2 == 0); sy = up ? 1 : -1;
            translate([xu(k), sy*Lb3/2]) intersection() {
                difference() { circle(r = r_in + tu3, $fn = 64); circle(r = r_in, $fn = 64); }
                translate([-(r_in + tu3 + 1), up ? 0 : -(r_in + tu3 + 1)]) square([2*(r_in + tu3 + 1), r_in + tu3 + 1]);
            }
            // raccordo U -> lamella sul lato esterno (la U è più spessa della radice)
            for (s = [-1, 1]) hull() {
                translate([xu(k) + s*(r_in + tu3/2) - tu3/2, sy*Lb3/2 - (up ? 0.01 : 0)]) square([tu3, 0.01]);
                translate([xu(k) + s*(r_in + te3/2) - te3/2, sy*(Lb3/2 - 3)]) square([te3, 0.01]);
            }
        }
    }
}
// Orecchie anti-distacco (solo per la stampa): 2 strati (0,48) fuori dalle U e dietro le piastre di testa,
// mai dentro gli spazi fra le lamelle. Si tagliano via dopo la stampa (cutter), poi si rifila a filo.
ear_h = 0.48;  ear_l = 4;
module spring3_ears() {
    r_in = g3/2;
    function xu(k) = e3 + g3/2 + k*(g3 + te3);
    linear_extrude(ear_h) {
        for (k = [0:m3]) {
            sy = (k % 2 == 0) ? 1 : -1;
            w = r_in + tu3 + 0.3;
            difference() {
                translate([xu(k) - w, sy > 0 ? Lb3/2 + r_in : -(Lb3/2 + r_in + tu3 + ear_l)]) square([2*w, tu3 + ear_l]);
                translate([xu(k), sy*Lb3/2]) circle(r = r_in, $fn = 64);
            }
        }
        translate([-ear_l, -Lb3/2]) square([ear_l + 0.01, Lb3]);
        translate([L03 - 0.01, -Lb3/2]) square([ear_l + 0.01, Lb3]);
    }
}
module spring3_print() { spring3(); spring3_ears(); }

// Tappo v4 = tappo v3 + finestra per la molla + cappuccio dietro (si stampa in piedi come il v3).
cap4_win = W3/2 + 0.6;     // semilarghezza finestra/cappuccio (barre del tappo da y = 20,05)
cap4_zw  = fl_pb + s_h + 2;  // tetto della finestra: 2 mm sopra la molla (ponte di ~40 mm, può cedere 1 mm)
cap4_wall = 2;  cap4_back = 3;  cap4_zt = cap4_zw + 3;
module cap4() {
    z0 = fl_pb + cap3_c;
    x_back = -plug + D3;   // faccia interna del fondo del cappuccio
    difference() {
        union() {
            cap3();
            translate([3 - 0.01, -cap4_win - cap4_wall, z0]) cube([x_back - 3 + cap4_back + 0.01, 2*(cap4_win + cap4_wall), cap4_zt - z0]);
        }
        translate([-plug - 1, -cap4_win, z0 - 1]) cube([x_back + plug + 1, 2*cap4_win, cap4_zw - z0 + 1]);
        translate([3, -cap4_win, z0 - 1]) cube([x_back - 3, 2*cap4_win, cap4_zt - z0 + 2]);   // cappuccio aperto sopra
    }
}
module pb_assembly4() {
    sx = xb + press*T;
    color("lightsteelblue", 0.55) housing();
    color("tomato") translate([sx, 0, fl_pb]) shuttle3();
    color("steelblue") translate([x_cap, 0, 0]) cap4();
    color("gold") translate([sx + L_sh - s_pk, 0, fl_pb]) scale([(Lr3 - press*T)/L03, 1, 1]) spring3();
}

module lid2() {      // coperchio con più gioco e labbro smussato
    lip = 8; c = lid_c;
    translate([-res_size/2, -res_size/2, 0]) {
        cube([res_size, res_size, 2.4]);
        translate([res_wall + c, res_wall + c, 2.3]) difference() {
            hull() {
                cube([res_in - 2*c, res_in - 2*c, lip - 1]);
                translate([0.6, 0.6, 0]) cube([res_in - 2*c - 1.2, res_in - 2*c - 1.2, lip]);
            }
            translate([1.6, 1.6, -1]) cube([res_in - 2*c - 3.2, res_in - 2*c - 3.2, lip + 2]);
        }
    }
}

module pb_assembly() {
    sx = xb + press*T;
    color("lightsteelblue", 0.55) housing();
    color("tomato") translate([sx, 0, fl_pb]) shuttle3();
    color("steelblue") translate([x_cap, 0, 0]) cap3();
    color("gold") translate([sx + L_sh - s_pk, 0, fl_pb + 0.3]) scale([(s_Lr - press*T)/s_L0, 1, 1]) spring();
    color("palegreen", 0.55) translate([0, 0, bh]) rotate([0, 0, sock_rot + turn + 2]) reservoir();
}

if (part == "housing") housing();
else if (part == "shuttle") shuttle();
else if (part == "spring") spring();
else if (part == "cap") translate([0, 0, 3]) rotate([0, 90, 0]) cap();   // piastra sul piatto
else if (part == "lid2") lid2();
else if (part == "spring2") spring2();
else if (part == "shuttle3") shuttle3();
else if (part == "cap3") translate([0, 0, -(fl_pb + cap3_c)]) cap3();
else if (part == "cap2") translate([0, 0, -(fl_pb + cap_c)]) cap2();   // in piedi, come montato
else if (part == "plate_spring_cap") { spring(); translate([s_L0 + 25, 0, 3]) rotate([0, 90, 0]) cap(); }
else if (part == "pb_assembly") pb_assembly();
else if (part == "pb_assembly4") pb_assembly4();
else if (part == "spring3") spring3();
else if (part == "cap4") translate([0, 0, -(fl_pb + cap3_c)]) cap4();   // in piedi, come montato
else if (part == "spring3_print") spring3_print();
else if (part == "plate_v4") { translate([0, 34, 0]) spring3_print(); translate([20, -25, -(fl_pb + cap3_c)]) cap4(); }
