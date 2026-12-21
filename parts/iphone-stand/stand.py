"""
stand.py — shared geometry of the MagSafe iPhone stand (keep in sync with
iphone-stand.scad), and the long-axis-Y rotation of the G-code.

Two styles:
    half   puck centre ON the upright's top edge: half-disc seat, the upper half
           of the puck stands free; square top with R5 corners (default)
    round  puck fully seated in a round pocket; the top is a semicircle
           concentric with the puck (R = W/2). The upright is longer by W/2,
           so the puck, the phone and the text sit at the same heights;
           the base is shorter (62) so the part fits a 200 mm blank.

Part frame: X along the board, X=0 = upright top edge; Y 0..W.
"""

import math
import re
from dataclasses import dataclass

T        = 10.0
W        = 70.0
LEAN     = 20.0
PHI      = 90.0 - LEAN
THETA    = 90.0 - PHI / 2.0          # mitre, deg from square (55)
DB       = 70.0                      # base, outer corner -> back edge
DB_ROUND = 62.0                      # round: shorter base, fits a 200 mm blank
CORNER_R = 5.0                       # top corners (half style)
BACK_R   = 5.0                       # back corners of the base
KERF     = 3.0                       # mitre saw kerf

MIN_MARGIN = 3.0                    # part edge -> blank edge, at least
BLANK    = (200.0, 80.0)             # default stock: 2 x 40x10x200 oak, edge-glued

POCK_D   = 56.2                      # seat (puck 55.50)
POCK_DEP = 3.0
CABLE_W  = 7.0                       # > USB-C plug body 6.49
SLOT_IN  = 3.0                       # slot starts inside the seat rim
SLOT_L   = 16.0                      # > USB-C plug body 12.35

PUCK_TO_BOTTOM = 105.0               # puck centre -> outer bottom corner, along the face
TEXT_BELOW_PUCK = 91.0               # engraving centre below the puck centre

STYLES = ("half", "round")


@dataclass(frozen=True)
class Geometry:
    style: str
    pock_x: float        # puck centre below the top edge
    hu: float            # upright length, top edge -> outer bottom corner
    top_r: float         # top corner radius (W/2 = full semicircle)
    db: float            # base length

    @property
    def shift(self):     # long face overhangs the short face by this
        return T * math.tan(math.radians(THETA))

    @property
    def kx(self):        # kerf along X on a face
        return KERF / math.cos(math.radians(THETA))

    @property
    def length(self):    # part length (flat)
        return self.hu - self.shift + self.kx + self.db

    @property
    def slot_x0(self):
        return self.pock_x + POCK_D / 2.0 - SLOT_IN

    @property
    def slot_x1(self):
        return self.slot_x0 + SLOT_L

    @property
    def text_x(self):
        return self.pock_x + TEXT_BELOW_PUCK


def geometry(style: str = "half") -> Geometry:
    if style == "half":
        return Geometry(style, 0.0, PUCK_TO_BOTTOM, CORNER_R, DB)
    if style == "round":
        return Geometry(style, W / 2.0, PUCK_TO_BOTTOM + W / 2.0, W / 2.0, DB_ROUND)
    raise ValueError(f"unknown style {style!r}, use one of {STYLES}")


def parse_blank(s: str) -> tuple[float, float]:
    """"200x80" -> (200.0, 80.0): blank length x width (mm)."""
    try:
        bl, bw = (float(v) for v in s.lower().split("x"))
    except ValueError:
        raise SystemExit(f"--blank {s!r}: use LENGTHxWIDTH, e.g. 200x80")
    return bl, bw


def margins(g: Geometry, blank: tuple[float, float]) -> tuple[float, float]:
    """Part centred on the blank: (margin along the length, margin across).

    The part must lie inside the blank with MIN_MARGIN to spare (uneven ends,
    tape). The outline cutter may run past the blank's edge: it cuts air there.
    """
    ml, mw = (blank[0] - g.length) / 2.0, (blank[1] - W) / 2.0
    need = MIN_MARGIN
    if ml < need or mw < need:
        raise SystemExit(
            f"blank {blank[0]:g} x {blank[1]:g} too small for the {g.style} part "
            f"{g.length:.1f} x {W:g} (needs >= {g.length + 2 * need:.1f} x {W + 2 * need:.1f})")
    return ml, mw


_NUM = r"(-?\d+\.?\d*)"


def long_axis_y(lines: list[str], blank_len: float) -> list[str]:
    """Rotate blank-frame G-code 90 deg so the long axis runs along machine Y.

    Same convention as plates' swap_xy:  X' = y,  Y' = blank_len - x,
    I' = J, J' = -I.  A rotation (no mirror), so G2/G3 stay as they are.
    The final park move "G0 X0 Y0" is kept at the origin.
    """
    out, x, y = [], 0.0, 0.0
    for line in lines:
        s = line.strip()
        if not s or s.startswith("(") or s in ("G0 X0 Y0", "G0 Y0 X0"):
            out.append(line)
            continue
        mx, my = re.search("X" + _NUM, s), re.search("Y" + _NUM, s)
        if mx or my:
            x = float(mx.group(1)) if mx else x
            y = float(my.group(1)) if my else y
            s = re.sub(r"\s*[XY]" + _NUM, "", s)
            g, _, rest = s.partition(" ")
            s = f"{g} X{y:.3f} Y{blank_len - x:.3f} {rest}".rstrip()
        mi, mj = re.search("I" + _NUM, s), re.search("J" + _NUM, s)
        if mi or mj:
            i = float(mi.group(1)) if mi else 0.0
            j = float(mj.group(1)) if mj else 0.0
            s = re.sub(r"\s*[IJ]" + _NUM, "", s)
            head, _, feed = s.partition(" F")
            s = f"{head} I{j:.3f} J{-i:.3f}" + (f" F{feed}" if feed else "")
        out.append(s)
    return out
