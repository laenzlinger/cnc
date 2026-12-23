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
make all       # STL + G-code, both variants (needs the plates project for the engraving)
make half      # only the half-seat variant   (iphone-stand*)
make round     # only the round variant       (iphone-stand-round*)
make view      # open the model in OpenSCAD (VIEW=exploded|flat|upright|base, STYLE=round)
make preview   # render preview PNGs
```

![assembled](preview/assembled.png) ![round](preview/round.png) ![side](preview/side.png)

## Variants

| | `half` (default) | `round` |
|---|---|---|
| puck | centre on the top edge, upper half free | fully seated, 6.9 mm wooden rim all round |
| seat | half-disc, open at the top | round pocket |
| top | square, R5 corners | semicircle R35, concentric with the puck |
| upright `HU` | 105 | 140 (+W/2: puck, phone and text at the same heights) |
| base `DB` | 70 | 62 (so the part fits the 200 mm blank) |
| part | 165.9 × 70 | 192.9 × 70 |
| outputs | `iphone-stand.{stl,nc}`, `iphone-stand-engrave.nc` | `iphone-stand-round.{stl,nc}`, `iphone-stand-round-engrave.nc` |

Select with `style` in the `.scad` and `--style` in both generators; the
geometry for the G-code is shared in `stand.py`. Everything below applies to
both, with the round variant's numbers where they differ.

Both run along machine X on the 200 × 80 blank. For a blank longer than
200 mm the programs are rotated like plates' `swap_xy` (X0 Y0 = blank corner
at the **base** end, upright top at +Y); `--long-axis x|y|auto` overrides.

In a slip-fit round pocket the puck can come out with the phone when you pull
the phone straight off. Slide the phone off, or hold the puck in with a dot of
double-sided tape.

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
| `T` | 10 | stock thickness |
| `W` | 70 | stand width |
| `LEAN` | 20 | upright lean back from vertical (deg) |
| `PHI` | 70 | included angle upright/base = `90 − LEAN` |
| `THETA` | 55 | mitre angle from square = `90 − PHI/2` = `45 + LEAN/2` |
| `HU` | 105 | upright length, outer corner → top edge (front face) |
| `DB` | 70 (round 62) | base length, outer corner → back edge (bottom face) |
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
| `iphone-stand.scad` | parametric model. `-D 'style="round"'`; `-D 'view=...'` = `assembled` \| `flat` \| `upright` \| `base` \| `exploded`; `-D show_puck=true` |
| `stand.py` | shared geometry of both variants, long-axis-Y rotation |
| `iphone-stand-gcode.py` | flat-board G-code (seat, cable slot, outline); `--style half\|round` |
| `iphone-stand.nc` | generated G-code (4 mm endmill) |
| `engrave.yaml` | the handwriting: text, font, size, V-bit ([plates](../../../plates) config) |
| `iphone-stand-engrave.py` | runs plates on `engrave.yaml`, rotates/places the result on the blank |
| `iphone-stand-engrave.nc` | generated V-carve G-code (30° V-bit) |
| `miter-wedge.scad` / `.stl` | 3D-printed wedge blocks for the mitre on the PCM 8S |
| `Makefile` | build / preview / clean |
| `preview/` | generated render PNGs (git-ignored) |

## Stock & tooling

- **Part:** `165.9 × 70 × 10 mm` (round: `192.9 × 70`) (`L = HU − T·tanθ +
  KERF/cosθ + DB`, printed by OpenSCAD), grain along the length.
- **Blank:** **oak (Eiche)**, two `40 × 10 × 200` strips edge-glued to
  `200 × 80 × 10` (`--blank 200x80`, the default). Glue them flat, let it cure
  a day, then scrape/sand the joint flush: the seat depth and the engraving
  are measured from that face. The seam runs down the middle, under the
  puck, through the slot and the text.
  The part is centred on the blank (5 mm spare at each side; 17 mm at each
  end, round 3.5 mm) and must keep ≥ 3 mm (`MIN_MARGIN`); the outline cutter
  may run past the blank's end, it just cuts air. Origin X0 Y0 = the blank's
  corner at the upright end, Z0 on the top face.
- **Bit:** `Green_4mm_1F_Endmill` (`tools/Bit/`): 4 mm, 1 flute, 12 mm cutting
  length, 4 mm shank. The through-cuts go 10.5 mm deep into a 7 mm slot.
  Defaults for oak: 12000 rpm, F720 (0.06 mm/tooth), plunge F150, 0.5 mm per
  pass. The bit is HSS: oak dulls it, so use a sharp one and watch for
  burning in the slot (then lower the rpm on the router dial, not the feed).
  - `TC_4mm_Endmill` only has 7 mm of cutting length and an 8 mm shank that
    can't enter the slot: usable only with careful stick-out, not recommended.
  - `XUHAN_4mm_4F_Endmill` (4 flutes) needs ~4× the feed (`--feed-xy 3000+`)
    or it rubs.
- **Engraving bit:** 30° V-bit, 4 mm shank, sharp tip (not in `tools/Bit/`).
  The 60° bit there has a 1 mm flat tip, which would blur the script.
  In oak: F400, plunge F100 (`engrave.yaml`). The hard growth rings leave
  fuzz on the letter edges; the 0.3 mm sanding allowance takes it off.

## Machining

Same blank, same X0 Y0 (blank corner) for both programs; engrave first, while
the top face is uncut and fully supported.

### 0 · Engraving (30° V-bit)
```
make iphone-stand-engrave.nc        # or: python3 iphone-stand-engrave.py > iphone-stand-engrave.nc
```
Handwritten "sweet dreams" in **Caveat** (the handwriting font bundled with
[plates](../../../plates)), 8 mm, centred 91 mm below the puck centre (below a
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
python3 iphone-stand-gcode.py --tool-dia 4 --feed-xy 720 > iphone-stand.nc
```
1. puck seat Ø56.2 × 3.0 deep — concentric half arcs, open at the top edge
2. cable slot 7 × 16 mm, **through**, closed, starting 3 mm inside the seat rim
3. outline 165.9 × 70 (round 192.9 × 70), **through**, corners R5 (upright top and base back),
   with 4 tabs (6 mm wide, 1.0 mm high: oak is strong) on the long sides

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

No room for screws on the 200 × 80 blank: tape only. (On a bigger blank,
e.g. `--blank 220x100`, 4–6 screws about 8 mm from its edge, plus tape.)

### 2 · Colour fill (still flat, before the mitre)
The part is one flat board now, which sands flat easily.

1. **Seal before filling**, ideally before engraving: one coat of shellac or
   sanding sealer on the top face. Otherwise the colour wicks into the grain
   around the letters and doesn't sand out. Oak has open pores that catch
   the fill around the letters: two coats, or a dark fill (black/dark brown)
   that reads as grain where it sticks. (Alternative: engrave through
   masking film / Oramask, fill, peel; probe Z on top of the film.)
2. **Fill** slightly proud: tinted epoxy (no bubbles, best edges), or acrylic
   paint / a wax filler stick. Let it cure fully.
3. **Sand flush** with a block (not by hand, it dishes the soft fill), about
   the 0.3 mm allowance, from ~180 to 240 grit. Stop when the outline of every
   letter is crisp. The whole face goes down a bit, so the puck stands ~0.3 mm
   prouder.

### 3 · Mitre cut, 55° from square
Mark the cut **105 mm from the top edge on the top face** (it exits 90.7 mm
from the top edge on the bottom face); round variant: **140 / 125.7 mm**. The kerf goes on the **base side** of the line.

The cut face makes 35° with the board face: lying flat that's a **55° bevel**,
past the 45° stop of a mitre saw. On the **Bosch PCM 8S** (bevel 45° L max),
raise the part 10° on the printed wedge blocks (`make wedge` →
`miter-wedge.stl`, `make view-wedge` shows them on the saw): 45° + 10° = 55°.

1. **Print** both blocks and the spacer (Ender-3 V2 Neo, PLA/PETG, 4
   perimeters, ~40% infill). They print lying on the fence face, so the slope
   is a smooth wall.
2. **Saw:** bevel **45° left**, table at **0°**. Unplug it.
3. **Blocks** with **FENCE** against the fence, names to the front: **BASE**
   (high) left, **UPRIGHT** (low) right; both arrows point at the blade gap.
   Spacer between them, push them together, then take the spacer out.
   Lower the blade: it must pass through the gap without touching a block
   (~3 mm each side). Tape or clamp the blocks down.
4. **Part** on the blocks, top face up, back edge against the fence, base end
   left (uphill). Line the blade up with the mark: the blade's right face
   enters the top face on the 105 mm (round 140 mm) line, the kerf to the left.
   Clamp **both** ends so neither piece drops.
5. **Check** with a bevel gauge: 35° between the blade and the top face on
   the upright side.

**Test on scrap first**, same blocks: glue the two scrap pieces and check the
included angle is 70°. Each degree off in the cut is 2° in the lean. The part
sits 24 mm up at the cut and ~36 mm at the base end; the fence only has to
back it near the cut.

Without the blocks: the board on end on a table saw (tenon jig / tall fence,
blade tilted 35°, board face against the fence).

(Not on the CNC from above: the upright's cut face points downward.)

### 4 · Glue up
Turn the upright over (see the mitre rule above) so the cut faces meet, with the
seat facing forward. Dry-fit (no gap at the sharp front-bottom edge), glue, and
tape across the joint as a hinge/clamp. The thin end-grain mitre is weak:
reinforce it with a strip glued into the inside corner, or with splines.

### 5 · Finish & fit
Break the edges, oil or wax. Oak's tannin turns blue-black with iron and
water: no steel wool with water-based finishes. Push the USB-C plug through the slot from the front
(edgewise), set the puck in the seat with the cable pointing down, and lay the
cable over the base.

## Status / TODO

- [x] base behind, 55° mitre, assembly derived from the flat board
- [x] closed cable slot at the puck rim, rounded top corners (like the reference)
- [x] full outline cut with tabs, rounded back corners on the base
- [x] handwritten V-carve via plates
- [x] round variant: puck fully seated, semicircular top
- [ ] confirm `T`, `LEAN`, `HU`, `DB` against a real phone + case
- [ ] confirm the 2025 25 W puck (A3502) matches the A2580/A3250 drawing
