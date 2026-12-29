# 3D design review model

Both halves of Lim, every part at its real size, plus the data for the review page in `site/review/`.

| File | What it holds |
|---|---|
| `model.py` | The parts and where they sit. Key positions come from `mech/lim_geom.py`, so spacing follows `LIM_PITCH` (`19` or `18x17`) |
| `parts.json` | What the page says about each part: exact part, size source, shop, price, stock date |
| `steps.json` | Assembly steps in order, with the direction each part goes in |
| `check.py` | Overlaps, whether each part can go in along its direction in build order, and use clearances (stick, knob, screws) |
| `export.py` | Problems found, then writes `site/review/model-<pitch>.json` |

Update the page (needs build123d and shapely), for each spacing:
`LIM_PITCH=19 python3 check.py && LIM_PITCH=19 python3 export.py`, then the same with `18x17`.

Options for the hexagon-accent trials: `LIM_ESC=hex`, `LIM_LCLICK=hex`, `LIM_STICKCAPS=hex`, `LIM_KNOB=hex`.

Look at it locally: `python3 -m http.server -d site/review`, then open the address it prints (add `?s=18x17` for the other spacing).

Sizes marked as estimates in `parts.json` (switch and keycap heights, stick length, socket height) are checked against parts in hand before the case is printed.
The page loads three.js 0.186.1 (MIT licence) from cdn.jsdelivr.net. Part outlines were read from the bR3iN/kicad_SK8707-01 and ceoloide/ergogen-footprints footprints as facts only; no code or files were copied.
