"""Writes each thumb keycap as its own STL in mech/out/caps/, so one cap can be reprinted in another colour (owner,
2026-12-31). Caps are untilted, centred on the origin, top up, skirt bottom on z = 0. Run: LIM_PITCH=19 python3 export_caps.py"""
import os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import model
from build123d import Axis, Pos, export_stl
M = model.build(); out = os.path.join(HERE, '..', 'out', 'caps'); os.makedirs(out, exist_ok=True)
for side, nm in (('L', 'left'), ('R', 'right')):
    h = model.half(side); t = h['tilt']; ax = Axis((0, t['pivot'], t['pz']), (1, 0, 0))
    labs = [k['lab'] for k in h['keys'] if k['thumb']]
    for lab, (q, _) in zip(labs, M[f'thumb_keycaps_{side}']):
        q = q.rotate(ax, -t['deg']); b = q.bounding_box(); q = Pos(-b.center().X, -b.center().Y, -b.min.Z) * q
        assert q.is_valid, lab
        f = os.path.join(out, f"lim-thumb-cap-{nm}-{re.sub('[^a-z0-9]+', '-', lab.lower()).strip('-')}.stl")
        export_stl(q, f); print(f, round(q.volume, 1), 'mm3')
