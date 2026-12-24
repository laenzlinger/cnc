#!/usr/bin/env python3
"""
Label for the underside of the base: QR code to the source, OSHW logo, licence.

Writes an A6 PDF with several labels to cut out. Needs qrencode and rsvg-convert.

Usage:
    python3 label.py label.pdf
"""

import re
import subprocess
import sys
from pathlib import Path

URL = "https://github.com/laenzlinger/cnc/tree/main/parts/iphone-stand"
W, H = 58.0, 30.0  # label (mm), the base is 70 x 62 or more
QR = 22.0  # QR code without its quiet zone (mm)
PAGE_W, PAGE_H = 105, 148  # A6
ROWS, GAP = 4, 4.0
LOGO = Path(__file__).resolve().parent / "oshw-logo.svg"


def qr_path() -> tuple[str, int]:
    out = subprocess.run(
        ["qrencode", "-l", "M", "-m", "0", "-t", "ASCII", "-o", "-", URL],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    n = len(out)
    cells = [
        f"M{x},{y}h1v1h-1z"
        for y, row in enumerate(out)
        for x in range(n)
        if row[2 * x : 2 * x + 1] == "#"
    ]
    return "".join(cells), n


def label() -> str:
    path, n = qr_path()
    svg = LOGO.read_text()
    box = re.search(r'viewBox="([^"]+)"', svg).group(1)
    logo = re.search(r"<path[^>]*/>", svg).group(0)
    m = (H - QR) / 2
    cx = (m + QR + W) / 2 + 1
    return f"""
<rect width="{W}" height="{H}" rx="2" fill="none" stroke="#bbb" stroke-width="0.1"/>
<g transform="translate({m} {m}) scale({QR / n})" shape-rendering="crispEdges"><path d="{path}"/></g>
<svg x="{cx - 9}" y="3.5" width="18" height="15.5" viewBox="{box}">{logo}</svg>
<g font-family="Roboto, sans-serif" text-anchor="middle">
<text x="{cx}" y="22.8" font-size="2.6" font-weight="bold">MagSafe iPhone stand</text>
<text x="{cx}" y="25.9" font-size="2.1">CERN-OHL-P-2.0</text></g>"""


def sheet() -> str:
    one = label()
    x0 = (PAGE_W - W) / 2
    y0 = (PAGE_H - ROWS * H - (ROWS - 1) * GAP) / 2
    cells = "".join(
        f'<g transform="translate({x0} {y0 + r * (H + GAP)})">{one}</g>'
        for r in range(ROWS)
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{PAGE_W}mm" '
        f'height="{PAGE_H}mm" viewBox="0 0 {PAGE_W} {PAGE_H}">{cells}</svg>'
    )


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    subprocess.run(
        ["rsvg-convert", "-f", "pdf", "-o", sys.argv[1]],
        input=sheet(),
        text=True,
        check=True,
    )
