# Changelog

## Rev A (not yet fabricated)

Changes after the design review, before the first order:

- Reverse-cell protection: Q3 (AO3400A) in the minus lead, gate on VBAT.
- The on-board reed SW3 moves to its own input (IO7, REED_BOARD) with R42 and C26. It no longer sits in parallel with the floor contact J5.
- TH1 is now a leaded NTC bead that touches the cell (it used to be an 0603 part on the board).
- Lid tamper post presses SW4 by 0.4 mm instead of 0.2 mm (one print layer was too little margin).
- Docs: bring-up steps for Q3, the DW01A first-insertion latch and a missing TH1; L1 current rating clarified.
- Fabrication files, schematic PDF and renders regenerated.

## First version

- KiCad project, fabrication files, enclosure and docs.
