# BougeRV BJ2440N: data point notes

Working notes for the BougeRV BJ2440N 40 A MPPT controller (Tuya BLE, category
`MPPT`, product `ma9qcjcn`). Readings are from one controller on 2026-12-31 with
no solar panel connected and nothing on the load output. These are not official.

Confidence: **Matched** = the reading agreed with the Smart Life app.
**Strong** or **Likely** = inferred from neighbouring data points or similar
controllers. **Unknown** = not identified. Do not write to any data point based
on this table alone.

## Tuya data points

| DP | Reading | Meaning | Confidence |
|---|---|---|---|
| 1 | "0" | Possibly charging stage | Unknown |
| 3 | 1310 | Load voltage, /100 V | Strong |
| 4 | 0 | Load current, scale unknown | Likely |
| 5 | 0 | Load power, scale unknown | Likely |
| 6 | true | Load output on/off | Likely |
| 7 | 15 | Possibly faults or load mode | Unknown |
| 8 | "1" | | Unknown |
| 9 | 200 | Running days | Matched |
| 10 | 0 | Total energy, scale unknown | Likely |
| 101 | 0 | Solar voltage, probably /100 V | Likely |
| 102 | 0 | Solar current, scale unknown | Likely |
| 103 | 0 | Solar power, scale unknown | Likely |
| 105 | 1310 | Battery voltage, /100 V | Strong |
| 106 | 0 | Battery current, scale unknown | Likely |
| 107 | 0 | Battery power, scale unknown | Likely |
| 108 | 25 | Battery temperature, °C (may be a default with no probe) | Matched |
| 109 | 19 | Controller temperature, °C | Matched |
| 110 | true | On/off setting (app shows charging switch and expert mode on) | Unknown |
| 111 | "4" | Battery type (4 = lithium) | Likely |
| 112 | true | On/off setting, see 110 | Unknown |
| 113 | text, 188 characters | Possibly packed history | Unknown |
| 114 | true | On/off setting, see 110 | Unknown |
| 115 | 144 | 14.4 V setting; boost voltage is one of 115, 118, 120 | Unknown |
| 116 | 120 | | Unknown |
| 117 | 132 | Boost reconnect voltage, /10 V | Matched |
| 118 | 144 | See 115 | Unknown |
| 119 | false | | Unknown |
| 120 | 144 | See 115 | Unknown |
| 121 | 0 | | Unknown |
| 122 | 0 | | Unknown |
| 123 | 164 | Overvoltage disconnect voltage, /10 V | Matched |
| 124 | 111 | Over-discharge voltage, /10 V | Matched |
| 125 | 126 | Over-discharge restoring voltage, /10 V | Matched |
| 126 | 5 | Over-discharge delay, s (138 has the same reading) | Likely |
| 127 | 120 | Under-voltage alarm voltage, /10 V (116 has the same reading) | Likely |
| 129 | 75 | Possibly a temperature limit | Unknown |
| 130 | -35 | Possibly a temperature limit | Unknown |
| 131 | 75 | Possibly a temperature limit | Unknown |
| 132 | -35 | Possibly a temperature limit | Unknown |
| 133 | false | Low temperature charging protection | Likely |
| 134 | 0 | Charging protection temperature, °C | Likely |
| 135 | 2 | Charging recovery temperature, °C | Likely |
| 136 | 40 | Charging current limit, A | Matched |
| 137 | 60 | Light control delay, s | Matched |
| 138 | 5 | Light control voltage, V | Likely |
| 139 | "1" | | Unknown |
| 141 | text, 8 characters | Possibly packed daily values | Unknown |
| 142 | text, 8 characters | Possibly packed daily values | Unknown |
| 143 | text, 8 characters | Possibly packed daily values | Unknown |
| 144 | text, 8 characters | Possibly packed daily values | Unknown |
| 145 | empty text | | Unknown |
| 146 | text, 32 characters | | Unknown |
| 147 | false | | Unknown |
| 148 | false | | Unknown |
| 151 | 95 | Battery level, % (a rough estimate that rises with charging voltage) | Matched |
| 152 | 91 | Full charges | Matched |
| 153 | 2 | Over-discharges | Matched |
| 154 | 0 | | Unknown |
| 155 | "0" | | Unknown |
| 156 | 7 | | Unknown |

The contents of longer text values were not captured, as they may hold identifiers.

## Behaviour

- Values are sent only when they change. A status request is acknowledged but
  does not return the full list.
- One Bluetooth connection at a time: the app and Home Assistant block each other.

## RS485 registers for comparison

From [gqwill69/bougerv](https://github.com/gqwill69/bougerv), written for the
BJ2460N and not yet tested on a BJ2440N. Modbus, 9600 8N1, address 1.

| Register | Value | Scale | Likely DP |
|---|---|---|---|
| 0x0100 | Battery level | % | 151 |
| 0x0101 | Battery voltage | 0.1 V | 105 |
| 0x0102 | Charging current | 0.01 A | 106 |
| 0x0103 | Controller / battery temperature (high / low byte) | °C | 109 / 108 |
| 0x0104 | Load voltage | 0.1 V | 3 |
| 0x0105 | Load current | 0.01 A | 4 |
| 0x0106 | Load power | W | 5 |
| 0x0107 | Solar voltage | 0.1 V | 101 |
| 0x0108 | Solar current | 0.01 A | 102 |
| 0x0109 | Charging power | W | 103 or 107 |
| 0x010B, 0x010C | Today's lowest and highest battery voltage | 0.1 V | not found |
| 0x010D, 0x010E | Today's peak charge and discharge current | 0.01 A | not found |
| 0x010F, 0x0110 | Today's peak charge and discharge power | W | not found |
| 0x0111, 0x0112 | Today's charge and discharge | Ah | not found |
| 0x0113, 0x0114 | Today's energy generated and used | 0.001 kWh | not found |
| 0x0115 | Running days | days | 9 |
| 0x0118-0x0119 | Total charge | Ah | not found |
| 0x011C-0x011D | Total energy generated | 0.001 kWh | possibly 10 |
| 0x0120 | Load on/off (top bit) and charging stage (low byte) | | 6, possibly 1 |
| 0x0121-0x0122 | Faults | bits | possibly 7 |

## Still to check

1. With a panel live: do 101 to 103 change, and does volts x amps = watts?
2. With the load output off: does 3 drop to zero while 105 stays the same?
3. Compare RS485 and Tuya readings taken at the same moment.
