# Keyboard: project memory

Follow `~/Documents/Projects/studio/RULES.md` before working here (it covers reading other projects and studio lessons).
No personal info in this repo: it is public.

## Name
Lim (product code K1; decided 2026-12-22, studio brand/BRAND.md). The repo keeps its name.

## Goal
Personal use, a product is not ruled out after prototypes. A split, semi-staggered, silent, low-profile keyboard with a trackpoint in the right half, a configurable screen, a knob and notification LEDs. Used mainly on a Windows work laptop; macOS is a bonus.

## Status
- Stage: 2 Concept (studio PROCESS.md)
- Last gate passed: SRR (approved 2026-12-21, docs/reviews/SRR.md)
- Next step (2026-12-21): concept review with 2–4 alternate concepts and option pricing against the CAD ~250 target. It must show: screen trade study (memory LCD, e-ink, colour LCD), arrows two ways, scrolling and control options (knob-joystick, touch case, thumbwheel, touch strip, magnets, lights), then printable paper layouts in early January for stagger and mouse buttons.
- **Before any order** (owner, 2026-12-28): a 3D design review page approved by the owner (studio PROCESS.md, "3D design review"). **All ordering is on hold until the owner says go (2026-12-31)**; the January order dates no longer hold and new ones come from the owner. Applies to early pointing-stick and switch samples too: no waiver for the sticks (owner, 2026-12-29).
- Schedule: ordering on hold until the owner's go-ahead (2026-12-31). When dates are set, remember Chinese New Year (2027 holiday 5–13 Feb) stalls Chinese PCB fabs. Switches settled (silent linear, no sampler)
- Budget: Rev A about CAD 450 landed, screen and both pointing sticks kept, tools not counted (owner, 2026-12-26; replaces CAD 400). Estimate CAD 405–475; running total and staged order in `bom/`. No factory assembly: easy through-hole parts for a first-time solderer. Wood case revisited after Rev A.

## Key decisions (details in docs/decisions.md)
Search `docs/decisions.md` before asking the owner anything, and log every answer there the same day (studio RULES.md section 13).
- 2026-12-18: Budget Tier B; printed case first, wood later if the layout is loved.
- 2026-12-18: Wired first; wireless only if it's easy.
- 2026-12-31: A light under each of the 56 keys, soldered by hand, soft tint; all key caps white. Read `docs/key-lights.md` before board, cap or assembly work.
- 2026-12-18: No .exe config tools: config as code or web UI.
- 2026-12-18: Repo is public from the first commit.

## Lessons to apply (from other products)
- **Nothing is designed around a part until it's confirmed we can buy it** (from Vak, 2026-12-26; studio PROCESS.md "Component review"). Before the case and PCB are drawn, review with the owner: the key switch first, then the keycaps, the pointing-stick module and the knob encoder. Flag anything from China, with a shipping charge, or oddball, each with an easier alternative. The screen is now the 1.28 in LS013B7DH03 (2026-12-30), stock and price checked at DigiKey.ca.
- **The Rev A order list is a draft until every line is exact and checked** (from Vak, 2026-12-26). Most lines of the draft Rev A list are still estimates or have no part number.
- **DigiKey.ca or Amazon.ca before AliExpress** (from Vak, 2026-12-26). The keycaps line still names AliExpress first.
- **Before PDR, check every key part again on the supplier's page** (from Vak, 2026-12-26): stock, lifecycle, and price with shipping, since the CAD 400 limit is landed cost.
- **Real part sizes in the CAD before the owner approves the case shape** (from Vak, 2026-12-26): switches, caps, stick module, screen, knob, and the sloped thumb caps.
- **Fit check before the case shape is approved** (from Vak, 2026-12-28; studio PROCESS.md "Fit check"): every size with its source, guesses named, and each part able to go in, in build order. Likely tight spots: the pointing-stick module under the keys, the screen and its ribbon, the knob encoder, and the USB-C socket at the case edge.

## Lessons: candidates for studio
- Screen data (calendar, notifications) needs host-side software; the alarm clock needs the same. Build one shared approach (web page / ICS links), not two.

## Open questions for the owner
- See "Open questions" in `docs/requirements.md`.

## Repo map
- `docs/`: benchmark, requirements, decisions, reviews, test reports
- `mech/`: build123d CAD source; `mech/out/` exports (STEP/STL/GLB)
- `elec/`: KiCad project
- `firmware/`: QMK keymap and keyboard definition
- `software/`: companion web page
- `bom/`: BOM CSVs per revision
- `build/`: assembly instructions
- `site/`: web viewer (GitHub Pages)
