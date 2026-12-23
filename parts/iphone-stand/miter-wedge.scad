/*
 * Mitre-saw wedge blocks for the stand's 55° mitre (Bosch PCM 8S, 3D printed)
 *
 * The saw bevels to 45° max; the mitre needs 55° (35° between blade and face).
 * Two blocks raise the part WEDGE = 10° so that 45° + 10° = 55°. They sit
 * left and right of the cut with a gap: the 45° blade drops through air.
 *
 * Saw frame (view "saw"): X along the fence, Z up, Y from the front edge
 * (Y = 0, operator side) to the fence (Y = DEPTH); left/right as the operator
 * sees it (OpenSCAD's front view). Blade bevelled LEFT (top leans left). The BASE end of the part lies left on
 * the HIGH block, the UPRIGHT end right on the LOW block. X = 0 is where the
 * upright's cut face meets the part's bottom face (the 90.7 mm / 125.7 mm
 * mark); the kerf lies left of it (base side).
 *
 * Front faces: the block's name and an arrow to the blade gap; back faces:
 * FENCE.
 *
 * Print each block lying on its back (fence) face: the slope is then a smooth
 * wall, not layer steps. PLA/PETG, 4 perimeters, ~40% infill.
 *
 *   openscad -o miter-wedge.stl miter-wedge.scad              (print plate)
 *   openscad -D 'view="saw"' miter-wedge.scad                 (check on saw)
 */

view = "print";               // print | saw

LEAN     = 20;                // must match iphone-stand.scad
THETA    = 45 + LEAN / 2;     // mitre from square (55)
BEVEL    = 45;                // saw bevel
WEDGE    = THETA - BEVEL;     // 10°
T_PART   = 10;                // stock thickness
SAW_KERF = 3;                 // blade kerf (PCM 8S, 216 mm blade)

ZC    = 24;                   // part bottom height at the cut (X = 0)
HU_MAX = 140;                 // longest upright (round), must match iphone-stand.scad
UPRIGHT = HU_MAX - T_PART * tan(THETA);   // its bottom face, cut -> top end (125.7)
CLEAR = 3;                    // blade clearance each side of the gap
LEN   = 60;                   // block length along the fence
DEPTH = 70;                   // block depth from the fence (= part width)
TXT_D = 0.6;                  // label depth

TW  = tan(WEDGE);
KXH = SAW_KERF / sin(BEVEL);  // kerf width, horizontal
// blade below the part: X from -KXH (at ZC) ... ZC (at the table)
// right face of the high (base) block; its top corner is above ZC, where the
// blade leans further left, hence the divisor
GAP_L = -(KXH + CLEAR) / (1 - TW * tan(BEVEL));
GAP_R = ZC + CLEAR;           // left face of the low (upright) block

function top_z(x) = ZC - x * TW;   // part bottom plane

echo(str("wedge ", WEDGE, "°; gap X ", GAP_L, " .. ", GAP_R,
         " (", GAP_R - GAP_L, " mm); low block ", top_z(GAP_R + LEN), " .. ",
         top_z(GAP_R), " mm; high block ", top_z(GAP_L), " .. ",
         top_z(GAP_L - LEN), " mm"));
assert(top_z(GAP_R + LEN) >= 3, "low block too thin: raise ZC");
assert(ZC - UPRIGHT * sin(WEDGE) >= 2, "upright end hits the saw table: raise ZC");

// arrow pointing +X, tip at the origin (2D)
module arrow(len = 12, w = 6) {
    polygon([[-len, -w / 5], [-w * 0.8, -w / 5], [-w * 0.8, -w / 2], [0, 0],
             [-w * 0.8, w / 2], [-w * 0.8, w / 5], [-len, w / 5]]);
}

// cut a 2D shape TXT_D into the front face (Y = 0), seen from the operator
module on_front(x, z) {
    translate([x, TXT_D, z]) rotate([90, 0, 0]) linear_extrude(TXT_D + 1) children();
}

// ... into the back face (Y = DEPTH, against the fence), seen from behind
module on_back(x, z) {
    translate([x, DEPTH - TXT_D, z]) rotate([0, 0, 180]) rotate([90, 0, 0])
        linear_extrude(TXT_D + 1) children();
}

// side profile from x0 to x1, extruded DEPTH along +Y (front -> fence).
// Front: the label and an arrow to the blade gap; back: "FENCE".
module block(x0, x1, label) {
    gap_x  = x0 > 0 ? x0 : x1;               // the block's end at the gap
    dir    = x0 > 0 ? -1 : 1;                // arrow direction, toward the gap
    h_low  = min(top_z(x0), top_z(x1));
    h_gap  = top_z(gap_x);
    difference() {
        rotate([90, 0, 0]) mirror([0, 0, 1])
            linear_extrude(DEPTH)
                polygon([[x0, 0], [x1, 0], [x1, top_z(x1)], [x0, top_z(x0)]]);
        on_front((x0 + x1) / 2, min(h_low / 2, 3))
            text(label, size = 4, halign = "center", valign = "center");
        on_front(gap_x - dir * 2, h_gap - 6)
            mirror([dir < 0 ? 1 : 0, 0]) arrow();
        on_back((x0 + x1) / 2, min(h_low / 2, 3))
            text("FENCE", size = 4, halign = "center", valign = "center");
    }
}

module high_block() { block(GAP_L - LEN, GAP_L, "BASE 10°"); }
module low_block()  { block(GAP_R, GAP_R + LEN, "UPRIGHT 10°"); }

// spacer: sets the gap between the blocks; take it out before cutting
module spacer() {
    cube([GAP_R - GAP_L, 15, 8]);
}

if (view == "print") {
    // each block lying on its fence face (Y = DEPTH -> bed), front face up
    translate([-(GAP_L - LEN), 0, DEPTH]) rotate([-90, 0, 0]) high_block();
    translate([-GAP_R, 40, DEPTH]) rotate([-90, 0, 0]) low_block();
    translate([0, 65, 0]) spacer();
} else {
    color("orange") high_block();
    color("orange") low_block();
    // part (generic slab), its bottom face on the wedge plane
    color("burlywood", 0.6)
        translate([0, 0, ZC]) rotate([0, WEDGE, 0])
            translate([-75, 0, 0]) cube([75 + UPRIGHT, DEPTH, T_PART]);
    // blade slab: right face through (0, ZC), leaning left at BEVEL
    color("silver", 0.6)
        translate([0, -10, ZC]) rotate([0, -BEVEL, 0])
            translate([-SAW_KERF, 0, -60]) cube([SAW_KERF, DEPTH + 20, 120]);
}
