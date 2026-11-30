// =====================================================================
//  Dosatore monodose per polveri (lavastoviglie / lavatrice)  —  v2
//  Modulare:
//   - SERBATOIO + COPERCHIO: uguali per tutte le versioni
//   - BASE + CASSETTO: dipendono dalla dose (lavastoviglie ~25 ml, lavatrice ~70 ml)
//  Il serbatoio si aggancia alla base con una baionetta (inserisci e ruota di 60°).
//  Principio: cassetto TIRATO -> la camera si riempie; SPINTO -> la dose cade.
//  Stampante: Ender-3 V2 (220x220). Unità: mm.
// =====================================================================

/* [Parte da esportare] */
part = "assembly"; // [assembly, section, reservoir, lid, base, slider, pin]
anim = 0; // [0:0.05:1]  0 = cassetto tirato, 1 = spinto

/* [Dose (solo base e cassetto)] */
dose_ml      = 25;   // lavastoviglie ~25, lavatrice ~70
slider_h     = 20;   // altezza camera: 20 per lavastoviglie, ~35 per lavatrice

/* [Serbatoio comune] */
res_size     = 90;   // lato esterno
res_h        = 90;   // altezza parte dritta
res_wall     = 1.7;  // = 4 linee da 0,42 (2 pareti per lato): basta per la polvere e dimezza i tempi
corner_angle = 55;   // pendenza minima degli SPIGOLI della tramoggia (gradi da orizzontale)

/* [Baionetta (comune)] */
neck_id      = 40;   // foro di uscita del serbatoio
neck_od      = 50;
neck_h       = 12;
lug_n        = 3;
lug_w        = 10;   // larghezza (arco) di ogni dente
lug_r        = 2.5;  // sporgenza radiale
lug_h        = 4;
bay_clr      = 0.3;  // gioco radiale baionetta
turn         = 60;   // rotazione di bloccaggio (gradi)

/* [Base] */
clr          = 0.35; // gioco per lato cassetto/tunnel
wall         = 3;
floor_t      = 3;
roof_t       = 3;
slider_side  = 6;
boss_wall    = 3;
pin_d        = 5;
pin_clr      = 0.25;
slot_depth   = 4;

$fn = 96;

// ---------------- serbatoio ----------------
res_in    = res_size - 2*res_wall;
// altezza tramoggia: lo spigolo (diagonale) deve avere almeno corner_angle
funnel_h  = (res_in/sqrt(2) - neck_id/2) * tan(corner_angle);
res_total = neck_h + funnel_h + res_h;

// ---------------- base ----------------
chamber_d  = sqrt(4 * dose_ml * 1000 / (PI * slider_h));
slider_w   = chamber_d + 2*slider_side;
stroke     = chamber_d + 12;
margin     = 6;
tun_w      = slider_w + 2*clr;
tun_h      = slider_h + 2*clr;
body_w     = tun_w + 2*wall;
body_h     = floor_t + tun_h + roof_t;
A          = res_size/2;
B          = A + stroke;
front_solid= stroke + chamber_d/2 + margin;
x_end      = B + front_solid;
body_len   = x_end + wall;
slider_len = x_end - 0.5;
handle_len = 30;
pin_x      = 12;
slot_u1    = x_end - stroke - pin_x - pin_d/2 - pin_clr;
slot_u2    = x_end - pin_x + pin_d/2 + pin_clr;
throat_d   = min(neck_id, chamber_d - 1);

sock_d     = neck_od + 2*bay_clr;                 // foro della presa
groove_d   = neck_od + 2*lug_r + 2*bay_clr + 0.4; // gola per i denti
boss_d     = groove_d + 2*boss_wall;
boss_h     = neck_h;
lug_ang    = lug_w / (PI*neck_od) * 360;          // apertura angolare dente
slot_ang   = lug_ang + 4;
// orientamento della presa: a baionetta chiusa il serbatoio resta dritto (allineato alla base)
sock_rot   = 270 - 2 - turn;

echo(str("SERBATOIO: ", res_size, "x", res_size, "x", round(res_total), " mm, capacità ~",
         round((res_in*res_in*res_h + funnel_h*(res_in*res_in + PI*neck_id*neck_id/4)/2)/1000), " ml"));
echo(str("BASE: dose ", dose_ml, " ml, camera Ø", chamber_d, " x ", slider_h,
         " | corpo ", body_len, " x ", max(body_w, boss_d), " | cassetto ", slider_len + handle_len));

// =====================================================================
module reservoir() {
    difference() {
        union() {
            // collo con denti della baionetta (appoggia sul piatto)
            cylinder(d = neck_od, h = neck_h);
            for (i = [0:lug_n-1]) rotate([0, 0, i*360/lug_n])
                rotate_extrude(angle = lug_ang, $fn = 180)
                    translate([neck_od/2 - 0.5, 0]) square([lug_r + 0.5, lug_h]);
            // guscio tramoggia
            hull() {
                translate([0, 0, neck_h - 0.01]) cylinder(d = neck_od, h = 0.01);
                translate([-res_size/2, -res_size/2, neck_h + funnel_h]) cube([res_size, res_size, 0.01]);
            }
            translate([-res_size/2, -res_size/2, neck_h + funnel_h]) cube([res_size, res_size, res_h]);
        }
        translate([0, 0, -1]) cylinder(d = neck_id, h = neck_h + 1.01);
        hull() {
            translate([0, 0, neck_h]) cylinder(d = neck_id, h = 0.01);
            translate([-res_in/2, -res_in/2, neck_h + funnel_h]) cube([res_in, res_in, 0.01]);
        }
        translate([-res_in/2, -res_in/2, neck_h + funnel_h - 0.01]) cube([res_in, res_in, res_h + 1]);
    }
}

module lid() {
    lip = 8; c = 0.3;
    translate([-res_size/2, -res_size/2, 0]) {
        cube([res_size, res_size, 2.4]);
        translate([res_wall + c, res_wall + c, 2.3]) difference() {
            cube([res_in - 2*c, res_in - 2*c, lip]);
            translate([1.6, 1.6, -1]) cube([res_in - 2*c - 3.2, res_in - 2*c - 3.2, lip + 2]);
        }
    }
}

// presa a baionetta da sottrarre/aggiungere sulla base (origine = piano del tetto)
module socket_cut() {
    translate([0, 0, -0.01]) cylinder(d = sock_d, h = boss_h + 1);
    // gola: dalla posizione d'ingresso fino a "turn" gradi
    for (i = [0:lug_n-1]) rotate([0, 0, i*360/lug_n]) {
        rotate_extrude(angle = slot_ang + turn, $fn = 180)
            translate([sock_d/2 - 0.5, -0.01]) square([(groove_d - sock_d)/2 + 0.5, lug_h + 0.6]);
        // canale verticale d'ingresso
        rotate_extrude(angle = slot_ang, $fn = 180)
            translate([sock_d/2 - 0.5, -0.01]) square([(groove_d - sock_d)/2 + 0.5, boss_h + 1]);
    }
}

module base() {
    difference() {
        union() {
            translate([0, -body_w/2, 0]) cube([body_len, body_w, body_h]);
            translate([A, 0, body_h - 0.01]) cylinder(d = boss_d, h = boss_h);
            // raccordo sotto il boss quando è più largo della base (sbalzo a 45°)
            if (boss_d > body_w) translate([A, 0, body_h - (boss_d - body_w)/2])
                cylinder(d1 = body_w, d2 = boss_d, h = (boss_d - body_w)/2 + 0.01);
        }
        translate([-1, -tun_w/2, floor_t]) cube([x_end + 1, tun_w, tun_h]);
        // gola di caduta dal collo alla camera
        translate([A, 0, body_h - roof_t - 0.5]) cylinder(d = throat_d, h = roof_t + 1);
        translate([A, 0, body_h - 1]) cylinder(d1 = throat_d, d2 = neck_id, h = 1.01);
        translate([A, 0, body_h]) rotate([0, 0, sock_rot]) socket_cut();
        // uscita
        translate([B, 0, -0.01]) cylinder(d1 = chamber_d + 2, d2 = chamber_d, h = floor_t + 0.5);
        translate([pin_x, 0, -1]) cylinder(d = pin_d + 2*pin_clr, h = floor_t + 2);
        translate([body_len/2 + 20, -body_w/2 + 0.6, body_h/2])
            rotate([90, 0, 0]) linear_extrude(1)
                text("SPINGI >", size = 6, halign = "center", valign = "center");
    }
}

module slider() {
    difference() {
        union() {
            translate([0, -slider_w/2, 0]) cube([slider_len, slider_w, slider_h]);
            translate([slider_len, -body_w/2 - 4, 0]) cube([handle_len, body_w + 8, slider_h]);
        }
        translate([front_solid, 0, -1]) cylinder(d = chamber_d, h = slider_h + 2);
        hull() {
            translate([slot_u1, 0, -1]) cylinder(d = pin_d + 2*pin_clr + 0.4, h = slot_depth + 1);
            translate([slot_u2, 0, -1]) cylinder(d = pin_d + 2*pin_clr + 0.4, h = slot_depth + 1);
        }
        translate([slider_len + handle_len/2, 0, -1]) cylinder(d = 20, h = slider_h + 2);
        translate([slider_len + handle_len/2, body_w/2 - 2, slider_h - 0.8])
            linear_extrude(1) text(str(dose_ml, " ml"), size = 5, halign = "center", valign = "center");
    }
}

module pin() { cylinder(d = pin_d, h = floor_t + slot_depth - 0.6); }

module assembly() {
    tip = x_end - stroke * (1 - anim);
    color("lightsteelblue", 0.6) base();
    color("tomato") translate([tip, 0, floor_t + clr]) mirror([1, 0, 0]) slider();
    color("gold") translate([pin_x, 0, 0]) pin();
    // serbatoio già ruotato in posizione bloccata
    color("palegreen", 0.6) translate([A, 0, body_h]) rotate([0, 0, sock_rot + turn + 2]) reservoir();
}

if (part == "reservoir") reservoir();
else if (part == "lid") lid();
else if (part == "base") base();
else if (part == "slider") slider();
else if (part == "pin") pin();
else if (part == "section") difference() { assembly(); translate([-50, -200, -10]) cube([400, 200, 400]); }
else if (part == "assembly") assembly();
