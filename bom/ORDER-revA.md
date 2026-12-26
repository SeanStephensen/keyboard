# Lim Rev A: order readiness (2026-12-26)
Nothing is ordered until the owner says so. "Read" means price and stock seen on the shop page; *stored copy* means a cached page from the date shown, so check stock in the cart. Budget card open (screen later / left stick later / raise the limit): lines it changes are marked **[budget]**.

## 1. Can buy now (doesn't depend on key spacing or PCB layout)
Best placed in the same DigiKey.ca order as the alarm clock's, so the order clears CAD 100 and ships free.

| Qty | Part | Exact part (DigiKey PN) | CAD each | Stock read | Page |
|---|---|---|---|---|---|
| 1 | 2.7 in memory LCD **[budget: screen later]** | Sharp LS027B7DH01A | 47.00 | 4,087 (2026-12-26) | [DigiKey.ca](https://www.digikey.ca/en/products/detail/sharp-microelectronics/LS027B7DH01A/5054067) |
| 3 | Controller, one per half + 1 spare | Raspberry Pi Pico SC0915 | 6.88 | 40,148 (stored copy 2026-10-24) | [DigiKey.ca](https://www.digikey.ca/en/products/detail/raspberry-pi/SC0915/13624793) |
| 2 | Knob encoder, low profile, push + 1 spare | Bourns PEC11L-4220F-S0015 | 4.96 | 3,077 (2026-12-26) | [DigiKey.ca](https://www.digikey.ca/en/products/detail/bourns-inc/PEC11L-4220F-S0015/2440942) |
| 100 | Key diodes, SOD-123 | Diodes Inc 1N4148W-7-F (1N4148W-FDICT-ND) | 0.0996 | 343,782 (stored copy 2026-10-06) | [DigiKey.ca](https://www.digikey.ca/en/products/detail/diodes-incorporated/1N4148W-7-F/814371) |
| 5 | USB-C receptacle (host + link, 4 + spare) | GCT USB4105-GF-A (2073-USB4105-GF-ACT-ND) | 1.19 | 86,038 (stored copy 2026-10-27) | [DigiKey.ca](https://www.digikey.ca/en/products/detail/gct/USB4105-GF-A/11198441) |

DigiKey subtotal: about CAD 93 (about 46 without the screen).

**DigiKey bulk add** (Quantity, Part Number, Customer Reference):
```
1,LS027B7DH01A,Lim screen
3,SC0915,Lim controller
2,PEC11L-4220F-S0015,Lim knob
100,1N4148W-FDICT-ND,Lim diodes
5,2073-USB4105-GF-ACT-ND,Lim USB-C
```

| Qty | Part | Shop | Price | Stock / shipping | Notes |
|---|---|---|---|---|---|
| 2 | Pointing-stick module (Sprintek SK8707 on adapter) **[budget: left stick later = 1]** | [holykeebs](https://reach.dog/shop/holykeebs/products/trackpoint-module) | USD 35 each | Stock not shown; ships from Israel via Belgium, free over USD 100, tax + about CAD 10 handling on delivery ([policy](https://holykeebs.com/policies/shipping-policy)) | Longest lead: about 10-day build queue + 10–15 days transit. Bare sensor is sold out. Can't move to DigiKey, Good Display or RobotShop |

## 2. Has to wait
| Part | Exact part / shop | Waits on | Notes |
|---|---|---|---|
| 60 silent switches | 19 mm: Kailh Choc v2 Deep Sea Mini (Islet 43 g / Pink Island 35 g / Whale tactile), [keeb.io](https://keeb.io/products/kailh-choc-v2-silent-low-profile-switches-mx-stem) 60-pack USD 41.99. 18 × 17: silent Choc v1 ([MoErgo](https://www.moergo.com/products/ships-from-usa-kailh-choc-v1-silent-key-switches-cherry-blossom-plum-blossom-20-pack) or Ambients) | Key spacing (iPad test) and which switch | keeb.io stock from a stored copy (2026-09-28); US shipping, duties prepaid. Not at DigiKey, Good Display or RobotShop |
| Keycaps | Print all (friend's printer) or Keychron LSA CA$58.99 (19 mm) / Choc v1 caps (18 × 17) | Spacing and **[budget: print all caps]** | |
| 60 hot-swap sockets | Kailh CPG135001S30, from LCSC with the PCB order | PCB order | Adafruit 5118 is out of stock at DigiKey (next stock 1 March 2027). Riding with the JLCPCB parcel avoids a separate shipping charge |
| Screen FPC connector, 10-pin 0.5 mm | Hirose FH12-10S-0.5SH(55) (bottom contacts) or FH12A-10S-0.5SH(55) (top contacts, 3,130 in stock) | PCB layout (which contact side) | FH12-10S is out of stock until 30 March 2027 |
| Mute light LED | Addressable reverse-mount LED, in-stock part picked at layout | PCB layout | Adafruit 4960 (SK6812-E) is out of stock until 2028 |
| CC resistors, polyfuse | 5.1 kΩ 0603, PTC 0.5 A | PCB layout | With the PCB order or DigiKey |
| PCBs | JLCPCB, 5 boards (one reversible design) **[budget: option B]** | PCB layout; order by about 20 Jan | China, unavoidable at this price |
| Case, knob, M2 hardware | Friend's printer; Amazon.ca insert kit | Case CAD | |

## 3. Owner choices before ordering
1. Budget card: screen later, left stick later, or raise the limit.
2. Key spacing: 19 or 18 × 17 mm (after the iPad test). Sets the switch family and caps.
3. Which silent switch. At 19 mm: Islet 43 g linear (recommended, closest to a silent linear), Pink Island 35 g linear (lighter), Whale tactile.
4. Keycaps: print them all (recommended, saves 60 to 75) or buy a set.
5. Stick spots C and C′ confirmed on the iPad (sets the PCB layout, not the order).
