# Ergonomic keyboard: requirements (draft for SRR)

Draft 2, 2026-12-18. From the owner's kickoff answers. Priorities: **M** must, **S** should, **N** nice to have.
Budget: Tier B (own design, CAD 600–900), starting with a 3D-printed case. A wood case is revisited after the Rev A prototype.
Goal: perfect fit for personal use. A small batch or product is not ruled out after prototypes, so avoid choices that block it (see R-50s).

## Feel
Filled from the feel words and moments in `inspiration.md`. A feel requirement is tested by the owner trying a sample, print or mockup.

| ID | Pri | Requirement |
|---|---|---|
| | | |

## Layout and feel
| ID | Pri | Requirement |
|---|---|---|
| R-01 | M | Split keyboard, two halves. |
| R-02 | M | Semi-staggered layout: column positions between row-stagger and ortholinear, tuned to the owner's hands. Needs a custom PCB. |
| R-03 | M | Low learning curve: letter keys and common punctuation stay close to a standard keyboard (Nocfree Lite feel is the reference). No unusual Shift or / placement. |
| R-04 | M | Silent switches, office-quiet. Reference: Nocfree Lite silent linears and the MacBook keyboard. |
| R-05 | S | Low profile, MacBook as inspiration (scissor switches aren't sold for DIY, so a COTS equivalent). Proposed: Kailh Choc silent linears (Choc v1 Ambients or a Choc v2 silent). |
| R-06 | S | Custom-shaped keycaps. Rev A: 3D-printed (resin) caps from our own CAD. Moulded caps only if it becomes a product. |
| R-07 | S | Thumb keys on each half, including mouse buttons on the right (or left) thumb. Exact use decided in the layout study. |
| R-08 | N | Tenting not required (the owner uses magnetic stands). Keep the base flat and compatible with them. |

## Pointing, screen, knob, lights
| ID | Pri | Requirement |
|---|---|---|
| R-10 | M | Trackpoint in the right half, between the home-row keys, usable without moving the hand from home row. |
| R-11 | M | Left and right mouse click plus a scroll mode, reachable without leaving home row (thumb keys or a layer). |
| R-12 | M | Screen on the keyboard, fully driven by firmware and a computer-side app. Content is configurable, not fixed. |
| R-13 | S | Screen content, first set: notifications (e.g. Claude needs input, new email), Spotify now playing and volume, next 3 calendar meetings, stretch-break reminder, live WPM, layer and modifier status. |
| R-14 | M | One rotary knob (with push) whose function is set in firmware; different functions per layer or modifier (volume, brightness, scroll). |
| R-15 | S | A few notification LEDs, controllable from the computer-side app. |
| R-16 | N | No per-key backlight (saves cost). Optional in a later revision. |

## Connection, firmware, software
| ID | Pri | Requirement |
|---|---|---|
| R-20 | M | Wired USB-C to the computer for Rev A. Halves linked by a cable. |
| R-21 | N | Wireless considered after Rev A if it doesn't compromise the screen and trackpoint. |
| R-22 | M | Open firmware (QMK proposed), keymap editable by the owner. |
| R-23 | M | Works on Windows (primary: work laptop). macOS is a bonus (S). |
| R-25 | M | Works on a managed work laptop: keyboard and trackpoint need no drivers. |
| R-26 | M | No .exe or installer tools. Keymap and settings are code in this repo or set from a web UI (e.g. a WebHID page in Edge/Chrome). |
| R-24 | M | Companion software, Windows first, with no installer (a web page using WebHID is the lead option), that sends data to the keyboard (notifications, music, calendar, reminders). |

## Build and product
| ID | Pri | Requirement |
|---|---|---|
| R-30 | M | Case 3D-printed for Rev A, by a friend (small parts) or an online or local service shipping to BC. |
| R-31 | S | Case design allows a wood version later without a new PCB. |
| R-32 | M | Hand-solderable assembly where possible; fine-pitch parts machine-assembled by the PCB fab. |
| R-50 | S | Parts chosen are still in production and buyable in quantity (keeps a small batch possible). |

## Open questions
- Q2. Screen type: trade study at concept stage: colour LCD, e-ink, memory LCD (owner likes memory LCD).
- Q3. Mouse buttons: thumb keys, or keys right below the trackpoint like a ThinkPad?
- Q4. Hand size: measure hand length and finger lengths, to set the stagger. A printed paper layout test comes first.
- Q5. Data sources for the screen without an installed app: calendar via ICS link (same approach as the alarm clock), Spotify via its web API, notifications via a browser page. Confirm at concept stage.
