# Decisions

| Date | Decision | Options considered | Why |
|---|---|---|---|
| 2026-12-18 | ~~Budget Tier B (CAD 600–900)~~ replaced 2026-12-21, see below | A adapt open design, B own design, C premium wood | Semi-stagger, trackpoint, screen and knob need a custom PCB anyway |
| 2026-12-18 | 3D-printed case for Rev A, wood later | Wood from the start | Prove the layout before paying for an expensive case |
| 2026-12-18 | Wired USB-C for Rev A | Wireless | Simpler for screen and trackpoint; revisit later |
| 2026-12-18 | No .exe tools; config as code or web UI | Desktop app | Works on a managed work laptop |
| 2026-12-18 | Public repo from day one | Private until presentable | Personal project, no patent planned |
| 2026-12-18 | No license for now; decide at PDR | Open hardware (CERN-OHL-S + GPL), permissive (MIT + CC BY) | A product is not ruled out; a license can be added later but not withdrawn |
| 2026-12-19 | Aggressive schedule: parts ordered January 2027 (SRR, PDR, CDR Jan; TRR Feb; MRR Apr) | Steady (Rev A by summer), fast (Rev A by late spring) | Owner: "Order parts in January. Let's try an aggressive timeline." |
| 2026-12-19 | Mouse-button placement decided at the paper layout test (print the options, try them) | A dedicated thumb keys (recommended), B ThinkPad-style click bar, C auto mode on existing thumb keys | Owner tapped "Decide at the paper layout test" on the card. Page: https://claude.ai/artifact/EHWsqYQgWbiZSv1cE7qqfP |
| 2026-12-20 | Controls wide open; knob becomes a could. Wanted: mic mute key, haptic feedback; explore a thumb touch strip and magnets at concept. No presence sensor | Presence sensor that locks the PC, foot-pedal jack, swappable modules | Owner: "No presence sensor", "Mute key would be great", "Haptic sounds like a great touch" |
| 2026-12-20 | No hand measurement; printable paper layouts after concept instead | Measure hand and finger lengths | Owner: stagger is an ergonomic choice; try printed layouts |
| 2026-12-20 | Concept review shows control ideas 1 (knob + 4-way joystick), 2 (touch-sensing case) and 3 (low-profile thumbwheel) | 4 scroll-only mini trackball, 5 pressure-sensing magnetic keys (both rejected) | Owner: "No to 4 and 5 ... Show 1 2 3 in concept review stage". Page: https://claude.ai/artifact/GwSerRSzRWiFKJcsZMijVa |
| 2026-12-19 | Full number row as physical keys | Numbers on a layer | Owner, brief brainstorm |
| 2026-12-20 | Feel words: quiet, efficient, simple. Not gamer, toy, busy or complicated. The three moments in `inspiration.md` accepted as a start | Earlier draft words (quiet, precise, calm, planted) | Owner, brief brainstorm. Recorded in `docs/inspiration.md` |
| 2026-12-20 | No F-key row: F1–F12 on a layer, with Alt+F4 quick to reach; Home, End, Page Up and Page Down on a layer too | Dedicated F-key row | Owner, brief brainstorm (R-09) |
| 2026-12-20 | Arrows: concept review shows both dedicated arrow keys and an arrow layer | Pick one now | Owner, brief brainstorm |
| 2026-12-20 | Pointing stick fully replaces the mouse or trackball; placed in the middle of the right hand (Atlas board as the reference) | Keep a separate trackball | Owner, brief brainstorm (R-10) |
| 2026-12-20 | Every control and display is software-configurable (screen content, knob/wheel/strip function, light meanings) | Fixed functions | Owner, brief brainstorm (R-13) |
| 2026-12-20 | Flat MagSafe-compatible base, ideally with a shallow recess for a standard adhesive ring; no specific tent kit; feet very simple or none | Built-in tenting; a specific tent kit | Owner, brief brainstorm (R-08) |
| 2026-12-20 | Final vision is a machined wood case; the printed Rev A case is designed so wood fits later without a new PCB | Printed only | Owner, brief brainstorm (R-31). Wood stays after Rev A (2026-12-18 budget row) |
| 2026-12-20 | Design-check requirements (R-60s: repairable, hot-swap, standard cables and parts) are all musts | Shoulds | Owner, brief brainstorm |
| 2026-12-20 | Screws on top of the case are fine; no logos on the face, one quiet accent at most | Hidden fasteners | Owner, brief brainstorm (R-62 vs R-94) |
| 2026-12-20 | The Strandberg guitar on the studio board is about its ethos, not form cues to copy | Use its shapes | Owner, studio inspiration board |
| 2026-12-21 | Rev A budget target close to CAD 250, tools not counted. Lean re-cost: about CAD 300 realistic, about 260 at the cheapest (benchmark.md section 5) | Tier B CAD 600–900 | Owner: "I feel like this should come in closer to 250, not 600-900. I'm not counting soldering iron etc." |
| 2026-12-21 | Keep the custom semi-stagger (R-02): costs about nothing over ortholinear, because the PCB is custom anyway for the pointing stick | Ortholinear on an existing open-source board | Owner asked the cost difference; answer in benchmark.md section 5 |
| 2026-12-21 | SRR approved: requirements "good enough for now", more may be added after the concept review | Change first | Owner: "Requirements look good enough for now, keeping in mind something could be added after concept review and my points above are addressed." Review: docs/reviews/SRR.md, page https://claude.ai/artifact/T1PQZcC2oXuowmFrNCT5Mh |
| 2026-12-21 | Thumb-key angle is a concept-review item (R-41): compare a sculpted thumb keycap (top slopes toward the thumb, like the owner's printed cap on the Nocfree Lite) with an angled thumb cluster like the ZSA Moonlander's, with cost against the CAD ~250 target | Flat thumb keys | Owner: "This subtle angle is a nice addition if possible"; open to a Moonlander-style cluster but expects more cost and complexity. Owner photos in chat |
| 2026-12-21 | Exact pointing-stick position is an explicit concept-review decision, settled on the printable paper layouts in early January | Decide now | Owner: "Also we need to decide on exact Trackpoint location" |
| 2026-12-22 | Correction: the Atlas stick is not mid right hand. It sits between Y, U, H and J (Atlas repo, pcb/atlas-right.kicad_pcb). Added as option D for the stick position; the 2026-12-20 "middle of the right hand, like the Atlas" row is ambiguous until the owner picks (studio #64) | — | Owner asked to check the Atlas reference |
