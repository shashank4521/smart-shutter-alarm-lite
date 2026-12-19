# Enclosure

| File | |
|---|---|
| `shutter_alarm_base.stl` | Base, print as is (floor on the bed) |
| `shutter_alarm_lid.stl` | Lid, already flipped (outer face down, tamper post up) |
| `shutter_alarm_enclosure.kcad.ts` | Parametric source (kernelCAD). All dimensions are at the top of the file |

**Size:** 109 × 75 × 32 mm plus a 2.5 mm lid, 121.5 mm wide with the mounting ears (the body between the screw columns is 97 × 63 mm). There's 23 mm of clear height above the PCB, enough for the 18650 and the upright RX480E.

**Openings:**
- **Front:** USB-C cut-out sized for a normal cable plug.
- **Left:** 7 mm hole beside J3 for the siren cable.
- **Right:** 6 mm hole beside J5 for the floor contact.
- **Lid:** a hole over LED3 and a slot over LED1/LED2, for 3 mm light pipes.

**Print:** PETG or ABS, not PLA, since the box can get hot in summer. 0.2 mm layers, 3 walls, 25 % infill, no supports. It has to be plastic so the radios work.

**Hardware:**
- 4 × M3 heat-set inserts in the PCB standoffs, with 4 × M3×6 screws.
- 4 × M3×12 self-tapping screws for the lid.
- 2 × 4 mm screws for the wall ears.
- Two rubber grommets for the cable holes.
