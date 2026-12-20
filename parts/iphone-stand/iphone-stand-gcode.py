#!/usr/bin/env python3
"""
Generate G-code for the flat machining of the MagSafe iPhone stand.

All operations run on an oversize blank, top face (= the upright's front and
the base's top) facing up:

  1. puck seat      — half-disc pocket at the upright's top edge
  2. cable slot     — closed through-slot at the puck's bottom rim
  3. outline        — the part's full outline with rounded corners (top and
                      back), through, with holding tabs

The mitre (THETA from square) is cut afterwards, see README.

Frames:
    part   X 0..L along the board (X=0 = upright top edge, mitre at X=HU on
           the top face), Y 0..W, as in iphone-stand.scad (Y shifted)
    G-code origin = the blank's corner: part X/Y + MARGIN.  Z0 = top face.

Usage:
    python3 iphone-stand-gcode.py > iphone-stand.nc
"""

import argparse
import math

# === GEOMETRY (keep in sync with iphone-stand.scad) ===
T        = 6.0
W        = 70.0
LEAN     = 20.0
PHI      = 90.0 - LEAN
THETA    = 90.0 - PHI / 2.0          # 55 deg from square
HU       = 105.0
DB       = 70.0
CORNER_R = 5.0                       # top corners (upright)
BACK_R   = 5.0                       # back corners (base)
KERF     = 3.0

POCK_D   = 56.2
POCK_DEP = 3.0
POCK_X   = 0.0

CABLE_W  = 7.0                       # > USB-C plug body 6.49
SLOT_IN  = 3.0
SLOT_L   = 16.0                      # > USB-C plug body 12.35
SLOT_X0  = POCK_X + POCK_D / 2.0 - SLOT_IN
SLOT_X1  = SLOT_X0 + SLOT_L

SHIFT = T * math.tan(math.radians(THETA))
KX    = KERF / math.cos(math.radians(THETA))
L     = HU - SHIFT + KX + DB
CY    = W / 2.0


def parse_args():
    p = argparse.ArgumentParser(description="MagSafe iPhone stand G-code generator")
    p.add_argument("--tool-name", default="Green_4mm_1F_Endmill",
                   help="bit from tools/Bit/ (header comment only)")
    p.add_argument("--tool-dia", type=float, default=4.0)
    p.add_argument("--feed-xy", type=float, default=900)
    p.add_argument("--feed-z", type=float, default=200)
    p.add_argument("--spindle-rpm", type=int, default=12000)
    p.add_argument("--depth-per-pass", type=float, default=1.0)
    p.add_argument("--stepover", type=float, default=0.6, help="fraction of tool dia")
    p.add_argument("--safe-z", type=float, default=10.0)
    p.add_argument("--through", type=float, default=0.5,
                   help="cut below the stock (mm); covers ~0.2 mm of double-sided tape")
    p.add_argument("--margin", type=float, default=8.0,
                   help="blank oversize on every side (mm), >= tool dia + 2")
    p.add_argument("--tab-w", type=float, default=6.0, help="tab width (mm)")
    p.add_argument("--tab-h", type=float, default=1.5, help="tab height left standing (mm)")
    return p.parse_args()


def levels(depth, step):
    n = max(1, math.ceil(depth / step - 1e-9))
    return [-depth * (i + 1) / n for i in range(n)]


class GCode:
    def __init__(self, a):
        self.a = a
        self.r = a.tool_dia / 2.0
        self.m = a.margin
        self.lines = []

    def e(self, s=""):
        self.lines.append(s)

    @staticmethod
    def f(v):
        return f"{v:.3f}"

    def xy(self, x=None, y=None):
        """Part coordinates -> G-code words (shifted to the blank corner)."""
        w = []
        if x is not None:
            w.append(f"X{self.f(x + self.m)}")
        if y is not None:
            w.append(f"Y{self.f(y + self.m)}")
        return " ".join(w)

    def header(self):
        a = self.a
        self.e("(MagSafe iPhone stand - flat board ops)")
        self.e("(Origin: X0 Y0 = blank corner, Z0 = top face)")
        self.e(f"(Blank {L + 2 * self.m:.1f} x {W + 2 * self.m:.1f} x {T:g} mm; "
               f"part {L:.1f} x {W:g} at offset {self.m:g}/{self.m:g})")
        self.e(f"(Lean {LEAN:g} deg; mitre {THETA:g} deg from square,)")
        self.e(f"({HU:g} mm from the part's top edge, on the top face)")
        self.e(f"(Tool: {a.tool_name}, {a.tool_dia:g}mm flat endmill, "
               f"{a.spindle_rpm} rpm, F{a.feed_xy:g}/{a.feed_z:g})")
        self.e(f"(Ops 2+3 cut THROUGH, {a.through:g} mm below the stock.)")
        self.e("(Double-sided tape under the whole part; tabs as backup)")
        self.e()
        self.e("G21 G90 G17 G94")
        self.e(f"G0 Z{a.safe_z}")
        self.e(f"M3 S{a.spindle_rpm}")
        self.e("G4 P2")

    def footer(self):
        self.e()
        self.e(f"G0 Z{self.a.safe_z}")
        self.e("M5")
        self.e("G0 X0 Y0")
        self.e("M2")

    def go(self, x, y):
        self.e(f"G0 Z{self.a.safe_z}")
        self.e(f"G0 {self.xy(x, y)}")
        self.e("G0 Z0.5")

    def plunge(self, z):
        self.e(f"G1 Z{self.f(z)} F{self.a.feed_z:g}")

    # 1 -----------------------------------------------------------------
    def half_pocket(self, cx, cy, dia, depth):
        """Half-disc on the +X side of (cx, cy), open at X=cx (the part edge).

        Concentric half arcs, alternating direction; the arc ends lie on the
        open edge, so stepping between them stays inside the pocket (or in the
        blank margin, which the outline removes anyway).
        """
        a = self.a
        r_max = dia / 2.0 - self.r
        step = a.tool_dia * a.stepover
        radii, r = [], r_max
        while r > self.r * 0.9:
            radii.append(r)
            r -= step
        radii.append(self.r * 0.5)               # last ring clears the centre

        self.e()
        self.e(f"(=== 1. PUCK SEAT: half-disc d{dia:g} x {depth:g} deep ===)")
        for z in levels(depth, a.depth_per_pass):
            self.go(cx, cy - radii[0])
            self.plunge(z)
            ccw = True
            for i, r in enumerate(radii):
                if i:
                    self.e(f"G1 {self.xy(cx, cy + (-r if ccw else r))} F{a.feed_xy:g}")
                if ccw:   # bottom -> top through +X
                    self.e(f"G3 {self.xy(cx, cy + r)} I0 J{self.f(r)} F{a.feed_xy:g}")
                else:     # top -> bottom through +X
                    self.e(f"G2 {self.xy(cx, cy - r)} I0 J{self.f(-r)} F{a.feed_xy:g}")
                ccw = not ccw

    # 2 -----------------------------------------------------------------
    def slot(self, x0, x1, cy, width, depth):
        """Closed slot X x0..x1 with round ends: centre line + one contour per level."""
        a = self.a
        o = width / 2.0 - self.r
        xa, xb = x0 + width / 2.0, x1 - width / 2.0     # centres of the round ends
        self.e()
        self.e(f"(=== 2. CABLE SLOT: W{width:g} through, part X{x0:g}..{x1:g} ===)")
        for z in levels(depth, a.depth_per_pass):
            self.go(xa, cy)
            self.plunge(z)
            self.e(f"G1 {self.xy(xb)} F{a.feed_xy:g}")
            if o > 0:
                self.e(f"G1 {self.xy(y=cy - o)}")
                self.e(f"G3 {self.xy(xb, cy + o)} I0 J{self.f(o)}")
                self.e(f"G1 {self.xy(xa)}")
                self.e(f"G3 {self.xy(xa, cy - o)} I0 J{self.f(-o)}")
                self.e(f"G1 {self.xy(xb)}")

    # 3 -----------------------------------------------------------------
    def outline(self, depth):
        """Outside profile of the L x W part, corners rounded (CORNER_R at X=0,
        BACK_R at X=L), CCW (conventional), tabs on the two long sides."""
        a = self.a
        r = self.r
        rt, rb = CORNER_R + r, BACK_R + r
        tab_z = -(T - a.tab_h)
        tabs = [L * 0.2, L * 0.8]                # along X, on both long sides
        half = a.tab_w / 2.0 + r                 # tool centre clears the tab

        # path: list of ("L", x, y) / ("A", x, y, cx, cy) in part coordinates
        path = [
            ("L", L - BACK_R, -r),
            ("A", L + r, BACK_R, L - BACK_R, BACK_R),
            ("L", L + r, W - BACK_R),
            ("A", L - BACK_R, W + r, L - BACK_R, W - BACK_R),
            ("L", CORNER_R, W + r),
            ("A", -r, W - CORNER_R, CORNER_R, W - CORNER_R),
            ("L", -r, CORNER_R),
            ("A", CORNER_R, -r, CORNER_R, CORNER_R),
        ]
        sx, sy = CORNER_R, -r

        self.e()
        self.e(f"(=== 3. OUTLINE: {L:.1f} x {W:g}, R{CORNER_R:g}/R{BACK_R:g}, through ===)")
        self.e(f"({2 * len(tabs)} tabs {a.tab_w:g} x {a.tab_h:g} mm on the long sides)")
        for z in levels(depth, a.depth_per_pass):
            self.go(sx, sy)
            self.plunge(z)
            x, y = sx, sy
            for seg in path:
                if seg[0] == "A":
                    _, ex, ey, cx, cy = seg
                    self.e(f"G3 {self.xy(ex, ey)} I{self.f(cx - x)} J{self.f(cy - y)} F{a.feed_xy:g}")
                    x, y = ex, ey
                    continue
                _, ex, ey = seg
                if z < tab_z and ey == y and ey in (-r, W + r):   # long side: hop the tabs
                    d = 1 if ex > x else -1
                    for t in sorted(tabs, key=lambda v: d * v):
                        t0, t1 = t - d * half, t + d * half
                        if d * (t0 - x) > 0 and d * (ex - t1) > 0:
                            self.e(f"G1 {self.xy(t0, y)} F{a.feed_xy:g}")
                            self.e(f"G1 Z{self.f(tab_z)} F{a.feed_z:g}")
                            self.e(f"G1 {self.xy(t1, y)} F{a.feed_xy:g}")
                            self.e(f"G1 Z{self.f(z)} F{a.feed_z:g}")
                self.e(f"G1 {self.xy(ex, ey)} F{a.feed_xy:g}")
                x, y = ex, ey

    def generate(self):
        a = self.a
        if a.margin < a.tool_dia + 2:
            raise SystemExit(f"--margin {a.margin} too small for a {a.tool_dia} mm tool")
        self.header()
        self.half_pocket(POCK_X, CY, POCK_D, POCK_DEP)
        self.slot(SLOT_X0, SLOT_X1, CY, CABLE_W, T + a.through)
        self.outline(T + a.through)
        self.footer()
        return "\n".join(self.lines) + "\n"


if __name__ == "__main__":
    print(GCode(parse_args()).generate(), end="")
