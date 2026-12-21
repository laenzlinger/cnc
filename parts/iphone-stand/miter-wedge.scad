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

ZC    = 19;                   // part bottom height at the cut (X = 0)
CLEAR = 3;                    // blade clearance each side of the gap
LEN   = 60;                   // block length along the fence
DEPTH = 70;                   // block depth from the fence (= part width)
TXT_D = 0.6;                  // label depth

TW  = tan(WEDGE);
KXH = SAW_KERF / sin(BEVEL);  // kerf width, horizontal
// blade below the part: X from -KXH (at ZC) ... ZC (at the table)
GAP_L = -KXH - CLEAR;         // right face of the high (base) block
GAP_R = ZC + CLEAR;           // left face of the low (upright) block

function top_z(x) = ZC - x * TW;   // part bottom plane

echo(str("wedge ", WEDGE, "°; gap X ", GAP_L, " .. ", GAP_R,
         " (", GAP_R - GAP_L, " mm); low block ", top_z(GAP_R + LEN), " .. ",
         top_z(GAP_R), " mm; high block ", top_z(GAP_L), " .. ",
         top_z(GAP_L - LEN), " mm"));
assert(top_z(GAP_R + LEN) >= 3, "low block too thin: raise ZC");

// side profile from x0 to x1, extruded DEPTH along +Y (front -> fence)
module block(x0, x1, label) {
    difference() {
        rotate([90, 0, 0]) mirror([0, 0, 1])
            linear_extrude(DEPTH)
                polygon([[x0, 0], [x1, 0], [x1, top_z(x1)], [x0, top_z(x0)]]);
        // label on the front face (operator side, Y = 0)
        translate([(x0 + x1) / 2, TXT_D, min(top_z(x0), top_z(x1)) / 2])
            rotate([90, 0, 0])
                linear_extrude(TXT_D + 1)
                    text(label, size = 4, halign = "center", valign = "center");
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
            translate([-95, 0, 0]) cube([200, DEPTH, T_PART]);
    // blade slab: right face through (0, ZC), leaning left at BEVEL
    color("silver", 0.6)
        translate([0, -10, ZC]) rotate([0, -BEVEL, 0])
            translate([-SAW_KERF, 0, -60]) cube([SAW_KERF, DEPTH + 20, 120]);
}
