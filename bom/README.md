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
