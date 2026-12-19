# Building and testing

## 1. Order the PCB

Everything JLCPCB needs is in [`hardware/fabrication/`](../hardware/fabrication/):

- `smart_shutter_GERBERS.zip`: 2 layers, 1.6 mm, HASL lead-free, any colour
- `smart_shutter_BOM_JLCPCB.csv`: 69 parts, all with LCSC numbers
- `smart_shutter_CPL_JLCPCB.csv`: positions and rotations

Choose Economic assembly, top side only. **Check the placement preview before paying.** Rotation offsets are already applied for the SOT-23 parts and the TP4056, but every polarised part should still be checked:

| Part | Should be |
|---|---|
| U1 TP4056 | pin 1 bottom-right (chip is rotated 180°) |
| U4 ESP32 | antenna at the bottom board edge |
| U5 LIS3DH | pin 1 top-left |
| D1, D3 | cathode band at the top |
| D2 | cathode band on the right |
| LED1, LED2 / LED3 | cathode left / right |
| BT1 | + end on the right |
| Q3 (new in Rev A) | pin 1 bottom-left, single drain pin at the top |

You can leave BT1 (battery holder) off the BOM and solder it by hand to save an extended-part fee.

## 2. Parts to buy locally

| Part | Notes |
|---|---|
| J3 | 2-pin screw terminal, 5.0 mm pitch (siren) |
| J5 | 2-pin header (floor contact) |
| J6 | 1×7 female header, 2.54 mm (receiver) |
| SW3 | Reed switch, optional (has its own input, IO7) |
| TH1 | 10 k NTC bead, leaded (MF52, B3950 or B3435). Solder with long legs and bend the bead onto the cell; kapton tape holds it |
| RX480E-4 + EV1527 keyfob | **Check the module's pin order against J6 before plugging in** |
| 18650 cell | A genuine one, 2500–3000 mAh |
| 12 V siren | 300 mA or less |
| Floor contact + magnet | Shutter/garage type |
| USB-C 5 V adapter | Any phone charger |

## 3. Bring-up

Do this in order, before fitting the cell, and stop at the first wrong reading.

> **The board has no reverse-polarity protection.** Check the cell's + end against the mark every time. Fit J5 **or** SW3, not both: in parallel, either one can hold the input closed. If 3V3 reads 0 V after first inserting the cell, plug in USB once to wake the protection chip.

| # | Setup | Measure | Expect |
|---|---|---|---|
| 1 | No power | CC1 → GND, CC2 → GND | 5.1 kΩ each |
| 2 | No power | VBUS_F → GND, VBAT → GND | not a short |
| 3 | Bench supply 3.7 V, 200 mA limit, on VBAT / B− | supply current; 3V3 net | tens of mA; 3.27–3.33 V |
| 4 | Same | BAT_SENSE | half of VBAT |
| 5 | Real cell + USB | red LED, then green | VBAT–B− 4.16–4.24 V when full |
| 6 | Flash firmware over USB | LED3 | blinks |
| 7 | I2C read | LIS3DH WHO_AM_I | 0x33 |
| 8 | Floor contact, on-board reed, lid, keyfob | IO5, IO7, IO6, IO11–13 | change state, each on its own pin |
| 9 | SIREN_EN high, siren connected | V_SIREN | about 11.4 V, siren on, silent when low |
| 10 | Bench supply 3.7 V, 200 mA limit, on the **holder pads** (+ and −) | VBAT to GND | within ~20 mV of the supply: Q3 is on |
| 11 | Same, but supply leads **swapped** on the holder pads | supply current; 3V3 | under 1 mA; 0 V. This proves the reverse-cell protection without risking a real cell |

Don't test the short-circuit protection with a real 18650. Use a current-limited bench supply.

If 3V3 reads 0 V the first time a real cell goes in, the DW01A has probably latched in protection, which is common. Plug in USB once to release it.

If neither charge LED lights with USB and a cell fitted, check TH1: with it missing or broken, the charger treats the cell as too cold and won't charge.

## 4. Enclosure

See [`enclosure/`](../enclosure/). Print the lid first and check that the post clicks the tamper switch when the lid is screwed down and releases it when you lift the lid.
