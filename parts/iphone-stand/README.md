# iphone-stand — wooden MagSafe iPhone stand

A slim wooden iPhone stand that **cradles the Apple MagSafe Charger** on a
leaning face. It is cut from **one board** with a single mitre cut: the upright
piece is turned over and glued back on, so the grain runs on from the base into
the charging face.

- The upright **leans back over the base** (base behind, 70° included angle).
- The charger is **cradled, not pocketed**: the upright's top edge is at the
  puck's centre, so the lower half sits in a shallow seat and the upper half is free.
- The cable leaves the puck at its **rim**, bends into a short **slot under the puck**
  and runs out the back over the base.
- Works in **portrait or landscape** (MagSafe magnets are rotationally symmetric).
- A handwritten **"sweet dreams"** is V-carved below the phone (it's for the night table).

```
make           # list targets
make all       # STL + G-code (needs the plates project for the engraving)
make view      # open the model in OpenSCAD (VIEW=exploded|flat|upright|base)
make preview   # render preview PNGs
```

![assembled](preview/assembled.png) ![side](preview/side.png)

The design follows a reference photo of a similar stand (kept locally in
`reference/`, not in the repo).

## The charger

| | |
|---|---|
| Model | Apple MagSafe Charger, **Qi2 25 W** (2025, 1 m `MGD74LL/A` / A3502) |
| Puck | **Ø 55.50 mm × 4.37 mm thick**, ~46 g |
| Cable | Ø 3.05 mm, leaves the puck **radially at the rim**; 1 m or 2 m |
| USB-C plug body | 19.38 × 12.35 × 6.49 mm |

From [Apple's dimensional drawing](https://developer.apple.com/download/files/accessories/dimensional-drawings/apple-magsafe-charger.pdf)
(titled A2580 & A3250; a local copy goes in `reference/`, git-ignored). Its notes: the holder must stay **below the puck's top
aluminium surface**, and should not strain the cable.

Sources: [Apple dimensional drawing (PDF)](https://developer.apple.com/download/files/accessories/dimensional-drawings/apple-magsafe-charger.pdf),
[ChargerLAB teardown A3502](https://www.chargerlab.com/teardown-of-apple-25w-qi2-2-magsafe-charger-a3502-hk-version),
[MacRumors](https://www.macrumors.com/2025/09/10/apple-releases-new-magsafe-charger).

> ⚠️ The new puck is **smaller** than the old 15 W one (Ø55.5 vs Ø55.9). Measure
> your charger and adjust `POCK_D`.

## Design parameters

All in `iphone-stand.scad`; the G-code generator repeats the numbers it needs.

| Parameter | Default | Meaning |
|---|---|---|
| `T` | 6 | stock thickness |
| `W` | 70 | stand width |
| `LEAN` | 20 | upright lean back from vertical (deg) |
| `PHI` | 70 | included angle upright/base = `90 − LEAN` |
| `THETA` | 55 | mitre angle from square = `90 − PHI/2` = `45 + LEAN/2` |
| `HU` | 105 | upright length, outer corner → top edge (front face) |
| `DB` | 70 | base length, outer corner → back edge (bottom face) |
| `CORNER_R` / `BACK_R` | 5 / 5 | corner radius, upright top / base back |
| `POCK_D` / `POCK_DEP` | 56.2 / 3.0 | seat diameter (slip fit) / depth |
| `POCK_X` | 0 | puck centre below the top edge; `0` → half-disc seat |
| `CABLE_W` / `SLOT_L` | 7 / 16 | cable slot width / length (USB-C plug passes edgewise) |
| `SLOT_IN` | 3 | slot starts this far inside the seat rim |
| `KERF` | 3 | width of the mitre cut (saw blade) |

**Mitre rule:** two boards meeting at an included angle `φ` each need an end cut
at `φ/2` to the face, i.e. **`θ = 90 − φ/2` from square**. A 90° corner = 45°.
Here the upright leans back over the base, so `φ = 90 − LEAN = 70°` →
**`θ = 55°`**. (The old `45 − LEAN/2 = 35°` gives 110°, with the base in front.)

**One cut, flip the upright:** a single planar cut at `θ` leaves the upright's
long (sharp) edge on the **top** face and the base's on the **bottom** face.
Turn the upright over **about the cut-face normal** (end over end *and* face
over face) and the two cut faces meet: the board's top face becomes both the
upright's front and the base's top, and the sharp edges meet at the front
bottom corner. `iphone-stand.scad` builds the assembly exactly this way from the
flat pieces (`view="exploded"` shows both).

## Files

| File | |
|---|---|
| `iphone-stand.scad` | parametric model. `-D 'view=...'` = `assembled` \| `flat` \| `upright` \| `base` \| `exploded`; `-D show_puck=true` |
| `iphone-stand-gcode.py` | flat-board G-code (seat, cable slot, outline) |
| `iphone-stand.nc` | generated G-code (4 mm endmill) |
| `engrave.yaml` | the handwriting: text, font, size, V-bit ([plates](../../../plates) config) |
| `iphone-stand-engrave.py` | runs plates on `engrave.yaml`, rotates/places the result on the blank |
| `iphone-stand-engrave.nc` | generated V-carve G-code (30° V-bit) |
| `Makefile` | build / preview / clean |
| `preview/` | generated render PNGs (git-ignored) |

## Stock & tooling

- **Part:** `171.7 × 70 × 6 mm` (`L = HU − T·tanθ + KERF/cosθ + DB`, printed
  by OpenSCAD), grain along the length.
- **Blank:** at least `187.7 × 86 × 6 mm` hardwood: the part plus an 8 mm
  margin on every side (`--margin`) for the outline cut. Origin X0 Y0 = the
  blank's corner, Z0 on the top face. The part's top edge (upright end) is
  at X = 8.
- **Bit:** `Green_4mm_1F_Endmill` (`tools/Bit/`): 4 mm, 1 flute, 12 mm cutting
  length, 4 mm shank. The through-cuts go 6.3 mm deep into a 7 mm slot.
  Defaults (12000 rpm, F900) give 0.075 mm/tooth.
  - `TC_4mm_Endmill` only has 7 mm of cutting length and an 8 mm shank that
    can't enter the slot: usable only with careful stick-out, not recommended.
  - `XUHAN_4mm_4F_Endmill` (4 flutes) needs ~4× the feed (`--feed-xy 3000+`)
    or it rubs.
- **Engraving bit:** 30° V-bit, 4 mm shank, sharp tip (not in `tools/Bit/`).
  The 60° bit there has a 1 mm flat tip, which would blur the script.

## Machining

Same blank, same X0 Y0 (blank corner) for both programs; engrave first, while
the top face is uncut and fully supported.

### 0 · Engraving (30° V-bit)
```
make iphone-stand-engrave.nc        # or: python3 iphone-stand-engrave.py > iphone-stand-engrave.nc
```
Handwritten "sweet dreams" in **Caveat** (the handwriting font bundled with
[plates](../../../plates)), 8 mm, centred 91 mm below the top edge (below a
portrait phone, even a Pro Max). plates V-carves along the stroke centreline
with depth following the stroke width (up to 2 mm for the 30° bit), in one pass.

- Change the text, font or size in `engrave.yaml`; move it with `--x-center`.
  For the preview, mirror the text in `ENGRAVE_TEXT` in the `.scad`.
- The text's top points to the upright's top edge, so it reads upright on
  the stand (the script rotates plates' output 90°; plates' own `swap_xy`
  would turn it upside down).
- Needs the plates project at `../../../plates` (`PLATES=...` to override) with
  its venv: `cd plates && mise install && .venv/bin/python -m ensurepip &&
  .venv/bin/python -m pip install -e .` (its `make install` currently picks
  the global pip, because mise creates the venv without pip).
- Probe Z0 on the top face with the V-bit; the V-carve depth is the line width.
- **Sanding allowance:** every cut goes 0.3 mm deeper (`--sand-allowance`),
  the layer that is sanded off after colour-filling. Then the lines come out at
  the design width and the thin parts (stroke ends) survive. With 30° the
  width barely changes with depth (0.27 mm per 0.5 mm), so the exact amount
  is forgiving.

Then change to the 4 mm endmill, **re-probe Z**, and run the flat-board ops.

### 1 · Flat-board ops (CNC, board flat, top face up)
```
python3 iphone-stand-gcode.py --tool-dia 4 --feed-xy 900 > iphone-stand.nc
```
1. puck seat Ø56.2 × 3.0 deep — concentric half arcs, open at the top edge
2. cable slot 7 × 16 mm, **through**, closed, starting 3 mm inside the seat rim
3. outline 171.7 × 70, **through**, corners R5 (upright top and base back),
   with 4 tabs (6 mm wide, 1.5 mm high) on the long sides

Ops 2 and 3 cut through, 0.5 mm below the stock (`--through`). Z0 probed on
the surface (see [`SENDERS.md`](../../SENDERS.md)).

**Workholding: double-sided tape** (CNC or carpet tape), covering the whole area
under the part, especially around the seat and the slot. Clean the spoilboard
and the blank's underside first. Tape holds the middle of a thin, possibly
cupped board flat, which edge screws can't: a lifted middle changes the seat
depth and can leave the through-cuts short. The tape lifts the board by
~0.1–0.2 mm, which is why `--through` is 0.5. The tabs keep the part attached if
the tape lets go. Pry the part off slowly with a putty knife (a little
isopropyl alcohol helps), cut the tabs with a knife or saw and sand the edges
flush.

Screws instead: the default 8 mm margin leaves only 4 mm outside the tool's
path, so use `--margin 15` with 4–6 screws about 10 mm from the blank edge
(not beyond the top edge or the back corners), and still tape under the part.

### 2 · Colour fill (still flat, before the mitre)
The part is one flat board now, which sands flat easily.

1. **Seal before filling**, ideally before engraving: one coat of shellac or
   sanding sealer on the top face. Otherwise the colour wicks into the grain
   around the letters and doesn't sand out. (Alternative: engrave through
   masking film / Oramask, fill, peel; probe Z on top of the film.)
2. **Fill** slightly proud: tinted epoxy (no bubbles, best edges), or acrylic
   paint / a wax filler stick. Let it cure fully.
3. **Sand flush** with a block (not by hand, it dishes the soft fill), about
   the 0.3 mm allowance, from ~180 to 240 grit. Stop when the outline of every
   letter is crisp. The whole face goes down a bit, so the puck stands ~0.3 mm
   prouder.

### 3 · Mitre cut, 55° from square
Mark the cut **105 mm from the top edge on the top face** (it exits 96.4 mm
from the top edge on the bottom face). The kerf goes on the **base side** of the line.

The cut face makes 35° with the board face, which is past a normal 45° bevel
stop, so cut it with the **board on end**: table saw with a tenon jig / tall
fence, blade tilted **35°** from vertical, board face against the fence. Test on
scrap: the cut sets the lean.

(Not on the CNC from above: the upright's cut face points downward.)

### 4 · Glue up
Turn the upright over (see the mitre rule above) so the cut faces meet, with the
seat facing forward. Dry-fit (no gap at the sharp front-bottom edge), glue, and
tape across the joint as a hinge/clamp. The thin end-grain mitre is weak:
reinforce it with a strip glued into the inside corner, or with splines.

### 5 · Finish & fit
Break the edges, oil or wax. Push the USB-C plug through the slot from the front
(edgewise), set the puck in the seat with the cable pointing down, and lay the
cable over the base.

## Status / TODO

- [x] base behind, 55° mitre, assembly derived from the flat board
- [x] closed cable slot at the puck rim, rounded top corners (like the reference)
- [x] full outline cut with tabs, rounded back corners on the base
- [x] handwritten V-carve via plates
- [ ] confirm `T`, `LEAN`, `HU`, `DB` against a real phone + case
- [ ] confirm the 2025 25 W puck (A3502) matches the A2580/A3250 drawing
