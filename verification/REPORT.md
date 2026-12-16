# Rev A design review

Scope: the files in this repository, reviewed before any board was made.
Automated results are in [RESULTS.md](RESULTS.md).

## Summary

The files agree with each other: BOM, placement file, netlist, Gerber outline
and enclosure holes all match, and the figures quoted in the docs follow from the
resistor values on the board. The review found one high-priority risk and four
medium ones worth a decision before ordering.

## Findings

| # | Severity | Finding | Suggested action |
|---|---|---|---|
| 1 | High | **No reverse-polarity protection for the 18650.** BT1 goes straight to VBAT and B−, and the cell is fitted by hand. DW01A + FS8205A do not protect against a reversed cell, so inserting it backwards is likely to destroy parts or heat the cell. | Rev B: add a series P-MOSFET. Rev A: check the + mark on the board and the box before every insertion. |
| 2 | Medium | **SW3 can hide the floor contact.** SW3 (optional reed) connects REED to GND, in parallel with J5. If both are fitted, REED stays low while *either* is closed, so lifting the shutter may not trigger if the reed is still closed. | Document "fit J5 **or** SW3, not both", or give SW3 its own GPIO in Rev B. |
| 3 | Medium | **TH1 does not measure the cell.** It sits on the board at (72, 29) mm, outside the battery holder. The charger's 0–46 °C window therefore follows board and air temperature. | Move TH1 under the cell or use a leaded NTC touching it. At least say so in the docs. |
| 4 | Medium | **Possible reset when the siren starts on a low cell.** The boost draws up to about 1.5 A from a 3.0 V cell. Sag across the cell, holder and protection FETs comes straight out of the LDO's headroom. | Measure 3V3 at siren start with the cell at 3.3 V. Firmware could stop using the siren below a set voltage. |
| 5 | Medium | **Tamper post preload is only 0.2 mm.** That is one print layer on a 21.7 mm post, so print tolerance or a warped lid can leave SW4 open (constant alarm). | Test-fit before wiring. Consider 0.4 mm preload, or a flexing tip. |
| 6 | Low | A short across the siren cable pulls current through L1 and D2 until DW01A trips, which powers off the whole board. The cable is inside the shutter, so an attacker has to get in first. | Rev B: fuse the siren output. |
| 7 | Low | DW01A boards often stay in protection after the first cell insertion until a charger is applied. | Add to bring-up: if 3V3 reads 0 V, plug in USB once. |
| 8 | Low | BOM calls L1 "10uH 2.1A", [how-it-works](../docs/how-it-works.md) says it saturates at 2.9 A. These may be the RMS and saturation ratings. | Confirm against the datasheet and state both. |
| 9 | Low | The enclosure is 109 × 75 mm including the screw columns (121.5 mm with ears). The enclosure README says 97 × 63 mm, which is the body without columns. | Quote the outer size. |

Already named by the author and still open: fixed-code EV1527 keyfobs can be
replayed, and the RX480E pin order must be checked against J6.

## How pinouts were checked

Pin-to-net connections for U1, U2, U3, U4, U5, U7, U9, Q1, Q2, the diodes and
LEDs were compared with each part's standard pinout from reviewer knowledge.
The datasheet PDFs were not opened.

## Not checked

- KiCad **ERC and DRC** were not re-run. The author reports they pass.
- Schematic-to-PCB parity, footprint land patterns, trace current capacity,
  return paths and RF performance.
- LCSC stock, and whether each LCSC number is the part named.
- Anything that needs a real board. See [metrics](../docs/metrics.md).
