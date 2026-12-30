"""Lim design review model: both halves, every part at its real size, in its place.
Key positions come from mech/lim_geom.py, so the spacing follows LIM_PITCH ('19' or '18x17').
Sizes and where each came from are in parts.json; anything marked "est" there is a guess to check
against the part in hand. World coordinates: x to the right, y away from the typist, z up, mm.
The case floor's underside is z = 0."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import lim_geom as LG
from build123d import *
G = LG
from shapely.geometry import Polygon as SPoly, Point as SPoint, box as sbox
from shapely.ops import unary_union
from shapely import affinity

PITCH = G.PITCH
# ---- heights (see parts.json for sources) -------------------------------------------------
FLOOR = 2.0            # printed floor
CAV = 5.5              # floor top to board underside: sockets 1.8, stick sensor, Pico upside down
PCB_B = FLOOR + CAV    # board underside, z 7.5
PCB_T = PCB_B + 1.6    # board top, z 9.1
SW_LO, SW_FL, SW_TOP, SW_STEM = 2.2, 3.0, 5.0, 8.0   # stem stands 3 mm above the top housing so it can travel 2.8   # Choc: lower housing, flange, top housing, stem top above the board (est.)
CAP_Z0, CAP_Z1 = 5.9, 9.4                            # keycap skirt bottom and top above the board (est.): at full press the
                                                     # skirt stops just above the flange and the top plate just above the housing
WALL_TOP = PCB_T + 2.0                               # tray wall top
COVER_Z0, COVER_Z1 = PCB_T + 5.5, PCB_T + CAP_Z1     # top cover over the band and knob area
SOCK_H = 1.8                                         # Kailh hot-swap socket height (est.)
STICK_H = 11.5                                       # Sprintek SK8707-01-005 M2 stick, from the sensor board top (datasheet)
SENS_T = 1.0                                         # sensor board thickness (est.)
SENS_TOP = FLOOR + 1.6                               # sensor board top: 0.6 mm over the floor, below the sockets and diodes
STICK_X = PCB_T + CAP_Z1 - SENS_TOP - STICK_H        # M2 extension needed so the stick top is level with the key tops (cap 1 mm proud)
TP_CAP_R, TP_CAP_H, TP_CAP_IN = 3.5, 3.5, 2.5        # rubber cap: radius, height, depth the stick goes in (est.)
NOTCH_R = TP_CAP_R + 0.8                             # keycap cut-out around the stick
SHAFT = 15.0                                         # PEC11L-4215F shaft length (proposed; the 4220F on the list has 20)
BAND_L, BAND_R = 47.0, 25.0                          # inner band: left carries screen + Pico, right only the Pico
GAP = 60.0                                           # space between the halves on the desk (just for the view)
# LIM_KNOB=hex makes the knob a hexagon (not chosen; the knob stays round)
KNOB_SHAPE = os.environ.get('LIM_KNOB', 'round')
# Hexagon accents (owner, 2026-12-29): Escape and left click are square against their neighbours with a hexagon
# point on their open edge, and the stick openings are hexagons. LIM_ACCENTS=plain gives square caps and round openings.
ACCENTS = os.environ.get('LIM_ACCENTS', 'hex')
SLANT = 10.05      # est.: depends on the switch's top-housing size; measure on a real switch before printing

def accent_outline(k):
    """Plan outline of a keycap in its own frame (x right, y away from the typist), or None for a plain cap."""
    W, H = k['w']/2, k['h']/2; r3 = math.sqrt(3)
    A = SLANT   # slanted sides at 60 degrees, this far from the key centre: housing corner 8.75 + 0.3 clearance + 1.0 wall
    if ACCENTS != 'hex': return None
    if k.get('ol') is not None: return k['ol']
    if k['lab'] == 'Esc':       # open edge on the outer (left) side
        return SPoly([(W, H), (-(2*A-H)/r3, H), (-2*A/r3, 0), (-(2*A-H)/r3, -H), (W, -H)])
    if k['lab'] == 'L click':   # open edge towards the typist
        return SPoly([(-W, H), (W, H), (W, -(2*A-W)/r3), (0, -2*A/r3), (-W, -(2*A-W)/r3)])
    return None

def slant_edges(ol):
    """The two slanted edges of an accent outline (the ones that are neither horizontal nor vertical)."""
    from shapely.geometry import LineString
    c = list(ol.exterior.coords); out = []
    for p, q in zip(c, c[1:]):
        if abs(p[0]-q[0]) > 0.01 and abs(p[1]-q[1]) > 0.01: out.append(LineString([p, q]))
    return out

def stick_opening(sx, sy):
    """Opening in the caps around a stick: hexagon 12.5 mm across flats, points up, with the top and bottom points
    moved by half the stagger step so they land on the gaps between keys. Round if accents are off."""
    if ACCENTS != 'hex': return SPoint(sx, sy).buffer(NOTCH_R, 64)
    r = 12.5/math.sqrt(3); d = (G.HALF_STAGGER[2]-G.HALF_STAGGER[1])/2
    pts = [(r*math.cos(math.radians(a)), r*math.sin(math.radians(a))) for a in (90, 30, -30, -90, -150, 150)]
    pts[0] = (pts[0][0]-d, pts[0][1]); pts[3] = (pts[3][0]+d, pts[3][1])
    return SPoly([(sx+x, sy+y) for x, y in pts])
# Hexagon keys and the tilted thumb block (owner, 2026-12-30, keyboard PR 27/28): outlines come from hexplan.py.
# Left half's hexagons point up, right half's flat side up. Three thumb keys per side on a block tilted THUMB_TILT
# degrees, turning about the top edge of the nearest thumb cap. Thumb switch positions are NOT fixed yet: they come
# from hexplan's plan(), so moving them there moves everything here.
HEXACC = os.environ.get('LIM_HEXACC', 'six+flat+nohex+hstick+quad+fullhex+tilt+bend+near+cutall+nosteep+kflat')   # hexplan accents (owner 2026-12-30, keyboard PR 36)
THUMB_TILT = float(os.environ.get('LIM_TILT', '15'))
os.environ.setdefault('LIM', os.path.join(HERE, '..')); os.environ['TILT'] = str(THUMB_TILT)
sys.path.insert(0, HERE)
import hexplan
PLAN = {s: hexplan.plan(s, 'A', HEXACC) for s in 'LR'} if ACCENTS == 'hex' else None
THUMB_FLOOR = 1.2      # printed floor under the thumb sockets
KNOB_R, KNOB_H = 10.5, 8.0
HAPTIC = True                                        # owner 2026-12-29: the haptic tick is fitted in Rev A

PCB_C, BLACK, WHITE, METAL, CHIP = '#1f3d36', '#26282b', '#ecebe6', '#b8bbbd', '#34373b'
CASE_C, COVER_C, CAPC, ACC = '#d8d4c8', '#cbc6b8', '#f3f1ea', '#c7d3cf'
SWC, SOCKC, RED, BLUE, GOLD = '#5b7c99', '#d9d2c2', '#b33a2e', '#2c4a63', '#c8a24a'

def box(x0, x1, y0, y1, z0, z1): return Pos((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)*Box(x1-x0, y1-y0, z1-z0)
def cyl(x, y, z0, z1, r): return Pos(x, y, (z0+z1)/2)*Cylinder(r, z1-z0)
def prism(poly, z0, z1):
    """Extrude a shapely polygon (holes kept) between z0 and z1."""
    def face(p):
        f = Face(Wire.make_polygon([(x, y, 0) for x, y in list(p.exterior.coords)[:-1]], close=True))
        for h in p.interiors: f -= Face(Wire.make_polygon([(x, y, 0) for x, y in list(h.coords)[:-1]], close=True))
        return f
    ps = [poly] if poly.geom_type == 'Polygon' else list(poly.geoms)
    out = None
    for p in ps:
        s = extrude(Pos(0, 0, z0)*face(p), amount=z1-z0, dir=(0, 0, 1)); out = s if out is None else out+s
    return out
def srect(x, y, w, h, rot=0):
    return affinity.rotate(sbox(x-w/2, y-h/2, x+w/2, y+h/2), rot, origin=(x, y))

THUMBS = {'L': ['Bksp', 'Lower', 'Win/Mute', 'Raise'], 'R': ['Enter', 'Space', 'L click', 'R click']}
ACCENT_KEYS = ('L click', 'R click', 'Win/Mute', 'Mute')

def half(side):
    """Plan geometry of one half in world coordinates."""
    lay = G.layout(side, THUMBS[side])
    m = 1 if side == 'R' else -1
    rows = [k for k in lay['keys'][:24]]
    # inner edge of the key rows (x in page coordinates), then the band beside it
    if side == 'R': inner = min(k[0]-k[2]/2 for k in rows)-1.0; band = (inner-BAND_R, inner)
    else: inner = max(k[0]+k[2]/2 for k in rows)-0+1.0; band = (inner, inner+BAND_L)
    ox = (GAP/2 - band[0]) if side == 'R' else (-GAP/2 - band[1])
    W = lambda x, y: (ox+x, -y)
    keys = []
    if PLAN:      # cap outlines (hexagons, widened edge keys, three thumb keys) from hexplan, in the key's own frame
        for c in PLAN[side]['caps']:
            X, Y = W(c['x'], c['y']); ol = affinity.scale(affinity.translate(c['p'], -c['x'], -c['y']), 1, -1, origin=(0, 0))
            keys.append(dict(x=X, y=Y, w=G.KW, h=G.KH, rot=-c['rot'], lab=c['lab'], thumb=c['thumb'], ol=ol))
    else:
        for x, y, w, h, rot, lab, acc, sub in lay['keys']:
            X, Y = W(x, y); keys.append(dict(x=X, y=Y, w=w, h=h, rot=-rot, lab=lab, thumb=len(keys) >= 24))
    sx, sy = W(*lay['spots']['C'])
    y_back = -(-G.KH/2-1.0)               # back edge of the rows (world y)
    y_front = -(3*G.P[1]+G.KH/2+1.0)      # front edge of the bottom row
    bx0, bx1 = ox+band[0], ox+band[1]
    knob = W(*(PLAN[side]['knob'] if PLAN else lay['knob'])) if lay['knob'] else None
    tilt = None
    if PLAN:      # fold line and pivot: top edge of the nearest thumb cap, at key-top height
        th = [k for k in keys if k['thumb']]
        if PLAN[side]['mod']: tilt = dict(fold=-PLAN[side]['mod'][0], pivot=max(k['y']+k['ol'].bounds[3] for k in th), pz=PCB_T+CAP_Z1, deg=THUMB_TILT)
        else:   # "bend": the case top bends 15 deg, 30 mm radius, centred 1.6 mm past the bottom row's cap edge; the
                # thumb plane turns about the bend's virtual sharp on the case top surface (the tray wall top here)
            yb = -(3*G.P[1]+G.KH/2+1.6); tilt = dict(fold=yb, pivot=yb, pz=WALL_TOP, deg=THUMB_TILT)
    by0 = y_front-3.0
    if tilt and any(k['thumb'] and bx0-12 < k['x'] < bx1+12 for k in keys): by0 = tilt['fold']+0.5   # thumb block under the band: band stops at the fold
    return dict(side=side, m=m, ox=ox, keys=keys, stick=(sx, sy), band=(bx0, bx1, by0, y_back), knob=knob, tilt=tilt)

def outline(h):
    """Shapely outline of the board (and the tray's inside, 1 mm bigger)."""
    ks = [k for k in h['keys'] if not (h.get('tilt') and k['thumb'])]
    shapes = [srect(k['x'], k['y'], k['w']+1.0, k['h']+1.0, k['rot']) for k in ks]
    for k in ks:
        ol = accent_outline(k)
        if ol is not None: shapes.append(affinity.translate(affinity.rotate(ol, k['rot'], origin=(0, 0)), k['x'], k['y']).buffer(0.5, join_style=2))
    bx0, bx1, y0, y1 = h['band']; shapes.append(sbox(bx0, y0, bx1, y1))
    if h['knob']: shapes.append(SPoint(*h['knob']).buffer(13.5))
    u = unary_union(shapes).buffer(2.0, join_style=1).buffer(-2.0, join_style=1)
    return u.simplify(0.05)

def thumb_outline(h):
    """Board outline of the tilted thumb block, in its own (untilted) frame: 8 mm round each thumb switch centre."""
    th = [k for k in h['keys'] if k['thumb']]
    u = unary_union([srect(k['x'], k['y'], 16.0, 16.0, k['rot']) for k in th]).convex_hull.buffer(1.0, join_style=1)
    # back edge only 7.5 mm behind the switch centres (the thumb sockets face the typist), so the tilted board's
    # underside clears the main board at the fold
    u = u.intersection(sbox(-500, -500, 500, max(k['y'] for k in th)+7.5))
    return u.simplify(0.05)

def is_accent(k):
    """True for a cap that isn't a plain KW x KH rectangle (hexagons, widened edge keys)."""
    ol = accent_outline(k)
    if ol is None: return False
    x0, y0, x1, y1 = ol.bounds
    return abs((x1-x0)-k['w']) > 0.3 or abs((y1-y0)-k['h']) > 0.3

def corner_posts(h):
    """M2 screw posts that hold the board down: two in the band, one or two in the key field."""
    bx0, bx1, y0, y1 = h['band']; cx = (bx0+bx1)/2 if h['side'] == 'R' else bx0+12.5
    pts = [(cx, y0+3.2)] + ([(bx0+35.0, y1-2.9)] if h['side'] == 'L' else [])
    k = h['keys']; m = h['m']
    # in the key field: in the gap between two rows, where no switch housing is above and no socket below
    # (5.5 mm to the inner side of the lower key's centre, half way between the rows); key index = column*4 + row
    for i in (4*3+3, 4*5+2):
        kb = k[i]; pts.append((kb['x']-m*5.5, kb['y']+G.P[1]/2))
    if h['knob']: pts.append((h['knob'][0]+9.0, h['knob'][1]+5.0))
    return pts

def socket_and_diode(k, m):
    """Hot-swap socket outline under the board and the through-hole diode beside it (rel. to key centre).
    Socket from the ceoloide/ergogen Choc footprint outline (x -2..7, y 1.5..8.2 towards the back)."""
    c, s = math.cos(math.radians(k['rot'])), math.sin(math.radians(k['rot']))
    def T(px, py): return (k['x']+(m*px)*c-py*s, k['y']+(m*px)*s+py*c)
    return T, k['rot']

def tilter(h):
    """Turns a shape from the untilted thumb frame onto the thumb block: about the x axis through the pivot (top edge of
    the nearest thumb cap, at key-top height), so the block falls away towards the typist."""
    if not h.get('tilt'): return lambda s: s
    t = h['tilt']; ax = Axis((0, t['pivot'], t['pz']), (1, 0, 0))
    return lambda s: s.rotate(ax, t['deg'])

def thumb_tray_local(h):
    """Thumb tray before tilting: 1.2 mm floor under the sockets, side and front walls, open at the back (towards
    the main keys), where it joins the main tray."""
    to = thumb_outline(h); zf0 = PCB_B-SOCK_H-0.4-THUMB_FLOOR
    t = prism(to.buffer(3.5, join_style=1), zf0, WALL_TOP) - prism(to.buffer(1.0, join_style=1), zf0+THUMB_FLOOR, WALL_TOP+1)
    x0, y0, x1, y1 = to.buffer(4).bounds
    t -= box(x0-1, x1+1, h['tilt']['pivot']-1.0, y1+60, zf0+THUMB_FLOOR, WALL_TOP+1)
    t -= box(x0-1, x1+1, to.bounds[3]+0.5, y1+60, zf0-1, WALL_TOP+1)      # floor stops at the board's back edge
    return t, to, zf0

def thumb_lift():
    """How far the whole half must stand up so the low end of the tilted thumb tray clears the desk."""
    z = 0
    for side in 'LR':
        h = half(side)
        if not h.get('tilt'): return 0.0
        t, _, _ = thumb_tray_local(h); z = min(z, tilter(h)(t).bounding_box().min.Z)
    return round(-z + 0.05, 2)
LIFT = thumb_lift() if ACCENTS == 'hex' else 0.0

def build():
    M = {}
    for side in ('L', 'R'):
        h = half(side); m = h['m']; o = outline(h); TL = tilter(h); tilted = bool(h.get('tilt'))
        tray_in = o.buffer(1.0, join_style=1); tray_out = o.buffer(3.5, join_style=1)
        posts = corner_posts(h)
        sx, sy = h['stick']
        # ---- printed tray --------------------------------------------------------------------
        tray = prism(tray_out, 0, WALL_TOP) - prism(tray_in, FLOOR, WALL_TOP+1)
        for px, py in posts:
            tray += cyl(px, py, FLOOR-0.1, PCB_B, 2.3) - cyl(px, py, FLOOR+0.5, PCB_B+1, 1.6)
        for dx, dy in ((-4.75, -4.75), (4.75, -4.75), (-4.75, 4.75), (4.75, 4.75)):   # stick sensor posts
            tray += cyl(sx+dx, sy+dy, FLOOR-0.1, SENS_TOP-SENS_T, 1.5) - cyl(sx+dx, sy+dy, FLOOR, SENS_TOP, 0.7)
        # MagSafe ring recess under the key field
        ring_c = (sum(k['x'] for k in h['keys'][:24])/24, sum(k['y'] for k in h['keys'][:24])/24)
        bx0, bx1, y0, y1 = h['band']
        pico_x = bx0+12.5 if side == 'L' else (bx0+bx1)/2
        # openings: Pico micro-USB in the back wall, USB-C link in the inner wall
        tray -= box(pico_x-5, pico_x+5, y1, y1+6, PCB_B-4.6, PCB_B-0.6)
        lx = bx1 if side == 'L' else bx0           # inner wall
        ly = y0+14.0
        tray -= box(lx-4 if side == 'L' else lx-6, lx+6 if side == 'L' else lx+4, ly-5.0, ly+5.0, FLOOR+1.6+0.2, FLOOR+1.6+3.6)
        if tilted:      # the tilted thumb block: tray, wedge underneath, board; the main tray is open towards it
            tt, to, zf0 = thumb_tray_local(h)
            tx0, ty0, tx1, ty1 = to.buffer(3.5).bounds; fold = h['tilt']['fold']
            tray -= box(tx0, tx1, fold-80, fold, FLOOR, WALL_TOP+1)
            tray -= box(tx0, tx1, fold-80, fold, -1, WALL_TOP+1)
            tray += prism(tray_out, -LIFT, 0)
            ttw = TL(tt); b = ttw.bounding_box()
            under = TL(box(tx0-5, tx1+5, ty0-5, ty1+5, zf0, zf0+80))
            wedge = box(tx0, tx1, b.min.Y, fold, -LIFT, b.max.Z) & prism(to.buffer(3.5, join_style=1).union(sbox(tx0, fold-6, tx1, fold)).convex_hull, -LIFT, b.max.Z)
            tray = tray + ttw + (wedge - under)
            tray -= prism(o.buffer(0.5, join_style=1), PCB_B-0.3, WALL_TOP+1)       # keep the tilted parts off the main board's edge
            tpcb = prism(to, PCB_B, PCB_T)
            for k in h['keys']:
                if k['thumb']: tpcb -= cyl(k['x'], k['y'], PCB_B-1, PCB_T+1, 2.5)
            M[f'thumb_board_{side}'] = [(TL(tpcb), PCB_C)]
        else:
            if LIFT: tray += prism(tray_out, -LIFT, 0)
        tray -= cyl(*ring_c, -LIFT-0.1, -LIFT+0.8, 28.25) - cyl(*ring_c, -LIFT-0.2, -LIFT+0.9, 22.75)
        M[f'tray_{side}'] = [(tray, CASE_C)]
        # ---- board ---------------------------------------------------------------------------
        pcb = prism(o, PCB_B, PCB_T) - cyl(sx, sy, PCB_B-1, PCB_T+1, 2.5)
        for k in h['keys']:
            if not (tilted and k['thumb']): pcb -= cyl(k['x'], k['y'], PCB_B-1, PCB_T+1, 2.5)          # 5 mm Choc v2 centre holes
        if side == 'L': pcb -= box(h['band'][0]+BAND_L/2-4, h['band'][0]+BAND_L/2+4, h['band'][3]-1.0, h['band'][3]-0.2, PCB_B-1, PCB_T+1)   # screen cable slot
        if side == 'L': pcb -= cyl(h['band'][0]+BAND_L/2, h['band'][2]+4.0, PCB_B-1, PCB_T+1, 2.6)     # notification light hole
        for px, py in posts: pcb -= cyl(px, py, PCB_B-1, PCB_T+1, 1.1)
        M[f'pcb_{side}'] = [(pcb, PCB_C)]
        # ---- keys ------------------------------------------------------------------------------
        sw, sk, di, caps = [], [], [], []; tsw, tsk, tcaps = [], [], []
        notch = prism(stick_opening(sx, sy), PCB_T, PCB_T+CAP_Z1+1)
        for k in h['keys']:
            T, r = socket_and_diode(k, m)
            R = lambda shape: Pos(k['x'], k['y'], 0)*Rot(0, 0, k['rot'])*shape
            Rs = (lambda shape: Pos(k['x'], k['y'], 0)*Rot(0, 0, k['rot']+180)*shape) if (tilted and k['thumb']) else R   # thumb sockets face the typist
            body = (R(box(-6.9, 6.9, -6.9, 6.9, PCB_T, PCB_T+SW_LO)) + R(box(-7.5, 7.5, -7.5, 7.5, PCB_T+SW_LO, PCB_T+SW_FL))
                    + R(box(-6.4, 6.4, -6.4, 6.4, PCB_T+SW_FL, PCB_T+SW_TOP)) + R(box(-2.2, 2.2, -2.2, 2.2, PCB_T+SW_TOP, PCB_T+SW_STEM))
                    + R(cyl(0, 0, PCB_B-1.05, PCB_T, 2.4)))
            th = tilted and k['thumb']
            (tsw if th else sw).append((TL(body) if th else body, SWC))
            a, b = sorted((m*-2.0, m*7.0)); c_, d_ = sorted((m*2.5, m*7.0))
            skt = Rs(box(a, b, 3.7, 8.2, PCB_B-SOCK_H, PCB_B)+box(c_, d_, 1.5, 3.8, PCB_B-SOCK_H, PCB_B))
            dxm = m*-8.0
            dio = Rs(Pos(dxm, -1.0, PCB_B-0.95)*Rot(90, 0, 0)*Cylinder(0.95, 3.9))
            if th: tsk += [(TL(skt), SOCKC), (TL(dio), '#b5523b')]
            else: sk.append((skt, SOCKC)); di.append((dio, '#b5523b'))
            cap = R(box(-k['w']/2, k['w']/2, -k['h']/2, k['h']/2, PCB_T+CAP_Z0, PCB_T+CAP_Z1)) - R(box(-k['w']/2+1.2, k['w']/2-1.2, -k['h']/2+1.2, k['h']/2-1.2, PCB_T+CAP_Z0-1, PCB_T+CAP_Z1-1.4))
            ol = accent_outline(k)
            if ol is not None:
                ol = affinity.translate(affinity.rotate(ol, k['rot'], origin=(0, 0)), k['x'], k['y'])
                cap = prism(ol, PCB_T+CAP_Z0, PCB_T+CAP_Z1) - prism(ol.buffer(-1.0, join_style=2), PCB_T+CAP_Z0-1, PCB_T+CAP_Z1-1.4)
                # on the slanted sides the skirt stops just above the 15 x 15 flange at full press (travel 2.8 mm)
                band = unary_union([e.buffer(3.0, cap_style=2) for e in slant_edges(ol)]).intersection(ol.buffer(0.5))
                cap -= prism(band, PCB_T+CAP_Z0-1, PCB_T+SW_FL+2.8+0.1)
            cap += R(box(-2.9, 2.9, -2.9, 2.9, PCB_T+SW_TOP+3.0, PCB_T+CAP_Z1-1.3) - box(-2.25, 2.25, -2.25, 2.25, PCB_T+SW_TOP, PCB_T+CAP_Z1-1.3))    # MX socket ring
            if math.hypot(k['x']-sx, k['y']-sy) < 16: cap -= notch
            (tcaps if th else caps).append((TL(cap) if th else cap, ACC if k['lab'] in ACCENT_KEYS else CAPC))
        M[f'switches_{side}'] = sw; M[f'sockets_{side}'] = sk; M[f'diodes_{side}'] = di; M[f'keycaps_{side}'] = caps
        if tilted: M[f'thumb_switches_{side}'] = tsw; M[f'thumb_sockets_{side}'] = tsk; M[f'thumb_keycaps_{side}'] = tcaps
        # ---- pointing stick: sensor on four printed posts, stick through the board, rubber cap ------
        st = [(box(sx-6.6, sx+6.6, sy-11.0, sy+7.6, SENS_TOP-SENS_T, SENS_TOP), BLUE),
              (box(sx-1.2, sx+1.2, sy-1.2, sy+1.2, SENS_TOP, SENS_TOP+1.0), CHIP),
              (cyl(sx, sy, SENS_TOP+1.0, SENS_TOP+STICK_H+STICK_X, 1.0), METAL)]
        M[f'stick_{side}'] = st
        top = SENS_TOP+STICK_H+STICK_X
        M[f'stick_cap_{side}'] = [(cyl(sx, sy, top-TP_CAP_IN, top-TP_CAP_IN+TP_CAP_H, TP_CAP_R) - cyl(sx, sy, top-TP_CAP_IN-1, top, 1.15), RED)]
        # driver/adapter board: placeholder space on the floor, in front of the sensor, under the sockets
        dy = sy-24.0
        M[f'stick_driver_{side}'] = [(box(sx-11.5, sx+11.5, dy-7.25, dy+7.25, FLOOR, FLOOR+1.0), BLUE), (box(sx-8, sx+5, dy-4, dy+4, FLOOR+1.0, FLOOR+2.2), CHIP),
                                     (box(sx-3.0, sx+3.0, dy+7.25, sy-11.0, FLOOR+0.02, FLOOR+0.14), '#c8913a')]
        # ---- Pico, upside down under the band, soldered flat by its castellated edge ------------------------
        py1 = y1-1.0; py0 = py1-51.0
        M[f'pico_{side}'] = [(box(pico_x-10.5, pico_x+10.5, py0, py1, PCB_B-1.0, PCB_B), '#1d5c3c'),
                             (box(pico_x-3.5, pico_x+3.5, py0+18, py0+25, PCB_B-1.9, PCB_B-1.0), CHIP),
                             (box(pico_x-4.0, pico_x+4.0, py1-5.0, py1+1.3, PCB_B-3.7, PCB_B-1.0), METAL)]
        # ---- USB-C link board on two posts by the inner wall ------------------------------------
        L0, L1 = (lx-20.4, lx-0.3) if side == 'L' else (lx+0.3, lx+20.4)
        cx0, cx1 = (L1-7.5, L1+0.0) if side == 'L' else (L0, L0+7.5)
        M[f'usbc_{side}'] = [(box(L0, L1, ly-7.1, ly+7.1, FLOOR+0.0, FLOOR+1.6), '#222'), (box(cx0, cx1, ly-4.5, ly+4.5, FLOOR+1.6+0.3, FLOOR+1.6+3.5), METAL)]
        # ---- screws ------------------------------------------------------------------------------------------
        M[f'screws_{side}'] = [(cyl(px, py, PCB_T, PCB_T+1.3, 1.75)+cyl(px, py, PCB_B-3.5, PCB_T, 0.95), '#6f7478') for px, py in posts]
        M[f'inserts_{side}'] = [(cyl(px, py, PCB_B-3.0, PCB_B-0.05, 1.6)-cyl(px, py, PCB_B-3.1, PCB_B, 1.0), GOLD) for px, py in posts]
        # ---- top cover over the band (and the knob corner on the right) --------------------------------------
        def cap_plan(k):
            ol = accent_outline(k)
            return affinity.translate(affinity.rotate(ol, k['rot'], origin=(0, 0)), k['x'], k['y']) if ol is not None else srect(k['x'], k['y'], k['w'], k['h'], k['rot'])
        keys_area = unary_union([cap_plan(k).buffer(0.5, join_style=2) for k in h['keys'] if not (tilted and k['thumb'])]).buffer(0.8, join_style=2)
        cov = o.buffer(0.6, join_style=1).difference(keys_area)
        cov = max(cov.geoms, key=lambda g: g.area) if cov.geom_type == 'MultiPolygon' else cov
        cover = prism(cov, COVER_Z0, COVER_Z1)
        # legs that stand on the board
        for px, py in ((((bx0+bx1)/2, y0+20), ((bx0+bx1)/2, y1-2.5)) if side == 'R' else ()):
            if cov.contains(SPoint(px, py)): cover += cyl(px, py, PCB_T, COVER_Z0+0.1, 1.6)
        if side == 'L':
            scx, scy = bx0+BAND_L/2, y1-2.0-31.4
            cover -= box(scx-21.41, scx+21.41, scy-31.4, scy+31.4, COVER_Z0-1, COVER_Z1+1)          # screen pocket
            cover += box(scx-21.9, scx+21.9, scy-31.9, scy+31.9, COVER_Z0, COVER_Z1) - box(scx-21.41, scx+21.41, scy-31.4, scy+31.4, COVER_Z0-1, COVER_Z1+1)
            cover += (box(scx-21.41, scx+21.41, scy-31.4, scy+31.4, PCB_T, COVER_Z1-1.67)
                      - box(scx-19.0, scx+19.0, scy-29.0, scy+29.0, PCB_T-1, COVER_Z0+1) - box(scx-4, scx+4, scy+29, scy+32, PCB_T-1, COVER_Z0+1))   # screen frame
            cover -= box(scx-3.5, scx+3.5, scy+31.3, scy+33.3, COVER_Z0-1, COVER_Z1-1.4)   # slot for the screen cable
            led = (scx, y0+4.0)               # centred under the screen (matches the hexagon-accent mockups)
            cover -= cyl(bx0+35.0, y1-2.9, PCB_T-1, PCB_T+2.0, 2.1)          # room for the screw head under the frame
            # notification light: hidden hexagon dot (owner 2026-12-29). From below, a hexagon pocket leaves a
            # 0.6 mm skin of light-coloured print that the LED glows through; nothing shows when it is off
            cover -= extrude(Pos(*led, COVER_Z0-1)*RegularPolygon(3.0, 6), amount=COVER_Z1-COVER_Z0+1-0.6)
            M['screen'] = [(box(scx-21.41, scx+21.41, scy-31.4, scy+31.4, COVER_Z1-1.67, COVER_Z1), '#cfd6d4'),
                           (box(scx-17.64, scx+17.64, scy-29.4+1.0, scy+29.4+1.0, COVER_Z1-0.02, COVER_Z1+0.01), '#b9c2bf'),
                           (box(scx-3.25, scx+3.25, scy+31.4, scy+33.0, COVER_Z1-1.67, COVER_Z1-1.55)+box(scx-3.25, scx+3.25, scy+32.88, scy+33.0, PCB_B-1.0, COVER_Z1-1.55), '#c8913a')]
            ax = bx0+BAND_L-10.0
            M['fpc_adapter'] = [(box(ax-8, ax+8, y1-21, y1-5, PCB_B-1.6, PCB_B), '#23537a'), (box(ax-4, ax+4, y1-9, y1-5.5, PCB_B-1.6-2.0, PCB_B-1.6), WHITE)]
            M['led'] = [(cyl(*led, PCB_B-1.0, PCB_B, 2.9) + cyl(*led, PCB_B, PCB_B+5.8, 2.5) + Pos(led[0], led[1], PCB_B+5.8)*Sphere(2.5) - box(led[0]-3, led[0]+3, led[1]-3, led[1]+3, PCB_B+7.9, PCB_B+10), '#eef2f0'),
                        (box(led[0]-0.25, led[0]+0.25, led[1]-1.9, led[1]+1.9, PCB_B-5.0, PCB_B-1.0), METAL)]
        else:
            kx, ky = h['knob']
            cover -= cyl(kx, ky, COVER_Z0-1, COVER_Z1+1, 3.6)       # bushing goes through; its nut clamps the cover
            cover -= box(kx-6.6, kx+6.6, ky-7.1, ky+7.1, COVER_Z0-1, COVER_Z0+1.2)                  # pocket over the encoder body
            enc_top = PCB_T+6.5
            M['encoder'] = [(box(kx-5.9, kx+5.9, ky-6.6, ky+6.6, PCB_T, enc_top), CHIP),
                            (cyl(kx, ky, enc_top, enc_top+5.0, 3.5), METAL),
                            (cyl(kx, ky, enc_top+5.0, enc_top+SHAFT, 3.0) - box(kx+1.5, kx+4, ky-4, ky+4, enc_top+SHAFT-7, enc_top+SHAFT+1), '#d6d8d9')]
            # shaft cut 6 mm short so the knob sits low; knob bottom 0.8 mm over the cover
            kz0 = COVER_Z1+0.8; bush = enc_top+5.0
            M['encoder'].append((cyl(kx, ky, COVER_Z1, COVER_Z1+2.0, 5.0)-cyl(kx, ky, COVER_Z1-1, COVER_Z1+3, 3.55), METAL))     # M7 nut
            body = cyl(kx, ky, kz0, kz0+KNOB_H, KNOB_R) if KNOB_SHAPE == 'round' else extrude(Pos(kx, ky, kz0)*RegularPolygon(KNOB_R*1.08, 6), amount=KNOB_H)
            M['knob'] = [(body - cyl(kx, ky, kz0-1, bush+0.4, 5.6) - cyl(kx, ky, kz0-1, kz0+KNOB_H-1.2, 3.05), '#3a3c3f')]
            M['encoder'][2] = (cyl(kx, ky, bush, kz0+KNOB_H-1.2, 3.0), '#d6d8d9')
            if HAPTIC:   # Adafruit 2305 DRV2605L board above the board in the strip, Adafruit 1201 motor disc glued to the board near the thumbs
                hx = (bx0+bx1)/2
                M['haptic_driver'] = [(box(hx-8.9, hx+8.9, -40.0, -14.2, PCB_T+0.6, PCB_T+2.2), BLUE), (box(hx-3, hx+3, -36, -32, PCB_T+2.2, PCB_T+4.6), WHITE), (box(hx-3, hx+3, -22.2, -18.2, PCB_T+2.2, PCB_T+4.6), WHITE),
                                      (cyl(hx-6.4, -16.5, PCB_T, PCB_T+0.6, 1.2)+cyl(hx+6.4, -37.7, PCB_T, PCB_T+0.6, 1.2), WHITE)]
                M['haptic_motor'] = [(cyl(hx, y0+12.0, PCB_T, PCB_T+2.7, 5.0), METAL)]
        M[f'cover_{side}'] = [(cover, COVER_C)]
        M[f'magsafe_{side}'] = [(cyl(*ring_c, -LIFT+0.05, -LIFT+0.75, 28.0) - cyl(*ring_c, -LIFT, -LIFT+0.8, 23.0), '#9aa0a4')]
    if LIFT:      # stand everything up so the case underside is z = 0 again
        M = {k: [(Pos(0, 0, LIFT)*s, c) for s, c in v] for k, v in M.items()}
    return M

if __name__ == '__main__':
    M = build()
    for k, v in M.items():
        print(k, len(v), round(sum(s.volume for s, _ in v)))
