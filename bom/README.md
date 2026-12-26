# BOMs

`K1-revA.csv` is the Rev A draft (part numbers as in studio PROCESS.md; internal only).

## Rev A against the limit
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
| Knob encoder | Needs a low-profile pick: Bourns PEC11L (Mouser.ca) or Alps EC11E; standard PEC11R-4220K-S0024 is CAD 4.94, 4,960 at DigiKey.ca but tall | about 5 | Both | Exact low-profile part to confirm at PCB layout |
| PCBs | JLCPCB, 5 per half | about 60, ships from China | Depends: board size set by spacing | **China, unavoidable at this price** (OSH Park US is roughly USD 150 per half for 3 boards). Order by about 20 Jan |
| Diodes, LEDs, USB-C, FPC | 1N4148W, SK6812MINI-E, USB-C receptacles, 0.5 mm FPC | a few dollars | Both | Move from LCSC (China) to DigiKey to drop a China order |
