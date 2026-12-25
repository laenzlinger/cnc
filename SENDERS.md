# G-code Senders

Configuration for the SRcnc machine.

## Active: gSender (Flexi-HAL / grblHAL)

### Connection

| Method | Address | Notes |
|--------|---------|-------|
| USB serial | `/dev/cnc` @ 115200 baud | Udev symlink to STM32 CDC (ttyACM0) |

### Setup

```bash
# repo -> gSender: close gSender first
chezmoi diff ~/.config/gSender/gsender-0.5.6.json ~/.sender_rc
chezmoi apply ~/.config/gSender/gsender-0.5.6.json ~/.sender_rc
# gSender -> repo: then review with git diff
make gsender-pull
gsender  # launch
```

Tracked: [`gsender/settings.json`](gsender/settings.json) and
[`gsender/macros.json`](gsender/macros.json). The machine profile defaults
come from [`settings.txt`](grblhal/SRcnc-flexihal/settings.txt). chezmoi
`modify_` scripts in the dotfiles repo merge them via `gsender/sync.py` and
leave everything else in the gSender files alone.

### Settings

- Firmware: **grblHAL**
- Port: `/dev/cnc`
- Baud: **115200**
- Units: **mm**
- Safe retract height: **15mm**
- Machine profile: SRcnc (220×380×95mm)

### Macros

Source of truth: [`gsender/macros.json`](gsender/macros.json)

| # | Name | G-code |
|---|------|--------|
| 1 | Go to XY zero | `G90 G0 X0 Y0` |
| 2 | Probe Z (XYZ plate, flipped) | `G91 G38.2 Z-15 F100; G0 Z2; G38.2 Z-5 F20; G90 G10 L20 P1 Z5; G0 Z15` |
| 3 | Load Workpiece | `G90 G53 G0 Z-2; G53 G0 X2 Y378` |
| 4 | Park | `G90 G53 G0 Z-2; G53 G0 X20 Y2` |
| 5 | Tool Change | `G90 G53 G0 Z-2; G53 G0 X110 Y378` |
| 6 | Center | `G90 G53 G0 Z-2; G53 G0 X110 Y190` |
| 7 | Probe XYZ (plate hole) | Hole-centre probe, see below |

### XYZ touch plate

Bulk Man 3D XYZ corner plate, connected to the probe input (swap with the
HLTNC 3D probe). Clip the ground wire to the bit.

| Dimension | Value |
|-----------|-------|
| Plate size | 50 × 50 mm |
| Body thickness (Z) | 5 mm |
| Lip height | 5 mm (total height 10 mm) |
| Lip width (XY thickness) | 10 mm |
| Corner hole | Ø15 mm |

gSender Config → Probe: type **Standard Block**, Z thickness **5**,
XY thickness **10**, plate **50 × 50**.

### Probe XYZ workflow (lips down, stock corner)
1. Hook the lips over the stock corner, body flat on top
2. Jog the bit above the plate near the corner
3. Probe widget → XYZ, enter the bit diameter
4. Dry-run first with the bit raised to check the moves next to the plate

### Probe XYZ workflow (hole, macro 7)
The hole centre sits exactly over the stock corner (2.5 mm wall + 7.5 mm
radius = 10 mm lip width), so it is the XY zero. Independent of bit
diameter. Requires grblHAL NGC expressions (`EXPR` in `$I`; present in build
20250311). Tested on the machine 2026-12-23.
1. Hook the lips over a **front** stock corner (left or right)
2. Jog the bit roughly centred above the hole, 5-10mm above
3. Run macro 7: Z on the body 15mm behind the hole, then X and Y walls
   3mm below the top
4. Ends at Z15; the debug message shows the approx. bit diameter as a check
5. Bit must be < 12mm
6. Soft limit alarm: the target is below machine Z-93 (`$132` 95 minus the 2mm
   pull-off `$27`). Let the bit stick out more or raise the stock

### Probe Z workflow (flipped, anywhere)
Use after a tool change or when no stock corner is available.
1. Flip the plate (lips up) and place it on the surface
2. Jog the bit over the body **between the lips**, 5-10mm above it
3. Run macro 2
4. Z lifts to Z15: clear of the lips (10mm), then remove the plate
5. G54 Z0 is now at the surface (body thickness: 5mm)

### Machine Coordinates

After homing (`$H`): X=0, Y=0, Z=0 at the home position (`$22=11` sets the origin).
X and Y travel is **positive**, Z travel is **negative**:
- X: 0 to 220 (right)
- Y: 0 to 380 (back)
- Z: 0 to -95 (down)

## Legacy: UGS (FluidNC / MKS DLC32 MAX)

### Connection

| Method | Address | Notes |
|--------|---------|-------|
| USB serial | `/dev/cnc` @ 115200 baud | Udev symlink to CH340 (ttyUSB0) |
| WiFi | `fluidnc.home:80` (WebSocket) | TCPDriver, port `fluidnc.home`, baud `23` |

### Setup

```bash
make setup   # symlink ugs/ → ~/.config/ugs
make ugs     # launch UGS
```

### Settings

- Firmware: **FluidNC**
- Connection driver: **JSERIALCOMM**
- Port: **cnc**
- Baud: **115200**

### Macros

Same as gSender (macros 1-6 above).

## Machine Parameters

| Parameter | X | Y | Z |
|-----------|---|---|---|
| Steps/mm | 400 | 400 | 400 |
| Max rate (mm/min) | 3000 | 3000 | 1000 |
| Acceleration (mm/s²) | 100 | 100 | 50 |
| Max travel (mm) | 220 | 380 | 95 |
| Homing direction | -X | -Y | +Z |

Spindle: 0–12000 RPM (manual router, no VFD)

## Top Panel Setup (pedalboard case)

Scripts live in the `pedalboard-case` repo under `cnc/`.
The sender must be disconnected before running (scripts own the serial port).

### 1. Cut holes — probe-setup.py

```bash
cd /path/to/pedalboard-case/cnc
make install          # first time only (pip install pyserial)
python3 probe-setup.py
```

Steps: home → install 3D probe → spoilboard Z ref → 5 edge probes (centre +
angle) → per-feature Z at 12 points → swap to cutting tool → touch plate Z →
generate `top-panel.nc`.

```bash
# Then in gSender: load top-panel.nc, dial 1, WD-40, run at 150% feed
```

### 2. Engrave labels — engrave-setup.py

Runs independently — no need to run probe-setup.py first.

```bash
python3 engrave-setup.py
```

Steps: home → install 3D probe → spoilboard Z ref → 5 edge probes (centre +
angle) → 6×10 surface height map (38 points, skips all holes) → generate
`engraving.nc` via plates.py → swap to V-bit → touch plate Z.

```bash
# Then in gSender: load engraving.nc, run
```

Options:
```bash
python3 probe-setup.py --dry-run           # print commands without connecting
python3 engrave-setup.py --dry-run
python3 probe-setup.py --port /tmp/cnc-sim # test with simulator
python3 engrave-setup.py --port /tmp/cnc-sim
```

### Testing with simulator

```bash
# Terminal 1 — start simulator
python3 mock-machine.py --angle 0.3 --crown 0.3

# Terminal 2 — run setup
python3 probe-setup.py --port /tmp/cnc-sim
python3 engrave-setup.py --port /tmp/cnc-sim

# Or use the test runner:
make test           # probe-setup against simulator
make test-engrave   # engrave-setup with 0.3mm crown
```
