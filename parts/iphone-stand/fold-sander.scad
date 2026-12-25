/*
 * Sanding block for the slopes of the folded joint (fold-test.py)
 *
 * The part lies on the table, front face down, slope up. The block's base
 * slides on the table beside it, its slanted underside carries the sandpaper:
 *
 *        ________________
 *       |     block      |
 *       |          _____/|      paper on the slanted underside
 *       |_________/ / part ...
 *      ======== table ========
 *
 * Paper: 60 x 28 mm, thin double-sided tape. The paper's thickness doesn't
 * change the angle. Put a card under the part, so the paper reaches its edge.
 * Print standing on its end as exported: the slope is then a smooth wall.
 */

LEAN  = 20;               // must match iphone-stand.scad
ANGLE = (90 - LEAN) / 2;  // slope to the table (35)
T     = 10;               // board thickness

LEN   = 60;               // length along the joint
BASE  = 36;               // base on the table
REACH = 23;               // slanted part, > T / tan(ANGLE)
H     = 28;               // total height
CH    = 2;                // chamfer for the hand

assert(REACH > T / tan(ANGLE) + 5, "slope longer than the block");

linear_extrude(LEN)
    polygon([[-BASE, 0], [0, 0], [REACH, REACH * tan(ANGLE)],
             [REACH, H - CH], [REACH - CH, H], [-BASE + CH, H], [-BASE, H - CH]]);

echo(str("slope ", ANGLE, " deg, paper ", LEN, " x ", REACH / cos(ANGLE), " mm"));
