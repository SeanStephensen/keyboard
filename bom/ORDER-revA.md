# Lim Rev A: staged order (2026-12-26)
Owner decisions (2026-12-26): keep the screen and both sticks, limit about CAD 450 landed; no factory assembly, easy through-hole parts. Nothing is ordered until the owner has approved Lim's 3D design review page (owner, 2026-12-28) and places the order. *Stored copy* = cached shop page from the date shown; check stock in the cart.

## Stage 1: first order, once the 3D design review is approved
Doesn't depend on key spacing or the board design.

**DigiKey.ca, on the same order as the alarm clock (free shipping over CAD 100).** Customer Reference = K1 + BOM number.
| Qty | Part | DigiKey PN | CAD each | Stock read |
|---|---|---|---|---|
| 1 | Sharp LS027B7DH01A 2.7 in memory LCD | LS027B7DH01A | 47.00 | 4,087 (2026-12-26) |
| 3 | Raspberry Pi Pico SC0915 (2 + spare) | 2648-SC0915CT-ND | 6.88 | 40,148 (stored copy 2026-10-24) |
| 2 | Bourns PEC11L-4220F-S0015 encoder (1 + spare) | PEC11L-4220F-S0015-ND | 4.96 | 3,077 (2026-12-26) |
| 1 | Adafruit 2305 DRV2605L haptic driver board | 1528-1346-ND | 11.91 | 1,359 (stored copy 2026-10-23) |
| 1 | Adafruit 1201 vibrating mini motor disc | 1528-1177-ND | 2.94 | 2,080 (2026-12-29) |
| 2 | Inolux HV-5RGB60 5 mm diffused RGB LED (notification light, 1 + spare) | 1830-1014-ND | 1.57 | 11,935 (2026-12-29) |
| 100 | onsemi 1N4148 through-hole diode | 1N4148FS-ND | 0.0549 | 345,213 (2026-12-26) |
| 3 | Adafruit 4090 USB-C breakout (2 + spare) | 1528-2873-ND | about 4.30 | 4,433 (UK page) |
```
1,LS027B7DH01A,K1-ELEC005 Lim screen
3,2648-SC0915CT-ND,K1-ELEC003 Lim controller
2,PEC11L-4220F-S0015-ND,K1-ELEC007 Lim knob encoder
100,1N4148FS-ND,K1-ELEC008 Lim key diode
3,1528-2873-ND,K1-ELEC011 Lim USB-C breakout
1,1528-1346-ND,K1-ELEC010 Lim haptic driver
1,1528-1177-ND,K1-ELEC013 Lim haptic motor
2,1830-1014-ND,K1-ELEC009 Lim notification light
```
Subtotal about CAD 114 + 12 % tax (96 before the haptic tick and light, 2026-12-29).

**On hold until the 3D design review is approved (owner, 2026-12-29, no waiver). holykeebs: 2 pointing-stick modules**, USD 35 each ([page](https://reach.dog/shop/holykeebs/products/trackpoint-module)). This is the longest lead: about a 10-day build queue plus 10–15 days from Israel via Belgium. Free shipping over USD 100; tax plus about CAD 10 handling on delivery. Landed about CAD 135–155. Order them the same day the review page is approved: about 3–4 weeks to arrive.

## Stage 2: after the iPad test (spacing and switch choice)
- **60 silent switches** (+ a few spares). At 19 mm: Kailh Choc v2 Deep Sea Mini from [keeb.io](https://keeb.io/products/kailh-choc-v2-silent-low-profile-switches-mx-stem), USD 41.99 per 60, duties prepaid. At 18 × 17: silent Choc v1 (MoErgo or Ambients). Compare Amazon.ca and beekeeb landed first. About CAD 75–90.
- **Keycaps:** all printed on the friend's printer (about CAD 8 filament), sized to the chosen spacing.

## Stage 3: after the board design, PCB order by about 20 January
- **JLCPCB:** one reversible board, 5 pcs, no assembly; about CAD 50 with DHL.
- **LCSC, in the same parcel:** 60 Kailh Choc sockets (CPG135001S30), about CAD 15.
- **Picked at layout and confirmed in stock:** screen FPC adapter board with the connector already fitted (about 10), 5 mm RGB mute LED + resistors (about 2).
- **Case and knob:** friend's printer (about 25). **M2 inserts and screws:** Amazon.ca (about 12).
- **USB-C to micro-USB cable** for the host port, only if none on hand (about 10).

## Total against about CAD 450
Landed estimate about **455** (range 415–495). The gap is mostly unquoted shipping (holykeebs, keeb.io, JLCPCB). To stay under 450: take the cheapest landed switch source, use a cable on hand, print at the friend's, and check the shipping quotes at checkout before buying. If holykeebs or keeb.io shipping comes in high, tell the owner before ordering.
