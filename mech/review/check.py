"""Fit checks for the Lim review model, at the spacing set by LIM_PITCH.
1. Every piece against every other piece (overlap volume).
2. Each step's parts slid in along their direction, against what is already in place.
3. Clearances that matter for use: stick to switches and keycaps, knob to keycaps, heights.
Writes out/checks-<pitch>.json. Run: LIM_PITCH=19 python3 check.py"""
import os, json, math, itertools
from build123d import *
import model
from model import HERE
M = model.build(); PITCH = model.PITCH
STEPS = json.load(open(os.path.join(HERE, os.environ.get('LIM_STEPS', 'steps.json'))))
def bb(s): b = s.bounding_box(); return (b.min.X, b.max.X, b.min.Y, b.max.Y, b.min.Z, b.max.Z)
def hit(a, b, m=.05): return all(a[2*i]+m < b[2*i+1] and b[2*i]+m < a[2*i+1] for i in range(3))
def vol(a, b):
    try:
        r = a & b
        return 0 if r is None else (r.volume if hasattr(r, 'volume') else sum(x.volume for x in r))
    except Exception: return 0
P = [(k, i, s, bb(s)) for k, ps in M.items() for i, (s, _) in enumerate(ps)]
over = {}
for (ka, ia, a, ba), (kb, ib, b, bbx) in itertools.combinations(P, 2):
    if ka == kb or not hit(ba, bbx): continue
    v = vol(a, b)
    if v > 0.5: over[(ka, kb)] = round(over.get((ka, kb), 0)+v, 1)
bad = []
for k in M:
    if k.startswith(model.PRINTED):
        for q, _ in M[k]:
            n = len(q.solids()) if hasattr(q, 'solids') else 1
            if n != 1 or not q.is_valid: bad.append((k, n, q.is_valid))
print('PRINTED PARTS NOT ONE VALID SOLID:', bad or 'none')
print('OVERLAPS (mm3)'); [print(' ', a, b, v) for (a, b), v in sorted(over.items())]
# ---- assembly paths
blocked, done, BENCH = [], [], set(); PLACED = False
for st in STEPS:
    d = st.get('dir'); dist = st.get('dist', 40)
    if d:
        for p in st['adds']:
            if p not in M or p in st.get('fixed', []): continue
            worst = (0, None, 0)
            env = [q for q in done if q not in BENCH or PLACED] if not st.get('bench') else [q for q in done if q in BENCH]
            for n in range(1, 6):
                off = [-c*dist*n/5 for c in st.get('dirs', {}).get(p, d)]
                for s, _ in M[p]:
                    t = Pos(*off)*s; tb = bb(t)
                    for q in env:
                        for u, _ in M.get(q, []):
                            if hit(tb, bb(u)):
                                v = vol(t, u)
                                if v > worst[0]+.5: worst = (round(v, 1), q, round(dist*n/5))
            if worst[0] > 1: blocked.append((st['title'], p, *worst))
        for p in st.get('moves', []):
            worst = (0, None, 0)
            for n in range(1, 6):
                off = [-c*dist*n/5 for c in d]
                for s, _ in M.get(p, []):
                    t = Pos(*off)*s; tb = bb(t)
                    for q in done:
                        if q in st['moves'] or q in BENCH: continue
                        for u, _ in M[q]:
                            if hit(tb, bb(u)):
                                v = vol(t, u)
                                if v > worst[0]+.5: worst = (round(v, 1), q, round(dist*n/5))
            if worst[0] > 1: blocked.append((st['title'], p, *worst))
    done += [p for p in st['adds'] if p in M]
    if st.get('bench'): BENCH.update(p for p in st['adds'])
    if st.get('moves'): PLACED = True
print('BLOCKED ON THE WAY IN'); [print(' ', *b) for b in blocked]
missing = set(M)-set(done); print('not in any step:', missing or 'none')
# ---- clearances
def min_gap_plan(c, r, rects):
    """Smallest plan gap between a circle and keycap rectangles."""
    from shapely.geometry import Point
    return min(Point(*c).buffer(r, 64).distance(q) for q in rects)
out = {}
from shapely.geometry import Point
for side in 'LR':
    h = model.half(side); sx, sy = h['stick']
    rects = [model.srect(k['x'], k['y'], k['w'], k['h'], k['rot']) for k in h['keys']]
    housings = [model.srect(k['x'], k['y'], 15.0, 15.0, k['rot']) for k in h['keys']]
    rod = min(Point(sx, sy).distance(q) for q in housings) - 1.0
    cap = min(Point(sx, sy).distance(q) for q in rects) - model.TP_CAP_R
    opening = model.stick_opening(sx, sy)
    depth = max(q.intersection(opening).bounds[2]-q.intersection(opening).bounds[0] if q.intersects(opening) else 0 for q in rects)
    o_clear = Point(sx, sy).distance(opening.exterior) - model.TP_CAP_R
    caps = []
    for k in h['keys']:
        ol = model.accent_outline(k)
        q = model.affinity.translate(model.affinity.rotate(ol, k['rot'], origin=(0, 0)), k['x'], k['y']) if ol is not None else model.srect(k['x'], k['y'], k['w'], k['h'], k['rot'])
        caps.append((k['lab'], q, model.is_accent(k)))
    acc_gap = {lab: round(min(q.distance(q2) for l2, q2, _ in caps if l2 != lab), 2) for lab, q, a in caps if a}
    o_t = {}
    if h.get('tilt'):   # tilted thumb block: pressed thumb caps against the bottom row, board gap at the fold, heights
        M_ = M; side_ = side
        def sol(key): return [s for s, _ in M_[key]]
        import math as _m
        t = _m.radians(h['tilt']['deg']); dn = (0, _m.sin(t)*2.8, -_m.cos(t)*2.8)
        main_caps = sol(f'keycaps_{side_}'); thumbs = sol(f'thumb_keycaps_{side_}')
        o_t['thumb_cap_pressed_to_bottom_row'] = round(min(min((Pos(*dn)*a).distance(b) for b in main_caps) for a in thumbs), 2)
        o_t['thumb_cap_to_bottom_row'] = round(min(min(a.distance(b) for b in main_caps) for a in thumbs), 2)
        o_t['thumb_board_to_main_board'] = round(sol(f'thumb_board_{side_}')[0].distance(sol(f'pcb_{side_}')[0]), 2)
        o_t['lift'] = model.LIFT
        o_t['thumb_key_top_low'] = round(min(a.bounding_box().max.Z for a in thumbs), 1)
    sq_gap = round(min([q.distance(q2) for (l1, q, a), (l2, q2, b) in itertools.combinations(caps, 2) if not a and not b] or [9]), 2)
    o = dict(stick_rod_to_switch_flange=round(rod, 2), stick_cap_to_uncut_caps=round(cap, 2), notch_depth_max=round(depth, 2), stick_cap_to_opening=round(o_clear, 2), accent_gap=acc_gap, square_cap_gap=sq_gap,
             stick_cap_top_above_keys=round(model.SENS_TOP+model.STICK_H+model.STICK_X-model.TP_CAP_IN+model.TP_CAP_H-(model.PCB_T+model.CAP_Z1), 2), stick_extension=round(model.STICK_X, 1),
             key_top=round(model.PCB_T+model.CAP_Z1+model.LIFT, 1), **o_t)
    if h['knob']:
        o['knob_to_caps_plan'] = round(min_gap_plan(h['knob'], 10.5, rects), 2)
        o['knob_top'] = round(model.COVER_Z1+2.3+model.KNOB_H, 1)
    elif side == 'R' and model.SCROLL != 'knob':
        kq = Compound(children=[q for q, _ in M['knob']]).bounding_box()
        kc = ((kq.min.X+kq.max.X)/2, (kq.min.Y+kq.max.Y)/2)
        from shapely import affinity as _af
        ols = [_af.translate(_af.rotate(model.accent_outline(k), k['rot'], origin=(0, 0)), k['x'], k['y']) if model.accent_outline(k) is not None else model.srect(k['x'], k['y'], k['w'], k['h'], k['rot']) for k in h['keys']]
        o['knob_to_caps_plan'] = round(min_gap_plan(kc, 17.5/math.sqrt(3), ols), 2)     # through a full turn (circle over the points), cap outlines in plan (thumb caps unfolded)
        o['knob_top'] = round(kq.max.Z, 1)
    for px, py in model.corner_posts(h):
        o.setdefault('screw_head_to_housing', []).append(round(min(Point(px, py).distance(model.srect(k['x'], k['y'], 13.8, 13.8, k['rot'])) for k in h['keys']) - 1.75, 2))
    from shapely.geometry import box as sb
    x0, y0, x1, y1 = model.outline(h).buffer(3.5).bounds; o['size'] = f'{x1-x0:.0f} x {y1-y0:.0f} mm'
    out[side] = o; print(side, o)
json.dump({'pitch': PITCH, 'overlaps': [[a, b, v] for (a, b), v in over.items()], 'blocked': blocked, 'clear': out},
          open(os.path.join(HERE, f'out/checks-{PITCH}.json'), 'w'), indent=1)
