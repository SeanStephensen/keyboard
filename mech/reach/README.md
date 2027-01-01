# Reach test (paused 2027-01-01, work in progress)

Lets the owner feel Lim's real layout before the board is drawn.

Done: `dummy.py` writes one solid printable piece per half to `../out/reach/` (159 x 123 x 24 and 147 x 123 x 26 mm), standing in the everyday desk position, flat underneath, no foot needed. Keys compared with the review model: they match, except the raised line on F and J (below). STLs not yet looked at in a slicer or render.

Next:
1. Render both dummies and check them by eye.
2. Paper sheets, US Letter at 100 %: one page per half with a 100 mm ruler and a bank card outline (85.6 x 54 mm). Cut at the fold. The thumb keys go on a folded card wedge (15 degrees, about 16 mm high at the back) that can slide along the fold, with a mm scale on both, so "move it 5 mm out" can be read off. Unfolded at key-top height, the thumb keys move 0.71 mm towards the typist.
3. One-page checklist with verdicts ("fine" or "move it this way"): each thumb key, Space against left click, both sticks, knob, mute, and the left thumb set sitting 9.5 mm further in.
4. Open a pull request.

Model fault to report to the 3D review: F and J still carry the old 0.5 mm raised line as well as the far-edge fold. In `mech/review/model.py` the `elif MUTE and k['lab'] in ('F', 'J')` hangs off the thumb-dip `if`, so it also runs when the fold is on.
