// Sezione di un listello a conca: strati piatti vs strati non planari (spessore strato esagerato)
L = 146; H = 18; d = 4; h = 0.7; leg = 6; t = 12.4; lip = 3;
function top(x) = H - d * (1 - pow((x - L/2) / (L/2), 2));
module profilo() {
    difference() {
        polygon(concat([[0,0],[L,0]], [for (x=[L:-1:0]) [x, top(x)]]));
        translate([lip - 0.2, -1]) square([t, leg + 1]);
        translate([L - lip - t + 0.2, -1]) square([t, leg + 1]);
    }
}
module banda_curva(k) {   // strato che segue la superficie
    polygon(concat([for (x=[0:1:L]) [x, top(x) - k*h]], [for (x=[L:-1:0]) [x, top(x) - (k+1)*h]]));
}
cols = ["#d9894a", "#a85f2a"];
module corpo() {   // sezione senza la curva superiore
    difference() {
        square([L, H]);
        translate([lip - 0.2, -1]) square([t, leg + 1]);
        translate([L - lip - t + 0.2, -1]) square([t, leg + 1]);
    }
}
module strato_piatto(i) {   // uno strato piano: dove la superficie è più bassa, lo strato manca -> gradino
    zm = i*h + h/2;
    intersection() {
        corpo(); translate([-1, i*h]) square([L+2, h]);
        if (zm > H - d) let(x0 = (L/2) * sqrt(1 - (H - zm)/d))
            union() { translate([-1, -1]) square([L/2 - x0 + 1, 50]); translate([L/2 + x0, -1]) square([L, 50]); }
        else translate([-1, -1]) square([L+2, 50]);
    }
}
// sopra: strati piatti
for (i = [0:ceil(H/h)-1]) color(cols[i % 2]) linear_extrude(4) strato_piatto(i);
// destra: base piatta + ultimi strati non planari
zb = H - d - 1.5;
translate([0, -32, 0]) {
    for (i = [0:ceil(zb/h)-1]) color(cols[i % 2]) linear_extrude(4) intersection() { profilo(); translate([-1, i*h]) square([L+2, min(h, zb - i*h)]); }
    for (k = [0:8]) color(k % 2 ? "#3e6455" : "#6fa58c") linear_extrude(4)
        intersection() { profilo(); banda_curva(k); translate([-1, zb]) square([L+2, 40]); }
}
