# How it works

This goes through the board one block at a time, in the order the power flows. Reference designators (R14, C10 …) match the schematic in [`hardware/schematic.pdf`](../hardware/schematic.pdf).

## 1. Power entry

USB-C gives 0 V until the charger sees a 5.1 kΩ resistor from each CC pin to ground (**R1, R2**). That's how a device says "I want power". Without them a C-to-C charger does nothing. Old A-to-C cables have the resistor built in, which hides the mistake.

- **F1**, a 1.1 A polyfuse, comes first. It trips at about 2.2 A and resets once it cools.
- **D1**, an SMF5.0A TVS diode, is invisible at 5 V and starts conducting around 6.4 V to clamp spikes. It sits after the fuse, so a long overvoltage trips F1 rather than burning D1.
- **U7**, a USBLC6, protects D+ and D− from static. The data lines go straight through it (pin 1 to 6, pin 3 to 4).

## 2. Charging

![Charge curve](../images/charge-curve.png)

**U1** (TP4056) is a linear CC/CV charger. It holds a constant current until the cell reaches 4.20 V, then a constant voltage while the current falls. It stops at one tenth of the set current.

- **R3 = 2.4 kΩ** sets the current: 1200 / 2.4 = 500 mA. I didn't go to 1 A because a linear charger burns (5 V − Vcell) × I as heat. That's already 1 W with a flat cell at 500 mA.
- **R6, R7, TH1** form a temperature divider on the TEMP pin. TP4056 only charges while TEMP is between 45 % and 80 % of VCC. With a 10 k NTC, that window works out to about 4 °C to 43 °C for B = 3950, or 1 °C to 45 °C for B = 3435. R7 pulls the cold limit down by a few degrees.
- **TH1 has to touch the cell** to be any use. In Rev A it's a leaded NTC bead (MF52 type) on two holes right beside the holder, soldered with long legs and bent so the bead lies on the cell. The first version used an 0603 NTC that sat on the board, so it measured the air, not the cell. If TH1 is left off, TEMP sits above 80 % and the charger refuses to charge, which is the safe way to fail.
- **C1, C2** (10 µF) are the input reservoir and the output stability capacitor.
- **LED1, LED2** (red = charging, green = full) hang from 5 V through 1 kΩ, because CHRG and STDBY are open-drain outputs that can only pull low. That gives about 3 mA each.
- The pad under U1 is soldered to ground copper with thermal vias. It's the chip's main way to get rid of heat.

## 3. Cell protection

**U2** (DW01A) watches the cell and drives **Q1** (FS8205A, two MOSFETs back to back) in the cell's minus lead.

| Fault | Trips at |
|---|---|
| Over-charge | 4.30 V |
| Over-discharge | 2.40 V |
| Over-current | ~3 A (0.15 V across Q1) |
| Short | 1.35 V across Q1, within microseconds |

- Q1 needs two MOSFETs because each one has a body diode. A single MOSFET can only block current in one direction, and two back to back can block both.
- The cell minus is the net **B−**, not GND. Q1 sits between them. If the holder's minus went straight to GND, the protection would be bypassed and no checker would complain.
- **R8 (100 Ω) + C3 (100 nF)** filter U2's supply, so short dips (the siren starting) don't fool it. C3 goes to B−, U2's own ground.

**Reversed cell (Q3, added in Rev A).** DW01A and Q1 don't help if the 18650 goes in backwards: the cell would sit straight across VBAT and GND the wrong way round, and the body diodes of everything on VBAT would short it. **Q3** (AO3400A, N-MOSFET) sits in the minus lead between the holder's minus contact (BT1_NEG) and B−, with its gate on VBAT.

- Cell in correctly: the gate is a full cell voltage above the source (B−), so Q3 is on. It's about 35 mΩ, roughly 50 mV of drop at the siren's 1.5 A peak.
- Cell in backwards: VBAT is now the cell's minus, the gate is below the source, Q3 stays off and its body diode points the wrong way. Nothing conducts.
- With USB also plugged in and the cell backwards, at most the TP4056's trickle current (about 50 mA) can flow. Nothing overheats, but take the cell out.
- Q3 is on whenever a cell is fitted correctly, so it also passes the charge current in the other direction. A diode would have done the blocking, but it would waste 0.3–0.5 V and stop the cell charging through it.
- U2's ground (and C3) stay on B−, the source side of Q3, not on the holder's minus. With a reversed cell Q3 is off, so B− is cut off from the cell and U2 can't be powered backwards.

## 4. 3.3 V supply

**U3** (ME6211C33) is an LDO. It's quiet, needs no inductor, and only draws about 40 µA itself, which matters on a board that spends its life asleep. **C4** (4.7 µF) at the input and **C5** (10 µF) at the output sit right at the pins. The output capacitor is what keeps an LDO from oscillating.

## 5. Battery measurement

**R10 = R11 = 100 kΩ** halve the cell voltage (4.2 V → 2.1 V) for the ESP32's ADC. They're high-value because the divider is always connected: 21 µA, versus 2.1 mA with 1 kΩ. **C6** (100 nF) holds a little charge for the ADC's sampling capacitor, so the reading doesn't sag through the 50 kΩ source.

## 6. ESP32-S3

- **C8** (22 µF) and **C9** (100 nF) at the 3V3 pin. Wi-Fi bursts pull a few hundred mA for microseconds.
- **R14 (10 k) + C10 (1 µF)** on EN give a 10 ms reset delay at power-up, which is Espressif's recommended value.
- **R15** pulls IO0 high so the chip boots normally, and **SW2** pulls it low for programming mode. **SW1** is reset.
- **R18** (100 k) pulls SIREN_EN *down*. GPIOs float while the chip boots, and the siren must stay quiet during that time.
- Every alarm input sits on IO0–IO21, the RTC pins that can wake the chip from deep sleep, and all of them are active-high. One wake rule ("any of these goes high") covers everything.
- USB is the ESP32's own USB on IO19/IO20, so there's no USB-serial chip.

## 7. Sensors

- **Floor contact (J5):** a long cable along a steel shutter picks up noise, so this input is the most protected one. It has a 10 k pull-up (**R32**), a 1 k series resistor (**R41**) and a 100 nF filter (**C24**).
- **On-board reed (SW3, optional):** has its own input, REED_BOARD on IO7, with a 100 k pull-up (**R42**) and 100 nF (**C26**). In the first version SW3 was wired in parallel with J5 on the same pin. Both contacts are closed while the shutter is shut, so in parallel the input only went high when *both* opened, and a reed still held by its magnet could hide a lifted shutter. On separate pins, firmware sees each one.
- **Tamper (SW4):** the lid post holds it pressed. Lid open means the switch is released, and R33 pulls TAMPER high.
- **Accelerometer (U5, LIS3DH):** connected over I2C at address 0x18 (SA0 to GND), with 4.7 k pull-ups (R16, R17). Firmware sets a vibration threshold, and INT1 wakes the ESP32 when it's crossed.

## 8. Keyfob receiver

The RX480E plugs into **J6**. It decodes EV1527 keyfobs (433.92 MHz on-off keying) and drives D0–D2 high while a button is held. **R38–R40** (100 k) pull those lines down so an unplugged or booting module can't fake a press. **C31/C32** keep its supply clean, because a noisy supply costs range. The antenna is a quarter-wave wire: 3×10⁸ / 433.92 MHz / 4 ≈ **17.3 cm**.

## 9. Siren driver

![Boost converter](../images/boost-converter.png)

**U9** (MT3608) boosts the cell to 11.4 V, and only runs while SIREN_EN is high. **R35/R36** set the output: 0.6 V × (1 + 180/10) = 11.4 V.

For a 300 mA siren at 3.7 V in: duty cycle ≈ 0.69, input current ≈ 1.1 A, inductor ripple ≈ 0.21 A, so the peak is ≈ 1.2 A. **L1** (10 µH, SWPA5040S100MT) is listed as 2.1 A in the BOM. That's the rated (heating) current, and the saturation current is higher; check both on the datasheet. The 1.2 A peak is under either one. **D2** (SS34) is a Schottky for its low drop. **C27/C28** are 22 µF, and C28 is rated 25 V.

![Siren switch](../images/siren-switch.png)

**Q2** (AO3400) switches the siren's minus lead. It's needed because a boost converter that's switched off still passes the cell voltage through L1 and D2, and without Q2 the siren would hum and drain the cell. **R37** (100 Ω) softens the gate edges. **D3** (SS14) catches the siren's inductive kick when Q2 turns off.

## 10. Power budget (estimated)

| | Current |
|---|---|
| RX480E receiver | ~5.0 mA |
| Floor-contact pull-up (shutter closed) | 0.33 mA |
| LDO, divider, ESP32 deep sleep, LIS3DH, DW01A, tamper pull-up | ~0.12 mA |
| **Total** | **~5.45 mA → about 19 days on 2500 mAh** |

The receiver is over 90 % of it. A lower-power receiver, or duty-cycling it, is the obvious next improvement.
