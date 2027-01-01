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
# Thin bent sheet (owner, 2026-12-30): one even 13.6 mm case, the thumb ends are the same sheet bent down 15 degrees.
FLOOR = 1.2            # printed floor
CAV = 4.1              # floor top to board underside: sockets 1.8, stick sensor below them, controllers on short headers
PCB_B = FLOOR + CAV    # board underside, z 7.5
PCB_T = PCB_B + 1.6    # board top, z 9.1
SW_LO, SW_FL, SW_TOP, SW_STEM = 2.2, 3.0, 5.0, 8.0   # stem stands 3 mm above the top housing so it can travel 2.8   # Choc: lower housing, flange, top housing, stem top above the board (est.)
CAP_Z0, CAP_Z1 = 5.9, 9.4                            # keycap skirt bottom and top above the board (est.): at full press the
                                                     # skirt stops just above the flange and the top plate just above the housing
COVER_Z0, COVER_Z1 = PCB_T + 5.5, PCB_T + 6.7       # top skin of the case, 1.2 mm, 13.6 mm above the desk; keys stand 2.7 mm proud
WALL_TOP = COVER_Z0                                  # side walls run up to the skin
SOCK_H = 1.8                                         # Kailh hot-swap socket height (est.)
STICK_H = 9.5                                        # Sprintek SK8707-01-006 M2 stick, 9.5 mm (datasheet); the -005's 11.5 mm needs a 4 mm minimum standoff and ends up too tall
SENS_T = 1.0                                         # sensor board thickness (est.)
SENS_TOP = PCB_B - SOCK_H - 0.7                      # sensor board top: below the sockets, 0.6 mm over the floor, so a 4 mm standoff fits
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
HEXACC = os.environ.get('LIM_HEXACC', 'six+flat+nohex+hstick+quad+fullhex+tilt+bend+near+cutall+nosteep+kflat+cutout+strout')   # hexplan accents (owner 2026-12-30, keyboard PR 36, 38)
THUMB_TILT = float(os.environ.get('LIM_TILT', '15'))
os.environ.setdefault('LIM', os.path.join(HERE, '..')); os.environ['TILT'] = str(THUMB_TILT)
# screen and light spot (owner, 2026-12-30, keyboard PR 35): hexagon window centre, glass shift right, light board centre
os.environ.setdefault('SCR', 'H'); os.environ.setdefault('POS', '28,14,1.5,35,39.3' if PITCH == '19' else '27.25,11,1.5,34.5,36.3')
sys.path.insert(0, HERE)
if os.environ.get('LIM_SHAPES', '1') == '1': os.environ.setdefault('ESCO', '2')     # Escape: top left corner cut to match the bottom left (owner)
if os.environ.get('LIM_MUTE', '1') == '1': os.environ.setdefault('BKS', '1')        # Backspace with a hexagon point outwards (shape thread, scene8 BKS=1)
import hexplan
PLAN = {s: hexplan.plan(s, 'A', HEXACC) for s in 'LR'} if ACCENTS == 'hex' else None
THUMB_FLOOR = 1.2      # printed floor under the thumb sockets
KNOB_R, KNOB_H = 10.5, 8.0
SCROLL = os.environ.get('LIM_SCROLL', 'dial2')    # trial 2026-12-31: 'dial' | 'roller' | 'touch' in the right half's inner strip, no knob bump
THUMB_DIPS = {('L','Mute'):[210],('L','Raise'):[90,150],('L','Lower'):[30],('L','Bksp'):[330,270],('R','Enter'):[330],('R','Space'):[90,30],('R','L click'):[150],('R','R click'):[210,270]}   # page angles from scene8 TFOLD=dip
LIGHTS = os.environ.get('LIM_LIGHTS', '1') == '1'  # owner 2026-12-31 20:3x: a light under every key, all caps white, thinner cap tops; LIM_LIGHTS=0 = before
CAP_TOP_T = 1.0 if LIGHTS else 1.4                  # cap top thickness: 1.0 lets the light tint show (test print decides 0.8-1.0)
def key_light(k, thumb_flip):
    """SK6812 MINI-E, reverse mounted from under the board, shining up through a hole 4.7 mm from the key centre on the side
    away from the socket (key-lights thread's spot). Returns (light solids, board hole), untilted."""
    W = lambda q: Pos(k['x'], k['y'], 0)*Rot(0, 0, k['rot']+(180 if thumb_flip else 0))*q
    # body 3.2 x 2.8 x 1.78: drawn flush with the board top; the real one may stand up to 0.18 mm proud, under the switch base (check on a switch in hand)
    body = W(box(-1.6, 1.6, -6.1, -3.3, PCB_B, PCB_T)) + W(box(-3.4, 3.4, -6.4, -3.0, PCB_B-0.6, PCB_B))   # pads and solder: 7.2 x 3.4 x 0.6 under the board
    return body, W(box(-1.7, 1.7, -6.2, -3.2, PCB_B-1, PCB_T+1))
SHAPES = os.environ.get('LIM_SHAPES', '1') == '1'  # owner 2026-12-31 18:2x: F/J far edge folds 15 deg, red Escape with top-left corner cut, knob corners R2.5; LIM_SHAPES=0 = before
MUTE = os.environ.get('LIM_MUTE', '1') == '1'     # DEFAULT 2026-12-31 (owner traded haptics for it; look not confirmed): red mute button up-left of the knob, haptic parts out,
                                                 # pointed Backspace, F/J line placeholder. LIM_MUTE=0 gives back the earlier design (haptics, square-sided Backspace, link board)
HAPTIC = not MUTE                                        # owner 2026-12-29: the haptic tick is fitted in Rev A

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
    """Plan geometry of one half in world coordinates. The case outline, screen and light board come from hexplan."""
    lay = G.layout(side, THUMBS[side])
    m = 1 if side == 'R' else -1
    P_ = PLAN[side]; case_p = P_['case']
    ox = (GAP/2 - case_p.bounds[0]) if side == 'R' else (-GAP/2 - case_p.bounds[2])
    W = lambda x, y: (ox+x, -y)
    Wg = lambda g: affinity.scale(affinity.translate(g, ox, 0), 1, -1, origin=(0, 0))
    keys = []
    for c in P_['caps']:
        X, Y = W(c['x'], c['y']); ol = affinity.scale(affinity.translate(c['p'], -c['x'], -c['y']), 1, -1, origin=(0, 0))
        keys.append(dict(x=X, y=Y, w=G.KW, h=G.KH, rot=-c['rot'], lab=c['lab'], thumb=c['thumb'], ol=ol, col=None, row=None))
    for i, k in enumerate(keys[:24]): k['col'], k['row'] = divmod(i, 4)
    sx, sy = W(*lay['spots']['C'])
    knob = W(*P_['knob']) if P_['knob'] else None
    if side == 'R' and SCROLL != 'knob': knob = None
    # "bend": the case top bends THUMB_TILT degrees, 30 mm radius, centred 1.6 mm past the bottom row's cap edge; the thumb
    # plane turns about the bend's virtual sharp on the case top surface (the tray wall top here)
    yb = -(3*G.P[1]+G.KH/2+1.6); tilt = dict(fold=yb, pivot=yb, pz=COVER_Z1, deg=THUMB_TILT)
    scr = None
    if P_['pan']:
        (wx, wy), glass, win = P_['pan']; scr = dict(window=Wg(win), glass=Wg(glass))
    light = W(*P_['light']) if P_['light'] else None
    case = Wg(case_p).buffer(0)
    if side == 'R' and SCROLL != 'knob':      # the knob bump goes: back edge straight at the level of the rest
        case = case.intersection(sbox(-500, -500, 500, 14.55)).buffer(-2, join_style=1).buffer(2, join_style=1)
    return dict(side=side, m=m, ox=ox, keys=keys, stick=(sx, sy), knob=knob, tilt=tilt, case=case, scr=scr, light=light)

def outline(h):
    """Shapely outline of the main board: the case inside, minus 1 mm, up to the fold (the thumb boards are separate)."""
    u = h['case'].buffer(-3.5, join_style=1).intersection(sbox(-500, h['tilt']['fold']+3.1, 500, 500))   # front edge 7.55 mm past the bottom row centres (trimmed 0.5 for the close 19 mm thumbs)
    u = max(u.geoms, key=lambda g: g.area) if u.geom_type == 'MultiPolygon' else u
    return u.simplify(0.05)

def thumb_outline(h):
    """Board outline of the tilted thumb block, in its own (untilted) frame: 8 mm round each thumb switch centre."""
    th = [k for k in h['keys'] if k['thumb']]
    u = unary_union([srect(k['x'], k['y'], 16.0, 16.0, k['rot']) for k in th]).convex_hull.buffer(1.0, join_style=1)
    # back edge only 7.5 mm behind the switch centres (the thumb sockets face the typist), so the tilted board's
    # underside clears the main board at the fold
    u = u.intersection(sbox(-500, -500, 500, max(k['y'] for k in th)+7.0))   # back edge 7.0 mm behind the top thumb centres (trimmed 0.5)
    return u.simplify(0.05)

def is_accent(k):
    """True for a cap that isn't a plain KW x KH rectangle (hexagons, widened edge keys)."""
    ol = accent_outline(k)
    if ol is None: return False
    x0, y0, x1, y1 = ol.bounds
    return abs((x1-x0)-k['w']) > 0.3 or abs((y1-y0)-k['h']) > 0.3

def corner_posts(h):
    """M2 screw posts that hold the main board down: two in the key field, two by the inner wall (left), or one by
    the inner wall and one by the knob (right). Spots are in the gaps between rows, clear of housings and sockets."""
    k = h['keys']; m = h['m']; ox = h['ox']
    pts = [(k[i]['x']-m*5.5, k[i]['y']+G.P[1]/2) for i in (4*3+3, 4*5+2)]
    W = lambda x, y: (ox+x, -y)
    f = G.P[1]/19.05
    if h['side'] == 'L': pts += [W(44.8*G.P[0]/19.05, 7.5*f), W(22.0*G.P[0]/19.05, 63.0*f)]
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
    to = thumb_outline(h); zf0 = 0.0
    outer = h['case'].intersection(sbox(-500, -500, 500, h['tilt']['fold'])).union(to.buffer(3.5, join_style=1).intersection(sbox(-500, -500, 500, h['tilt']['fold'])))
    outer = max(outer.geoms, key=lambda g: g.area) if outer.geom_type == 'MultiPolygon' else outer
    t = prism(outer, zf0, WALL_TOP) - prism(outer.buffer(-2.5, join_style=1), zf0+THUMB_FLOOR, WALL_TOP+1)
    x0, y0, x1, y1 = outer.buffer(1).bounds
    inner = outer.buffer(-2.5, join_style=1)
    t -= prism(affinity.translate(inner, 0, 3.5).intersection(sbox(-500, h['tilt']['fold']-3.5, 500, h['tilt']['fold']+1.5)), zf0+THUMB_FLOOR, WALL_TOP+1)
    return t, to, zf0, outer

def thumb_lift():
    """How far the whole half must stand up so the low end of the tilted thumb tray clears the desk."""
    z = 0
    for side in 'LR':
        h = half(side)
        if not h.get('tilt'): return 0.0
        t, _, _, _ = thumb_tray_local(h); z = min(z, tilter(h)(t).bounding_box().min.Z)
    return round(-z + 0.05, 2)
LIFT = 0.0      # thin sheet: nothing is lifted; the thumb ends hang below the main underside

def keyfree(h):
    """Spots for the controller, link, haptic and stick boards, in left-half layout coordinates (x, y of the page),
    all in areas without keys above or sockets below (estimates until the board is drawn). Set at 19 mm, scaled with the pitch."""
    d = _keyfree(h)
    sc = lambda p: (p[0]*G.P[0]/19.05, p[1]*G.P[1]/19.05)
    for k, v in d.items():
        if k in ('ctl', 'link'): d[k] = sc(v[:2])+tuple(v[2:])
        elif k == 'ctl_flip': continue
        elif k == 'mag': d[k] = [sc(p) for p in v]
        elif isinstance(v, tuple): d[k] = sc(v)
    if PITCH != '19':   # 18 x 17 is tighter: these spots are set by hand, not scaled
        for k, v in _keyfree_18.get(h['side'], {}).items():
            d[k] = v + d[k][2:] if k in ('ctl', 'link') else v
    return d

_keyfree_18 = {'L': dict(ctl=(28.9, 8.6), sdrv=(31.5, 39.0), host=(13.4, 0.0)),
               'R': dict(ctl=(-12.4, 24.5))}

LABEL_19 = {'L': (30.5, 48.0), 'R': (-7.2, 16.0)}      # serial label centres, page coords: inner front, clear of the MagSafe slide path (2027-01-01; was (-84, 17) and (95, 19))
LABEL_18 = {'L': (-84.15, 7.0), 'R': (90.0, 16.0)}
MAGSAFE_D = 56.6     # outside recess diameter; owner to measure his MagSafe mounts (hex thread, 2026-12-30)

def ramp_cut(cx, cy, dx, dy, w, a, b, dep):
    """Slide-off ramp under a recess (owner approved, 2026-12-30): full depth to a mm from the centre along (dx, dy)
    in world x/y, fading to nothing at b mm, w mm wide (hex thread's ramp() in scene8.py)."""
    f = Plane.XZ * Polygon((0, -1), (b + 0.5, -1), (b, 0), (a, dep), (0, dep), align=None)
    sol = extrude(f, amount=w/2, both=True)
    return sol.rotate(Axis.Z, math.degrees(math.atan2(dy, dx))).translate((cx, cy, 0))

def ring_centre(h, posts, mags, sx, sy, main_out):
    """MagSafe ring (54 x 46 x 1.5) centre: as near the stick as possible, with the stick sensor inside the ring's hole
    and the ring clear of screw posts, foot bosses and the case wall."""
    best = None
    for dx in range(-10, 11):
        for dy in range(-10, 11):
            cx, cy = sx+dx, sy+dy
            if math.hypot(dx, dy) + 11.6 > 22.0: continue                       # sensor corners inside the hole
            ok = all(math.hypot(px-cx, py-cy) > 27.0+2.3+0.4 or math.hypot(px-cx, py-cy) < 23.0-2.3-0.4 for px, py in posts)
            ok = ok and all(math.hypot(mx-cx, my-cy) > MAGSAFE_D/2+4.2+0.4 for mx, my in mags)
            ok = ok and SPoint(cx, cy).buffer(MAGSAFE_D/2+0.4).within(main_out.buffer(-2.5))
            if ok and (best is None or math.hypot(dx, dy) < best[0]): best = (math.hypot(dx, dy), (cx, cy))
    if best is None: raise RuntimeError('no room for the MagSafe ring on ' + h['side'])
    return best[1]

def _keyfree(h):
    if h['side'] == 'L':
        return dict(ctl=(28.9, 6.7, 'v', None),            # KB2040 on headers; the computer socket is a separate board (host)
                    host=(14.9, 0.0),                        # Adafruit 4090 on top under the skin, socket in the back wall
                    link=(36.5, 58.6, 'h', 'inner'),        # on top under the skin, socket in the inner wall
                    sdrv=(31.5, 36.2),                       # stick driver on the floor under the board
                    mag=[(-3.5, -3.5), (-88.0, 56.0)])       # foot magnets: inner back (under the 5 key), outer front
    if SCROLL == 'dial2':    # knob down by N and the thumb keys (2026-12-31 later): link socket and haptic driver move up the strip
        return dict(ctl=(-13.1, 14.0, 'v', None), ctl_flip=True, link=(-12.0, 44.0, 'h', 'inner'), sdrv=(-12.5, 20.5), sdrv_top=True,
                    hap=(-9.3, 41.8), mot=(-14.5, 2.0), scroll=(-9.8, 56.8), mag=[(-15.7, -7.0), (112.0, 56.0)])
    if SCROLL != 'knob':     # strip trial: scroll part beside H and N; controller up beside 6 and Y, USB end towards the typist
        return dict(ctl=(-13.1, 14.0, 'v', None), ctl_flip=True, link=(-12.0, 57.6, 'h', 'inner'), sdrv=(-12.5, 20.5), sdrv_top=True,
                    hap=(-9.1, 58.4), mot=(-14.5, 2.0), scroll=(-13.7, 43.0), mag=[(-15.7, -7.0), (112.0, 56.0)])
    return dict(ctl=(-13.1, 30.0, 'v', None), link=(-12.0, 57.6, 'h', 'inner'), sdrv=(-12.5, 23.5), sdrv_top=True, hap=(-9.1, 58.4), mot=(-11.0, 42.0),
                mag=[(-15.7, -3.5), (112.0, 47.0)])

SPLIT = os.environ.get('LIM_SPLIT', 'shell')   # 'shell' (proposed 2026-12-30): top shell + flat floor plates; 'tray': floor tray + skin
PLATE = 2.3                                    # floor plate thickness in the shell split: flat inside, so it prints outside face up
FLOOR_TOP = PLATE if SPLIT == 'shell' else FLOOR

PRINTED = ('shell_', 'floor_', 'floor_thumb_', 'knob', 'screen_frame', 'tray_', 'cover_', 'desk_foot_', 'mute_cap')
MUTE_SPOT = (-18.8, 41.2)     # page coords: on the hexagon line up-left of the knob, 18 mm from its centre
SOCK_OUT = 1.5 if os.environ.get('LIM_SOCKFIX', '1') == '1' else 0.0   # 4090 sockets moved out so plugs click in (2027-01-01)
R_TAB = 0.7 if SOCK_OUT else 0.0
PLUGS = []
PLUG_INFO = {}
FOOT_INFO = {}
DOORS = {'L': [], 'R': []}     # wall fillers carried by the floor plate: close the notch the socket rises through (2027-01-01)
MUTE_LINK_Y = 6.5            # world y of the right link socket in the inner wall (clear of the controller header pins below, which end at y 1.2)
SCROLL_CUT = [None]
def scroll_spacer_pts(cy): return [(36.5, cy+2.5), (36.5, cy-4.5)] if SCROLL == 'dial2' else [(38.5, cy+8.3), (51.0, cy-2.0)]
LOW_Z0 = PLATE - 1.6        # encoder board = 1.6 mm break-off tab of the right board, in a floor pocket (0.7 to 2.3), so standard M2 x 3 spacers reach the main board
def scroll_parts(M, cover, c):
    """Strip trial (2026-12-31). dial: Bourns PEC11L-4215F-S0015 on a small low board hung under the main board on two
    M2 x 3 brass spacers, body up through a cut-out, shaft cut short, hexagon knob 20 mm across the flats.
    roller: Alps EC10E1220501 mouse-wheel encoder on the same low board, printed wheel. touch: pads under the skin."""
    cx, cy = c
    lz0, lz1 = LOW_Z0, LOW_Z0 + 1.0
    if SCROLL in ('dial', 'roller', 'dial2'):
        lb = box(33.5, 54.5, cy-7.0, cy+6.0, lz0, lz1) if SCROLL == 'dial2' else box(33.5, 53.3, cy-6.3, cy+11.0, lz0, lz1)
        sp_pts = scroll_spacer_pts(cy)
        for px, py in sp_pts: lb -= cyl(px, py, lz0-1, lz1+1, 1.1)
        M['scroll_board_R'] = [(lb, '#1f5130')]
        sp = [(Pos(px, py, (lz1+PCB_B)/2)*Rot(0, 0, 30)*extrude(RegularPolygon(2.0/math.cos(math.radians(30)), 6), amount=(PCB_B-lz1)/2, both=True)
               - cyl(px, py, lz1-1, PCB_B+1, 1.0), GOLD) for px, py in sp_pts]
        M['scroll_spacers_R'] = sp
        M['scroll_screws_R'] = [(cyl(px, py, PCB_T, PCB_T+1.3, 1.75)+cyl(px, py, PCB_B-1.4, PCB_T, 0.95), '#6f7478') for px, py in sp_pts]
        M['scroll_bscrews_R'] = [(cyl(px, py, lz0-0.9, lz0, 1.75)+cyl(px, py, lz0, lz1+1.4, 0.95), '#6f7478') for px, py in sp_pts]
    if SCROLL in ('dial', 'dial2'):
        bh, bu = 5.4, 5.0                       # guessed: body height and bushing length (datasheet drawing not readable here)
        b0 = lz1; b1 = b0+bh; u1 = b1+bu
        M['scroll_enc_R'] = [(box(cx-6.6, cx+6.6, cy-5.9, cy+5.9, b0, b1), CHIP), (cyl(cx, cy, b1, u1, 3.5), METAL),
                             (cyl(cx, cy, u1, COVER_Z1+KNOB_GAP+KNOB_TOP-1.2, 3.0), '#d6d8d9')]
        SCROLL_CUT[0] = box(cx-7.0, cx+7.0, cy-6.3, cy+6.3, PCB_B-1, PCB_T+1)
        cover -= cyl(cx, cy, COVER_Z0-1, COVER_Z1+1, 4.0)
        k0 = COVER_Z1+KNOB_GAP; k1 = k0+KNOB_TOP
        af = 17.5 if SCROLL == 'dial2' else 18.0          # across the flats; a point faces the typist
        hp = SPoly([(cx + af/math.sqrt(3)*math.cos(math.radians(90+60*i)), cy + af/math.sqrt(3)*math.sin(math.radians(90+60*i))) for i in range(6)])
        KR_ = 2.5 if SHAPES else 1.2      # corner radius (owner: 'a touch more rounded')
        hp = hp.buffer(-KR_, join_style=1).buffer(KR_, join_style=1) if SCROLL == 'dial2' else hp
        hx = prism(hp, k0, k1)
        if SCROLL == 'dial2': cover -= cyl(cx, cy, COVER_Z1-0.6, COVER_Z1+1, 10.2)
        if MUTE:      # red printed cap, 8 mm, 0.5 mm proud; a flange under the skin keeps it in; rests on the switch plunger
            mx_, my_ = cx + (-18.8 - -9.8), cy - (41.2 - 56.8)
            cover -= cyl(mx_, my_, COVER_Z0-1, COVER_Z1+1, 4.25)
            pz = PCB_T+4.3
            M['mute_cap'] = [((cyl(mx_, my_, pz, pz+0.6, 5.0) & box(mx_-4.0, mx_+6, my_-6, my_+6, pz-1, pz+1)) +   # flange flat on the wall side, also stops it turning
                           cyl(mx_, my_, pz+0.6, COVER_Z1+0.5, 4.0), '#B5523B')]   # 0.6 mm round well under the knob (clears its points at any angle): 1.1 mm under it, 0.6 left when pushed (0.5 click)
        M['knob'] = [(hx - cyl(cx, cy, k0-1, k1-1.2, 3.05) - cyl(cx, cy, k0-1, k0+1.0, 4.4), '#3a3c3f')]
    if SCROLL == 'roller':
        ax = lz1 + 9.0                           # axle height above the encoder board (guessed for EC10E1220501)
        wr, ww = 7.0, 9.0                        # printed wheel 14 across, 9 wide, turning towards and away from the typist
        M['scroll_enc_R'] = [(box(cx-6.0+ww/2+0.5, cx+ww/2+0.5+7.0, cy-5.0, cy+5.0, lz1, lz1+11.0), CHIP)]
        M['scroll_support_R'] = [(box(cx-ww/2-3.0, cx-ww/2-0.5, cy-4.0, cy+4.0, lz1, ax+2.0) - (Pos(cx-ww/2-1.75, cy, ax)*Rot(0, 90, 0)*Cylinder(1.6, 3)), '#e9e6df')]
        M['knob'] = [(Pos(cx, cy, ax)*Rot(0, 90, 0)*Cylinder(wr, ww), '#3a3c3f'), (Pos(cx-1.0, cy, ax)*Rot(0, 90, 0)*Cylinder(1.5, ww+5.5), METAL)]
        SCROLL_CUT[0] = box(cx-ww/2-3.5, cx+ww/2+8.0, cy-wr-1.0, cy+wr+1.0, PCB_B-1, PCB_T+1)
        cover -= box(cx-ww/2-0.6, cx+ww/2+0.6, cy-wr-0.6, cy+wr+0.6, COVER_Z0-1, COVER_Z1+1)
    if SCROLL == 'touch':       # five hexagon copper pads on a 0.2 mm flex stuck under the 0.6 mm skin, MPR121 board beside
        pads = []
        for i in range(5):
            py = cy+12.0-6.0*i
            pads.append((Pos(cx, py, COVER_Z0-0.2)*Rot(0, 0, 30)*extrude(RegularPolygon(3.2, 6), amount=0.2), '#c7864a'))
        M['scroll_enc_R'] = pads
        cover -= box(cx-4.5, cx+4.5, cy-16, cy+16, COVER_Z0-1, COVER_Z1-0.6)        # skin thinned to 0.6 over the pads
        M['scroll_chip_R'] = [(box(33.5, 33.5+25.4, cy-6.0, cy-6.0+17.8, FLOOR_TOP, FLOOR_TOP+1.6), BLUE), (box(44.0, 48.0, cy+1, cy+5, FLOOR_TOP+1.6, FLOOR_TOP+2.5), CHIP)]   # MPR121 breakout on the floor under the board, 25.4 x 17.8 guessed   # MPR121 board on spacers, size guessed
    return cover
KNOB_TOP = 4.9      # dial height
KNOB_GAP = 0.5 if SCROLL == 'dial2' else 0.3      # knob underside above the skin top; with the 0.6 well, 1.1 above the well floor

def split_shell(M, side, h, tray, cover, main_out, tray_in, tout, fold, half_space, TL, posts, ring_c, spots, Wp, sx, sy):
    """Proposed print split (coordinator's call, 2026-12-30, not approved by the owner): one top shell (skin and walls,
    printed top face up), and two flat floor plates (main and thumb) that print outside face up. Brass M2 x 3 spacers
    replace the floor posts; the shell holds the board by two skin posts; the stick sensor sits in a pocket in the plate."""
    tp = h['tilt']; inner_t = tout.buffer(-2.5, join_style=1)
    tx0, _, tx1, _ = inner_t.bounds          # strips only where the thumb part joins, not under the plain front wall
    fold_strip = affinity.translate(tray_in, 0, -3.5).intersection(sbox(tx0, fold-1.5, tx1, fold+3.0))
    back_strip = affinity.translate(inner_t, 0, 3.5).intersection(sbox(tx0, fold-3.5, tx1, fold+1.5))
    # shell = walls of the old tray (with their socket windows) + the skin
    wall_reg = prism(main_out.difference(tray_in), -1, 40) + (TL(prism(tout.difference(inner_t).difference(sbox(tx0, fold-3.0, tx1, fold+1.0)), -40, 40)) & half_space)
    shell = (tray & wall_reg) - prism(fold_strip, -1, WALL_TOP+1) - TL(prism(back_strip, -5, WALL_TOP+1))
    shell = shell + cover
    # floor plates
    fpm = unary_union([tray_in, fold_strip]).buffer(-0.2, join_style=1)
    fpt = unary_union([inner_t, back_strip]).buffer(-0.2, join_style=1)
    hs_main = half_space.translate((0, 0.1, 0)); hs_thumb = half_space.translate((0, -0.1, 0))
    fl = prism(fpm, 0, PLATE) - hs_main
    flt = TL(prism(fpt, 0, PLATE)) & hs_thumb
    # MagSafe ring: pocket from inside down to a 0.6 mm skin, 0.6 mm recess and ramp outside
    fl -= cyl(*ring_c, 1.2, PLATE+1, 27.2) - cyl(*ring_c, 1.1, PLATE+2, 22.8)
    fl -= cyl(*ring_c, -0.1, 0.6, MAGSAFE_D/2)
    fl -= ramp_cut(*ring_c, 1 if side == 'R' else -1, 0, MAGSAFE_D, 20.0, 42.0, 0.6)
    sg = 1 if side == 'R' else -1
    for i_, mp in enumerate(spots['mag']):
        mx_, my_ = Wp(*mp)
        fl -= cyl(mx_, my_, 1.0, PLATE+1, 3.28)
        rw, rd = (14.4, 12.6) if i_ == 1 else (7.5, 14.4)
        fl -= box(mx_-rw/2, mx_+rw/2, my_-rd/2, my_+rd/2, -0.1, 0.4)
        fl -= ramp_cut(mx_, my_, 0, 1, 14.4, 5.0, 11.5, 0.4) if i_ == 1 else ramp_cut(mx_, my_, sg, 0, 14.4, 2.5, 9.0, 0.4)
    lx, ly = Wp(*(LABEL_19 if PITCH == '19' else LABEL_18)[side])
    hexl = SPoly([(lx + 13.9*math.sin(math.radians(60*i)), ly + 13.9*math.cos(math.radians(60*i))) for i in range(6)]).buffer(-0.8, join_style=1).buffer(0.8, join_style=1)
    fl -= prism(hexl, -0.1, 0.3)
    # pockets in the inside face for parts that hang lower than the plate top (they print as voids on the bed)
    for key in (f'stick_{side}', f'controller_{side}') + (('scroll_board_R', 'scroll_bscrews_R') if side == 'R' and SCROLL in ('dial', 'roller', 'dial2') else ()):
        bb = Compound(children=[q for q, _ in M[key]]).bounding_box()
        if bb.min.Z < PLATE + 0.3:
            if key == 'scroll_bscrews_R':
                for q, _ in M[key]:
                    b = q.bounding_box()
                    if b.min.Z < PLATE: fl -= cyl((b.min.X+b.max.X)/2, (b.min.Y+b.max.Y)/2, b.min.Z-0.1, PLATE+1, 2.1)
                continue
            fl -= box(bb.min.X-0.3, bb.max.X+0.3, bb.min.Y-0.3, bb.max.Y+0.3, bb.min.Z-0.05 if key == 'scroll_board_R' else max(0.9, bb.min.Z-0.3), PLATE+1)   # encoder board: 0.65 floor left under it
    # brass spacers at the old post spots, screwed to the board from the top and to the plate from below (countersunk)
    sp, fs = [], []
    for px, py in posts:
        sp.append((extrude(Pos(px, py, PLATE)*Rot(0, 0, 30)*RegularPolygon(1.85, 6), amount=PCB_B-PLATE) - cyl(px, py, PLATE-1, PCB_B+1, 1.0), GOLD))
        cs = Solid.make_cone(1.95, 1.0, 1.2, Plane((px, py, 0))) + cyl(px, py, 1.1, PLATE+1.4, 0.95)   # M2 x 4 countersunk
        fs.append((cs, '#6f7478'))
        fl -= Solid.make_cone(2.05, 1.1, 1.25, Plane((px, py, -0.05))) + cyl(px, py, -1, PLATE+1, 1.1)
    M[f'spacers_{side}'] = sp; M[f'floor_screws_{side}'] = fs
    M.pop(f'inserts_{side}', None)
    # two skin posts hold the shell to the board: screws from the board underside into inserts in the posts
    top_parts = [k for k in M if (k.endswith('_'+side) or k in (('screen', 'zif', 'host_usbc', 'light_board') if side == 'L' else ('encoder', 'haptic_motor')))
                 and not k.startswith(('tray', 'cover', 'pcb', 'thumb', 'floor', 'spacers', 'magsafe', 'foot', 'stick_cap', 'keycaps'))]
    blocked = []
    for k in top_parts:
        for q, _ in M[k]:
            b = q.bounding_box()
            if b.max.Z > PCB_T + 0.05 and b.min.Z < COVER_Z0: blocked.append(sbox(b.min.X, b.min.Y, b.max.X, b.max.Y))
    for px, py in posts: blocked.append(SPoint(px, py).buffer(3.5))
    if MUTE and f'controller_{side}' in M:     # the post screw comes up from under the board: keep it off the controller
        for q, _ in M[f'controller_{side}']:
            b = q.bounding_box(); blocked.append(sbox(b.min.X, b.min.Y, b.max.X, b.max.Y))
    skin_solid = main_out.buffer(-2.5).intersection(outline(h).buffer(-1.0))
    solid_top = Compound(children=[cover]).bounding_box()
    free = skin_solid.difference(unary_union(blocked).buffer(3.0))
    cands = []
    x0, y0, x1, y1 = free.bounds
    import numpy as _np
    for x in _np.arange(x0, x1, 1.5):
        for y in _np.arange(y0, y1, 1.5):
            if free.contains(SPoint(x, y)): cands.append((x, y))
    # the skin must be solid above: test with a thin slice of the cover
    probe = []
    for c in cands:
        if (cover & cyl(c[0], c[1], COVER_Z0+0.1, COVER_Z0+0.3, 2.6)).volume > 0.9*math.pi*2.6**2*0.2: probe.append(c)
    best = max(((a, b) for a in probe for b in probe), key=lambda ab: math.dist(*ab)) if len(probe) > 1 else None
    if best is None: raise RuntimeError('no room for skin posts on ' + side)
    si, ss = [], []
    for px, py in best:
        shell += cyl(px, py, PCB_T+0.2, COVER_Z0+0.01, 2.5) - cyl(px, py, PCB_T, PCB_T+3.2, 1.6)
        si.append((cyl(px, py, PCB_T+0.2, PCB_T+3.2, 1.6) - cyl(px, py, PCB_T, PCB_T+3.3, 1.0), GOLD))
        ss.append((cyl(px, py, PCB_B-1.3, PCB_B, 1.75) + cyl(px, py, PCB_B, PCB_T+3.0, 0.95), '#6f7478'))
    M[f'skin_inserts_{side}'] = si; M[f'skin_screws_{side}'] = ss
    M[f'pcb_{side}'] = [(M[f'pcb_{side}'][0][0] - cyl(best[0][0], best[0][1], PCB_B-1, PCB_T+1, 1.1) - cyl(best[1][0], best[1][1], PCB_B-1, PCB_T+1, 1.1), PCB_C)]
    M.pop(f'tray_{side}', None); M.pop(f'cover_{side}', None)
    M[f'shell_{side}'] = [(shell, COVER_C)]
    for d_ in DOORS.get(side, []): fl = fl + d_
    M[f'floor_{side}'] = [(fl, CASE_C)]
    M[f'floor_thumb_{side}'] = [(flt, CASE_C)]
    SKIN_POSTS[side] = best
    shell = M[f'shell_{side}'][0][0]; pcbm = M[f'pcb_{side}'][0][0]; extra = []
    # -- screen frame on the board (left): the glass rests on it, so the shell lifts off without unlatching the cable
    if side == 'L':
        sc = h['scr']; glass = sc['glass']; gz1 = COVER_Z1-1.2; gz0 = gz1-0.75
        gb = glass.bounds; gx = (gb[0]+gb[2])/2
        rim = glass.buffer(1.4, join_style=2).difference(glass.buffer(0.15, join_style=2))
        ledge = glass.buffer(0.15, join_style=2).difference(glass.buffer(-1.5, join_style=2))
        keep_out = sbox(gx-7.6, gb[3]-5.0, gx+7.6, gb[3]+1.6)          # ribbon fold and connector at the back end
        fr = prism(rim.difference(keep_out), PCB_T+0.05, gz1-0.05) + prism(ledge.difference(keep_out), PCB_T+0.05, gz0)
        for px, py in ((gb[0]-0.8, (gb[1]+gb[3])/2), (gb[2]+0.8, (gb[1]+gb[3])/2)):     # two pegs through the board, melted underneath
            fr += cyl(px, py, PCB_B-0.4, PCB_T+0.1, 0.7)
            pcbm -= cyl(px, py, PCB_B-1, PCB_T+1, 0.8)
        for key, column in (('host_usbc', False), ('screws_L', False), ('light_board', True), ('usbc_L', False)):
            for q, _ in M.get(key, []):
                b = q.bounding_box()
                fr -= box(b.min.X-0.4, b.max.X+0.4, b.min.Y-0.4, b.max.Y+0.4, -50 if column else b.min.Z-0.4, 50 if column else b.max.Z+0.4)
        M['screen_frame'] = [(fr, COVER_C)]
        shell -= prism(glass.buffer(1.6, join_style=2).difference(keep_out), PCB_T, COVER_Z0+0.01)   # room for the frame under the skin
    # -- link boards: two bosses from the skin, M2 screws up through the board's holes (hole spots guessed)
    for q, _ in (M[f'usbc_{side}'][:1] if not (side == 'R' and MUTE) else []):
        b = q.bounding_box(); inner_end = b.max.X - 2.5 if side == 'R' else b.min.X + 2.5
        for yy in (b.min.Y + 2.6, b.max.Y - 2.6):
            shell += cyl(inner_end, yy, b.max.Z + 0.05, COVER_Z0 + 0.01, 2.2) - cyl(inner_end, yy, b.max.Z, b.max.Z + 3.1, 1.6)
            extra.append(('ins', cyl(inner_end, yy, b.max.Z + 0.1, b.max.Z + 3.1, 1.6) - cyl(inner_end, yy, b.max.Z, b.max.Z + 3.2, 1.0)))
            extra.append(('scr', cyl(inner_end, yy, b.min.Z - 1.0, b.min.Z, 1.75) + cyl(inner_end, yy, b.min.Z, b.max.Z + 2.6, 0.95)))
            pcbm -= cyl(inner_end, yy, PCB_B - 1, PCB_T + 1, 2.2)        # clearance for the screw head
            ub = M[f'usbc_{side}']; ub[0] = (ub[0][0] - cyl(inner_end, yy, b.min.Z - 1, b.max.Z + 1, 1.1), ub[0][1])
    if extra: M[f'usbc_fix_{side}'] = [(g, GOLD if k == 'ins' else '#6f7478') for k, g in extra]
    # -- thumb tab and plate: two brass spacers between them, and two ribs from the skin pressing on the tab
    th = [k for k in h['keys'] if k['thumb']]
    zone = unary_union([srect(k['x'], k['y'], 18.5, 18.5, k['rot']) for k in th])
    to = thumb_outline(h)
    def far_pair(poly):
        pts = []
        if poly.is_empty: return None
        x0, y0, x1, y1 = poly.bounds
        import numpy as _np
        for x in _np.arange(x0, x1, 0.8):
            for y in _np.arange(y0, y1, 0.8):
                if poly.contains(SPoint(x, y)): pts.append((x, y))
        return max(((p, q) for p in pts for q in pts), key=lambda pq: math.dist(*pq)) if len(pts) > 1 else None
    sp_spots = far_pair(to.buffer(-2.2).difference(zone))
    tsp, tscr, tfs = [], [], []
    flt = M[f'floor_thumb_{side}'][0][0]; tb = M[f'thumb_board_{side}'][0][0]
    if sp_spots:
        for px, py in sp_spots:
            tsp.append((TL(extrude(Pos(px, py, PLATE)*Rot(0, 0, 30)*RegularPolygon(1.85, 6), amount=PCB_B-PLATE) - cyl(px, py, PLATE-1, PCB_B+1, 1.0)), GOLD))
            tscr.append((TL(cyl(px, py, PCB_T, PCB_T+1.3, 1.75) + cyl(px, py, PCB_B-1.4, PCB_T, 0.95)), '#6f7478'))
            tfs.append((TL(Solid.make_cone(1.95, 1.0, 1.2, Plane((px, py, 0))) + cyl(px, py, 1.1, PLATE+1.4, 0.95)), '#6f7478'))
            flt -= TL(Solid.make_cone(2.05, 1.1, 1.25, Plane((px, py, -0.05))) + cyl(px, py, -1, PLATE+1, 1.1))
            tb -= TL(cyl(px, py, PCB_B-1, PCB_T+1, 1.1))
    skin_t = tout.difference(zone.buffer(0.3))
    rib_area = to.buffer(-1.8).intersection(skin_t.buffer(-1.8))
    if sp_spots: rib_area = rib_area.difference(unary_union([SPoint(*p).buffer(4.0) for p in sp_spots]))
    rib_spots = far_pair(rib_area)
    if rib_spots:
        for px, py in rib_spots: shell += TL(cyl(px, py, PCB_T+0.05, COVER_Z0+0.01, 1.5))
    M[f'thumb_spacers_{side}'] = tsp; M[f'thumb_screws_{side}'] = tscr; M[f'thumb_floor_screws_{side}'] = tfs
    M[f'floor_thumb_{side}'] = [(flt, CASE_C)]; M[f'thumb_board_{side}'] = [(tb, PCB_C)]
    M[f'shell_{side}'] = [(shell, COVER_C)]; M[f'pcb_{side}'] = [(pcbm, PCB_C)]
    THUMB_FIX[side] = (sp_spots, rib_spots)

SKIN_POSTS = {}
THUMB_FIX = {}

FOOT_L, FOOT_LIE, FOOT_STAND, RUB_T, RUB_PROUD, RUB_RIM = 14.0, 6.6, 11.9, 1.59, 0.2, 0.8   # rubber: Rubber-Cal 33-P007-062, 1/16 in adhesive-backed 70A
def foot_section():
    """Desk foot cross-section (shape thread, 2027-01-01), u across the wide magnet face, v down from it. Returns the body
    corners A, B, C, D (desk faces D-C and B-C sit RUB_PROUD inside the heights, so the rubber makes up 6.6 and 11.9)."""
    t5 = math.tan(math.radians(5)); hl, hs = FOOT_LIE - RUB_PROUD, FOOT_STAND - RUB_PROUD
    vC = (hl + 6.0*t5 - hs*t5 - 3.5*t5*t5) / (1 - t5*t5); uC = hs - (vC - 3.5)*t5
    return [(0, 0), (hs + 3.5*t5, 0), (uC, vC), (0, hl + 6.0*t5)]
def foot_pieces():
    """Rubber pieces and their pockets along each desk face: (start point, unit vector along the face, face length, piece length along u-v, inward normal)."""
    A, B, C, D = foot_section(); out = []
    for p, q in ((D, C), (B, C)):
        L_ = math.dist(p, q); ex = ((q[0]-p[0])/L_, (q[1]-p[1])/L_); n_in = (-ex[1], ex[0])
        cx_, cy_ = sum(x for x, _ in foot_section())/4, sum(y for _, y in foot_section())/4
        if (cx_-p[0])*n_in[0] + (cy_-p[1])*n_in[1] < 0: n_in = (-n_in[0], -n_in[1])
        out.append(dict(p=p, e=ex, L=L_, n=n_in))
    return out
def foot_solids(fx, fy, z0_):
    """Printed body with two magnet pockets and two rubber pockets (0.35 deep, 0.8 rim), the two discs, the two rubber pieces."""
    sec = foot_section(); u0 = fy - sec[1][0]/2
    toYZ = lambda pts: Plane.YZ * Polygon(*[(u0 + u, z0_ - v) for u, v in pts], align=None)
    body = extrude(toYZ(sec), amount=FOOT_L/2, both=True).translate((fx, 0, 0))
    rub = []; info = dict(lying=FOOT_LIE, standing=FOOT_STAND, length=FOOT_L, wide=round(sec[1][0], 2), narrow=round(sec[3][1], 2), pieces=[])
    dep = RUB_T - RUB_PROUD
    for f, (r0, r1) in zip(foot_pieces(), ((2.7, 1.6), (RUB_RIM, 1.6))):      # rims: 2.7 leaves 0.9 of plastic between rubber and the narrow magnet
        p, e, L_, n = f['p'], f['e'], f['L'], f['n']
        a0, a1 = r0, L_ - r1
        P = lambda s_, t_: (p[0] + e[0]*s_ + n[0]*t_, p[1] + e[1]*s_ + n[1]*t_)
        pocket = [P(a0, -0.5), P(a1, -0.5), P(a1, dep), P(a0, dep)]
        body -= extrude(toYZ(pocket), amount=FOOT_L/2 - RUB_RIM, both=True).translate((fx, 0, 0))
        piece = [P(a0+0.1, -RUB_PROUD), P(a1-0.1, -RUB_PROUD), P(a1-0.1, dep), P(a0+0.1, dep)]
        rub.append(extrude(toYZ(piece), amount=FOOT_L/2 - RUB_RIM - 0.1, both=True).translate((fx, 0, 0)))
        info['pieces'].append((round(FOOT_L - 2*RUB_RIM - 0.2, 1), round(a1 - a0 - 0.2, 1)))
    wide_c = (sec[1][0]/2, 0); nar_c = (0, 3.3)          # narrow disc 3.3 from the wide face: 0.8 wall there
    discs = [cyl(fx, u0 + wide_c[0], z0_ - 1.59, z0_, 3.175), Pos(fx, u0 + 0.75, z0_ - nar_c[1])*Rot(0, 90, 0)*Rot(0, 0, 0)*(Rot(0, 0, 90)*Pos(0, 0, 0)*Cylinder(2.5, 1.5)).rotate(Axis.X, 0)]
    discs[1] = Pos(fx, u0 + 0.795, z0_ - nar_c[1])*Rot(90, 0, 0)*Cylinder(2.38, 1.59)   # 4.76 x 1.59 (3/16 x 1/16 in)
    body -= cyl(fx, u0 + wide_c[0], z0_ - 1.69, z0_ + 0.1, 3.275)                                     # pocket 0.2 wider, 0.1 deeper than the disc
    body -= Pos(fx, u0 + 0.745, z0_ - nar_c[1])*Rot(90, 0, 0)*Cylinder(2.48, 1.89)
    info['pockets'] = ['6.55 across x 1.7 deep (wide face, 6.35 x 1.59 disc)', '4.96 across x 1.69 deep (narrow face, 4.76 x 1.59 disc)']
    return dict(body=body, discs=discs, rubber=rub, sec=sec, info=info)

def build():
    M = {}
    DOORS['L'].clear(); DOORS['R'].clear(); PLUGS.clear(); PLUG_INFO.clear(); FOOT_INFO.clear()
    for side in ('L', 'R'):
        h = half(side); m = h['m']; o = outline(h); TL = tilter(h); tilted = True
        fold = h['tilt']['fold']; ox = h['ox']; Wp = lambda x, y: (ox+x, -y)
        main_out = h['case'].intersection(sbox(-500, fold, 500, 500))
        main_out = max(main_out.geoms, key=lambda g: g.area) if main_out.geom_type == 'MultiPolygon' else main_out
        tray_in = main_out.buffer(-2.5, join_style=1)
        posts = corner_posts(h); sx, sy = h['stick']; spots = keyfree(h)
        # ---- printed shell: floor and walls (the skin is the 'cover' part) ----------------------------------
        tray = prism(main_out, 0, WALL_TOP) - prism(tray_in, FLOOR, WALL_TOP+1)
        for px, py in posts:
            tray += cyl(px, py, FLOOR-0.1, PCB_B, 2.3) - cyl(px, py, FLOOR+0.5, PCB_B+1, 1.6)
        for dx, dy in ((-4.75, -4.75), (4.75, -4.75), (-4.75, 4.75), (4.75, 4.75)):   # stick sensor posts
            tray += cyl(sx+dx, sy+dy, FLOOR-0.1, SENS_TOP-SENS_T, 1.5) - cyl(sx+dx, sy+dy, FLOOR, SENS_TOP, 0.7)
        # MagSafe: 54 x 46 x 1.5 mm magnet ring hidden inside on a 0.6 mm skin, with a 0.6 mm round recess outside
        # (owner 2026-12-30). Centred on the stick, so the stick sensor sits in the ring's hole.
        ring_c = ring_centre(h, posts, [Wp(*p) for p in spots['mag']], sx, sy, main_out)
        tray += cyl(*ring_c, FLOOR-0.1, 2.7, MAGSAFE_D/2+0.2) - cyl(*ring_c, FLOOR-0.2, 2.8, 22.5)
        tray -= cyl(*ring_c, 1.2, 2.8, 27.2) - cyl(*ring_c, 1.1, 2.9, 22.8)          # pocket for the ring, from inside
        tray -= cyl(*ring_c, -0.1, 0.6, MAGSAFE_D/2)
        tray -= ramp_cut(*ring_c, 1 if side == 'R' else -1, 0, MAGSAFE_D, 20.0, 42.0, 0.6)    # slides off towards the outer edge                                          # shallow recess outside
        # ---- thumb end: the same sheet bent down; floor, walls, board ---------------------------------------
        tt, to, zf0, tout = thumb_tray_local(h)
        # open the main shell's wall along the fold, where it joins the bent thumb part
        tray -= prism(affinity.translate(tray_in, 0, -3.5).intersection(sbox(-500, fold-1.5, 500, fold+3.0)), FLOOR, WALL_TOP+1)
        # the bent part ends on the bend's bisecting plane, so its inside corner doesn't poke into the main cavity
        tt_w = TL(tt); tp = h['tilt']
        half_space = box(-500, 500, fold-400, fold, -200, 200).rotate(Axis((0, tp['pivot'], tp['pz']), (1, 0, 0)), tp['deg']/2)
        tray = tray + (tt_w & half_space)
        tray -= prism(o.buffer(0.5, join_style=1), PCB_B-0.3, WALL_TOP+1)       # keep the bent part off the main board's edge
        tpcb = prism(to, PCB_B, PCB_T)
        tl_ = []
        for k in h['keys']:
            if k['thumb']:
                tpcb -= cyl(k['x'], k['y'], PCB_B-1, PCB_T+1, 2.5)
                if LIGHTS: b_, h_ = key_light(k, True); tpcb -= h_; tl_.append((TL(b_), '#f4f4f0'))
        if tl_: M[f'thumb_key_lights_{side}'] = tl_
        M[f'thumb_board_{side}'] = [(TL(tpcb), PCB_C)]
        # ---- controller: Adafruit KB2040, 35.0 x 17.8 x 4.9, on 2.5 mm headers under the board, parts facing up ----
        cx, cy, _, out = spots['ctl']; X, Y = Wp(cx, cy)
        z1 = PCB_B-2.5; z0 = z1-1.0
        ctl = [(box(X-8.9, X+8.9, Y-17.5, Y+17.5, z0, z1), '#1d1d4f'), (box(X-3.5, X+3.5, Y-4, Y+3, z1, z1+0.9), CHIP),
               (box(X-8.9, X-6.4, Y-15.2, Y+15.2, z1, PCB_B), BLACK), (box(X+6.4, X+8.9, Y-15.2, Y+15.2, z1, PCB_B), BLACK)]
        usb_top = z1+3.2
        if spots.get('ctl_flip'):      # USB-C end towards the typist
            ctl.append((box(X-4.5, X+4.5, Y-17.5-1.0, Y-17.5+7.3, z1, usb_top), METAL))
            notch_ctl = box(X-5.2, X+5.2, Y-17.5-1.5, Y-17.5+7.8, PCB_B-1, PCB_T+1)
        else:
            ctl.append((box(X-4.5, X+4.5, Y+17.5-7.3, Y+17.5+1.0, z1, usb_top), METAL))      # USB-C at the back end
            notch_ctl = box(X-5.2, X+5.2, Y+17.5-7.8, Y+17.5+1.5, PCB_B-1, PCB_T+1)
        M[f'controller_{side}'] = ctl      # board cut-out over the KB2040's own USB-C socket (unused), which stands taller than the headers
        if side == 'L':      # computer socket: Adafruit 4090 on top of the board under the skin, wired to the KB2040's USB pads
            hx, hy = Wp(*spots['host']); back = main_out.bounds[3]-2.5
            so_ = SOCK_OUT      # board and socket moved out so the socket face is 0.3 mm inside the outer wall (plugs need it, 2027-01-01)
            hb = [(box(hx-7.1, hx+7.1, back-20.7+so_, back-0.3+so_, PCB_T+0.3, PCB_T+1.9), '#222'), (box(hx-4.5, hx+4.5, back-7.8+so_, back+0.7+so_, PCB_T+1.9+0.3, PCB_T+1.9+3.5), METAL)]
            PLUGS.append(('host', 'y', hx, main_out.bounds[3], PCB_T+1.9+0.3+1.75, +1))
            M['host_usbc'] = hb
            tray -= box(hx-4.9, hx+4.9, back-1, back+6, PCB_T+2.0, PCB_T+1.9+3.9)
            if SPLIT == 'shell':   # it rises into place with the board: a hidden groove inside the back wall, 1 mm of wall left outside
                if SOCK_OUT:      # socket face 0.3 mm inside the wall: it rises through a notch in the wall, which a filler on the floor plate closes
                    ob = main_out.bounds[3]
                    tray -= box(hx-4.9, hx+4.9, back-1, ob+1, -1, PCB_T+2.1)
                    DOORS['L'].append(box(hx-4.75, hx+4.75, back+1.35, ob, 0, PCB_T+2.05) + box(hx-4.75, hx+4.75, back-0.4, back+1.4, 0, PLATE))
                else: tray -= box(hx-4.9, hx+4.9, back-1, back+1.5, -1, PCB_T+2.1)
                if SOCK_OUT: tray -= box(hx-7.5, hx+7.5, back-1, back+1.5, -1, PCB_T+2.1)      # the board end now goes 1.2 mm into the wall: groove as wide as the board, 1 mm of wall left outside
        # ---- USB-C link board (Adafruit 4090, 20.4 x 14.2 x 5.0) on top of the board, under the skin, socket in the inner wall
        lx, ly, _, _ = spots['link']; X, Y = Wp(lx, ly)
        wall = (main_out.bounds[2]-2.5) if side == 'L' else (main_out.bounds[0]+2.5)
        if side == 'L': x0, x1 = wall-20.4-0.3+SOCK_OUT, wall-0.3+SOCK_OUT; s0, s1 = x1-7.5, x1+1.0
        else: x0, x1 = wall+0.3, wall+20.4+0.3; s0, s1 = x0-1.0, x0+7.5
        if side == 'R' and MUTE:     # link socket: GCT USB4085-GF-A, through-hole right-angle USB-C on the main board, in the inner wall behind the stick driver (sizes from memory: 8.94 x 7.35 x 3.26)
            be = Compound(children=[prism(o, PCB_B, PCB_T)]).bounding_box().min.X - R_TAB; uy = MUTE_LINK_Y; wx = main_out.bounds[0]+2.5   # board edge, wall inside
            M['usbc_R'] = [(box(be-2.51, be-2.51+9.17, uy-4.475, uy+4.475, PCB_T, PCB_T+3.46), METAL),
                           (box(be+3.5, be+6.5, uy-3.0, uy+3.0, PCB_B-0.5, PCB_T), METAL),                          # 16 pins, trimmed flush
                           (box(be+0.9, be+5.9, uy-4.8, uy-3.9, PCB_B-0.5, PCB_T) + box(be+0.9, be+5.9, uy+3.9, uy+4.8, PCB_B-0.5, PCB_T), METAL)]   # shell stakes 2.1 long
            tray -= box(wx-3.5, be+0.5, uy-4.9, uy+4.9, PCB_T-0.1, PCB_T+3.8)               # opening in the inner wall
            if SPLIT == 'shell':      # it rises into place with the board through a notch in the wall; a filler on the floor plate closes it
                tray -= box(main_out.bounds[0]-1, be+0.5, uy-4.9, uy+4.9, -1, PCB_T+0.1)
                DOORS['R'].append(box(main_out.bounds[0], be-0.15, uy-4.75, uy+4.75, 0, PCB_T-0.15) + box(be-0.6, be+0.2, uy-4.75, uy+4.75, 0, PLATE))
            PLUGS.append(('link_R', 'x', uy, main_out.bounds[0], PCB_T+1.73, -1))
            mx_, my_ = Wp(*MUTE_SPOT)
            M['mute_switch_R'] = [(box(mx_-3.0, mx_+3.0, my_-3.0, my_+3.0, PCB_T, PCB_T+3.5), BLACK), (cyl(mx_, my_, PCB_T+3.5, PCB_T+4.3, 1.75), '#8a8a8a'),
                                  (cyl(mx_-3.25, my_-2.25, PCB_B-1.5, PCB_T, 0.5)+cyl(mx_+3.25, my_-2.25, PCB_B-1.5, PCB_T, 0.5)+cyl(mx_-3.25, my_+2.25, PCB_B-1.5, PCB_T, 0.5)+cyl(mx_+3.25, my_+2.25, PCB_B-1.5, PCB_T, 0.5), METAL)]
        else:
            M[f'usbc_{side}'] = [(box(x0, x1, Y-7.1, Y+7.1, PCB_T+0.3, PCB_T+1.9), '#222'), (box(s0, s1, Y-4.5, Y+4.5, PCB_T+1.9+0.3, PCB_T+1.9+3.5), METAL)]
            link_cut = box(min(s0, s1)-(0 if side == 'L' else 6), max(s0, s1)+(6 if side == 'L' else 0), Y-4.9, Y+4.9, PCB_T+2.0, PCB_T+1.9+3.9)
            tray -= link_cut
            if side == 'L' and SOCK_OUT:
                tray -= box(wall-0.5, x1+0.3, Y-7.5, Y+7.5, PCB_T+0.1, PCB_T+2.2)      # pocket in the inner wall for the board end
                PLUGS.append(('link_L', 'x', Y, main_out.bounds[2], PCB_T+1.9+0.3+1.75, +1))
        # ---- board ---------------------------------------------------------------------------
        pcb = prism(o, PCB_B, PCB_T) - cyl(sx, sy, PCB_B-1, PCB_T+1, 2.5)
        if LIGHTS:
            kl_ = []
            for k in h['keys']:
                if not k['thumb']: b_, h_ = key_light(k, False); pcb -= h_; kl_.append((b_, '#f4f4f0'))
            M[f'key_lights_{side}'] = kl_
        if notch_ctl is not None: pcb -= notch_ctl
        if side == 'R' and MUTE:
            be_ = Compound(children=[pcb]).bounding_box().min.X - R_TAB
            if R_TAB: pcb += box(be_, be_+R_TAB+0.01, MUTE_LINK_Y-4.0, MUTE_LINK_Y+4.0, PCB_B, PCB_T)      # small tab under the socket, 0.3 mm from the wall
            pcb -= box(be_+0.8, be_+6.6, MUTE_LINK_Y-4.9, MUTE_LINK_Y+4.9, PCB_B-1, PCB_T+1)   # link socket pins and stakes (drawn as one slot)
            mx_, my_ = Wp(*MUTE_SPOT)
            for ddx in (-3.25, 3.25):
                for ddy in (-2.25, 2.25): pcb -= cyl(mx_+ddx, my_+ddy, PCB_B-1, PCB_T+1, 0.55)
        if side == 'R' and SCROLL in ('dial', 'roller', 'dial2'):
            scx, scy = Wp(*spots['scroll'])
            if SCROLL == 'dial': pcb -= box(scx-7.0, scx+7.0, scy-6.3, scy+6.3, PCB_B-1, PCB_T+1)
            elif SCROLL == 'dial2': pcb -= box(scx-7.0, scx+7.0, scy-20.0, scy+6.3, PCB_B-1, PCB_T+1)    # open notch: the encoder sits 1 mm from the front edge
            else: pcb -= box(scx-4.5-3.5, scx+4.5+8.0, scy-8.0, scy+8.0, PCB_B-1, PCB_T+1)
            for px, py in scroll_spacer_pts(scy): pcb -= cyl(px, py, PCB_B-1, PCB_T+1, 1.1)
        for k in h['keys']:
            if not k['thumb']: pcb -= cyl(k['x'], k['y'], PCB_B-1, PCB_T+1, 2.5)          # 5 mm Choc v2 centre holes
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
            dxm, dym = (m*-8.0, -1.0) if k.get('col') != 0 else (m*9.5, -6.0 if k.get('row') != 3 else -4.5)     # inner column: diode on the outer side; bottom row 1.5 mm further in, clear of the trimmed front edge
            dio = Rs(Pos(dxm, dym, PCB_B-0.95)*Rot(90, 0, 0)*Cylinder(0.95, 3.9))
            if th: tsk += [(TL(skt), SOCKC), (TL(dio), '#b5523b')]
            else: sk.append((skt, SOCKC)); di.append((dio, '#b5523b'))
            cap = R(box(-k['w']/2, k['w']/2, -k['h']/2, k['h']/2, PCB_T+CAP_Z0, PCB_T+CAP_Z1)) - R(box(-k['w']/2+1.2, k['w']/2-1.2, -k['h']/2+1.2, k['h']/2-1.2, PCB_T+CAP_Z0-1, PCB_T+CAP_Z1-CAP_TOP_T))
            ol = accent_outline(k)
            if ol is not None:
                ol = affinity.translate(affinity.rotate(ol, k['rot'], origin=(0, 0)), k['x'], k['y'])
                cap = prism(ol, PCB_T+CAP_Z0, PCB_T+CAP_Z1) - prism(ol.buffer(-1.0, join_style=2), PCB_T+CAP_Z0-1, PCB_T+CAP_Z1-CAP_TOP_T)
                # on the slanted sides the skirt stops just above the 15 x 15 flange at full press (travel 2.8 mm)
                band = unary_union([e.buffer(3.0, cap_style=2) for e in slant_edges(ol)]).intersection(ol.buffer(0.5))
                cap -= prism(band, PCB_T+CAP_Z0-1, PCB_T+SW_FL+2.8+0.1)
            cap += R(box(-2.9, 2.9, -2.9, 2.9, PCB_T+SW_TOP+3.0, PCB_T+CAP_Z1-CAP_TOP_T+0.1) - box(-2.25, 2.25, -2.25, 2.25, PCB_T+SW_TOP, PCB_T+CAP_Z1-CAP_TOP_T+0.1))    # MX socket ring
            if math.hypot(k['x']-sx, k['y']-sy) < 16: cap -= notch
            if k['lab'] in ('F', 'J') and not k['thumb'] and SHAPES:    # level cap whose far edge folds down 15 deg from a crease 4.8 mm past centre (owner); wall filled in beyond the housing
                hh = k['h']/2; top = PCB_T+CAP_Z1
                cap += R(box(-k['w']/2+0.01, k['w']/2-0.01, 6.6, hh-0.01, top-3.0, top))   # fill stops 0.2 mm outside the housing top (pressed, 0.4 over the flange)
                cap += R(box(-k['w']/2+0.01, k['w']/2-0.01, 4.8, hh-0.01, top-1.4, top))      # 1.4 top kept under the fold
                cap -= R(Pos(0, 4.8, top)*Rot(-15, 0, 0)*box(-15, 15, 0, 14, 0, 6))
                if math.hypot(k['x']-sx, k['y']-sy) < 16: cap -= notch      # keep the stick cut-out through the filled wall
            if th and SHAPES and ol is not None:      # thumb dips (owner 2026-12-31): where three thumb keys meet, the corner folds down 15 deg from a crease 6.5 mm out; filled in beyond the housing
                top = PCB_T+CAP_Z1
                for dg in THUMB_DIPS.get((side, k['lab']), []):
                    W_ = lambda q: Pos(k['x'], k['y'], 0)*Rot(0, 0, -dg)*q          # page angle -> world (y flipped)
                    cap += (prism(ol.buffer(-0.01), top-3.0, top) & W_(box(6.5, 25, -25, 25, top-3.0, top))) - R(box(-6.6, 6.6, -6.6, 6.6, top-4, top+1))
                    cap += prism(ol.buffer(-0.01), top-1.4, top) & W_(box(6.5, 25, -25, 25, top-1.4, top))      # 1.4 top kept under the dip
                    cap -= W_(Pos(6.5, 0, top)*Rot(0, 15, 0)*box(0, 16, -25, 25, 0, 6))
            elif MUTE and not SHAPES and k['lab'] in ('F', 'J') and not k['thumb']: cap += R(box(-2.5, 2.5, -4.0, -3.0, PCB_T+CAP_Z1, PCB_T+CAP_Z1+0.5))   # 0.5 mm raised line (earlier placeholder)
            (tcaps if th else caps).append((TL(cap) if th else cap, (CAPC if LIGHTS else {'Esc': '#B87F6A' if SHAPES else '#2F5D4A', 'L click': '#B5653F'}.get(k['lab'], CAPC))))   # all white with the key lights (owner)   # accents: pine Escape, clay left click (owner)
        M[f'switches_{side}'] = sw; M[f'sockets_{side}'] = sk; M[f'diodes_{side}'] = di; M[f'keycaps_{side}'] = caps
        if tilted: M[f'thumb_switches_{side}'] = tsw; M[f'thumb_sockets_{side}'] = tsk; M[f'thumb_keycaps_{side}'] = tcaps
        # ---- pointing stick: sensor on four printed posts, stick through the board, rubber cap ------
        st = [(box(sx-6.6, sx+6.6, sy-11.0, sy+7.6, SENS_TOP-SENS_T, SENS_TOP), BLUE),
              (box(sx-1.2, sx+1.2, sy-1.2, sy+1.2, SENS_TOP, SENS_TOP+1.0), CHIP),
              (cyl(sx, sy, SENS_TOP+1.0, SENS_TOP+STICK_H+STICK_X, 1.0), METAL)]
        M[f'stick_{side}'] = st
        top = SENS_TOP+STICK_H+STICK_X
        M[f'stick_cap_{side}'] = [(cyl(sx, sy, top-TP_CAP_IN, top-TP_CAP_IN+TP_CAP_H, TP_CAP_R) - cyl(sx, sy, top-TP_CAP_IN-1, top, 1.15), '#2a2a2a')]   # black cap (owner prefers black)
        # stick driver/adapter board: placeholder size, on the floor under the board in a key-free spot
        dx, dy = Wp(*spots['sdrv']); dz = PCB_T+1.2 if spots.get('sdrv_top') else FLOOR_TOP      # right: on top of the board on spacers, under the skin
        M[f'stick_driver_{side}'] = [(box(dx-7.25, dx+7.25, dy-11.5, dy+11.5, dz, dz+1.0), BLUE), (box(dx-4, dx+4, dy-6, dy+4, dz+1.0, dz+2.2), CHIP)]
        # ---- foot magnets (6 x 2 mm discs) in floor bosses, put in from inside: one per foot spot
        mags = []
        for i_, mp in enumerate(spots["mag"]):
            mx_, my_ = Wp(*mp); tray += cyl(mx_, my_, FLOOR-0.1, 2.6, 4.4) - cyl(mx_, my_, 1.0, 2.7, 3.28)   # 0.4 recess + 0.6 skin under a 6.35 x 1.59 disc (Radial Magnets 9146)
            mags.append((cyl(mx_, my_, 1.0, 2.59, 3.175), METAL))
            tray -= cyl(mx_, my_, 1.0, 2.7, 3.28)
            rw, rd = (14.4, 12.6) if i_ == 1 else (7.5, 14.4)      # flat 0.4 mm recess outside (hex thread's sizes); ramps not drawn
            tray -= box(mx_-rw/2, mx_+rw/2, my_-rd/2, my_+rd/2, -0.1, 0.4)
            sg = 1 if side == 'R' else -1
            tray -= ramp_cut(mx_, my_, 0, 1, 14.4, 5.0, 11.5, 0.4) if i_ == 1 else ramp_cut(mx_, my_, sg, 0, 14.4, 2.5, 9.0, 0.4)
        M[f'foot_magnets_{side}'] = mags
        # ---- desk foot (shape thread, 2027-01-01): one printed block per half, 14 long, two magnet faces square to each other
        # (12.2 and 7.1 wide), the two desk faces opposite them sloped 5 deg; lying 6.6 tall (outer front, also where it is stored),
        # standing 11.9 (inner back). Drawn lying in its outer front recess, 0.4 deep. Heights from the pose gaps, with 0.5 mm rubber inside them.
        fx, fy = Wp(*spots['mag'][1]); z0_ = 0.35
        fs = foot_solids(fx, fy, z0_)
        M[f'desk_foot_{side}'] = [(fs['body'], '#3a3c3f')]
        M[f'foot_discs_{side}'] = [(q, METAL) for q in fs['discs']]
        M[f'foot_rubber_long_{side}'] = [(fs['rubber'][0], '#1b1b1b')]; M[f'foot_rubber_short_{side}'] = [(fs['rubber'][1], '#1b1b1b')]
        sec = fs['sec']
        FOOT_INFO[side] = fs['info']
        # serial label: the Vak sticker, a hexagon pointing back and front, 13.9 mm centre to point, corners R0.8, 0.3 mm deep
        lx, ly = Wp(*(LABEL_19 if PITCH == '19' else LABEL_18)[side])
        hexl = SPoly([(lx + 13.9*math.sin(math.radians(60*i)), ly + 13.9*math.cos(math.radians(60*i))) for i in range(6)]).buffer(-0.8, join_style=1).buffer(0.8, join_style=1)
        tray -= prism(hexl, -0.1, 0.3)
        M[f'tray_{side}'] = [(tray, CASE_C)]
        # ---- screws ------------------------------------------------------------------------------------------
        M[f'screws_{side}'] = [(cyl(px, py, PCB_T, PCB_T+1.3, 1.75)+cyl(px, py, PCB_B-(1.4 if SPLIT == 'shell' else 3.0), PCB_T, 0.95), '#6f7478') for px, py in posts]   # shell split: M2 x 3 into the spacer
        M[f'inserts_{side}'] = [(cyl(px, py, PCB_B-3.0, PCB_B-0.05, 1.6)-cyl(px, py, PCB_B-3.1, PCB_B, 1.0), GOLD) for px, py in posts]
        # ---- top skin: one level surface with openings for the keys (and the bent thumb part, tilted) ------------
        def cap_plan(k):
            ol = accent_outline(k)
            return affinity.translate(affinity.rotate(ol, k['rot'], origin=(0, 0)), k['x'], k['y']) if ol is not None else srect(k['x'], k['y'], k['w'], k['h'], k['rot'])
        keys_area = unary_union([cap_plan(k).buffer(1.3, join_style=2) for k in h['keys'] if not k['thumb']])
        cover = prism(main_out.difference(keys_area).difference(stick_opening(sx, sy).buffer(0.3)), COVER_Z0, COVER_Z1)
        th_area = unary_union([cap_plan(k).buffer(1.3, join_style=2) for k in h['keys'] if k['thumb']])
        cover += TL(prism(tout.difference(th_area), COVER_Z0, COVER_Z1))
        cover -= TL(prism(th_area, COVER_Z0-3, COVER_Z1+3))       # the thumb openings run on into the bend
        if side == 'L':
            sc = h['scr']; win, glass = sc['window'], sc['glass']
            gz1 = COVER_Z1-1.2; gz0 = gz1-0.75
            cover -= prism(win, COVER_Z0-1, COVER_Z1+1)                                   # hexagon window
            cover -= prism(glass.buffer(0.2, join_style=2), COVER_Z0-1, gz1)               # glass pocket from below
            M['screen'] = [(prism(glass, gz0, gz1), '#cfd6d4'), (prism(win.buffer(-0.3), gz1-0.02, gz1+0.01), '#b9c2bf')]
            gb = glass.bounds        # ribbon folds back under the glass at its number-row end, to a ZIF connector on the board
            gx = (gb[0]+gb[2])/2
            M['screen'].append((box(gx-5.5, gx+5.5, gb[3]-0.6, gb[3]+0.9, PCB_T+1.5, gz1-0.1) - box(gx-6, gx+6, gb[3]-1.0, gb[3]+0.7, PCB_T+1.6, gz1-0.3), '#c8913a'))
            M['zif'] = [(box(gx-7.0, gx+7.0, gb[3]-4.5, gb[3]-0.5, PCB_T, PCB_T+1.5), WHITE)]
            # seven hidden lights: Adafruit NeoPixel Jewel (23 mm), on two pegs from the skin, turned 30 degrees
            lx, ly = h['light']; bz1 = COVER_Z0-2.1; bz0 = bz1-1.6
            leds = [(lx, ly)] + [(lx+7.3*math.cos(math.radians(30+60*i)), ly+7.3*math.sin(math.radians(30+60*i))) for i in range(6)]
            lb = [(cyl(lx, ly, bz0, bz1, 11.5) - cyl(lx, ly, bz0-1, bz1+1, 2.0) if False else cyl(lx, ly, bz0, bz1, 11.5), '#1b1b1b')]
            for ex, ey in leds: lb.append((box(ex-2.5, ex+2.5, ey-2.5, ey+2.5, bz1, bz1+1.6), WHITE))
            M['light_board'] = lb
            for ex, ey in leds:      # hexagon pockets from below leave a 0.6 mm skin the light shows through
                cover -= extrude(Pos(ex, ey, COVER_Z0-1)*Rot(0, 0, 30)*RegularPolygon(3.2, 6), amount=COVER_Z1-COVER_Z0+1-0.6)
            for a in (120, 300):     # two pegs from the skin hold the board by its edge
                px, py = lx+12.6*math.cos(math.radians(a)), ly+12.6*math.sin(math.radians(a))
                cover += cyl(px, py, bz0-0.6, COVER_Z0, 1.2)
        elif SCROLL != 'knob':
            cover = scroll_parts(M, cover, Wp(*spots['scroll']))
            if HAPTIC:
                hx, hy = Wp(*spots['hap'])
                M['haptic_driver'] = [(box(hx-12.9, hx+12.9, hy-8.9, hy+8.9, FLOOR_TOP, FLOOR_TOP+1.6), BLUE), (box(hx-3, hx+3, hy-3, hy+3, FLOOR_TOP+1.6, FLOOR_TOP+2.6), CHIP)]
                mx, my = Wp(*spots['mot'])
                M['haptic_motor'] = [(cyl(mx, my, PCB_T, PCB_T+2.7, 5.0), METAL)]
        else:
            kx, ky = h['knob']
            cover -= cyl(kx, ky, COVER_Z0-1, COVER_Z1+1, 3.6)       # bushing goes through; its nut clamps the skin
            enc_top = PCB_T+5.4
            M['encoder'] = [(box(kx-5.9, kx+5.9, ky-6.6, ky+6.6, PCB_T, enc_top), CHIP),
                            (cyl(kx, ky, enc_top, COVER_Z1+2.0, 3.5), METAL)]
            kz0 = COVER_Z1+2.0+0.3
            body = cyl(kx, ky, kz0, kz0+KNOB_H, KNOB_R)
            M['knob'] = [(cyl(kx, ky, COVER_Z1, COVER_Z1+2.0, 5.0)-cyl(kx, ky, COVER_Z1-1, COVER_Z1+3, 3.55), METAL),     # M7 nut, after the skin
                         (body - cyl(kx, ky, kz0-1, kz0+KNOB_H-1.2, 3.05), '#3a3c3f')]
            M['encoder'].append((cyl(kx, ky, COVER_Z1+2.0, kz0+KNOB_H-1.2, 3.0), '#d6d8d9'))
            if HAPTIC:   # Adafruit 2305 DRV2605L board on the floor in the key-free strip by the thumbs; motor disc on the board top
                hx, hy = Wp(*spots['hap'])
                M['haptic_driver'] = [(box(hx-12.9, hx+12.9, hy-8.9, hy+8.9, FLOOR_TOP, FLOOR_TOP+1.6), BLUE), (box(hx-3, hx+3, hy-3, hy+3, FLOOR_TOP+1.6, FLOOR_TOP+2.6), CHIP)]
                mx, my = Wp(*spots['mot'])
                M['haptic_motor'] = [(cyl(mx, my, PCB_T, PCB_T+2.7, 5.0), METAL)]
        M[f'cover_{side}'] = [(cover, COVER_C)]
        M[f'magsafe_{side}'] = [(cyl(*ring_c, 1.25, 2.7, 27.0) - cyl(*ring_c, 1.2, 2.8, 23.0), '#9aa0a4')]
        for nm_, ax_, c_, face, zc, sg in PLUGS:      # USB-C plug in place: usual overmold 12.4 x 6.6 x 22 mm, starting 0.05 mm off the wall
            if ax_ == 'y': pl = [(box(c_-6.2, c_+6.2, face+0.05, face+22, zc-3.3, zc+3.3), '#2b2b2b'), (Pos(c_, face+22+15, zc)*Rot(90, 0, 0)*Cylinder(2.0, 30), '#2b2b2b')]
            else:
                a_, b_ = sorted((face+sg*0.05, face+sg*22)); pl = [(box(a_, b_, c_-6.2, c_+6.2, zc-3.3, zc+3.3), '#2b2b2b'), (Pos(face+sg*37, c_, zc)*Rot(0, 90, 0)*Cylinder(2.0, 30), '#2b2b2b')]
            M[f'plug_{nm_}'] = pl
            PLUG_INFO[nm_] = dict(z=round(zc, 2), face=round(face, 2))
        PLUGS.clear()
        if SPLIT == 'shell':
            split_shell(M, side, h, tray, cover, main_out, tray_in, tout, fold, half_space, TL, posts, ring_c, spots, Wp, sx, sy)
    if LIFT:      # stand everything up so the case underside is z = 0 again
        M = {k: [(Pos(0, 0, LIFT)*s, c) for s, c in v] for k, v in M.items()}
    for k in list(M):      # printed parts must each be one solid: drop loose slivers left by the boolean cuts (under 10 mm3)
        if k.startswith(PRINTED):
            out = []
            for q, col in M[k]:
                sols = q.solids() if hasattr(q, 'solids') else [q]
                if len(sols) > 1:
                    keep = [x for x in sols if x.volume >= 10.0]
                    q = keep[0] if len(keep) == 1 else Compound(children=keep)
                out.append((q, col))
            M[k] = out
    return M

if __name__ == '__main__':
    M = build()
    for k, v in M.items():
        print(k, len(v), round(sum(s.volume for s, _ in v)))
