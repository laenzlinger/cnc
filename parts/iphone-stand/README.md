# iphone-stand — wooden MagSafe iPhone stand

An oak stand that holds the Apple MagSafe charger on a leaning face, with
"sweet dreams" engraved below the phone. Cut from one board: one mitre, then the
upright is turned over and glued back on.

**View in 3D:** [half](iphone-stand.stl) · [round](iphone-stand-round.stl)

```
make           # list targets
make all       # STL + G-code for both variants, wedge blocks
make view      # open in OpenSCAD (STYLE=round, VIEW=exploded|flat|...)
make preview   # render PNGs into preview/
```

| | `half` (default) | `round` |
| --- | --- | --- |
| puck | lower half in the seat | fully seated, round top |
| part | 165.9 × 70 × 10 | 192.9 × 70 × 10 |
| mitre mark from the top edge (top face) | 105 | 140 |
| files | `iphone-stand*.nc` | `iphone-stand-round*.nc` |

Dimensions are in `iphone-stand.scad` and `stand.py` (keep both in sync), the
text in `engrave.yaml` (preview text: `ENGRAVE_TEXT` in the `.scad`). The
engraving needs [plates](https://github.com/laenzlinger/plates) with its
`.venv`, in `../../../plates` or `PLATES=...`.

The Ø 56.2 mm seat fits all MagSafe Charger pucks so far (Ø 55.5 mm, the first
model A2140 Ø 55.9 mm).

## Material and bits

- **Blank:** oak 200 × 80 × 10, e.g. two 40 mm strips edge-glued and sanded flush.
- **Endmill:** `Green_4mm_1F_Endmill`, sharp. 12000 rpm, F720, 0.5 mm per pass.
  If the oak burns, lower the rpm, not the feed.
- **V-bit:** 30°, sharp tip. 12000 rpm, F400.
- **Double-sided tape** under the whole part. No screws: there is no room.

## 1 · CNC

Blank's long side along Y, 10 mm free at the left and front for the probe
plate. X0 Y0 = front-left corner, Z0 = top face, the same for both programs. The
base end is at the front, the upright's top at the back. (Long side along X:
`make -B half round LONG_AXIS=x`.) Macros: see [`SENDERS.md`](../../SENDERS.md).

1. Endmill: probe XYZ at the corner (macro 7).
2. V-bit: probe Z only (macro 2), run `iphone-stand-engrave.nc`.
3. Endmill: probe Z only (macro 2), run `iphone-stand.nc`.
4. Pry the part off slowly, cut the 4 tabs, sand the edges.

Remove the plate and the clip after each probe.

## 2 · Colour the text

1. Seal the top face (shellac or sanding sealer, two coats: oak has open pores),
   best before engraving, or the colour bleeds into the grain.
2. Fill slightly proud with tinted epoxy, acrylic paint or wax. Let it cure.
3. Sand flush with a block, about 0.3 mm: the engraving is that much deeper.

## 3 · Mitre, 55° from square

The mitre saw (Bosch PCM 8S) stops at 45°, the printed wedge blocks add 10°
(`make wedge`, `make view-wedge`). Print them lying on the FENCE face.
**Test on scrap first:** the two glued pieces must include 70°.

1. Unplug the saw. Bevel 45° left, table 0°.
2. Blocks against the fence, **BASE** left, **UPRIGHT** right. Set the gap with
   the spacer, take it out, fix the blocks. Lower the blade: it must not touch them.
3. Part on the blocks, top face up, base end left. The blade's right face meets
   the mark, the kerf is on the base side. Clamp both ends.
4. Check 35° between the blade and the top face, then cut.

## 4 · Glue and finish

1. Turn the upright over, end over end and face over face: the cut faces meet,
   the seat faces forward. Dry-fit, glue, tape across the joint.
2. Reinforce the inside corner with a glued strip, or use splines: the end-grain
   joint is weak.
3. Oil or wax, but leave the bottom of the seat bare for the tape. No steel wool
   with water-based finishes: it stains oak black.
4. Push the USB-C plug through the slot from the front, edgewise, and set the
   puck with the cable pointing down.
5. Hold the puck with thin, removable double-sided tape, clear of the slot:
   the phone's magnets are stronger than its weight and pull it out otherwise.

The stand is light: tilt the phone off by one edge. Rubber feet help.
