// =====================================================================
//  Dosatore a DISCO ROTANTE  —  usa il serbatoio/coperchio/baionetta di dosatore_v2
//  Disco con 4 camere passanti tra due piatti fissi.
//   - ingresso dal serbatoio a 0°, uscita a 180°
//   - ogni 1/4 di giro: una camera si riempie, quella opposta si svuota  -> "clic"
//   - 4 clic = 1 giro = 4 dosi
//  Montaggio senza colla: perno centrale del piatto inferiore che scatta nel piatto superiore.
// =====================================================================
include <dosatore_v2.scad>

part = "rot_assembly"; // [rot_assembly, rot_section, top_plate, disc, bottom_plate]
rot = 0;               // rotazione del disco per l'anteprima (gradi)

/* [Disco] */
pocket_ml  = 21.25;  // 85 ml / 4  -> 1 giro = 85 ml
disc_t     = 20;     // spessore disco = altezza camere
n_pock     = 4;
R_p        = 38;     // raggio del cerchio delle camere
rim_extra  = 5;      // il bordo zigrinato sporge oltre i piatti
gap        = 0.3;    // gioco assiale disco/piatti (per lato)

/* [Piatti] */
plate_t    = 4;
axle_d     = 12;     // parte su cui gira il disco
axle_clr   = 0.25;
top_axle_d = 10;     // parte che entra nel piatto superiore (doppio piatto anti-rotazione)
dd_w       = 8;      // larghezza tra i piatti del doppio-D
hook       = 0.6;    // sporgenza dente di scatto
prong_slot = 3;
prong_len  = 14;

pock_d   = sqrt(4 * pocket_ml * 1000 / (PI * disc_t));
plate_r  = R_p + pock_d/2 + 4.5;
disc_r   = plate_r + rim_extra;
inlet_d  = pock_d - 2;
outlet_d = pock_d + 1;
z_disc   = plate_t + gap;
z_top    = z_disc + disc_t + gap;
z_boss   = z_top + plate_t;

echo(str("DISCO: camere Ø", pock_d, " x ", disc_t, " (", pocket_ml, " ml), disco Ø", 2*disc_r,
         ", piatti Ø", 2*plate_r, ", altezza base ", z_boss + boss_h));

// --- detent: linguetta elastica nel piatto inferiore, 4 tacche sotto il disco ---
det_ang = 45;            // tra due camere
det_r1  = 23; det_r2 = 45; det_w = 7;   // linguetta radiale (punta verso il centro)
bump_r  = 28;            // posizione del dente sulla linguetta
tongue_t = 1.6;

module dd_profile(d, w) { intersection() { circle(d = d); square([w, d + 2], center = true); } }

module top_plate() {
    difference() {
        union() {
            hull() {
                cylinder(r = plate_r, h = plate_t);
                translate([R_p, 0, 0]) cylinder(d = boss_d, h = plate_t);
            }
            translate([R_p, 0, plate_t - 0.01]) cylinder(d = boss_d, h = boss_h);
        }
        // ingresso dal collo del serbatoio verso la camera (svasato, niente gradino)
        translate([R_p, 0, -0.01]) cylinder(d = inlet_d, h = plate_t + 0.02);
        translate([R_p, 0, plate_t - 2.5]) cylinder(d1 = inlet_d, d2 = neck_id, h = 2.51);
        translate([R_p, 0, plate_t]) rotate([0, 0, sock_rot]) socket_cut();
        // foro doppio-D per il perno
        translate([0, 0, -1]) linear_extrude(plate_t + 2) dd_profile(top_axle_d + 0.4, dd_w + 0.4);
        // freccia: verso di rotazione
        translate([-plate_r + 12, 0, plate_t - 0.6]) linear_extrude(1)
            text("↻", size = 10, halign = "center", valign = "center", font = "DejaVu Sans");
    }
}

module disc() {
    difference() {
        cylinder(r = disc_r, h = disc_t, $fn = 240);
        for (i = [0:n_pock-1]) rotate([0, 0, i*360/n_pock]) translate([R_p, 0, -1]) {
            cylinder(d = pock_d, h = disc_t + 2);
            cylinder(d1 = pock_d + 1.2, d2 = pock_d, h = 1.6);       // smusso anti piede d'elefante
        }
        translate([0, 0, -1]) cylinder(d = axle_d + 2*axle_clr, h = disc_t + 2);
        translate([0, 0, -0.01]) cylinder(d1 = axle_d + 2*axle_clr + 1.2, d2 = axle_d + 2*axle_clr, h = 0.6);
        // zigrinatura del bordo
        for (i = [0:47]) rotate([0, 0, i*360/48]) translate([disc_r + 0.6, 0, -1]) cylinder(d = 3, h = disc_t + 2, $fn = 24);
        translate([0, 0, -0.01]) difference() {    // smusso bordo inferiore
            cylinder(r = disc_r + 2, h = 0.8, $fn = 240);
            cylinder(r1 = disc_r - 0.8, r2 = disc_r, h = 0.8, $fn = 240);
        }
        // tacche a V del clic (sotto), tra le camere
        for (i = [0:n_pock-1]) rotate([0, 0, det_ang + i*360/n_pock])
            translate([(det_r1 + det_r2)/2 - 4, 0, 0]) rotate([0, 90, 0])
                cylinder(r = 1.5, h = 14, center = true, $fn = 4);
        // tacca segno sul bordo superiore, allineata alla camera 0
        translate([disc_r - 3, -1, disc_t - 1]) cube([4, 2, 2]);
    }
}

module bottom_plate() {
    difference() {
        union() {
            cylinder(r = plate_r, h = plate_t);
            // perno: parte tonda per il disco
            cylinder(d = axle_d, h = z_top);
            // parte doppio-D con dentini di scatto
            translate([0, 0, z_top - 0.01]) linear_extrude(plate_t + 0.01) dd_profile(top_axle_d, dd_w);
            // dentini (sporgono in ±Y)
            translate([0, 0, z_top + plate_t]) hull() {
                linear_extrude(0.01) dd_profile(top_axle_d + 2*hook, dd_w);
                translate([0, 0, 1.6]) linear_extrude(0.01) dd_profile(top_axle_d - 1, dd_w - 1);
            }
        }
        // taglio che rende elastici i due rebbi
        translate([-dd_w, -prong_slot/2, z_top + plate_t + 1.6 - prong_len]) cube([2*dd_w, prong_slot, prong_len + 1]);
        // uscita a 180°, svasata verso il basso
        translate([-R_p, 0, -0.01]) cylinder(d1 = outlet_d + 2, d2 = outlet_d, h = plate_t + 0.02);
        // linguetta del clic: fessura a U + assottigliamento dall'alto
        rotate([0, 0, det_ang]) {
            difference() {
                translate([det_r1 - 1, -det_w/2 - 1, -1]) cube([det_r2 - det_r1 + 1, det_w + 2, plate_t + 2]);
                translate([det_r1, -det_w/2, -2]) cube([det_r2 - det_r1 + 2, det_w, plate_t + 4]);
            }
            translate([det_r1, -det_w/2 - 0.01, tongue_t]) cube([det_r2 - det_r1 + 0.01, det_w + 0.02, plate_t]);
        }
    }
    // dente sulla linguetta (sporge 0,8 mm sopra il piano del piatto)
    rotate([0, 0, det_ang]) translate([bump_r, 0, 0]) intersection() {
        translate([-1.2, -det_w/2, tongue_t - 0.01]) cube([2.4, det_w, plate_t + 0.8 - tongue_t]);
        translate([0, 0, plate_t + 0.8 - 1.2]) rotate([90, 0, 0]) cylinder(r = 1.2, h = det_w + 1, center = true, $fn = 32)
        ;
    }
    rotate([0, 0, det_ang]) translate([bump_r - 1.2, -det_w/2, tongue_t - 0.01])
        cube([2.4, det_w, plate_t + 0.8 - 1.2 - tongue_t + 0.01]);
}

module rot_assembly() {
    color("lightsteelblue") bottom_plate();
    color("tomato") translate([0, 0, z_disc]) rotate([0, 0, rot]) disc();
    color("lightsteelblue", 0.7) translate([0, 0, z_top]) top_plate();
    color("palegreen", 0.6) translate([R_p, 0, z_boss]) rotate([0, 0, sock_rot + turn + 2]) reservoir();
}

if (part == "top_plate") top_plate();
else if (part == "disc") disc();
else if (part == "bottom_plate") bottom_plate();
else if (part == "rot_section") difference() { rot_assembly(); translate([-200, 0, -10]) cube([400, 200, 400]); }
else if (part == "rot_assembly") rot_assembly();
