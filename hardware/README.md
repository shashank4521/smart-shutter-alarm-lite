# Hardware

- `kicad/`: KiCad 10 project. Open `smart_shutter.kicad_pro`.
  - Custom footprints are in `smart_shutter_lib.pretty` (project library, already in `fp-lib-table`).
  - Symbols are embedded in the schematic, so no extra libraries are needed to open it.
  - `smart_shutter.kicad_dru` lets the fine-pitch LIS3DH and USB-C pads keep their 0.15 mm spacing.
- `fabrication/`: Gerbers, BOM and CPL for JLCPCB. See [docs/build-and-test.md](../docs/build-and-test.md).
- `schematic.pdf`: all 7 sheets.

## Rev A changes

Made after a design review, before any boards were ordered:

- **Q3** (AO3400A) in the cell's minus lead, gate on VBAT: a reversed 18650 no longer shorts through the board.
- **SW3** (on-board reed) has its own input, IO7, with **R42** (100 k) and **C26** (100 nF). It used to share the REED pin with J5, where a closed reed could hide a lifted shutter.
- **TH1** is a leaded NTC bead beside the holder, bent onto the cell, so the charger's temperature window follows the cell instead of the board. It's hand-soldered and not in the JLCPCB BOM.

ERC: one expected item (LIS3DH SDO tied to GND). DRC: 0 violations, 0 unconnected, matches the schematic.

## Schematic sheets

1. USB-C input and charger
2. Cell protection, 3.3 V regulator, battery sense
3. ESP32-S3
4. Keyfob receiver
5. Sensors
6. Siren driver

## Board

| | |
|---|---|
| Size | 90 × 56 mm, 2 layers |
| Stack | 1.6 mm FR4, 1 oz copper |
| Track / space | 0.15 / 0.15 mm minimum |
| Power tracks | 0.4–1.0 mm |
| Vias | 0.6 mm / 0.3 mm drill |
| Ground | Pours on both layers, antenna keep-out under the ESP32 |
| Mounting | 4 × M3 at (4, 27), (86, 27), (4, 52), (86, 52) mm from the top-left corner |

## Footprint changes from the stock libraries

- **ESP32-S3-WROOM-1_Lite:** antenna keep-out narrowed to 4 mm around the module so the USB-C socket fits beside it, and thermal vias opened to 0.3 mm for a standard 2-layer process.
- **SOIC-8 EP (TP4056):** thermal vias 0.6 / 0.3 mm instead of 0.5 / 0.2 mm.
- **BH-18650-B1BA002_Pad1Plus:** pads renumbered so pad 1 is the + contact, matching the battery symbol. The locating peg hole is non-plated.
- **USB-C and screw terminal:** silkscreen trimmed back from the board edge.
