// =====================================================================
//  TEST DI CALIBRAZIONE PLA — Ender-3 V2
//  Righe in Z: 7 fasce di temperatura (dal basso 230 -> 200 °C), 6 mm ciascuna.
//  Oggetti (impostazioni diverse per oggetto nello slicer / post-processing):
//   B0..B3: torri ponte (luce 30 mm) con velocità/flusso ponte diversi
//           + sbalzi a 45° e 60° + temperatura incisa
//   R0..R3: coppie di pilastri a 30 mm per le ragnatele, retrazione diversa
// =====================================================================
which = "all";       // "B0".."B3", "R0".."R3", "all"
bands = [230, 225, 220, 215, 210, 205, 200];
bridge_lbl = ["A", "B", "C", "D"];
retr_lbl   = ["4", "6", "7", "8"];

base = 1.2;  bh = 6;  N = len(bands);
H    = base + N*bh;
pw   = 8;  span = 30;  deck = 1.2;
pp   = 5;  pgap = 30;
$fn = 32;

module label_pad(txt) {
    cube([12, 8, 0.6]);
    translate([6, 4, 0.59]) linear_extrude(0.6)
        text(txt, size = 5, halign = "center", valign = "center", font = "Liberation Sans:style=Bold");
}

module bridge_tower(i) {
    y = -64 + i*17;
    translate([-(pw + span/2), y, 0]) difference() {
        union() {
            translate([-6, -2, 0]) cube([2*pw + span + 12, pw + 4, base]);       // basetta
            translate([0, 0, base]) cube([pw, pw, N*bh]);                           // pilastro sx
            translate([pw + span, 0, base]) cube([pw, pw, N*bh]);                   // pilastro dx
            for (b = [0:N-1]) translate([0, 0, base + (b+1)*bh - deck]) {
                translate([pw - 0.01, 0, 0]) cube([span + 0.02, pw, deck]);        // ponte
                // sbalzo 45° a destra, 60° a sinistra (misurati dall'orizzontale)
                translate([2*pw + span, 0, deck]) rotate([90, 0, 0]) translate([0, 0, -pw])
                    linear_extrude(pw) polygon([[0, 0], [4, 0], [0, -4]]);
                translate([0, 0, deck]) rotate([90, 0, 0]) translate([0, 0, -pw])
                    linear_extrude(pw) polygon([[0, 0], [-4/tan(60), 0], [0, -4]]);
            }
        }
        // temperatura incisa sul fronte del pilastro sinistro (solo torre 0)
        if (i == 0) for (b = [0:N-1])
            translate([pw/2, 0.5, base + b*bh + (bh - deck)/2]) rotate([90, 0, 0]) linear_extrude(1)
                text(str(bands[b]), size = 2.6, halign = "center", valign = "center",
                     font = "Liberation Sans:style=Bold");
    }
    translate([-(pw + span/2) - 22, y, 0]) label_pad(bridge_lbl[i]);
}

module retraction_pair(i) {
    y = 10 + i*14;
    for (x = [-pgap/2 - pp, pgap/2]) translate([x, y, 0]) {
        translate([-2, -2, 0]) cube([pp + 4, pp + 4, base]);
        cube([pp, pp, H]);
    }
    translate([-pgap/2 - pp - 22, y - 1.5, 0]) label_pad(retr_lbl[i]);
}

if (which == "all") { for (i = [0:3]) { bridge_tower(i); retraction_pair(i); } }
else if (which[0] == "B") bridge_tower(ord(which[1]) - 48);
else if (which[0] == "R") retraction_pair(ord(which[1]) - 48);
