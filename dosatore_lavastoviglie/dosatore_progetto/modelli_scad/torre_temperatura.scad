// Torre di temperatura PLA: 5 fasce da 8 mm, dal basso 230 -> 210 °C
// Ogni fascia: 2 pilastri distanti 25 mm (ragnatele), ponte da 25 mm, sbalzo a 45°, numero inciso.
temps = [230, 225, 220, 215, 210];
seg   = 8;      // altezza fascia
base  = 1.2;    // basetta
pw    = 10;     // pilastro
gap   = 25;     // luce tra i pilastri
$fn = 32;

module segment(t) {
    // pilastri
    cube([pw, pw, seg]);
    translate([pw + gap, 0, 0]) cube([pw, pw, seg]);
    // ponte in cima alla fascia
    translate([pw - 0.01, 0, seg - 1.2]) cube([gap + 0.02, pw, 1.2]);
    // sbalzo a 45° sul lato esterno del pilastro destro
    translate([2*pw + gap, 0, 0]) rotate([90, 0, 0]) translate([0, 0, -pw])
        linear_extrude(pw) polygon([[0, seg - 6], [6, seg], [0, seg]]);
}

difference() {
    union() {
        translate([-3, -3, 0]) cube([2*pw + gap + 6 + 6, pw + 6, base]);
        for (i = [0:len(temps)-1]) translate([0, 0, base + i*seg]) segment(temps[i]);
    }
    // numeri incisi sul fronte del pilastro sinistro
    for (i = [0:len(temps)-1])
        translate([pw/2, 0.6, base + i*seg + (seg - 1.2)/2]) rotate([90, 0, 0])
            linear_extrude(1) text(str(temps[i]), size = 3.6, halign = "center", valign = "center",
                                   font = "Liberation Sans:style=Bold");
    // divisori tra le fasce (tacchetta sul pilastro sinistro)
    for (i = [1:len(temps)-1]) translate([-1, -1, base + i*seg - 0.2]) cube([pw + 2, 0.6, 0.4]);
}
