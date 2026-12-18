# Keyboard: project memory

Follow `~/Documents/Projects/studio/RULES.md` before working here (it covers reading other projects and studio lessons).
No personal info in this repo: it is public.

## Goal
Personal use, a product is not ruled out after prototypes. A split, semi-staggered, silent, low-profile keyboard with a trackpoint in the right half, a configurable screen, a knob and notification LEDs. Used mainly on a Windows work laptop; macOS is a bonus.

## Status
- Stage: 0 Kickoff
- Last gate passed: none
- Next step: owner reviews `docs/requirements.md` (SRR draft) and answers open questions; then concept stage with screen trade study (colour LCD / e-ink / memory LCD)
- Budget: Tier B, CAD 600–900 (own design, one PCB re-spin, 3D-printed case). Wood case revisited after Rev A.

## Key decisions (details in docs/decisions.md)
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
