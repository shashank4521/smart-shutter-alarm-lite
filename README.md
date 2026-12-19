# Smart Shutter Alarm (Lite)

[![Verify](https://github.com/shashank4521/smart-shutter-alarm-lite/actions/workflows/verify.yml/badge.svg)](https://github.com/shashank4521/smart-shutter-alarm-lite/actions/workflows/verify.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Status](https://img.shields.io/badge/Rev%20A-not%20yet%20fabricated-orange)

A small battery-backed alarm for rolling shutters, the kind you see on almost every shop front in India. It sits inside the shop next to the shutter's guide channel and sounds a 12 V siren if someone lifts the shutter, attacks the lock, or opens the alarm box. You arm and disarm it with a 433 MHz keyfob. It keeps working through power cuts.

![PCB 3D view](images/pcb-3d-angle.png)

This is the **Lite** version: no SIM card, no app, no cloud. Just sensors, a microcontroller and a loud siren.

## Why I built this

Shutter break-ins usually happen at night, often during a power cut, and most small shops have no alarm at all. Commercial systems need wiring, a control panel and usually a monthly fee. I wanted something that screws onto an existing shutter in under an hour and runs for weeks on one 18650 cell.

## What it does

- **Shutter lifted:** a floor contact under the bottom slat opens, and the siren goes off within a fraction of a second.
- **Lock attacked:** an accelerometer picks up hammering or sawing before the shutter even moves.
- **Box opened:** a tamper switch under the lid triggers the alarm.
- **Power cut:** the board always runs from the cell, so nothing changes when mains goes off. USB-C only charges it.
- **Keyfob:** ARM, DISARM and PANIC buttons, received by a plug-in RX480E module.

## Try the dashboard

![The dashboard in its alarm state, with the shutter lifted and the siren sounding](images/dashboard.jpg)

[`web/`](web/) is a single page with no dependencies. The demo lets you arm the alarm from a keyfob and try a break-in. Once firmware follows the [serial protocol](docs/interface-protocol.md), the same page reads a real board over USB in Chrome or Edge.

```
python -m http.server 8000 --directory web
```

Then open <http://localhost:8000>.

## What has been checked

Nothing has been measured on hardware yet. A script compares the BOM, placement file, netlist, Gerbers, enclosure and the figures in these docs, and all 32 checks pass:

```
python verification/verify.py
node --test web/core.test.js
```

It does not replace KiCad's ERC and DRC. The [design review](verification/REPORT.md) lists what is still open. Read its first finding before fitting a cell, because the board has no protection against a reversed one. [Metrics](docs/metrics.md) has the targets and how each will be measured.

## How it works

![Block diagram](images/block-diagram.png)

| Block | Parts | Job |
|---|---|---|
| Power entry | USB-C, 1.1 A polyfuse, SMF5.0A TVS, USBLC6 | 5 V in, protected against shorts, spikes and static |
| Charger | TP4056 | CC/CV lithium charging at 500 mA, pauses outside 0–46 °C |
| Cell protection | DW01A + FS8205A | Cuts off on over-charge, deep discharge and short circuit |
| 3.3 V supply | ME6211 LDO | Steady 3.3 V from a 3.0–4.2 V cell |
| Brain | ESP32-S3-WROOM-1 | Sleeps, wakes on any input, decides what to do |
| Sensors | Floor contact, LIS3DH accelerometer, lid switch | Shutter lifted / lock attacked / box opened |
| Radio | RX480E 433 MHz receiver | Keyfob ARM, DISARM, PANIC |
| Siren driver | MT3608 boost (11.4 V) + AO3400 low-side switch | Drives a 12 V siren from a single cell |

There's a longer write-up of every block in [docs/how-it-works.md](docs/how-it-works.md), including why each resistor and capacitor has the value it does.

## Installation

![Installation](images/installation.png)

Everything goes on the inside of the shutter, so you can't get at the box or the siren wiring without opening the shutter first, and opening it sets the alarm off.

## Hardware

| | |
|---|---|
| Board | 90 × 56 mm, 2 layers, 1.6 mm FR4 |
| Design rules | 0.15 mm track / 0.15 mm clearance, 0.6/0.3 mm vias (JLCPCB standard) |
| Power | USB-C 5 V, one 18650 cell (on-board holder) |
| Standby current | about 5.4 mA, roughly 19 days on a 2500 mAh cell (estimated) |
| Siren output | 11.4 V, sized for sirens up to about 300 mA |
| Tools | KiCad 10 |

| Top | Bottom |
|---|---|
| ![top](images/pcb-3d-top.png) | ![bottom](images/pcb-3d-bottom.png) |
| ![top copper](images/pcb-layout-top.png) | ![bottom copper](images/pcb-layout-bottom.png) |

The bottom layer is almost entirely ground. There's no copper under the ESP32's antenna on either layer.

### Enclosure

![Enclosure](images/enclosure.png)

A 3D-printed box with a screw-down lid. A post on the lid holds the tamper switch closed, so lifting the lid trips the alarm. STL files and notes are in [enclosure/](enclosure/).

## Repository layout

```
hardware/
  kicad/            KiCad 10 project (schematic, PCB, custom footprints, design rules)
  fabrication/      Gerbers, BOM and placement file for JLCPCB
  schematic.pdf     Full schematic, 7 pages
enclosure/          Printable base + lid (STL) and the parametric source
docs/               How it works, build and test, metrics, serial protocol
verification/       Automated checks and the design review
web/                USB dashboard and demo
images/             Renders and diagrams used in these docs
```

## Building one

See [docs/build-and-test.md](docs/build-and-test.md). In short: order the board assembled from the files in `hardware/fabrication/`, hand-solder the four through-hole parts, print the enclosure, and go through the bring-up checks before fitting a cell.

## Status

- **Rev A.** The design passes ERC and DRC, and the PCB matches the schematic. **It has not been fabricated or tested yet**, so treat it as untested hardware.
- Firmware isn't in this repo yet.
- Known limitation: EV1527 keyfobs send a fixed code, so a code grabber could replay DISARM. That's normal for alarms in this class, but it's the weakest point of the design.

## Team

- [@shashank4521](https://github.com/shashank4521): hardware and embedded
- [@JeyaVardhan-L](https://github.com/JeyaVardhan-L): verification, metrics, interface and presentation

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT, see [LICENSE](LICENSE).
