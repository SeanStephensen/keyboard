"""One-piece reach dummies of Lim, one per half, from the review model (mech/review/model.py).
Outside shape, key tops, key gaps, folds, dips, stick caps, knob and mute button are the model's own. The half stands in its
everyday desk position (foot at the outer front) and is filled down to the desk, so it prints flat with no supports and needs no foot.
Run: python3 dummy.py L   and   python3 dummy.py R   (about a minute each). Needs build123d, shapely, numpy, scipy.
Writes ../out/reach/lim-reach-dummy-<side>.stl and out/pose-<side>.json."""
import os, sys, json, math
os.environ.setdefault('LIM_PITCH', '19')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'review'))
import numpy as np
from scipy.spatial import ConvexHull
from shapely.ops import unary_union
from shapely.geometry import box as sbox
from shapely import affinity
import model as m
from build123d import *

side = sys.argv[1]; name = {'L': 'left', 'R': 'right'}[side]
GAP_Z = 12.4                    # the gaps between keys go this deep (key tops are at 16.3)
TOP = m.PCB_T + m.CAP_Z1
M = m.build(); h = m.half(side); TL = m.tilter(h); fold = h['tilt']['fold']; sx, sy = h['stick']

# ---- desk position: the plane the real case, foot and rubber rest on, under the centre of mass
pts, vol, mom = [], 0, np.zeros(3)
for k, ps in M.items():
    if not (k.endswith('_' + side) or (side == 'L' and k in ('screen', 'host_usbc', 'light_board'))) or k.startswith('plug'): continue
    for s, _ in ps:
        v = s.volume; c = s.center(CenterOf.MASS); vol += v; mom += v*np.array([c.X, c.Y, c.Z])
        if k.startswith(('shell', 'floor', 'desk_foot', 'foot_rubber')): pts += [(p.X, p.Y, p.Z) for p in s.tessellate(.05, .2)[0]]
pts = np.array(pts); com = mom/vol; hull = ConvexHull(pts)
best = None
for eq, tri in zip(hull.equations, hull.simplices):
    n = eq[:3]
    if n[2] > -0.5: continue
    z = -(eq[3] + n[0]*com[0] + n[1]*com[1])/n[2]
    if best is None or z > best[0]: best = (z, -n, tri)       # lower hull is convex: the facet under the centre of mass is the highest plane
_, n, tri = best
touch = [[round(float(x), 1) for x in pts[i]] for i in tri]
up = Vector(*n); xd = Vector(1, 0, 0); xd = (xd - up*xd.dot(up)).normalized()
desk = Plane(origin=tuple(pts[tri[0]]), x_dir=tuple(xd), z_dir=tuple(up))

# ---- body: the case outside, filled down past the desk
main_out = h['case'].intersection(sbox(-500, fold, 500, 500)); main_out = max(getattr(main_out, 'geoms', [main_out]), key=lambda g: g.area)
_, _, _, tout = m.thumb_tray_local(h)
half_space = m.box(-500, 500, fold-400, fold, -200, 200).rotate(Axis((0, fold, h['tilt']['pz']), (1, 0, 0)), h['tilt']['deg']/2)
body = m.prism(main_out, -40, m.COVER_Z1) + (TL(m.prism(tout, -40, m.COVER_Z1)) & half_space)

def plan(k):
    return affinity.translate(affinity.rotate(m.accent_outline(k), k['rot'], origin=(0, 0)), k['x'], k['y'])
area = unary_union([plan(k).buffer(1.3, join_style=2) for k in h['keys'] if not k['thumb']] + [m.stick_opening(sx, sy).buffer(0.3)])
th_area = unary_union([plan(k).buffer(1.3, join_style=2) for k in h['keys'] if k['thumb']])
body = body - m.prism(area, GAP_Z, 30) - TL(m.prism(th_area, GAP_Z, 30))

# ---- keys, solid, with the model's folds and dips
def key(k):
    ol = plan(k); q = m.prism(ol, GAP_Z-1, TOP)
    if math.hypot(k['x']-sx, k['y']-sy) < 16: q -= m.prism(m.stick_opening(sx, sy), 0, 30)
    at = lambda s, r=0: Pos(k['x'], k['y'], 0)*Rot(0, 0, r)*s
    if k['lab'] in ('F', 'J'): q -= at(Pos(0, 4.8, TOP)*Rot(-15, 0, 0)*m.box(-15, 15, 0, 14, 0, 6))
    if k['thumb']:
        for d in m.THUMB_DIPS[(side, k['lab'])]: q -= at(Pos(6.5, 0, TOP)*Rot(0, 15, 0)*m.box(0, 16, -25, 25, 0, 6), -d)
        q = TL(q)
    return q
worst = 0
mk, tk = [x for x, _ in M[f'keycaps_{side}']], [x for x, _ in M[f'thumb_keycaps_{side}']]
for k in h['keys']:
    q = key(k); real = (tk if k['thumb'] else mk).pop(0)
    r = real - q; worst = max(worst, getattr(r, 'volume', 0) if r is not None else 0)          # nothing of the real cap sticks out of the dummy key
    a, b = real.bounding_box(), q.bounding_box(); worst = max(worst, abs(a.max.Z-b.max.Z), abs(a.min.Y-b.min.Y) if not k['thumb'] else 0, abs(a.max.X-b.max.X))
    body += q
# ---- stick cap, knob, mute button
body += m.cyl(sx, sy, GAP_Z-1, M[f'stick_cap_{side}'][0][0].bounding_box().max.Z, m.TP_CAP_R)
if side == 'R':
    for nm in ('knob', 'mute_cap'):
        s = M[nm][0][0]; b = s.bounding_box(); f = s.faces().sort_by(Axis.Z)[-1]
        f = Face(f.outer_wire()); body += extrude(f, amount=b.max.Z-10, dir=(0, 0, -1))

out = desk.location.inverse()*body
out = out & m.box(-400, 400, -400, 400, 0, 100)
b = out.bounding_box(); out = Pos(-b.center().X, -b.center().Y, 0)*out
sol = out.solids(); print(side, 'solids', len(sol), 'valid', out.is_valid, 'cap mismatch', round(worst, 3))
assert len(sol) == 1 and out.is_valid
b = out.bounding_box()
d = os.path.join(HERE, '..', 'out', 'reach'); os.makedirs(d, exist_ok=True); os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
export_stl(sol[0], os.path.join(d, f'lim-reach-dummy-{name}.stl'), tolerance=.03, angular_tolerance=.2)
inv = desk.location.inverse()
H = lambda x, y, z, t=False: round(((inv*(TL(Pos(x, y, z)*Box(.001, .001, .001)) if t else Pos(x, y, z)*Box(.001, .001, .001)))).center().Z, 1)
info = dict(size=[round(v, 1) for v in (b.size.X, b.size.Y, b.size.Z)], volume_cm3=round(out.volume/1000), touch=touch,
            slope_away=round(math.degrees(math.atan2(-n[1], n[2])), 2), slope_side=round(math.degrees(math.atan2(n[0], n[2])), 2),
            key_top_height={k['lab']+('*' if k['thumb'] else ''): H(k['x'], k['y'], TOP, k['thumb']) for k in h['keys']})
json.dump(info, open(os.path.join(HERE, 'out', f'pose-{side}.json'), 'w'), indent=1); print(json.dumps(info))
