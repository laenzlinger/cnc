/*
 * iphone-stand.scad — wooden MagSafe iPhone stand (one board, one mitre cut)
 *
 *   side view (assembled)          the upright leans back OVER the base
 *
 *            ___                    included angle  PHI   = 90 - LEAN   (70°)
 *           /  /   <- puck seat     mitre from square THETA = 90 - PHI/2 (55°)
 *          /  /
 *         /  /
 *        /  /________
 *  front /__/_________/  base (behind)
 *       O
 *
 * How it is made (and how this file models it — the assembly is DERIVED from
 * the flat board, so what you see is what the cut produces):
 *   1. Flat board, top face up. Mill the puck seat, the cable slot and the
 *      rounded top corners (iphone-stand-gcode.py).
 *   2. ONE straight cut through the board at THETA from square.
 *   3. Turn the upright piece over (rotate it 180° about the cut-face normal)
 *      so the two cut faces meet, glue. The top face of the board becomes both
 *      the upright's front and the base's top.
 *
 * Frame of the flat board: X along the board, X=0 at the upright's top edge,
 * Y centred, Z=0 bottom face, Z=T top face (front of the upright).
 *
 * style = "half"  : puck centre on the top edge, half-disc seat, R5 corners
 *         "round" : puck fully seated, semicircular top concentric with it;
 *                   upright longer by W/2 so puck, phone and text keep their
 *                   heights (geometry shared with the G-code in stand.py)
 * view  = "assembled" | "flat" | "upright" | "base" | "exploded"
 */

use <../../../plates/fonts/Caveat-Regular.ttf>

// === PARAMETERS ===

style = "half";            // "half" | "round"

T      = 10;                 // board thickness (mm)
W      = 70;                 // stand width (mm)
LEAN   = 20;                 // upright lean back from vertical (deg)
PHI    = 90 - LEAN;          // included angle upright/base (deg)
THETA  = 90 - PHI/2;         // mitre angle from square (deg) -> 55

PUCK_TO_BOTTOM = 105;        // puck centre -> outer bottom corner (front face)
DB     = style == "round" ? 62 : 70;  // base, outer corner -> back edge (bottom face)
CORNER_R = 5;                // rounded top corners (upright)
BACK_R   = 5;                // rounded back corners (base)

// MagSafe Charger: puck Ø55.50 x 4.37 mm (reference/ dimensional drawing)
PUCK_D   = 55.5;
PUCK_T   = 4.37;
POCK_D   = 56.2;             // seat diameter (slip fit)
POCK_DEP = 3.0;              // seat depth
POCK_X   = style == "round" ? W/2 : 0;   // puck centre below the top edge
HU       = PUCK_TO_BOTTOM + POCK_X;     // upright, outer corner -> top edge
TOP_R    = style == "round" ? W/2 : CORNER_R;   // W/2 = semicircular top

// cable slot: closed, through. The cable (Ø3.05) leaves the puck radially at the
// rim, bends back into the slot and runs out behind. The USB-C plug body
// (12.35 x 6.49) must pass through it edgewise -> W > 6.5, length > 13.
CABLE_W   = 7;               // slot width
SLOT_IN   = 3;               // slot starts this far inside the seat rim
SLOT_L    = 16;              // slot length
SLOT_X0   = POCK_X + POCK_D/2 - SLOT_IN;
SLOT_X1   = SLOT_X0 + SLOT_L;

// handwritten V-carve (preview only; the toolpath comes from engrave.yaml via
// plates -> iphone-stand-engrave.py: keep text, size and position in sync)
ENGRAVE_TEXT = "sweet dreams";   // "" = none
ENGRAVE_SIZE = 8;
ENGRAVE_X    = POCK_X + 91;      // text centre below the top edge
ENGRAVE_DEP  = 0.8;

KERF = 3;                    // width of the mitre cut (saw blade kerf)

$fn = 96;

// === DERIVED ===

TAN   = tan(THETA);
SHIFT = T * TAN;                     // long face overhangs the short face by this
KX    = KERF / cos(THETA);           // kerf measured along X on a face
XB0   = HU - SHIFT + KX;             // base's outer (bottom) corner in the flat frame
L     = XB0 + DB;                    // blank length

// cut-face normal in XZ (points from the upright into the base)
N = [cos(THETA), 0, -sin(THETA)];

// === FLAT PIECES ===

// half-space on the upright side of the cut plane through (HU, *, T)
module upright_side() {
    translate([HU, 0, T]) rotate([0, THETA, 0])
        translate([-500, -500, -500]) cube([500, 1000, 1000]);
}

module base_side() {
    translate([HU + KX, 0, T]) rotate([0, THETA, 0])
        translate([0, -500, -500]) cube([500, 1000, 1000]);
}

// material to remove to round both corners of the board end at X = x
// (at_end = false: the end at X=0; true: the end at X=L)
module rounded_corners(x, r, at_end = false) {
    translate([x, 0, 0]) mirror([at_end ? 1 : 0, 0, 0])
        for (s = [-1, 1])
            translate([0, s * W/2, -1])
                difference() {
                    translate([-1, s > 0 ? -r : -1, 0]) cube([r + 1, r + 1, T + 2]);
                    translate([r, -s * r, 0]) cylinder(r = r, h = T + 2);
                }
}

module upright_features() {
    // puck seat on the top face (half-disc when POCK_X = 0)
    translate([POCK_X, 0, T - POCK_DEP]) cylinder(d = POCK_D, h = POCK_DEP + 1);
    // cable slot, straight through
    hull() {
        translate([SLOT_X0 + CABLE_W/2, 0, -1]) cylinder(d = CABLE_W, h = T + 2);
        translate([SLOT_X1 - CABLE_W/2, 0, -1]) cylinder(d = CABLE_W, h = T + 2);
    }
    rounded_corners(0, TOP_R);
    // engraving: text "up" = towards the top edge (-X), reads left->right on +Y
    if (ENGRAVE_TEXT != "")
        translate([ENGRAVE_X, 0, T - ENGRAVE_DEP]) rotate([0, 0, 90])
            linear_extrude(ENGRAVE_DEP + 1)
                text(ENGRAVE_TEXT, size = ENGRAVE_SIZE, font = "Caveat",
                     halign = "center", valign = "center");
}

module flat_upright() {
    difference() {
        intersection() {
            translate([0, -W/2, 0]) cube([HU, W, T]);
            upright_side();
        }
        upright_features();
    }
}

module flat_base() {
    difference() {
        intersection() {
            translate([0, -W/2, 0]) cube([L, W, T]);
            base_side();
        }
        rounded_corners(L, BACK_R, at_end = true);
    }
}

// === ASSEMBLY (derived from the flat pieces) ===

// upright: turn it over about the cut-face normal, outer corner onto the base's
module place_upright() {
    translate([XB0, 0, 0]) rotate(a = 180, v = N) translate([-HU, 0, -T]) children();
}

// world frame: outer front-bottom corner at the origin, front = -X, base behind (+X)
module assembled() {
    color("peru") translate([-XB0, 0, 0]) {
        flat_base();
        place_upright() flat_upright();
    }
}

module puck() {
    // sits in the seat: centre on the upright's front face
    color("silver") translate([-XB0, 0, 0]) place_upright()
        translate([POCK_X, 0, T - POCK_DEP]) cylinder(d = PUCK_D, h = PUCK_T);
}

module flat_board() {
    color("peru") { flat_upright(); flat_base(); }
}

// === RENDER ===

view = "assembled";
show_puck = false;

if (view == "flat") flat_board();
else if (view == "upright") flat_upright();
else if (view == "base") flat_base();
else if (view == "exploded") { flat_board(); translate([0, W + 20, 0]) assembled(); }
else { assembled(); if (show_puck) puck(); }

echo(str("blank ", L, " x ", W, " x ", T, " mm; mitre ", THETA, "° from square; ",
         "cut at X=", HU, " (top face) / X=", HU - SHIFT, " (bottom face)"));
