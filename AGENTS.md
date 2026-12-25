# AGENTS.md

SRCNC: a custom-built 3-axis desktop CNC router. This repo holds the machine design, controller
configs, sender settings, tool library and parts. This is real hardware that can be damaged:
keep configurations and toolpaths conservative.

## Where to look

- `README.md`: BOM, electronics, repository structure
- `SENDERS.md`: active controller and sender, macros, probing, machine coordinates, limits. Read it
  before touching G-code, macros or settings
- `grblhal/SRcnc-flexihal/`: active controller (Flexi-HAL, grblHAL): wiring, `settings.txt`
- `fluidnc/`: earlier FluidNC controllers (MKS DLC32 MAX, TinyBee)
- `gsender/`: gSender settings and macros (source of truth, synced with `gsender/sync.py`)
- `srcnc/`: machine design in OpenSCAD with NopSCADlib; main file `srcnc/scad/main.scad`
- `parts/`: standalone parts (OpenSCAD with BOSL2, FreeCAD)
- `tools/`: FreeCAD tool library (`.fctb` bits, `.fctl` libraries)

## Conventions

- All dimensions in mm.
- In `srcnc/`, follow the NopSCADlib patterns (assembly/vitamin/stl modules).
- When changing controller settings, point out the safety implications (motor currents, speeds, limits).
- Consider physical constraints and machine geometry.

## G-code safety rules

Always follow these when generating toolpaths. Coordinates are for the active grblHAL machine:
home is X0 Y0 Z0, X and Y travel is **positive** (X to 220, Y to 380), Z travel is **negative** (to -95).
Sources of truth: `grblhal/SRcnc-flexihal/settings.txt` and `gsender/macros.json`.

1. **Safe Z is at least 15 mm** above the workpiece for all retracts between cuts, to clear clamps and fixtures.
2. **Initial approach from the center**: start every program with `G90 G53 G0 Z-2`, then
   `G53 G0 X110 Y190` (same as the Center macro), before any lateral move at cutting height.
3. **Z first, then XY**: retract Z before lateral rapids; never rapid in XY at cutting depth.
4. **`G53 G0 Z-2` before distant rapids** (e.g. tool change to first cut): full machine retract, not just safe Z.
5. **Double-contact probing**: fast approach, then slow, in every probe sequence.
6. **Set the WCS at the contact point, then retract.** Never move to a WCS position that may be inside
   the touch plate while it is still on the workpiece; see `SENDERS.md` for its dimensions.
7. **Verify the probe before use**: check for `Pn:P` in the status before running probe macros.
