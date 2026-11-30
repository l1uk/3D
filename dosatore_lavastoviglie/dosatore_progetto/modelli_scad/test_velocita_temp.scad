// Test combinato velocità x temperatura (PLA, Ender-3 V2)
// 4 scatole a parete sottile (2 linee), ognuna stampata a una velocità diversa
// (impostazione per-oggetto nello slicer). La temperatura scende a fasce di 8 mm.
// Le pareti lunghe 60 mm permettono alla testina di raggiungere davvero la velocità.
which  = 0;        // 0..3 = scatola, 9 = anteprima tutte
speeds = [40, 70, 100, 130];
L = 60; W = 12; H = 40.6;   // 5 fasce x 8 mm + fondo
pitch = 22;                  // passo tra le scatole (Y)

module box(i) {
    y = (i - 1.5) * pitch;
    translate([-L/2, y - W/2, 0]) difference() {
        cube([L, W, H]);
        translate([1, 1, 0.6]) cube([L - 2, W - 2, H]);   // aperta sopra, fondo 0,6
    }
    // targhetta con la velocità, davanti alla scatola
    translate([-L/2 - 14, y - 4, 0]) {
        cube([12, 8, 0.6]);
        translate([6, 4, 0.59]) linear_extrude(0.6)
            text(str(speeds[i]), size = 4.5, halign = "center", valign = "center", font = "Liberation Sans:style=Bold");
    }
}
if (which == 9) for (i = [0:3]) box(i); else box(which);
