# Lim: a light under each key

Decided 2026-12-31 ([decisions.md](decisions.md)). One SK6812 MINI-E under each of the 56 keys, soldered by hand.

## Can it be soldered with a hobby setup?
**Yes**, with a temperature-controlled iron. It's slow and repetitive more than difficult. An iron without temperature control isn't suitable, because the lights fail when they get too hot.

| | |
|---|---|
| Joints | 4 per light, 224 in all |
| Joint size | Pads 0.82 × 1.6 mm, 1.5 mm from centre to centre ([ebastler footprint](https://github.com/ebastler/kicad-keyboard-parts.pretty/blob/master/MX_SK6812MINI-E_REV.kicad_mod)). Smaller than a normal through-hole joint. The light has flat legs, so every joint can be seen and reached |
| Iron | 220 to 280 °C at the tip ([Keyball guide](https://github.com/Yowkees/keyball/blob/main/keyball44/doc/rev1/buildguide_en.md)), small chisel tip of about 1.5 to 2 mm |
| Solder | Thin leaded or other low-melting solder (0.5 to 0.6 mm) and flux. Common lead-free solder needs a hotter tip, which is the main way to kill a light |
| Also needed | Tweezers, solder wick, flush cutters, a multimeter, good light or a magnifier |

## Order of work
1. Solder the sockets and diodes.
2. Solder the lights from the underside **before the pointing sticks and controllers go in**. The sticks sit under the lights of E, R, U and I, and the right controller under the light of 6.
3. Match the cut corner of each light to the mark on the board. Tin one pad, tack one leg, check the light sits flat in its hole.
4. Solder one leg per light, then move to the next, about ten lights at a time, so each one cools between joints.
5. Test after every ten or so with a controller on short wires. The lights are a chain, so the first dark one shows where the fault is: that light or the one before it.

## Replacing a bad light
1. Reflow the first dark light, then the one before it.
2. If it stays dark, cut its four legs with flush cutters, lift it out, clean the pads with wick and flux, and fit a new one. No hot air needed. The switch above plugs out first.
3. For E, R, U, I and 6, the stick or controller has to come out first.

Six packs of ten give 4 spares. A few more are worth having for practice.

## What the board and case need
- Light centre 4.7 mm from the key centre, on the side opposite the socket: towards the typist on the main keys, away from the typist on the thumb keys.
- Board hole about 3.4 × 3.0 mm. Keep 7.2 × 3.4 mm around it clear on the underside for pads. All 56 are clear in the 3D model (2026-12-31); copper traces aren't drawn yet.
- One bypass jumper per light, so a missing light doesn't stop the chain.
- Right half: one more controller pin and a level shifter (3.3 V to 5 V). Left half: the chain continues from the seven hidden lights.
- A switch for the lights' 5 V, because they draw about 1 to 2 mA each even when dark.
- Firmware limits the brightness, so the keyboard stays under 300 mA.
- Test pads on the chain about every ten lights.

## Caps
White, with tops of 0.8 to 1.0 mm where the shape allows. A test print over a real light comes before the full set.

The light is off centre and the switch stem is in the middle, so a plain cap would glow from one edge, not evenly (light model of one cap, 2026-12-31: about 40 to 1 from the near to the far side; an estimate until a cap is printed). The chosen pattern is a short line over the light, or a hidden Shift character on the number keys and minus.

- Level line on the main keys: 7.0 x 1.1 mm, rounded ends, centred 5.5 mm from the key centre towards the typist. R and I: 5.0 mm long, centred 1.5 mm to the right.
- Thumb keys: 6.3 x 1.1 mm at 30 degrees, parallel to the upper inner edge, centred 4.3 mm from the key centre away from the typist and 0.9 mm towards the inner edge. About 0.35 mm clear of the nearest dip.
- Print face down: about 0.5 mm of white skin, one thin light grey layer (about 0.2 mm) with the line or character left open and mirrored, then white. Two filament changes per plate.
- Keep the grey about 1 mm in from the cap edge, and stop it before the F and J folds and the thumb dips, or it shows on the slope.
- Four thumb caps have a dip close to the light (left: both lower keys; right: both lower keys). They need a second grey patch deeper down, under the dip. Keep that patch out of the small corner over the switch, 8.4 to 9.3 mm from the key centre along the dip, where the top is down to 0.73 mm and too thin for it. Checked by sums against 3D review model 5, not modelled; every other grey layer fits.
- Openings of about 0.8 mm suit a 0.4 mm nozzle. Simplify @, % and & at this size.
- The grey must match the white closely enough to stay hidden with the light off. Only a test cap can settle that.
