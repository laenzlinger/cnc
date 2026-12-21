# SRCNC

This repository contains the code for my SRCNC project.
![Main Assembly](https://raw.githubusercontent.com/laenzlinger/cnc/main/srcnc/assemblies/main_assembled.png)

It contains configurations for my machine and several parts that I have designed for my CNC machine.

## Assembly

See [instructions](srcnc/readme.md)

## BOM

The below table just lists the main components. For a complete BOM see the assembly instructions above.

| Amount | Description | Source |
|--:|:-----------|:-------|
|  2 | SBR12UU, rail 550mm | [AliExpress](https://www.aliexpress.com/item/1005008976304126.html) |
|  2 | SBR12UU, rail 350mm | [AliExpress](https://www.aliexpress.com/item/1005008976304126.html) |
|  1 | SFU1204 Set, 550mm | [AliExpress](https://www.aliexpress.com/item/1005004058956836.html) |
|  1 | SFU1204 Set, 350mm | [AliExpress](https://www.aliexpress.com/item/1005004058956836.html) |
|  1 | Openbuilds Nema 23 Stepper Motor Mount | [AliExpress](https://www.aliexpress.com/item/1005008656695586.html) |
|  3 | Nema 23 Stepper Motor | [AliExpress](https://www.aliexpress.com/item/1005006435245504.html) |
|  5 | CR10 Endstop | [AliExpress](https://www.aliexpress.com/item/1005001599112235.html) |
| 16 | M6 Threaded insert nut | [AliExpress](https://www.aliexpress.com/item/1005008275463912.html) |
|  1 | Openbuilds Router Spindle Mount 65mm | [AliExpress](https://www.aliexpress.com/item/1005007218914903.html) |
|  1 | Double Square Linear Guide Sliding Table 100mm | [AliExpress](https://www.aliexpress.com/item/1005005320373835.html) |

## Electronics

Built following [PrintNC electronics guidelines](https://wiki.printnc.info/en/electronics) for future migration to a PrintNC build.

| Amount | Description | Source |
|--:|:-----------|:-------|
|  1 | MKS DLC32 MAX V1.1 (ESP32-S3) | [AliExpress](https://www.aliexpress.com/item/1005005320373835.html) |
|  3 | DM542T Stepper Driver | |
|  1 | HLTNC 3D Touch Probe | |
|  1 | Bulk Man 3D XYZ Touch Plate (50×50 mm, 5 mm body + 5 mm lips) | |

Spindle: Manual router (no VFD)

Firmware: [FluidNC v4.0.3](https://github.com/bdring/FluidNC)

See [wiring documentation](fluidnc/SRcnc-dlc32max/README.md)

## Libs

<https://github.com/nophead/NopSCADlib>

## Repository Structure

```
cnc/
  fluidnc/          — FluidNC firmware configs (MKS DLC32 MAX, TinyBee)
  grblhal/          — grblHAL configs (Flexi-HAL, future)
  ugs/              — Universal G-code Sender config and macros
  probe/            — Automated probe setup script (center finding, angle, Z)
  srcnc/            — Machine design (OpenSCAD + NopSCADlib)
    surfacing/      — Wasteboard surfacing G-code
  tools/            — FreeCAD tool library (bits + libraries)
  parts/
    BOSL2/          — OpenSCAD library (git submodule)
    calibrate/      — Calibration square
    coffee-time/    — First test job
    dc-plate/       — Electronics panel
    end-stop/       — End-stop mount
    fixture-plate/  — MDF fixture plate for Hammond 1590DD top panel milling
    flexi-hal/      — FlexiHAL mounting parts
    iphone-stand/   — Wooden MagSafe iPhone stand (one board, one mitre cut, engraved)
```

## Workflow

See [SENDERS.md](SENDERS.md) for the complete operating workflow including
probe setup, macros, and the top panel milling procedure.
