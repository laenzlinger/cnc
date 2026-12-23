#!/usr/bin/env python3
"""
Generate G-code for the flat machining of the MagSafe iPhone stand.

All operations run on an oversize blank, top face (= the upright's front and
the base's top) facing up:

  1. puck seat      — half-disc at the top edge (--style half) or a full
                      round pocket (--style round)
  2. cable slot     — closed through-slot at the puck's bottom rim
  3. outline        — the part's full outline, through, with holding tabs:
                      R5 corners, or a semicircular top (round)

The mitre (THETA from square) is cut afterwards, see README. Geometry lives in
stand.py (keep in sync with iphone-stand.scad).

Frames:
    part   X 0..L along the board (X=0 = upright top edge), Y 0..W
    blank  --blank LxW, part centred; G-code origin = the blank's corner, Z0 = top face
    --long-axis y rotates the program so the blank's length runs along machine
    Y (same convention as plates' swap_xy), for blanks longer than X travel.

Usage:
    python3 iphone-stand-gcode.py [--style half|round] > iphone-stand.nc
"""

import argparse
import math

import stand
from stand import BACK_R, CABLE_W, LEAN, POCK_D, POCK_DEP, THETA, T, W

MAX_X_BLANK = 200.0  # X travel is 220 mm: longer blanks go along Y (auto)


def parse_args():
    p = argparse.ArgumentParser(description="MagSafe iPhone stand G-code generator")
    p.add_argument("--style", choices=stand.STYLES, default="half")
    p.add_argument(
        "--tool-name",
        default="Green_4mm_1F_Endmill",
        help="bit from tools/Bit/ (header comment only)",
    )
    p.add_argument("--tool-dia", type=float, default=4.0)
    p.add_argument("--feed-xy", type=float, default=720)
    p.add_argument("--feed-z", type=float, default=150)
    p.add_argument("--spindle-rpm", type=int, default=12000)
    p.add_argument("--depth-per-pass", type=float, default=0.5)
    p.add_argument("--stepover", type=float, default=0.6, help="fraction of tool dia")
    p.add_argument("--safe-z", type=float, default=10.0)
    p.add_argument(
        "--through",
        type=float,
        default=0.5,
        help="cut below the stock (mm); covers ~0.2 mm of double-sided tape",
    )
    p.add_argument(
        "--blank",
        default="{:g}x{:g}".format(*stand.BLANK),
        help="stock LENGTHxWIDTH (mm); the part is centred on it",
    )
    p.add_argument(
        "--long-axis",
        choices=("x", "y", "auto"),
        default="auto",
        help=f"machine axis along the blank's length (auto: y if > {MAX_X_BLANK:g} mm)",
    )
    p.add_argument("--tab-w", type=float, default=6.0, help="tab width (mm)")
    p.add_argument(
        "--tab-h", type=float, default=1.0, help="tab height left standing (mm)"
    )
    return p.parse_args()


def long_axis(a, g) -> str:
    if a.long_axis != "auto":
        return a.long_axis
    return "y" if stand.parse_blank(a.blank)[0] > MAX_X_BLANK else "x"


def levels(depth, step):
    n = max(1, math.ceil(depth / step - 1e-9))
    return [-depth * (i + 1) / n for i in range(n)]


class GCode:
    def __init__(self, a):
        self.a = a
        self.g = stand.geometry(a.style)
        self.r = a.tool_dia / 2.0
        self.blank = stand.parse_blank(a.blank)
        self.ml, self.mw = stand.margins(self.g, self.blank)
        self.axis = long_axis(a, self.g)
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
            w.append(f"X{self.f(x + self.ml)}")
        if y is not None:
            w.append(f"Y{self.f(y + self.mw)}")
        return " ".join(w)

    def header(self):
        a, g = self.a, self.g
        bl, bw = self.blank
        self.e(f"(MagSafe iPhone stand, style {g.style} - flat board ops)")
        self.e(f"(Blank {bl:.1f} x {bw:.1f} x {T:g} mm; part {g.length:.1f} x {W:g})")
        if self.axis == "y":
            self.e("(LONG AXIS ALONG MACHINE Y, as plates swap_xy:)")
            self.e("(X0 Y0 = blank corner at the BASE end; upright top at +Y)")
        else:
            self.e("(Long axis along machine X:)")
            self.e("(X0 Y0 = blank corner at the UPRIGHT end)")
        self.e("(Z0 = top face)")
        self.e(f"(Lean {LEAN:g} deg; mitre {THETA:g} deg from square,)")
        self.e(f"({g.hu:g} mm from the part's top edge, on the top face)")
        self.e(f"(Tool: {a.tool_name}, {a.tool_dia:g}mm flat endmill,)")
        self.e(f"({a.spindle_rpm} rpm, F{a.feed_xy:g}/{a.feed_z:g})")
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
        radii.append(self.r * 0.5)  # last ring clears the centre

        self.e()
        self.e(f"(=== 1. PUCK SEAT: half-disc d{dia:g} x {depth:g} deep ===)")
        for z in levels(depth, a.depth_per_pass):
            self.go(cx, cy - radii[0])
            self.plunge(z)
            ccw = True
            for i, r in enumerate(radii):
                if i:
                    self.e(f"G1 {self.xy(cx, cy + (-r if ccw else r))} F{a.feed_xy:g}")
                if ccw:  # bottom -> top through +X
                    self.e(f"G3 {self.xy(cx, cy + r)} I0 J{self.f(r)} F{a.feed_xy:g}")
                else:  # top -> bottom through +X
                    self.e(f"G2 {self.xy(cx, cy - r)} I0 J{self.f(-r)} F{a.feed_xy:g}")
                ccw = not ccw

    def round_pocket(self, cx, cy, dia, depth):
        """Full round pocket: plunge at the centre, concentric circles outwards."""
        a = self.a
        r_max = dia / 2.0 - self.r
        step = a.tool_dia * a.stepover
        n = max(1, math.ceil(r_max / step))
        radii = [
            r_max * i / n for i in range(1, n + 1)
        ]  # first ring <= step clears the centre

        self.e()
        self.e(f"(=== 1. PUCK SEAT: round pocket d{dia:g} x {depth:g} deep ===)")
        for z in levels(depth, a.depth_per_pass):
            self.go(cx, cy)
            self.plunge(z)
            for r in radii:
                self.e(f"G1 {self.xy(cx + r, cy)} F{a.feed_xy:g}")
                self.e(f"G3 {self.xy(cx + r, cy)} I{self.f(-r)} J0 F{a.feed_xy:g}")

    # 2 -----------------------------------------------------------------
    def slot(self, x0, x1, cy, width, depth):
        """Closed slot X x0..x1 with round ends: centre line + one contour per level."""
        a = self.a
        o = width / 2.0 - self.r
        xa, xb = x0 + width / 2.0, x1 - width / 2.0  # centres of the round ends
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
        """Outside profile of the L x W part, CCW (conventional), tabs on the two
        long sides. Top corners R = top_r (W/2 makes the top a semicircle: the
        two corner arcs meet), back corners R = BACK_R."""
        a, g = self.a, self.g
        r = self.r
        L, rt = g.length, g.top_r
        tab_z = -(T - a.tab_h)
        x0, x1 = rt, L - BACK_R  # straight part of the long sides
        tabs = [x0 + (x1 - x0) * f for f in (0.2, 0.8)]
        half = a.tab_w / 2.0 + r  # tool centre clears the tab

        # path: ("L", x, y) / ("A", x, y, cx, cy) in part coordinates
        path = [
            ("L", L - BACK_R, -r),
            ("A", L + r, BACK_R, L - BACK_R, BACK_R),
            ("L", L + r, W - BACK_R),
            ("A", L - BACK_R, W + r, L - BACK_R, W - BACK_R),
            ("L", rt, W + r),
            ("A", -r, W - rt, rt, W - rt),
            ("L", -r, rt),
            ("A", rt, -r, rt, rt),
        ]
        sx, sy = rt, -r
        top = "semicircle" if rt >= W / 2.0 else f"R{rt:g}"

        self.e()
        self.e(f"(=== 3. OUTLINE: {L:.1f} x {W:g}, top {top}, through ===)")
        self.e(f"({2 * len(tabs)} tabs {a.tab_w:g} x {a.tab_h:g} mm on the long sides)")
        for z in levels(depth, a.depth_per_pass):
            self.go(sx, sy)
            self.plunge(z)
            x, y = sx, sy
            for seg in path:
                if seg[0] == "A":
                    _, ex, ey, cx, cy = seg
                    self.e(
                        f"G3 {self.xy(ex, ey)} I{self.f(cx - x)} J{self.f(cy - y)} F{a.feed_xy:g}"
                    )
                    x, y = ex, ey
                    continue
                _, ex, ey = seg
                if (
                    abs(ex - x) < 1e-9 and abs(ey - y) < 1e-9
                ):  # zero-length (semicircle top)
                    continue
                if (
                    z < tab_z and ey == y and ey in (-r, W + r)
                ):  # long side: hop the tabs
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
        a, g = self.a, self.g
        self.header()
        if g.style == "round":
            self.round_pocket(g.pock_x, W / 2.0, POCK_D, POCK_DEP)
        else:
            self.half_pocket(g.pock_x, W / 2.0, POCK_D, POCK_DEP)
        self.slot(g.slot_x0, g.slot_x1, W / 2.0, CABLE_W, T + a.through)
        self.outline(T + a.through)
        self.footer()
        lines = self.lines
        if self.axis == "y":
            lines = stand.long_axis_y(lines, self.blank[0])
        return "\n".join(lines) + "\n"


if __name__ == "__main__":
    print(GCode(parse_args()).generate(), end="")
