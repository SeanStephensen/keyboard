# Keyboard: project memory

Follow `~/Documents/Projects/studio/RULES.md` before working here (it covers reading other projects and studio lessons).
No personal info in this repo: it is public.

## Goal
Personal use, a product is not ruled out after prototypes. A split, semi-staggered, silent, low-profile keyboard with a trackpoint in the right half, a configurable screen, a knob and notification LEDs. Used mainly on a Windows work laptop; macOS is a bonus.

## Status
- Stage: 1 Brief (inspiration + requirements, studio PROCESS.md)
- Last gate passed: Kickoff (approved 2026-12-18, docs/reviews/KICKOFF.md)
- Next step (2026-12-19): brief draft 3 has user stories, design-check requirements (R-60s), test methods and a first inspiration board. Brief brainstorm with the owner under way (feel words quiet, efficient, simple); then SRR. No hand measurement: printable paper layouts after the concept review (early January) set the stagger check and mouse buttons. After that: concept stage with screen trade study (colour LCD / e-ink / memory LCD).
- Schedule risks (aggressive plan): paper layout test must land in early January; Chinese New Year 2027 (holiday 5–13 Feb) stalls Chinese PCB fabs from about late January, so the PCB order should go in by about 20 January or TRR slips to March; order a trackpoint module and switch sampler early as risk-reduction parts
- Budget: Tier B, CAD 600–900 (own design, one PCB re-spin, 3D-printed case). Wood case revisited after Rev A.

## Key decisions (details in docs/decisions.md)
Search `docs/decisions.md` before asking the owner anything, and log every answer there the same day (studio RULES.md section 13).
- 2026-12-18: Budget Tier B; printed case first, wood later if the layout is loved.
- 2026-12-18: Wired first; wireless only if it's easy.
- 2026-12-18: No .exe config tools: config as code or web UI.
- 2026-12-18: Repo is public from the first commit.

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
