#!/usr/bin/env python3
"""
V-carve the handwritten text (engrave.yaml) onto the stand's blank.

Runs the plates generator (github.com/laenzlinger/plates) on engrave.yaml, then
rotates and moves its G-code into the frame of iphone-stand-gcode.py:

    plates band frame  x -> along the text (reading direction), y -> up
    stand part frame   X along the board, X=0 = upright top edge; Y 0..W
    G-code origin      blank corner = part + MARGIN

The text's "up" points to the upright's top edge (-X), so it reads upright on
the assembled stand:  X = X_TOP + BAND_H - y,  Y = x  (a rotation, no mirror).

With --sand-allowance every cut goes deeper by the layer that is sanded off
after filling the lines with colour, so the lines end up at the design width.

Run it BEFORE iphone-stand.nc (same origin), with the V-bit, while the top face
is still uncut and fully supported.

Usage:
    python3 iphone-stand-engrave.py > iphone-stand-engrave.nc
"""

import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent


def parse_args():
    p = argparse.ArgumentParser(description="Place the plates V-carve on the stand blank")
    p.add_argument("--config", default=str(HERE / "engrave.yaml"))
    p.add_argument("--plates", default=str(HERE / "../../../plates"),
                   help="path to the plates project (with its .venv)")
    p.add_argument("--x-center", type=float, default=91.0,
                   help="text centre, mm from the upright's top edge (joint at 105)")
    p.add_argument("--sand-allowance", type=float, default=0.3,
                   help="cut this much deeper everywhere: the surface you sand off "
                        "after filling the lines with colour (mm)")
    p.add_argument("--margin", type=float, default=8.0,
                   help="blank margin; must match iphone-stand-gcode.py --margin")
    return p.parse_args()


def run_plates(plates: Path, config: Path) -> str:
    py = plates / ".venv/bin/python"
    if not py.exists():
        sys.exit(f"plates venv not found: {py}  (cd {plates} && make install)")
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([str(py), "plates.py", str(config), "--gcode-only", "--output-dir", tmp],
                       cwd=plates, check=True, stdout=subprocess.DEVNULL)
        return (Path(tmp) / f"{config.stem}.nc").read_text()


def place(gcode: str, x_top: float, band_h: float, margin: float, sand: float) -> list[str]:
    out = []
    x = y = 0.0
    for line in gcode.splitlines():
        s = line.strip()
        if s.startswith("(") or not s:
            out.append(line)
            continue
        if s in ("G0 X0 Y0", "G0 Y0 X0"):        # park at the blank corner, as is
            out.append(line)
            continue
        if re.search(r"[IJ]-?\d", s):
            sys.exit(f"arcs not supported: {s}")
        mx = re.search(r"X(-?\d+\.?\d*)", s)
        my = re.search(r"Y(-?\d+\.?\d*)", s)
        if mx or my:
            x = float(mx.group(1)) if mx else x
            y = float(my.group(1)) if my else y
            nx, ny = margin + x_top + band_h - y, margin + x
            s = re.sub(r"\s*[XY]-?\d+\.?\d*", "", s)
            g, _, rest = s.partition(" ")
            s = f"{g} X{nx:.3f} Y{ny:.3f} {rest}".rstrip()
        # sanding allowance: lower every cutting depth (Z <= 0), keep retracts
        s = re.sub(r"Z(-?\d+\.?\d*)",
                   lambda m: f"Z{float(m.group(1)) - sand:.3f}" if float(m.group(1)) <= 0 else m.group(0), s)
        out.append(s)
    return out


def main():
    a = parse_args()
    config = Path(a.config).resolve()
    conf = yaml.safe_load(config.read_text())
    band_h = float(conf["plate"]["height"])
    x_top = a.x_center - band_h / 2.0
    texts = ", ".join(f'"{f["text"]}"' for f in conf["features"] if f.get("type") == "text")

    body = place(run_plates(Path(a.plates).resolve(), config), x_top, band_h, a.margin,
                 a.sand_allowance)
    print("(MagSafe iPhone stand - V-carve engraving, run BEFORE iphone-stand.nc)")
    print(f"(Text {texts})")
    print(f"(centre {a.x_center:g} mm below the part's top edge)")
    print(f"(Tool: {conf['tool']['vbit_angle']} deg V-bit, sharp tip)")
    print(f"(+{a.sand_allowance:g} mm deeper: sanding allowance for colour fill)")
    print("(Origin: X0 Y0 = blank corner, Z0 = top face)")
    print("(Re-probe Z after the tool change)")
    print("\n".join(body))


if __name__ == "__main__":
    main()
