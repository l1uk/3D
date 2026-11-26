// =====================================================================
//  Supporto ciotole gatto — v5 "DUE ANELLI"
//  - anello alto inclinato 15°: la ciotola ci entra dentro
//  - anello a terra: canale per la zavorra con coperchio a incastro
//  - 6 nervature curve a spirale collegano i due anelli (incastro a perno
//    nel canale: i perni bloccano anche il coperchio, niente colla)
//  - 4 barrette che scorrono nell'anello alto: ogni barretta ha un dito che
//    tocca il fianco della ciotola e una mensola su cui appoggia la base.
//    Si bloccano a scatto su tacche ogni 3 mm (niente filetti).
//  Pezzi: alto (capovolto, anello sul piatto), anello a terra, coperchio,
//  4 barrette (corte per basi Ø136–172, lunghe per Ø56–136).
// =====================================================================
part = "assembly";   // assembly | top | top_print | base | cover | bars | bar_short | bar_long | bowl_big | bowl_small
bowl_d = 150;        // anteprima: Ø base ciotola (posiziona le barrette)

tilt   = 15;
h_front= 55;         // altezza del piano d'appoggio sul davanti (r = R)
R      = 86;         // raggio medio anello alto (più stretto)
ring_w = 8;   ring_dn = 9;  ring_up = 3;   // anello: sotto/sopra il piano d'appoggio
Rb     = 100; base_w = 14;  base_h = 10;  wall = 1.6;   // anello a terra (canale)
n_rib  = 6;   rib_d = 7;   twist = 14;     // nervature (versione curva)
style  = "radial";   // "radial": aste dritte a raggiera | "zigzag": aste dritte incrociate
n_top  = 8;          // zigzag: punti sull'anello alto (2 aste per punto)
zz     = 22.5;         // zigzag: scarto angolare tra alto e basso [°]
pin_d  = 6;   pin_l = 9;

bar_w = 8;  bar_h = 5;  slot_clr = 0.3;   // barrette
shelf = 15; finger_h = 8; finger_t = 5;
notch = 3;

$fn = 48;
hc = h_front + R*tan(tilt);
cover_t = 1.6;
floor_top = base_h + cover_t;

// piano d'appoggio -> mondo
function W(p) = [p[0], p[1]*cos(tilt) - p[2]*sin(tilt), hc + p[1]*sin(tilt) + p[2]*cos(tilt)];
module top_frame() translate([0,0,hc]) rotate([tilt,0,0]) children();
nrm = [0, -sin(tilt), cos(tilt)];

// ---------------- anello alto ----------------
bar_ang = [0, 90, 180, 270];
module top_ring() top_frame() difference() {
    translate([0,0,-ring_dn]) linear_extrude(ring_dn+ring_up)
        difference() { circle(r=R+ring_w/2, $fn=180); circle(r=R-ring_w/2, $fn=180); }
    // feritoie per le barrette
    for (a=bar_ang) rotate(a) translate([R, 0, -bar_h/2])
        cube([ring_w+10, bar_w+2*slot_clr, bar_h+2*slot_clr], center=true);
}
// dentino a scatto nella feritoia (lingua flessibile) — solo indicativo
module clicks() top_frame() for (a=bar_ang) rotate(a) translate([R-1, 0, -bar_h-slot_clr-0.01])
    hull() { translate([0,-2,0]) cube([2,4,0.01]); translate([0.5,-2,0]) cube([1,4,0.9]); }

// ---------------- nervature a spirale ----------------
function bez(p0,p1,p2,p3,t) = pow(1-t,3)*p0 + 3*pow(1-t,2)*t*p1 + 3*(1-t)*t*t*p2 + pow(t,3)*p3;
function rib_dz(i) = let(a0=i*360/n_rib + 30) W([R*cos(a0), R*sin(a0), -ring_dn+1])[2] - floor_top;
dz_max = max([for (i=[0:n_rib-1]) rib_dz(i)]);
function rib_tw(i) = twist * rib_dz(i) / dz_max;     // più corta = meno torsione
function rib_pts(i) = let(
    a0 = i*360/n_rib + 30, a1 = a0 + rib_tw(i),
    p0 = W([R*cos(a0), R*sin(a0), -ring_dn+1]),
    p3 = [Rb*cos(a1), Rb*sin(a1), floor_top],
    L  = norm(p0 - p3),
    p1 = p0 - nrm*L*0.35,                 // esce perpendicolare all'anello
    p2 = p3 + [0,0,L*0.35])               // entra verticale nel canale
    [for (t=[0:0.05:1.0001]) bez(p0,p1,p2,p3,t)];
echo_pts = [for (i=[0:n_rib-1]) rib_pts(i)];
module rib(i) let(P=rib_pts(i)) {
    for (k=[0:len(P)-2]) hull() { translate(P[k]) sphere(d=rib_d, $fn=20); translate(P[k+1]) sphere(d=rib_d, $fn=20); }
    translate(P[len(P)-1]) translate([0,0,-pin_l]) cylinder(d=pin_d, h=pin_l+0.1, $fn=24);   // perno
}
function top_pt(a) = W([R*cos(a), R*sin(a), -ring_dn+1]);
function bot_pt(a) = [Rb*cos(a), Rb*sin(a), floor_top];
// elenco aste dritte [angolo alto, angolo basso]
function zz_eff(a) = zz * (top_pt(a)[2] - floor_top) / (top_pt(90)[2] - floor_top);  // aste corte = scarto minore
struts = (style=="zigzag")
    ? [for (i=[0:n_top-1], s=[-1,1]) let(a=i*360/n_top + 22.5) [a, a + s*zz_eff(a)]]
    : [for (i=[0:n_rib-1]) [i*360/n_rib + 30, i*360/n_rib + 30]];
nodes = (style=="zigzag") ? [for (s=struts) s[1]] : [for (i=[0:n_rib-1]) i*360/n_rib + 30];
module strut(a0,a1) {
    hull() { translate(top_pt(a0)) sphere(d=rib_d, $fn=20); translate(bot_pt(a1)) sphere(d=rib_d, $fn=20); }
}
module ribs() difference() {
    union() {
        for (s=struts) strut(s[0], s[1]);
        for (a=nodes) translate(bot_pt(a)) translate([0,0,-pin_l]) cylinder(d=pin_d, h=pin_l+0.1, $fn=24);
    }
    top_frame() translate([0,0,-ring_dn+0.5]) cylinder(r=R-ring_w/2, h=50);   // non entrano nella sede
}

module top_part() { top_ring(); ribs(); clicks(); }

// ---------------- anello a terra (canale zavorra) ----------------

module base_ring() difference() {
    union() {
        difference() {
            cylinder(r=Rb+base_w/2, h=base_h, $fn=180);
            translate([0,0,wall]) cylinder(r=Rb+base_w/2-wall, h=base_h, $fn=180);
        }
        cylinder(r=Rb-base_w/2+wall, h=base_h, $fn=180);
        for (a=nodes) translate([Rb*cos(a),Rb*sin(a)]) cylinder(d=12, h=base_h);   // pozzetti per i perni
    }
    translate([0,0,-1]) cylinder(r=Rb-base_w/2, h=base_h+2, $fn=180);
    for (a=nodes) translate([Rb*cos(a),Rb*sin(a)]) translate([0,0,base_h-pin_l+cover_t]) cylinder(d=pin_d+0.4, h=pin_l, $fn=24);
}
module cover() translate([0,0,base_h]) difference() {
    union() {
        difference() { cylinder(r=Rb+base_w/2, h=cover_t, $fn=180); translate([0,0,-1]) cylinder(r=Rb-base_w/2, h=cover_t+2, $fn=180); }
        // bordini che entrano nel canale
        translate([0,0,-2]) difference() { cylinder(r=Rb+base_w/2-wall-0.3, h=2, $fn=180); translate([0,0,-1]) cylinder(r=Rb+base_w/2-wall-1.5, h=4, $fn=180); }
    }
    for (a=nodes) translate([Rb*cos(a),Rb*sin(a)]) translate([0,0,-3]) cylinder(d=pin_d+0.4, h=10, $fn=24);
}

// ---------------- barrette ----------------
module bar(len) {   // x=0 punta interna; dito a x=shelf
    difference() {
        union() {
            translate([0,-bar_w/2,-bar_h]) cube([len, bar_w, bar_h]);
            translate([shelf, -bar_w/2, 0]) hull() {                   // dito
                cube([finger_t, bar_w, 0.01]);
                translate([finger_t/2, 0, finger_h-finger_t/2]) rotate([-90,0,0]) cylinder(d=finger_t, h=bar_w);
            }
            translate([len-3, 0, -bar_h]) hull() {                       // pomello
                translate([0,-bar_w/2-2,0]) cube([3, bar_w+4, bar_h]);
                translate([0,-bar_w/2-2,-6]) cube([0.01, bar_w+4, 1]);
            }
        }
        for (x=[shelf+finger_t+4 : notch : len-8]) translate([x, -bar_w, -bar_h-0.01])  // tacche
            rotate([0,0,0]) linear_extrude(1.0) polygon([[0,0],[notch/2,0],[notch/2,2*bar_w],[0,2*bar_w]]);
    }
}
bar_short = 48; bar_long = 88;
module bars_for(d) let(len = (d >= 136) ? bar_short : bar_long)
    top_frame() for (a=bar_ang) rotate(a) translate([d/2 - shelf, 0, 0]) bar(len);

// ---------------- ciotole fantasma ----------------
module bowl(base_d, top_d, h) top_frame() difference() {
    cylinder(d1=base_d, d2=top_d, h=h, $fn=96);
    translate([0,0,2]) cylinder(d1=base_d-4, d2=top_d-4, h=h, $fn=96);
}

if (part=="top")       top_part();
if (part=="top_print") rotate([180,0,0]) rotate([-tilt,0,0]) translate([0,0,-hc]) top_part();
if (part=="base")      base_ring();
if (part=="cover")     cover();
if (part=="bars")      bars_for(bowl_d);
if (part=="bar_short") rotate([90,0,0]) bar(bar_short);
if (part=="bar_long")  rotate([90,0,0]) bar(bar_long);
if (part=="bowl_big")  bowl(150, 136, 55);
if (part=="bowl_small")bowl(80, 110, 45);
if (part=="assembly")  { top_part(); base_ring(); cover(); bars_for(bowl_d); }

if (part=="pts") echo(PTS=[for (s=struts) [top_pt(s[0]), bot_pt(s[1])]], HC=hc);
