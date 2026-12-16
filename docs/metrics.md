# Metrics

Nothing here has been measured yet, because no board has been made. "Design"
values come from the schematic. "Target" values are proposals to agree on.
Fill in "Measured" with the date and the instrument used.

## Electrical

| Metric | Design | Target | Measured | How to measure |
|---|---|---|---|---|
| Standby current | 5.45 mA (estimate) | ≤ 6 mA | | Meter in series with the cell, 60 s after arming, USB unplugged |
| Battery life, 2500 mAh | 19 days (100 % of rating) | ≥ 14 days | | Capacity × 0.8 ÷ measured standby gives about 15 days |
| Charge current | 500 mA | 450–550 mA | | Meter in series with the cell at 3.7 V |
| Full-charge voltage | 4.20 V | 4.16–4.24 V | | VBAT to B− when the green LED lights |
| 3V3 rail | 3.3 V | 3.27–3.33 V | | Meter, board idle |
| 3V3 minimum at siren start | unknown | ≥ 3.0 V | | Oscilloscope, cell at 3.3 V |
| Siren rail | 11.4 V | 11.1–11.7 V | | V_SIREN with a 300 mA load |
| Siren current limit | 300 mA | holds 11 V at 300 mA | | Electronic load |

## Behaviour (needs firmware)

| Metric | Target | Measured | How to measure |
|---|---|---|---|
| Shutter lift to siren | ≤ 300 ms | | Scope: REED and V_SIREN |
| Hammer on lock detected | ≥ 9 of 10 | | 10 strikes on the installed shutter |
| False alarms | 0 in 7 days | | Armed on a real shutter, log every trigger |
| Keyfob range, shutter closed | ≥ 10 m | | Walk away until ARM fails, 3 runs |
| Tamper on lid open | 10 of 10 | | Open the lid while armed |

## Budget breakdown

| Load | Current | Share |
|---|---|---|
| RX480E receiver (assumed, check the module) | 5.00 mA | 92 % |
| Floor-contact pull-up, shutter closed | 0.30 mA | 6 % |
| LDO, divider, ESP32 sleep, LIS3DH, DW01A, tamper | 0.12 mA | 2 % |

The receiver decides battery life. Measure it first.
