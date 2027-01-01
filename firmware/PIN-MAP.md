# Lim firmware: pin map and plan (draft, paused 2027-01-01)

Nothing is compiled yet. The pin map is checked on paper only, so don't draw the board from it.

## Finding
The Adafruit KB2040 has 18 GPIO on its header pins. GP12 and GP13 only come out on its STEMMA QT plug ([Adafruit](https://learn.adafruit.com/adafruit-kb2040)). The earlier plan needs 20 on the left half and 19 on the right.

## Proposed fix, no added part
- Link between the halves on one data wire (QMK half-duplex serial). Saves one pin per half.
- On the left, the screen's clock and data share two matrix column pins. Saves two.

| Job | Left | Right |
|---|---|---|
| Light data | GP0 | GP0 |
| Link | GP1 | GP1 |
| Stick data, clock (must be neighbours) | GP2, GP3 | GP2, GP3 |
| Matrix rows 1 to 5 (row 5 is the thumbs) | GP4 to GP8 | GP4 to GP8 |
| Matrix columns 1 to 6 | GP9, 10, 18, 19, 20, 26 | same |
| Screen clock, data (shared with columns 3 and 4) | GP18, GP19 | none |
| Screen select | GP27 | none |
| Knob A, B | none | GP27, GP28 |
| Light power switch | GP29 | GP29 |
| Free on the headers | GP28 | none |

Mute and the knob's push are matrix keys on the right thumb row, so that matrix is full: 30 of 30. The STEMMA QT plug (GP12, GP13) stays free on both halves and could be the spare connector, if it can be reached.

## Checked in documents
- The computer socket can use the D+ and D- pads beside the KB2040's own USB-C.
- The stick's datasheet (SK8707-01) lists 3.05 to 5.25 V, so it may run at 3.3 V with no level shifter. The holykeebs adapter board's own wiring isn't known.
- The screen's datasheet (LS013B7DH03) gives a 1.1 MHz maximum clock. It doesn't say the clock and data are ignored while the screen isn't selected, so the sharing needs a bench test. GP28 is free if it fails, but the screen would need one more pin than that.
- QMK's stick, link and light drivers can share the controller if the stick uses PIO1 and the other two PIO0 (from reading the code).

## Next step
1. Write the keyboard for vial-qmk at commit `dd43959ae5c08d8a28d38a1acf7b04e86b14a344`. Toolchain: `gcc-arm-none-eabi`, `libnewlib-arm-none-eabi`, and the `qmk` Python package.
2. Custom parts needed: a stick driver for both halves (left one scrolls), a screen driver (QMK has none for this screen), and key light colours per layer sent to the right half.
3. Compile, check memory, then try the build in the `rp2040js` emulator before sending the final pin map for the board.
4. List what only hardware can prove.

QMK is GPL-2.0. The licence is still the owner's decision, so no licence file is added here.
