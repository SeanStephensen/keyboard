# Lim Rev A: electronics plan (draft, 2026-12-22)

This plan doesn't depend on the key layout. The paper test only moves footprints. Parts and costs are in `bom/K1-revA.csv`.

## Blocks per half
| Block | Left half | Right half | Requirement |
|---|---|---|---|
| Controller | Raspberry Pi Pico (RP2040), plug-in on headers | same | R-22, R-32, R-65 |
| Key matrix | 28 keys: 6 columns × 5 rows (4 rows + thumb row), one diode per key | 28 keys, same | R-02, R-60 (hot-swap sockets) |
| Pointing stick | holykeebs SK8707 module, PS/2 on 2 GPIO, 5 V | same | R-10, R-42 |
| Screen | 2.7 in Sharp memory LCD LS027B7DH01A, unlit, SPI | none | R-12 |
| Edge light (later) | footprints for 2 side-emitting LEDs on 1 PWM pin via a transistor, left unfitted | none | R-12, R-63 |
| Knob | none | EC11-class encoder: A and B on 2 GPIO, push in the matrix | R-14 |
| Lights | mute LED (SK6812MINI-E) on the mute key | none | R-17 |
| Haptics | none | DRV2605L footprint, I²C, fitted only if budget allows | R-40 |
| USB-C to computer | yes (either half can be the host side) | yes | R-20, R-25 |
| Link to the other half | USB-C socket, full-duplex serial | same | R-61 |

## Pin budget (Pico: 26 usable GPIO)
- Left half: matrix 11, stick 2, screen 3 (SCK, MOSI, CS; DISP tied high; EXTCOMIN toggled in software), edge light 1 (unfitted), mute LED 1, link 2. **20 of 26**, with 6 spare.
- Right half: matrix 11, stick 2, encoder 2, haptic I²C 2, link 2. **19 of 26**, with 7 spare.
- Why a Pico and not a Pro Micro-size board: those have only about 18 to 20 GPIO, so the left half would have no spare pins. The Pico costs about the same (about CAD 7), is stocked in Canada (PiShop.ca, DigiKey.ca), is supported by QMK, and fits under the keys.

## Link between halves (R-61: standard cable, safe to unplug while powered)
- Use **USB-C sockets with an ordinary USB-C cable**, carrying 5 V, ground and two serial lines (QMK full-duplex serial on the RP2040's PIO). TRRS is out, because a TRRS plug shorts its contacts while you insert or remove it.
- Protection: a polyfuse on 5 V, and a 5.1 kΩ resistor on CC pulled down only on the host port, so a computer plugged into a link port by mistake sees nothing to power. The link port is labelled on the case.

## Power (R-63: under 100 mA)
- Estimate, typing with the light on: 2 × Pico about 25 mA each, 2 sticks about 3 mA each, screen under 0.1 mA, edge light 0 mA (unfitted, 10 mA if fitted), LED about 5 mA. **About 70 mA.** Haptic pulses are short (about 100 mA for 20 ms). This gets measured with a USB meter at TRR.

## Firmware fit (R-22, R-29)
- QMK on RP2040: split keyboard over serial, PS/2 mouse driver for each stick (the left stick's motion is turned into scrolling, R-18), encoder, the optional auto mouse layer, and Vial for live remapping from a browser.
- The memory LCD needs a QMK Quantum Painter driver. A Sharp memory LCD driver isn't in QMK's mainline drivers as far as we know, so that driver is the biggest firmware risk. Fallbacks are a small custom driver (the protocol is simple SPI) or porting the ZMK nice!view code.

## January order risks
1. **PCB order by about 20 January** (Chinese New Year, 5 to 13 Feb). The PCB only needs the paper-test answers (stagger direction, stick spots, clicks), so the paper test has to happen in the first week of January.
2. **holykeebs lead time**: order the two stick modules first, as risk-reduction parts. Their shipping from the US takes 1 to 3 weeks.
3. **Switch sampler**: needed to pick the silent Choc v2 variant (R-90). Order with the sticks.
