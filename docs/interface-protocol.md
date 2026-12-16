# USB serial protocol (draft, version 1)

The contract between the firmware and the [dashboard](../web/). Status:
**proposal**, to be agreed before the firmware is written.

- ESP32-S3 native USB (CDC), 115200 baud.
- One JSON object per line, ending in `\n`.
- Lines that don't start with `{` are ignored, so debug prints are safe.
- The dashboard only reads. It cannot arm, disarm or sound the siren.

## Messages

```json
{"type":"hello","proto":1,"fw":"0.1.0"}
{"type":"status","t":5000,"state":"armed","vbat":3.91,"reed":0,"tamper":0,"acc":0,"siren":0}
{"type":"event","t":7420,"event":"shutter_open"}
```

| Field | Meaning |
|---|---|
| `t` | Milliseconds since boot |
| `state` | `disarmed`, `armed` or `alarm` |
| `vbat` | Cell voltage in volts (ADC reading × 2) |
| `reed`, `tamper`, `acc` | 1 when the input is active (pin high) |
| `siren` | 1 while SIREN_EN is high |
| `event` | `arm`, `disarm`, `panic`, `shutter_open`, `impact`, `tamper`, `siren_on`, `siren_off` |

Send `status` once a second and `event` as it happens.

**Note for firmware:** deep sleep drops the USB port. Stay awake while a USB
host is connected, or the dashboard will disconnect.

## Pin map (read from the PCB netlist)

| Signal | GPIO | Direction | Notes |
|---|---|---|---|
| BAT_SENSE | IO1 | ADC1 in | Half of VBAT |
| ACC_INT1 | IO4 | in, wake | LIS3DH INT1, active high |
| REED | IO5 | in, wake | High = shutter lifted or cable cut |
| TAMPER | IO6 | in, wake | High = lid open |
| I2C_SDA / SCL | IO8 / IO9 | I2C | LIS3DH at 0x18 |
| SIREN_EN | IO10 | out | High = boost and siren on |
| RF_ARM | IO11 | in, wake | High while held |
| RF_DISARM | IO12 | in, wake | High while held |
| RF_PANIC | IO13 | in, wake | High while held |
| LED3 | IO21 | out | High = on |
