// Campana / bicchierino per scarico doccia — versione a passaggio maggiorato
// Modello upright: z=0 = fondo del bicchiere, in alto l'anello.
// Per la stampa viene capovolto (anello sul piatto) se per_stampa = true.

per_stampa      = true;

// --- misure prese dall'originale (non toccare se non per correggere) ---
altezza_totale  = 50;    // dal fondo del bicchiere alla cima dell'anello  << CONTROLLA sull'originale
anello_est      = 47.5;
anello_int      = 45;
anello_spess    = 1.5;   // spessore verticale dell'anello
pioli_quadrato  = 30;    // lato del quadrato dei 4 pioli
piolo_d         = 2.5;
piolo_d_alto    = 4.5;   // si allarga dove tocca l'anello
piolo_alt       = 10;    // dal bordo del bicchiere all'anello
scarico_int     = 48.5;  // diametro interno dello scarico (per le alette di centraggio)

// --- bicchiere nuovo ---
bicchiere_est   = 38;
parete          = 1.5;
raggio_fondo    = 6;     // raccordo del fondo
n_aperture      = 4;
apertura_larg   = 20;
apertura_alt    = 20;
foro_fondo      = 3.5;   // impedisce il galleggiamento

// --- alette di centraggio ---
aletta_gioco    = 0.8;   // gioco radiale verso la parete dello scarico
aletta_spess    = 1.2;
aletta_z0       = 4;
aletta_z1       = 17;   // sotto le aperture

$fn = 96;

h_bicchiere = altezza_totale - anello_spess - piolo_alt;
r_b   = bicchiere_est/2;
r_piolo = pioli_quadrato/sqrt(2);
r_aletta = scarico_int/2 - aletta_gioco;

module guscio(r, h, rf) {
    hull() {
        translate([0,0,rf]) rotate_extrude() translate([r-rf,0]) circle(rf);
        translate([0,0,rf]) cylinder(r=r, h=h-rf);
    }
}

module bicchiere() {
    difference() {
        guscio(r_b, h_bicchiere, raggio_fondo);
        translate([0,0,parete]) guscio(r_b-parete, h_bicchiere, raggio_fondo-parete);
        translate([0,0,h_bicchiere]) cylinder(r=r_b-parete, h=10);
        // aperture ad arco, centrate tra i pioli
        for (i=[0:n_aperture-1]) rotate([0,0,i*360/n_aperture])
            translate([r_b-parete*2,0,h_bicchiere-apertura_alt]) rotate([0,90,0])
                linear_extrude(parete*4) hull() {
                    translate([-apertura_alt+apertura_larg/2,0]) circle(d=apertura_larg);
                    translate([-apertura_alt-5,-apertura_larg/2]) square([1,apertura_larg]);
                }
        translate([0,0,-1]) cylinder(d=foro_fondo, h=parete+2);
    }
}

module pioli() {
    for (a=[45:90:315]) rotate([0,0,a]) {
        // piede che collega il piolo al bordo del bicchiere (raccordo a 45° per la stampa capovolta)
        hull() {
            translate([r_b-parete-0.5, -4.5, h_bicchiere-3])
                cube([r_piolo - r_b + parete + 0.5 + piolo_d/2, 9, 3]);
            translate([r_piolo,0,h_bicchiere+4.5]) cylinder(d=piolo_d, h=0.1);
        }
        translate([r_piolo,0,h_bicchiere]) {
            cylinder(d=piolo_d, h=piolo_alt);
            translate([0,0,piolo_alt-3]) cylinder(d1=piolo_d, d2=piolo_d_alto, h=3);
        }
    }
}

module anello() {
    translate([0,0,altezza_totale-anello_spess])
        difference() {
            cylinder(d=anello_est, h=anello_spess);
            translate([0,0,-1]) cylinder(d=anello_int, h=anello_spess+2);
        }
}

module alette() {
    for (a=[0:90:270]) rotate([0,0,a+45])
        translate([r_b-parete, -aletta_spess/2, aletta_z0])
            cube([r_aletta-r_b+parete, aletta_spess, aletta_z1-aletta_z0]);
}

module pezzo() { union() { bicchiere(); pioli(); anello(); alette(); } }

if (per_stampa) translate([0,0,altezza_totale]) rotate([180,0,0]) pezzo();
else pezzo();
