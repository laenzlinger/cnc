#!/usr/bin/env python3
"""
Scrap test for the folded joint: one groove across the board, cut from the BACK.

Replaces the mitre-saw cut. The groove has two slopes at THETA from vertical and
goes right through, so it leaves two pieces with matching mitres. Join their
sharp edges with tape on the front face, glue, and fold: the pieces must include
PHI = 70 deg.

A flat endmill can't cut a sharp V, so the groove is one tool diameter wide at
the bottom (front face). The slopes are a staircase of --step high steps, fine
enough to glue after light sanding.

Frame: BACK face up, long side (grain) along Y; X0 Y0 = the board's front-left
corner, Z0 = top. The passes run across the board (X) and start and end in the
air: --width must be the board's real width.

Usage:
    python3 fold-test.py > fold-test.nc
"""

import argparse
import math

import stand


def parse_args():
    p = argparse.ArgumentParser(description="folded joint, scrap test")
    p.add_argument("--width", type=float, default=stand.W, help="board width, X (mm)")
    p.add_argument("--length", type=float, default=100.0, help="board length, Y (mm)")
    p.add_argument("--thickness", type=float, default=stand.T, help="measure it (mm)")
    p.add_argument("--tool-dia", type=float, default=4.0)
    p.add_argument("--step", type=float, default=0.2, help="stair height (mm)")
    p.add_argument("--depth-per-pass", type=float, default=1.0, help="clearing (mm)")
    p.add_argument("--stepover", type=float, default=0.6, help="fraction of tool dia")
    p.add_argument("--through", type=float, default=0.5, help="below the board (mm)")
    p.add_argument("--feed-xy", type=float, default=720)
    p.add_argument("--feed-stairs", type=float, default=1500, help="shallow stair cuts")
    p.add_argument("--feed-z", type=float, default=150)
    p.add_argument("--spindle-rpm", type=int, default=12000)
    p.add_argument("--safe-z", type=float, default=10.0)
    return p.parse_args()


def offsets(reach, max_step, clear):
    """Tool centre lines, relative to the groove's centre line."""
    if reach < 1e-6:
        return [0.0]
    n = math.ceil(2 * reach / max_step) if clear else 1
    return [-reach + 2 * reach * i / n for i in range(n + 1)]


def generate(a) -> str:
    r, t = a.tool_dia / 2, a.thickness
    tan = math.tan(math.radians(stand.THETA))
    n = math.ceil(t / a.step - 1e-9)
    every = max(1, int(a.depth_per_pass / (t / n) + 1e-9))
    top = 2 * (r + t * tan)
    yc = a.length / 2
    if yc - top / 2 < 25:
        raise SystemExit(f"--length {a.length:g} too short, needs >= {top + 50:.0f}")
    out = [
        "(Folded joint, scrap test: ONE groove, cut from the BACK face)",
        f"(Board {a.width:g} along X, {a.length:g} along Y, {t:g} mm thick)",
        "(X0 Y0 = front-left corner, Z0 = top = BACK face)",
        f"(Slopes {stand.THETA:g} deg from vertical, folds to {stand.PHI:g} deg)",
        f"(Groove Y{yc - top / 2:.1f}..{yc + top / 2:.1f}, {a.tool_dia:g} mm wide at the bottom)",
        f"(Tool: {a.tool_dia:g} mm flat endmill, {a.spindle_rpm} rpm)",
        f"(Cuts THROUGH, {a.through:g} mm below: tape BOTH halves down)",
        "",
        "G21 G90 G17 G94",
        f"G0 Z{a.safe_z:g}",
        f"M3 S{a.spindle_rpm}",
        "G4 P2",
    ]
    xs = (-r - 1.5, a.width + r + 1.5)  # both ends in the air
    side, first = 0, True

    def level(z, ys, feed):
        nonlocal side, first
        for i, y in enumerate(ys):
            if first:
                out.append(f"G0 X{xs[side]:.3f} Y{yc + y:.3f}")
                out.append("G0 Z0.5")
                first = False
            elif i == 0:
                out.append(f"G1 Y{yc + y:.3f} F{a.feed_stairs:g}")
            if i == 0:
                out.append(f"G1 Z{z:.3f} F{a.feed_z:g}")
            else:
                out.append(f"G1 Y{yc + y:.3f} F{a.feed_stairs:g}")
            side = 1 - side
            out.append(f"G1 X{xs[side]:.3f} F{feed:g}")

    for k in range(1, n + 1):
        z = -t * k / n
        # slope at this depth: the middle is cleared once per --depth-per-pass,
        # the levels between only cut the stairs
        clear = k % every == 0 or k == n
        ys = offsets((t + z) * tan, a.tool_dia * a.stepover, clear)
        level(z, ys, a.feed_xy if clear else a.feed_stairs)
    if a.through > 0:
        level(-t - a.through, [0.0], a.feed_xy)
    out += ["", f"G0 Z{a.safe_z:g}", "M5", "G0 X0 Y0", "M2"]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    print(generate(parse_args()), end="")
