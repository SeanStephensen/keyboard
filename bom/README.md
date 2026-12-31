# BOMs

`K1-revA.csv` is the Rev A draft (part numbers as in studio PROCESS.md; internal only).

## Rev A against the limit (2026-12-29)
**Limit: about CAD 450 landed** with the screen and both pointing sticks (owner, 2026-12-26). Tools aren't counted.

| | CAD |
|---|---|
| Estimate on 2026-12-26 | about 455 |
| Haptic tick fitted (owner, 2026-12-29): DRV2605L board 11.91 + motor disc 2.94, with tax | +15 |
| Notification light: exact LED picked (Inolux HV-5RGB60, 1.57 each, 2 with a spare) | +2 |
| Two board designs instead of one reversible (3D review problem 1) | +15 (est.) |
| **New estimate** | **about 485** (range 445–525) |

Ways back to about 450, none of them dropping anything the owner chose:
- **A. Slow shipping for the boards** (JLCPCB Global Standard Direct instead of DHL): about −15 to −20 (est.). It costs no time, because the pointing sticks arrive about the same week anyway.
- **B. No spares** for the Pico (6.88), the encoder (4.96), the USB-C board (about 4.30) and the light (1.57): about −18. The cost is a delay if one gets damaged while soldering.
- **C. Switches**: buy exactly 56 + 4 at the cheapest landed source (already planned).
- **D.** If the iPad test picks the mirrored left half (concept B), one reversible board works again: −15.

A + B gives **about 450–455**.

### Earlier: against CAD 400 (2026-12-22, replaced)
**Limit: under CAD 400 landed, both pointing sticks kept** (owner, 2026-12-22; replaces the CAD 250 target). Tools aren't counted.

| | CAD |
|---|---|
| Itemised total (`K1-revA.csv`, landed, incl. GST and PST), with the owner's own cables and MagSafe rings (2026-12-23) | about 432 |
| Limit | 400 |
| **Still to find** | **about 32** |

Counting only checked prices (DigiKey free shipping over CAD 100, switch prices), the next two savings bring it to **about 409**. The two estimated ones (friend's printer, slowest PCB shipping) would take it to about 380 to 385, once checked.

## Savings (checked 2026-12-22 unless marked est.)
Ranked by what you give up, least first. Nothing here is applied until the owner agrees.

| # | Saving | CAD | What it gives up | Basis |
|---|---|---|---|---|
| 1 | **Applied 2026-12-23:** owner's own USB-C cables and MagSafe rings | 23 | Nothing | Owner has them; CBL001 and HW002 now 0 |
| 2 | Two orders instead of three: put every electronic part (screen, Picos, encoder, sockets, diodes, LEDs, connectors) in one DigiKey.ca order over CAD 100, which ships free (CAD 15 under 100), and drop LCSC | 15 to 20 | A few cents more per part than LCSC | DigiKey.ca delivery page; LCSC shipping est. |
| 3 | Case and knob on a friend's printer, filament only | 14 | Print quality depends on the printer; a service print is the backup | est. |
| 4 | Switches from ThockKing (USD 0.60 each) instead of keeb.io (USD 0.70 each) | 8 | Canadian shipping not stated, may cancel the saving | ThockKing and keeb.io pages |
| 5 | Leave the second spare PCB set: order 5 of each half (minimum) with the slowest shipping | 10 to 15 | About a week slower; fine if ordered by 15 Jan | est. (JLCPCB quote at CDR) |
| | **Total of 1 to 5** | **about 70 to 80** | | |

**Not worth it:** silent Choc v1 switches (Ambients Nocturnal, about EUR 0.85 each, so more, not less); a different stick source (UHK's module is USD 61; holykeebs at USD 35 is the cheapest found, and no bare SK8707 seller was found); dropping hot-swap sockets (R-60 is a must).

**Not touched without asking:** both sticks, the 2.7 in screen, the knob, the mute light.

## Open issue found while costing: keycaps and key spacing
Choc v2 switches take low-profile **MX-stem** caps, which are about 18 mm square (THT, LPF sets). That's too big for the 18 × 17 mm Choc spacing on the paper sheets. Two ways out:
- **A. Keep Choc v2, move to about 19 × 19 mm spacing** (normal keyboard spacing). The halves grow about 6 % and the sheets get reprinted. Silent v2 switches are the cheapest (about USD 0.60 to 0.70).
- **B. Switch to Choc v1 with MBK caps at 18 × 17 mm.** The caps are cheap (EUR 3.68 for 10) and the board stays compact, but silent v1 switches cost more (about EUR 0.85) and there are fewer silent options.
Recommendation: **A**, since the switches cost less and there are more silent choices. The owner will decide after feeling both on paper (2026-12-23): `mech/out/lim-paper-layouts-19.pdf` and `-18x17.pdf`, identical except spacing.

## Parts review before ordering (2026-12-26)
Owner rule (2026-12-26): review each part as soon as it's picked. Flag anything from China, anything with a shipping charge, and any oddball part, with an easier alternative. Cheap parts in stock at DigiKey only need confirming. "Spacing" says whether a part works with both key spacings (19 and 18 × 17 mm) or depends on the choice.

| Part | Exact part, shop | CAD, stock, shipping to Vernon | Spacing | Flag |
|---|---|---|---|---|
| Switches | Kailh Choc v2 Deep Sea Mini silent (Islet 43 g linear, Pink Island 35 g linear, Whale tactile), [keeb.io](https://keeb.io/products/kailh-choc-v2-silent-low-profile-switches-mx-stem) 60-pack USD 41.99 | about 58 + shipping; all variants listed available (stored copy 2026-09-28, live stock not readable from here); ships from the US, duties prepaid, 7–28 days | Switch fits both. Its MX-stem caps need 19 mm | **US shipping charge; Kailh is the only maker of silent Choc v2.** Backups: same switch from [beekeeb](https://shop.beekeeb.com/product/chocv2-key-switch-deep-sea-mini/) (China, USD 9.80/10, free shipping over USD 40), [OZO](https://www.ozokeyboards.com/products/kailh-deep-sea-silent-mini-low-profile-switches-choc-v2) (UK/HK, GBP 25.65/50, duties prepaid) or Amazon.ca (listed, not readable). Footprint backup: the PCB footprint and sockets are shared by Choc v1 and v2, so silent Choc v1 (Ambients, about EUR 0.85, UK/US) fits the same board with v1 caps. No Canadian shop with stock found |
| Sockets | Kailh Choc hot-swap, Adafruit 5118 (10-pack) at DigiKey | about CAD 3.50 per 10 (converted from DigiKey UK GBP 1.87), 51 packs in stock; DigiKey order | Both | None; moved off keeb.io/LCSC so it rides the free-shipping DigiKey order |
| Keycaps, 19 mm | MX-stem low profile, e.g. Keychron LSA PBT v2 (133 keys), [keychron.ca](https://keychron.ca/products/low-profile-double-shot-pbt-lsa-keycap-set-version-2) | CA$58.99 (Camel backordered), shipping not stated | 19 mm only | **About CAD 29 over the 30 budgeted.** Cheaper sets are AliExpress (China) |
| Keycaps, 18 × 17 | Kailh Choc v1 slim caps, [Adafruit 5737](https://www.adafruit.com/products/5737), or MBK | USD 3.38 per 10 (6 packs about CAD 28), 30 packs in stock at Adafruit | 18 × 17 only (Choc v1 switches) | Adafruit ships from the US; check if DigiKey lists it |
| Pointing sticks | holykeebs trackpoint module (Sprintek SK8707 on adapter), [reach.dog/holykeebs](https://reach.dog/shop/holykeebs/products/trackpoint-module) | USD 35 each, stock and Canada shipping not stated | Both | **Oddball, small US maker, shipping and duty.** Only other found: UHK module USD 61. Order early as a risk part |
| Screen | Sharp LS027B7DH01A at [DigiKey.ca](https://www.digikey.ca/en/products/detail/sharp-microelectronics/LS027B7DH01A/5054067) | CAD 47.00, 4,087 in stock, active | Both | None (Canadian distributor, free shipping order) |
| Controllers | Raspberry Pi Pico SC0915 at [DigiKey.ca](https://www.digikey.ca/en/products/detail/raspberry-pi/SC0915/13624793) | CAD 6.88, 40,148 in stock (copy 2026-10-24) | Both | None; move from PiShop.ca into the DigiKey order |
| Knob encoder | Bourns PEC11L-4220F-S0015 (low profile, push) at [DigiKey.ca](https://www.digikey.ca/en/products/detail/bourns-inc/PEC11L-4220F-S0015/2440942) | CAD 4.96, 3,077 in stock, active (2026-12-26) | Both | None (PEC11L-4015F, shorter shaft, isn't stocked: 20-week lead) |
| PCBs | JLCPCB, 5 per half | about 60, ships from China | Depends: board size set by spacing | **China, unavoidable at this price** (OSH Park US is roughly USD 150 per half for 3 boards). Order by about 20 Jan |
| Diodes, LEDs, USB-C, FPC | 1N4148W, SK6812MINI-E, USB-C receptacles, 0.5 mm FPC | a few dollars | Both | Move from LCSC (China) to DigiKey to drop a China order |

### Landed cost with real shipping and tax (2026-12-26)
Shops don't show shipping before checkout, so shipping is estimated where marked. Taxes: GST 5 % + BC PST 7 % on imports; Canada Post adds about CAD 10 handling when it collects tax.
- [holykeebs](https://holykeebs.com/policies/shipping-policy) ships from Israel through Belgium (economy 10–15 days, FedEx 5–10), free worldwide shipping over USD 100, duties and tax paid by the buyer on delivery. The bare SK8707 sensor is sold out (2026-12-25); the USD 35 module is the part we use.

| Shop | Goods CAD | Shipping | Tax and fees | Landed CAD |
|---|---|---|---|---|
| keeb.io, 60 silent switches | 58 | est. 15–30 (duties prepaid) | in shipping | 75–90 |
| DigiKey.ca: screen, Picos, sockets, encoder, small parts | about 100 | free over 100 | 12 | 112 |
| holykeebs, 2 stick modules | 96 | est. 15–35 | 12 + about 10 handling | 135–155 |
| JLCPCB, two boards x 5 | est. 40–50 | est. 25–30 (DHL) | est. 8–12 | 70–85 |
| Keychron.ca LSA caps (19 mm) | 59 | est. 0–15 | 7 | 66–81 |
| Case, knob, hardware | 37 | 0 | 2 | 39 |
| **Total** | | | | **about 500 to 560** |

The itemised CAD 432 above was low: it left out most shipping and the handling fees.

### Ways back under 400
| Option | Saves CAD | Gives up |
|---|---|---|
| A. Print every keycap on a friend's printer, not just thumb and dip caps | 60–75 | Shop-made finish and legends (blank caps); also removes the colour-match risk and frees the spacing choice from the cap market |
| B. One reversible PCB for both halves (populate per side) | 20–30 | Some layout freedom and a bit more design time |
| C. Fit the screen later: footprint and window ready, panel bought when wanted | about 55 | The screen at first; it also moves the top firmware risk (no QMK driver) out of the January rush |
| D. Fit the left stick later | 65–75 | Left-hand scrolling at first (owner chose both sticks) |
| E. Switches from Amazon.ca or beekeeb, whichever is cheapest landed | 0–15 | Unverified seller or China |
A + B + E gets to about 400–440. A + B + C gets to about 370–410; A + B + C + E is under 400.

## Assembly route for a first-time solderer (2026-12-26)
The owner has never soldered. Two ways to handle the fine-pitch parts:

| | 1. JLCPCB Economic assembly | 2. Design them out (recommended for Rev A) |
|---|---|---|
| Diodes | SOD-123, fitted by JLC | Through-hole 1N4148 (onsemi, DigiKey 1N4148FS-ND, CAD 0.055 at 100, 345,213 in stock) |
| USB-C link | Bare receptacle, fitted by JLC | Adafruit 4090 USB-C breakout, through-hole (DigiKey 1528-2873-ND, about CAD 4.30, 4,433 in stock, UK page), one per half; has the CC resistors |
| Host port | Bare receptacle | The Pico's own micro-USB port (needs a USB-C to micro-USB cable), or a Pico-pinout board with USB-C, to confirm |
| Mute light | SK6812 reverse-mount, fitted by JLC | 5 mm through-hole RGB LED + 3 resistors on spare pins (Adafruit 1938 through-hole NeoPixel is out of stock until Apr 2027) |
| Screen connector | 0.5 mm FPC, fitted by JLC | Only if the screen is in the first build: a small adapter board with the connector already fitted |
| Cost vs plan | About +55, and the reversible PCB is lost (one-side assembly): about +80 | About +10 (cable), reversible PCB kept (−25): about −15 |
| Case height | Lowest | About the same: the Pico already sets the height; breakouts sit at the back edge |
| Reliability | Best (reflow) | Good: through-hole joints are forgiving and easy to redo |
| Difficulty | Sockets, Pico, encoder, stick wires | Same plus about 120 easy through-hole joints; good practice |

Rev B, or a product, would move to factory assembly.
