# Ergonomic keyboard: benchmark report and budget tiers

Stage 0 (Kickoff). Prepared 2026-12-18. All prices in CAD, landed in BC, unless noted.
Exchange rate used: 1 USD = 1.444 CAD (18 Dec 2026). Taxes: GST 5% + BC PST 7% = 12%.
Keyboards (HS 8471.60) are normally duty-free into Canada, so the main import costs are tax and the courier's brokerage fee (ZSA says usually under CAD 20).

## 1. Commercial (COTS) benchmarks

| Product | List price | Landed estimate (CAD) | Has trackpoint | Has screen | Has knob | Notes |
|---|---|---|---|---|---|---|
| ZSA Voyager (wired, "Classic") | USD 365, shipping incl. | ~610 | No | No | No | Low-profile Choc switches, hot-swap, tenting legs included, QMK/Oryx |
| ZSA Voyager wireless | USD 429 | ~715 | No | No | No | Launched Nov 2026; replaceable 18650 cells; takes Navigator trackball/trackpad |
| ZSA Voyager wireless bundle | USD 699 | ~1,150 | No (trackball + trackpad instead) | No | No | Adds Navigator modules, PBT caps, case |
| ZSA Moonlander Mark I | USD 365, shipping incl. | ~610 | No | No | No | Full-height MX switches, thumb clusters, wired; Platform tenting kit extra |
| Nocfree Lite | USD 166 preorder, USD 210 list | ~270–360 | No | No | No | 60% split, wireless with dongle, hot-swap, Vial; walnut palm rest add-on; odd right Shift and / placement noted in reviews |
| Ploopy Bean (standalone pointing stick) | CAD 70–75 | ~80–85 | Yes (separate device) | No | No | Made in Toronto, open source, QMK. Useful reference design or donor for our trackpoint |

Takeaway: no off-the-shelf split ergo board combines a trackpoint, a screen and a knob. Getting all three means a custom or heavily modified build. ZSA's best equivalent (wireless + Navigator) lands around CAD 1,150, which is a useful ceiling for "is DIY worth it".

## 2. DIY building blocks (typical prices, CAD landed)

| Part | Typical cost | Notes |
|---|---|---|
| Split PCB, open-source design (Corne, Sofle, Lily58 etc.), fab only | 30–60 | JLCPCB / PCBWay, 5-board minimum |
| Custom PCB, own KiCad design, with SMT assembly | 100–250 per spin | 5-board minimum; expect at least one re-spin |
| Controllers, wireless (2× nice!nano class) | 60–90 | ZMK firmware; wired RP2040 boards are 10–30 for two |
| Batteries (2× LiPo) | 15–30 | Not needed if wired |
| Switches (~50–60) | 25–80 | Choc low-profile or MX; silent / tactile / clicky |
| Keycaps | 20–120 | Blank PBT is cheap; Choc caps cost more |
| Trackpoint (pointing stick sensor + driver) | 25–85 | Salvaged ThinkPad stick + PS/2 driver (cheapest, more work) up to Holykeebs module or Ploopy Bean parts |
| Screen | 10–60 | Small OLED is cheapest; nice!view memory LCD (looks paper-like, very low power); true e-ink 1.5–2.9" panels exist but refresh slowly |
| Rotary encoder + knob | 5–40 | EC11 encoder is a few dollars; a turned wood or aluminium knob costs most of this |
| Case: 3D printed via friend / online service | 20–120 | Online services ship to BC; quality and lead time vary |
| Case: CNC wood or machined | 150–400+ | One-off CNC is expensive; laser-cut layered wood is a cheaper path |
| Tenting, magnets, cable, small hardware | 20–60 | |
| Tools if missing (iron, flux, tweezers, multimeter) | 0–120 | Ask what's already in the shop |

Typical community builds: a wired Corne kit with cheap parts is about USD 90–110; a wireless Corne with displays and nicer parts is about USD 200–250 (madebycarson.com, 2023–24 prices).

## 3. Proposed budget tiers

Each tier assumes one keyboard for personal use, including one revision where noted.

| Tier | Total (CAD) | What you get | Trade-offs |
|---|---|---|---|
| **A: Adapt an open design** | 300–450 | Existing open-source split PCB that already supports an encoder and display, a trackpoint module added, printed case, wireless | Fastest and cheapest; layout and shape limited to the base design; less "ours" |
| **B: Own design, one spin** (recommended) | 600–900 | Our own KiCad PCB and code-based CAD case fitted to your hands, trackpoint, paper-like screen, knob, nicer switches and caps, one PCB re-spin and a test-print round | Real product-development practice through PDR/CDR; 2–4 months; leftover boards from 5-piece minimums |
| **C: Premium finish** | 1,000–1,500 | Tier B plus a wood or machined case (CNC or laser-cut hardwood), premium keycaps, spare boards for a second unit | Matches the wood/minimalist taste fully; costs about the same as a ZSA Voyager wireless bundle |

Optional across tiers: a 3D printer (roughly CAD 400–700 for a decent entry machine). It would pay off over this project plus the alarm clock and other planned products, since printed test fits will be frequent. Worth deciding before PDR.

## 4. Recommendation

Tier B. The trackpoint + screen + knob combination doesn't exist off the shelf, so a custom design is needed anyway, and Tier B is where that design gets done properly through the gates. The wood case from Tier C can be added after the Rev A prototype proves the layout, which avoids paying for an expensive case before the shape is right.

## Sources
- ZSA Voyager buy page: https://zsa.io/voyager/buy
- ZSA Moonlander: https://www.zsa.io/moonlander/
- ZSA customs FAQ (Canada): https://zsa.io/voyager/faq/who-is-responsible-for-customs-duties-and-taxes
- Wireless Voyager launch coverage: https://xiaomitoday.com/?p=44266
- Nocfree Lite review: https://the-gadgeteer.com/?p=416715
- Nocfree Lite pricing: https://www.yankodesign.com/?p=471700
- Ploopy Bean: https://ploopy.co/shop/bean-pointing-stick/
- Trackpoint module for splits: https://kbd.news/Trackpoint-shield-for-splits-2083.html
- DIY split costs: https://madebycarson.com/posts/keyboard_buying/
- Exchange rate: https://tradingeconomics.com/canada/currency

## 5. Lean re-cost (2026-12-21)

The owner pushed back on Tier B: Rev A should land closer to **CAD 250**, tools not counted. The CAD 600–900 tier assumed machine assembly by the PCB fab, a second PCB round, resin custom keycaps, a print service and a lot of margin. Leaner approach: one hand-soldered board design, a plug-in controller board instead of soldered-down chips, blank keycaps for Rev A, friend's printer, and as few separate orders as possible.

| Part (Rev A, one keyboard) | Lean | Comfortable | Notes |
|---|---|---|---|
| PCBs, 2-layer, 5 of each half, no assembly | 45 | 65 | JLCPCB or similar, incl. courier; spare boards come free with the 5-piece minimum |
| Controllers, 2× RP2040 Pro Micro-style | 15 | 25 | Plug-in boards, so no fine-pitch soldering |
| Switches, ~60 low-profile silent | 40 | 75 | Kailh Choc v2 silent are about USD 0.70 each at keeb.io; marketplace sellers cheaper |
| Hot-swap sockets, ~60 | 10 | 15 | |
| Keycaps, blank low-profile | 20 | 40 | Custom resin caps wait for Rev B |
| Pointing-stick module | 65 | 80 | holykeebs kit, USD 35 plus build service and shipping |
| Small memory-LCD screen | 20 | 50 | nice!view-class 1.1 in is cheap; 2.7 in Sharp is about CAD 52 |
| Case print | 10 | 50 | Friend's printer (filament) vs a print service |
| Link cable, USB-C cable, adhesive MagSafe rings | 10 | 25 | |
| Extras: plain EC11-class knob, haptic driver and motor, LEDs | 0 | 25 | Can wait for Rev B if money is tight |
| GST/PST and brokerage on ~3 orders | 25 | 50 | |
| **Total** | **~260** | **~510** | |

Realistic plan: **about CAD 300 for Rev A**. The pointing stick, switches and PCBs are about two thirds of it. Each extra PCB round adds about CAD 50–60. Prices are typical December 2026 figures, checked again when the BOM is made at CDR.

**Custom stagger vs ortholinear (R-02, owner's question).** The stagger costs about nothing extra. The PCB is custom either way, because no off-the-shelf split board puts a pointing stick in the middle of the right hand with our controls and screen. Stagger only changes where the switch footprints sit on that same board. Going ortholinear would only save money if we bought an existing open-source ortho board, about CAD 30–50, and then we would lose the stick placement. Stagger also keeps the learning curve low (R-03).

**Update 2026-12-22: second pointing stick (R-42).** A second holykeebs kit (Sprintek SK8707 stick on an adapter, USD 35) in the same order, soldered by us, adds about CAD 45–55, taking the realistic Rev A estimate to **about CAD 350**. The Atlas way (a bare stick read by an ADS1220 chip on our own PCB) isn't cheaper for Rev A right now: the ADS1220 is out of stock at DigiKey.ca until about April 2027 (about CAD 15 each when in stock; LCSC to check), and we haven't found a seller for the bare stick yet. Worth looking at again for Rev B. To get back toward CAD 250: blank marketplace switches and caps, friend-printed case, no extras in Rev A, and one consolidated order.

**Update 2026-12-22 (controls simplified).** The knob-joystick (Alps RKJXT1F42001, about CAD 15) is replaced by a plain low-profile EC11-class encoder with push (about CAD 3). That saves about CAD 12. Rev A is now about **CAD 415** with the front-lit screen and two sticks (about 470 if the Azumo part turns out to be film only).
