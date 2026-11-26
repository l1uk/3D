// =====================================================================
//  Supporto inclinato per ciotole gatto — v3 (anello universale + zavorra)
//  Ender 3 V2 (220x220) — PLA/PETG
//  Il modulo si stampa A TESTA IN GIÙ (piano superiore sul piatto):
//  il cono dell'anello ha allora sbalzo = funnel_half (30°) → zero supporti.
// =====================================================================
//  design = "A" anello universale a cono: la ciotola scende finché il suo
//                diametro più largo in basso tocca il cono. Ciotole con
//                base larga (come la tua inox con gomma) appoggiano sullo
//                spigolo della gomma; ciotole strette in basso sul fianco.
//           "B" sede piatta   "C" incastro specifico (vedi v2)
//  layout = "single" | "double" (2 moduli uniti con viti M4 / fascette)
//  part   = "assembly" | "print" | "lid" | "insert" | "chamber"
//  ballast = true → vano chiuso per zavorra (sabbia/ghiaia/pallini) con
//            coperchio avvitato sotto (4 viti autofilettanti 3x12)
// =====================================================================

design  = "A";
layout  = "single";
part    = "assembly";
ballast = true;
show_bowl = false;

// ---------- geometria generale ----------
tilt     = 15;
h_front  = 50;
margin   = 6;
corner_r = 9;
wall     = 2.4;
plate_t  = 7;
rib_t    = 2.4;

// ---------- ciotola inox con gomma (misurare!) ----------
ring_od  = 150;   // Ø esterno gomma = Ø più largo della ciotola
ring_id  = 128;
cavity_h = 7;
clr      = 0.8;

// ---------- A: anello universale ----------
funnel_top  = 175;  // Ø in alto
funnel_half = 30;   // semi-angolo cono (in stampa = sbalzo, max ~45)
funnel_deep = 40;   // → Ø in basso = 175 - 2*40*tan30 ≈ 129
cone_wall   = 3;

// ---------- B ----------
d_bowl = 150;
pocket_d = 3.5;

// ---------- coperchio zavorra ----------
lid_t     = 2.4;
lid_lip   = 5;      // bordino che entra tra le pareti
screw_pilot = 2.6;  // foro guida per vite autofilettante 3 mm
screw_clear = 3.4;

win = !ballast;     // finestre solo se NON c'è zavorra
$fn = 120;
// ---------------------------------------------------------------------
seat = (design=="A") ? funnel_top+2*cone_wall : (design=="B") ? d_bowl : ring_od;
W  = seat + 2*margin;
hc = h_front + (W/2)*tan(tilt);
cone_bot = funnel_top - 2*funnel_deep*tan(funnel_half);
c_hole   = ring_id-2*clr-6-0.4-6;          // foro centrale design C
bowl_sink = (funnel_top - ring_od)/2 / tan(funnel_half); // quanto affonda la tua ciotola

// ---------- riduttore per ciotole piccole (design A) ----------
// si stampa DENTRO il modulo (stesso piatto), capovolto, gioco red_gap.
// In uso si appoggia nel cono e accoglie ciotole con base Ø ~97–155.
red_gap   = 2.5;   // gioco orizzontale verso l'imbuto
red_in    = 155;   // Ø interno in alto
red_out_cyl = cone_bot - 2*red_gap;   // parte cilindrica dentro il tubo
red_drop  = red_gap / tan(funnel_half); // in uso scende di tanto finché tocca il cono
// lunghezza massima perché il fondo non sporga dal pavimento sul lato anteriore (−2 mm)
red_len   = min(50, (hc - (red_out_cyl/2)*sin(tilt))/cos(tilt) - red_drop - 2);


module fp(d=0) offset(r=corner_r+d) square(W-2*corner_r, center=true);
module top_frame() translate([0,0,hc]) rotate([tilt,0,0]) children();
module below_plane() difference() {
    linear_extrude(hc+W) fp();
    top_frame() translate([-500,-500,0]) cube(1000);
}
corners = [for (sx=[-1,1], sy=[-1,1]) [sx*(W/2-corner_r), sy*(W/2-corner_r)]];

// vuoto centrale passante (dove sta la ciotola / foro sotto)
module center_void() {
    if (design=="A") top_frame() {
        translate([0,0,-funnel_deep-0.01]) cylinder(d1=cone_bot, d2=funnel_top, h=funnel_deep+0.02);
        cylinder(d=funnel_top, h=80);
        translate([0,0,-400]) cylinder(d=cone_bot, h=400-funnel_deep+0.02);
    }
    if (design=="C") top_frame() translate([0,0,-400]) cylinder(d=c_hole, h=480);
}
// tubo che separa il vuoto centrale dal vano zavorra
module center_tube() {
    if (design=="A") top_frame() {
        translate([0,0,-funnel_deep]) cylinder(d1=cone_bot+2*cone_wall, d2=funnel_top+2*cone_wall, h=funnel_deep);
        translate([0,0,-400]) cylinder(d=cone_bot+2*cone_wall, h=400-funnel_deep+0.01);
    }
    if (design=="C") top_frame() translate([0,0,-400]) cylinder(d=c_hole+2*rib_t, h=400);
}

module window(pos, axis)
    translate(pos) rotate(axis=="x" ? [0,0,90] : [0,0,0]) rotate([90,0,0])
        linear_extrude(20, center=true) translate([0,22]) rotate(45) square(24, center=true);

module stand(joint_side=0) {
    difference() {
        intersection() {
            below_plane();
            union() {
                top_frame() translate([-500,-500,-plate_t]) cube([1000,1000,plate_t]);
                linear_extrude(hc+W) difference() { fp(); fp(-wall); }
                for (c=corners) translate(c) cylinder(r=corner_r, h=hc+W);
                center_tube();
                if (design=="A")
                    for (a=[45:90:315]) rotate(a) translate([cone_bot/2, -rib_t/2, ballast ? lid_lip+0.4 : 0]) cube([W, rib_t, hc+W]);
                else
                    for (a=[0,90]) rotate(a) translate([-W/2, -rib_t/2, ballast ? lid_lip+0.4 : 0]) cube([W, rib_t, hc+W]);
            }
        }
        center_void();
        // scanalatura per il bordino del coperchio (taglia le colonnine)
        if (ballast) translate([0,0,-0.01]) linear_extrude(lid_lip+0.4) difference() { fp(-wall); fp(-wall-1.6-0.9); }
        if (design=="B") top_frame() {
            translate([0,0,-pocket_d]) cylinder(d=d_bowl+2*clr, h=60);
            if (!ballast) for (a=[30:60:330]) rotate(a) translate([d_bowl*0.3,0,-300]) cylinder(d=d_bowl*0.2, h=400, $fn=6);
        }
        if (design=="C") top_frame() {
            translate([0,0,-pocket_d]) cylinder(d=ring_od+2*clr, h=60);
            translate([0,0,-pocket_d-2]) difference() {
                cylinder(d=ring_id-2*clr+0.4, h=2.1);
                translate([0,0,-1]) cylinder(d=ring_id-2*clr-6-0.4, h=4);
            }
        }
        if (win) for (s=[-1,1]) {
            window([s*W/4, -W/2, 0], "y");  window([s*W/4, W/2, 0], "y");
            window([-W/2, s*(W/4+8), 0], "x");  window([W/2, s*(W/4+8), 0], "x");
        }
        if (joint_side!=0) for (y=[-W/2+28, W/2-28])
            translate([joint_side*W/2, y, (ballast ? lid_lip+12 : 14)]) rotate([0,90,0])
                cylinder(d=4.5, h=20, center=true, $fn=24);
        for (c=corners) translate(c) {
            if (ballast) translate([0,0,-0.01]) cylinder(d=screw_pilot, h=14, $fn=24);
            else translate([0,0,-0.01]) cylinder(d=12.5, h=1.2);
        }
    }
}

// coperchio del vano zavorra (si stampa così com'è, piatto)
module lid() {
    difference() {
        union() {
            linear_extrude(lid_t) fp();
            // bordino interno: tiene la sabbia e centra il coperchio
            translate([0,0,lid_t]) linear_extrude(lid_lip) difference() {
                fp(-wall-0.3);
                fp(-wall-0.3-1.6);
            }
        }
        // foro centrale = impronta del tubo sul pavimento (+ gioco)
        translate([0,0,-1]) linear_extrude(lid_t+lid_lip+2) offset(delta=0.4)
            projection(cut=true) translate([0,0,-0.5]) center_tube();
        // fori viti svasati + incavi piedini
        for (c=corners) translate(c) {
            translate([0,0,-1]) cylinder(d=screw_clear, h=10, $fn=24);
            translate([0,0,-0.01]) cylinder(d1=6.5, d2=screw_clear, h=1.6, $fn=24);
        }
        for (sx=[-1,1], sy=[-1,1]) translate([sx*(W/2-corner_r-16), sy*(W/2-corner_r-16), -0.01]) cylinder(d=12.5, h=1.2);
    }
    // collare attorno al foro centrale (anche lui trattiene la sabbia)
    if (design!="B") translate([0,0,lid_t]) linear_extrude(lid_lip) difference() {
        offset(delta=0.4+0.2+1.6) projection(cut=true) translate([0,0,-0.5]) center_tube();
        offset(delta=0.4+0.2)      projection(cut=true) translate([0,0,-0.5]) center_tube();
    }
}

// volume utile per la zavorra (solo per calcolo)
module chamber() difference() {
    intersection() { below_plane(); linear_extrude(hc+W) fp(-wall); translate([0,0,lid_lip]) cube([2*W,2*W,2*(hc+W)],center=true); }
    stand(); center_void(); center_tube();
}

module insert() difference() {
    cylinder(d=ring_id-2*clr, h=2 + cavity_h - 1);
    translate([0,0,-1]) cylinder(d=ring_id-2*clr-6, h=cavity_h+5);
}

// ciotola inox con gomma, posizionata come si appoggerebbe davvero
module bowl_ghost() top_frame()
    translate([0,0, design=="A" ? -bowl_sink : -pocket_d+0.2]) {
        color([0.1,0.1,0.1]) difference(){ cylinder(d1=ring_od, d2=ring_od-2, h=5); translate([0,0,-1]) cylinder(d=ring_id,h=7);}
        color([0.82,0.82,0.86]) translate([0,0,cavity_h]) difference() {
            cylinder(d1=ring_od-12, d2=128, h=48); translate([0,0,2]) cylinder(d1=ring_od-18, d2=124, h=48); }
    }

module placed(side) {
    stand(side);
    if (design=="C") color("orange") top_frame() translate([0,0,-pocket_d-2]) insert();
    if (ballast) color("tomato") translate([0,0,-lid_t-0.01]) lid();
    if (show_bowl) bowl_ghost();
}

// riduttore in coordinate "di stampa": asse z, lato largo a z=0
module reducer_print() rotate_extrude($fn=160) polygon(concat(
    [[red_in/2, 0], [funnel_top/2 - red_gap, 0]],
    [[red_out_cyl/2, (funnel_top/2 - red_gap - red_out_cyl/2)/tan(funnel_half)]],
    [[red_out_cyl/2, red_len], [red_in/2 - red_len*tan(funnel_half), red_len]]));

// ----------------------------- output --------------------------------
if (part=="assembly") {
    if (layout=="single") placed(0);
    else for (m=[0,1]) mirror([m,0,0]) translate([-W/2,0,0]) placed(1);
}
if (part=="print")   rotate([180,0,0]) rotate([-tilt,0,0]) translate([0,0,-hc]) stand(layout=="double" ? 1 : 0);
if (part=="lid")     lid();
if (part=="reducer") reducer_print();
if (part=="plate") {   // modulo + riduttore sullo stesso piatto
    rotate([180,0,0]) rotate([-tilt,0,0]) translate([0,0,-hc]) stand(layout=="double" ? 1 : 0);
    rotate([180,0,0]) rotate([-tilt,0,0]) translate([0,0,-hc]) top_frame() mirror([0,0,1]) reducer_print();
}
if (part=="insert")  insert();
if (part=="chamber") chamber();
echo(red_len=red_len, red_bottom_depth=red_drop+red_len, red_in_bottom=red_in-2*red_len*tan(funnel_half), W=W, hc=hc, cone_bot=cone_bot, bowl_sink=bowl_sink);
