# Keyboard: requirements (draft 4, for SRR)

Stage 1 (Brief). The hard half of the brief; the soft half is `inspiration.md`. Priorities: **M** must, **S** should, **N** could (nice to have).
Draft 4, 2026-12-20: reworked with the owner in a brief brainstorm (stories, feel words, keys, pointing, scrolling, controls, lights, MagSafe base, materials). Every requirement traces to a user story and has a test method.
Budget: Rev A target close to CAD 250, tools not counted (owner, 2026-12-21); lean estimate about CAD 300 in `benchmark.md` section 5. 3D-printed case first; machined wood is the final vision, revisited after Rev A.
Goal: perfect fit for personal use, with ergonomics as the main driver. A small batch or product is not ruled out after prototypes, so avoid choices that block it.
Schedule: aggressive (`status.toml`): SRR, PDR and CDR in January 2027, parts ordered by the end of January.

## User stories
"As the owner, at <moment>, I want <something>, so that <why>." Every requirement traces to at least one story (Story column). A story with no requirement, or a requirement with no story, is a gap to discuss.

| ID | Story | |
|---|---|---|
| US-1 | **All-day typing** | As the owner, typing and pointing about 8 hours a day at my work laptop, mostly writing (email, prompts), I want my hands apart and relaxed on a layout I already know, so I'm comfortable from the first day without relearning to type. |
| US-2 | **On a call** | As the owner, on a call or in a quiet room, I want my typing to be near silent, so nobody hears it. |
| US-3 | **Point without reaching** | As the owner, mid-sentence, I want to move the cursor, click and scroll without lifting my hands from the keys, so I never reach for a mouse and my wrist doesn't swing sideways between keyboard and mouse all day. |
| US-4 | **Glance** | As the owner, deep in work, I want to see what needs me (next meeting, Claude waiting for input, new email, what's playing) on the keyboard, so I don't switch windows to check. |
| US-5 | **One turn** | As the owner, when music or a call is too loud, I want one quick control (a knob, wheel or strip), so the change is instant and doesn't need a shortcut. |
| US-6 | **Work laptop** | As the owner, on a managed Windows work laptop, I want to plug in and have everything work with no drivers, installers or admin rights. |
| US-7 | **Make it mine** | As the owner, when I want a different key, control or screen setup, I want to change it myself from code or a web page, so the keyboard keeps fitting how I work. |
| US-8 | **Stretch** | As the owner, after a long stretch of typing, I want a quiet nudge to take a break, so long days don't hurt. |
| US-9 | **Fix it myself** | As the owner, when a switch, cable or part fails years from now, I want to replace it myself in minutes with parts I can still buy, so the keyboard lasts a decade. |
| US-10 | **On the desk** | As the owner, at my desk, I want the keyboard to look calm, sit planted on my MagSafe tents and belong next to wood and paper, not look like a gadget. |
| US-11 | **Grows** | As the owner, if I love Rev A, I want a wood case or a small batch to be possible without starting over. |
| US-12 | **Home Mac** | As the owner, at home, I want the same keyboard to work on my Mac too. |
| US-13 | **Ergonomics first** | As a user with a repetitive strain injury in my hand and wrist, I want to stop swinging my hand between keyboard and mouse all day, so the motions that hurt are designed out, not just tolerated. |

## Test methods
Every requirement has a test method; every **must** gets a pass/fail test in the test plan before TRR (studio `PROCESS.md`).
**I** inspection (look at the design, BOM or part), **A** analysis (calculation or datasheet check), **D** demonstration (does it work, yes/no), **T** test (measured against a number), **O** owner trial (the owner tries a sample, print or the prototype and says yes).

## Layout
| ID | Pri | Requirement | Story | Test |
|---|---|---|---|---|
| R-01 | M | Split keyboard, two separate halves (kept from today's keyboard). | US-1, US-13 | I: two halves, joined only by a cable. |
| R-02 | M | Semi-staggered layout: column positions between row-stagger and ortholinear, an ergonomic choice made at concept and confirmed on printed paper layouts the owner tries (no hand measurement needed; owner, 2026-12-20). Needs a custom PCB. | US-1 | O: printable paper layouts after the concept review (early January), then a printed plate, typed on before the PCB order (ordering on hold until the owner says go). |
| R-03 | M | Low learning curve: letter keys and common punctuation stay close to a standard keyboard (Nocfree Lite feel is the reference). No unusual Shift or / placement. | US-1 | O: after one work day on Rev A, typing speed at least 80% of the owner's current keyboard (WPM shown on screen, R-13). |
| R-04 | M | Silent switches, office-quiet. Reference: Nocfree Lite silent linears and the MacBook keyboard. | US-2 | T: phone sound meter at 50 cm, same typing test: no more than 3 dB above the MacBook keyboard. O: nobody notices on a call. |
| R-05 | S | Low profile, MacBook as inspiration. Proposed: Kailh Choc silent linears (v1 Ambients or a v2 silent). | US-1, US-10 | I: switch and case height on the CAD. O: switch sampler tried before CDR. |
| R-06 | S | Custom-shaped keycaps. Rev A: 3D-printed (resin) caps from our own CAD. Moulded caps only if it becomes a product. | US-1, US-10 | O: printed cap samples tried before CDR. |
| R-07 | S | Thumb keys on each half. Mouse-button placement: chosen at the paper layout test (A dedicated thumb keys, B click bar below, C auto mode; decision 2026-12-19). | US-1, US-3 | I: layout drawing. O: paper layout test. |
| R-08 | M | MagSafe-compatible base: a flat bottom that takes a standard MagSafe adhesive ring, ideally with a shallow round recess that seats the ring flush. No specific tent kit targeted. Any feet are extremely simple and low-profile, or left out (owner, 2026-12-20). | US-10 | D: each half with a ring on a MagSafe tent, typed on hard for 10 min without shifting. |
| R-09 | M | Familiar keys: an agreed list of keys are physical keys, not on a layer: a full number row (owner, 2026-12-19). No F-key row: F1–F12 on a layer, with Alt+F4 (close window) quick to reach (owner, 2026-12-20). Home, End, Page Up and Page Down on a layer only (owner never uses them, 2026-12-20). A few easy layers are fine if they are quick to learn (e.g. hold one key and WASD become arrows). Arrows: concept review shows both options, dedicated arrow keys and arrows on an easy layer, and picks whichever fits the design intent best (owner, 2026-12-19). Decided: no dedicated arrow keys; hold a modifier for arrows on W, A, S and D (owner, 2026-12-22). = [ ] \\ and ` on a layer; / keeps its own key next to right Shift (owner, 2026-12-23). | US-1 | I: layout drawing against the list. O: paper layout test. |
| R-41 | S | Thumb keys meet the thumb at a natural angle: at least a sculpted thumb keycap whose top slopes toward the thumb (the owner's printed cap on the Nocfree Lite is the reference); an angled thumb cluster like the ZSA Moonlander's is compared at concept (owner, 2026-12-21). The cluster's benefits per the owner: the angle is adjustable, and every thumb key (incl. the mouse buttons) tilts together. | US-1, US-13 | O: printed thumb cap tried on the current keyboard, then on Rev A. |

## Pointing
| ID | Pri | Requirement | Story | Test |
|---|---|---|---|---|
| R-10 | M | Pointing stick in the right half, between the home-row keys, usable without moving the hand from home row, in the right hand, with the MW Labs Atlas as the reference (owner, 2026-12-20; the Atlas stick sits between Y, U, H and J, checked 2026-12-22). Exact spot: Q10. It fully replaces the mouse or trackball: the right hand never leaves the keyboard to point (owner, 2026-12-20). | US-3, US-13 | D: move the cursor across the screen with the hands on home row. O: one full work week with no mouse or trackball on the desk. |
| R-11 | M | Left and right click reachable without leaving home row (placement: paper layout test). | US-3 | D: click, right-click and drag without lifting the hands. |
| R-18 | M | Scroll up, down and sideways without leaving home position, as easily as the owner's current hold-a-key-and-roll trackball. Main method: a left-hand pointing stick (R-42, owner, 2026-12-22). Backups: hold a key and use either stick, or turn the knob (R-14). Thumbwheel, tiny trackpad and touch strip dropped as duplicates (2026-12-22). | US-3, US-13 | D: scroll a long document and a wide sheet without lifting the hands. O: preferred over today's trackball scrolling. |
| R-19 | M | Minimise hand travel and wrist ulnar deviation (sideways bend) between typing and pointing: pointing and clicking happen from home position, with no reach to a separate device. Key driver for the built-in pointing stick. | US-3, US-13 | O: a work day with no mouse on the desk. I: no layout or posture that needs the wrist bent sideways to reach the stick or click keys. |
| R-42 | M | A second pointing stick in the left half, used for scrolling (any function set in software) (owner, 2026-12-22). Position chosen on the paper layouts from the mirrors of the right-hand candidates. | US-3, US-13 | D: scroll a long document and a wide sheet with the left stick while the right stick points. |

## Screen, knob, lights
| ID | Pri | Requirement | Story | Test |
|---|---|---|---|---|
| R-12 | M | Screen on the keyboard, driven by firmware and companion software. Content is configurable, not fixed. Unlit 1.28 in Sharp memory LCD on the left half's inner edge, beside 5 and T (owner, 2026-12-30, behind a hexagon window), with unfitted edge-LED footprints for a later light (decision 2026-12-22, replaces the Azumo front-lit choice). | US-4, US-7 | D: change a screen layout from the keymap or web page, see it on Rev A. |
| R-13 | M | Every control and display is fully software-configurable: what the screen shows, what the knob does, and what each light means are set in software, not fixed in hardware (owner, 2026-12-20). Example content only: notifications, next meetings, volume shown while it changes, stretch reminder (US-8), layer status. | US-4, US-7, US-8 | D: change what the screen shows and what a control does from the web page, no firmware build. |
| R-14 | N | A rotary knob (with push) if it fits the design nicely; fully software-configurable, any function per layer (volume, scroll, zoom, brightness and more). Not a hard requirement (owner, 2026-12-20). Place: right half beside N, just above the fold, a low hexagon in line with the thumb keys, for thumb or index finger (owner, 2026-12-31). No dimple (owner, 2026-12-22). | US-5, US-7 | D: two different functions on two layers. |
| R-15 | S | Low-profile notification lights, meaning set in software; hidden or quiet when off (ideas: light line in the case edge, hidden-until-lit dot, glowing key, desk glow, dot glyph; shown at concept). The screen covers notifications if none fits (owner, 2026-12-20). Chosen: seven hidden lights, six around one, next to the screen (owner, 2026-12-30). | US-4, US-10 | D: a light shows a test notification. O: owner likes it in a dim room. |
| R-16 | S | A light under each of the 56 keys, soft tint only, colour set per key in software and able to change while a thumb key is held (owner, 2026-12-31; replaces "no per-key backlight"). All key caps are white. Hand-soldered: [key-lights.md](key-lights.md). | US-7, US-10 | D: tint one key, then see W, A, S, D light up while the Arrows key is held. O: owner can tell the colours apart in office daylight. |
| R-17 | S | A mic mute key for meetings, working on the work laptop with nothing installed (e.g. Teams Ctrl+Shift+M or Windows 11 Win+Alt+K); a mute light if it can show the true state (owner, 2026-12-20). | US-2, US-6 | D: mute and unmute a Teams call on the work laptop. |
| R-40 | N | (Dropped from Rev A 2026-12-31: its room goes to the mute button.) Haptic feedback: a soft tick for clicks, layer changes or notifications, set in software (owner, 2026-12-20). | US-3, US-4 | D: tick felt on a click and on a layer change. O: owner likes it. |

## Connection, firmware, software
| ID | Pri | Requirement | Story | Test |
|---|---|---|---|---|
| R-20 | M | Wired USB-C to the computer for Rev A. Halves linked by a cable. | US-6 | D. |
| R-21 | N | Wireless considered after Rev A if it doesn't compromise the screen and pointing stick. | US-10 | A: power study after Rev A. |
| R-22 | M | Open firmware (QMK proposed; GPL-2.0, licence decision at PDR), keymap editable by the owner. | US-7, US-9 | D: owner changes one key, builds and flashes. |
| R-23 | M | Works on Windows (primary: the work laptop). | US-6 | D: full day of use on the work laptop. |
| R-24 | M | Companion software, Windows first, with no installer (a web page using WebHID is the lead option), that sends data to the keyboard (notifications, music, calendar, reminders). | US-4, US-6 | D: page opened in Edge on the work laptop sends data with no install or admin rights. |
| R-25 | M | Keyboard and pointing stick work on a managed work laptop with no drivers (standard USB HID). | US-6 | D: plug in to the work laptop, type and point within 10 s. |
| R-26 | M | No .exe or installer tools. Keymap and settings are code in this repo or set from a web UI. | US-6, US-7 | I: repo and docs. |
| R-27 | S | Works on macOS. | US-12 | D: type, point and knob on the owner's Mac. |
| R-28 | S | Calendar via ICS link, shared with the alarm clock (one approach, studio lesson candidate). | US-4 | D: next 3 meetings from an ICS link. |
| R-29 | M | As easy to reprogram as the owner's current keyboard and trackball: remap keys, layers, knob and pointing settings live from a browser page, without building firmware (Vial-style). | US-7 | D: owner remaps a key and changes pointer speed from a browser on the work laptop in under 2 minutes, no build. |

## Build and product
| ID | Pri | Requirement | Story | Test |
|---|---|---|---|---|
| R-30 | M | Case 3D-printed for Rev A, by a friend (small parts) or an online or local service shipping to BC. | US-11 | I: quote that ships to Vernon. |
| R-31 | S | Final vision: a machined wood case (owner, 2026-12-20). The printed Rev A case is designed so a wood version fits later without a new PCB. | US-10, US-11 | I: CAD review at CDR (mount points, heights, wall thickness for wood). |
| R-32 | M | Hand-solderable assembly where possible; fine-pitch parts machine-assembled by the PCB fab. | US-9, US-11 | I: BOM and PCB review at CDR. |

## Design checks (studio RULES sec 10)
All musts (owner, 2026-12-20). Goal is `personal`, so obsolescence is otherwise a light check. Environmental levers are in the order of studio `PROCESS.md`: lasting and fixable first.

| ID | Pri | Requirement | Story | Test |
|---|---|---|---|---|
| R-60 | M | **Hot-swap switches**: every switch sits in a socket and comes out with a puller, no soldering. *[enviro]* | US-9 | D: swap one switch on Rev A in under a minute. |
| R-61 | M | **Standard cables**: USB-C to the computer, and an off-the-shelf cable between halves that is safe to unplug while powered. *[enviro]* | US-6, US-9 | I: cables are catalogue parts. D: unplug and replug the link cable while typing; nothing resets badly or breaks. |
| R-62 | M | **Opens with screws**: case, plate and PCB held by screws (threaded inserts), no glue. Screen, pointing stick, knob and controller come out without desoldering where a connector or header costs little. *[enviro]* | US-9, US-11 | I: CAD and BOM at CDR. D: Rev A taken apart and rebuilt with a screwdriver. |
| R-63 | M | **Low power**: under 100 mA from USB with the screen on and the key lights' power cut, under 300 mA with all 56 key lights softly tinted (raised 2026-12-31 for R-16; a basic USB port gives 500 mA), so it runs from any laptop port and stays ready for wireless later. *[enviro]* | US-6, US-11 | T: USB power meter, typing with screen and LEDs on. |
| R-64 | M | **Buyable here**: every key part (switches, caps, controller, pointing stick, screen, knob, cables, PCB fab) ships to a BC individual at a sane landed cost. Salvaged parts don't count as a source. | US-9, US-11 | I: every BOM line has a Vernon-reachable source and lead time at CDR. |
| R-65 | M | **Common standards, still made**: no part already NRND or EOL; Choc switch footprint, EC11-class encoder, a QMK-supported controller, USB-C. | US-9, US-11 | I: lifecycle column in the BOM at CDR. |
| R-66 | M | **No lock-in**: no vendor account, cloud service or closed app needed to use or reconfigure it. | US-7, US-9 | I. |
| R-67 | M | **Materials**: printed parts in one material each (no bonded mixes), recycled or plant-based filament where it meets strength and heat needs; no PVC; plastic parts marked. *[enviro]* | US-9, US-10 | I: print spec and BOM. |

## Feel
From the feel words (quiet, efficient, simple; owner, 2026-12-20) and moments in `inspiration.md`. Tested by the owner trying a sample, print or mockup.

| ID | Pri | Requirement | Story | Test |
|---|---|---|---|---|
| R-90 | M | Each press is soft, short and quiet, close to a MacBook key: no rattle, no click, no ping. | US-1, US-2 | O: switch sampler, then one printed key cluster. |
| R-91 | S | If there is a knob (R-14), it feels weighty and smooth, with soft detents; it never wobbles. | US-5 | O: two or three knob samples before CDR. |
| R-92 | S | The screen reads like paper and doesn't glow in a dim room. | US-4, US-10 | O: screen samples side by side at concept. |
| R-93 | M | Each half sits planted: on the MagSafe tents it doesn't slide, rock or twist while typing hard (see R-08). | US-1, US-10 | O: printed case on the tents. |
| R-94 | S | Looks calm on a desk: no logos on the face, one quiet accent at most. Screws on top are fine (owner, 2026-12-20). | US-10 | O: render, then the printed case. |

## Open questions (all for concept; none blocks SRR)
- Q2. Screen type: trade study at concept (colour LCD, e-ink, memory LCD). E-ink refreshes slowly, which matters for live feedback like volume.
- Q3. Mouse buttons: picked at the paper layout test after concept (decision 2026-12-19).
- Q4. Hand size: dropped (owner, 2026-12-20). Stagger is an ergonomic choice, checked on printable paper layouts after concept.
- Q5. Data sources without an installed app: calendar via ICS (same as the alarm clock), music via its web API, notifications via a browser page.
- Q6. Familiar keys (R-09): answered 2026-12-20. Number row physical; F-keys and Home/End/PgUp/PgDn on layers; arrows shown two ways at concept.
- Q7. Scrolling (R-18): creative options at concept.
- Q8. Controls are wide open (owner, 2026-12-20). Simplified 2026-12-22 (owner: "Let's simplify if they don't add value"): with two pointing sticks, the concept review shows a plain rotary knob with push, magnet ideas and the low-profile light ideas. Dropped as duplicates of the sticks and keys: knob-joystick, touch-sensing case, thumb touch strip, thumbwheel, tiny trackpad (page: https://claude.ai/artifact/GwSerRSzRWiFKJcsZMijVa). Rejected earlier: presence sensor, scroll-only mini trackball, pressure-sensing magnetic keys.
- Q9. Thumb-key angle (R-41, added 2026-12-21): concept review compares a sculpted thumb keycap with an angled thumb cluster, with cost. **Answered 2026-12-30:** the whole cluster sits on its own plane, tilted at a fixed angle, 15° to start (docs/decisions.md).
- Q10. Exact pointing-stick position (R-10, added 2026-12-21): concept review shows 4 candidates (A inner low, between H, J, N and M, like a ThinkPad; B centre, between J, K, M and comma; C upper, between U, I, J and K; D inner high, between Y, U, H and J, like the Atlas; studio #64). Left stick (R-42): the mirror spots, A' between F, G, V and B; B' between D, F, C and V; C' between E, R, D and F; D' between R, T, F and G, then the owner picks on the printable paper layouts in early January, before PCB layout. Preference 2026-12-22: C and C′, to be confirmed on paper.

## Two-way check (draft for SRR)
- R-62 (screws, repairable) against R-94 (calm look): screws on top are allowed (owner, 2026-12-20), so repair access wins; neat, even screw placement keeps it calm.
- R-60 (hot-swap sockets) adds about 1.5 mm under each key against R-05 (low profile): accepted; Choc hot-swap is the thinnest socket there is.
- R-15 (LEDs) against R-94 (calm): LEDs stay off unless something needs the owner, and dim.
- R-14 (knob) and R-18 (scrolling) against "simple": controls stay few; the concept review picks the one or two that earn their place.
- No requirement without a story, no story without a requirement (checked 2026-12-20).
