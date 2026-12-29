"""Writes site/review/model-<pitch>.json for the review page from the model, parts.json, steps.json
and the fit check results. Run: LIM_PITCH=19 python3 check.py && LIM_PITCH=19 python3 export.py"""
import os, json, base64, array
import model
from build123d import *
HERE = model.HERE; PITCH = model.PITCH; Q = 100      # positions stored as int16, 1/100 mm
CX, CY, CZ = 0, -30, 8
info = json.load(open(os.path.join(HERE, 'parts.json'))); steps = json.load(open(os.path.join(HERE, 'steps.json')))
chk = json.load(open(os.path.join(HERE, f'out/checks-{PITCH}.json')))
M = model.build()
b64 = lambda a: base64.b64encode(a.tobytes()).decode()
def mesh(s):
    P, I = array.array('h'), array.array('H')
    for f in s.faces():
        v, t = f.tessellate(.08, .35); n = len(P)//3
        for q in v: P.extend((round((q.X-CX)*Q), round((q.Y-CY)*Q), round((q.Z-CZ)*Q)))
        for a in t: I.extend(n+i for i in a)
    assert len(P)//3 < 65536
    return P, I
DENS = {'Printed PETG': 1.27e-3, 'FR4': 1.85e-3, 'Steel': 7.85e-3, 'Brass': 8.4e-3}
out, tris, W = {}, 0, 0
lo, hi = [1e9]*3, [-1e9]*3
for k, ps in M.items():
    d = info['parts'][k]; pc = []
    for s, c in ps:
        P, I = mesh(s); tris += len(I)//3; x = s.center()
        pc.append({'c': c, 'p': b64(P), 'i': b64(I), 's': 1 if x.X > 0 else -1})
        b = s.bounding_box(); lo = [min(lo[i], (b.min.X, b.min.Y, b.min.Z)[i]) for i in range(3)]; hi = [max(hi[i], (b.max.X, b.max.Y, b.max.Z)[i]) for i in range(3)]
    vol = sum(s.volume for s, _ in ps); cm = [sum(s.volume*tuple(s.center())[i] for s, _ in ps)/vol for i in range(3)]
    g = d.pop('g_', None) if 'g_' in d else None
    if g is None: g = vol*DENS.get(d.get('mat'), 0)
    if g: d['w'] = round(g, 1 if g < 20 else None)
    if 'size' not in d:
        one = ps[0][0] if d['q'] > 1 else Compound(children=[s for s, _ in ps])
        b = one.bounding_box().size; v = sorted((b.X, b.Y, b.Z), reverse=True); d['size'] = ' x '.join(f'{q:.1f}' for q in v) + (' each' if d['q'] > 1 else '')
    d['c'] = [round(q, 1) for q in cm]; W += g or 0
    out[k] = pc
c = chk['clear']; L, R = c['L'], c['R']
narrow = PITCH != '19'
probs = [
 dict(t='One board design can\u2019t serve both halves', lvl='Solved in the model, costs a little', p=['pcb_L', 'pcb_R'], view=[0, -0.2, 1],
      d='The plan was one reversible board for both halves. That only works if the halves are mirror images, but the recommended layout staggers both halves the familiar way (lower rows move right on both), so they aren\u2019t.',
      s='Two board designs, left and right. That also lets the right half drop the empty screen band: it is 25 mm wide there instead of 47. JLCPCB charges per design, about CAD 10\u201320 more (not quoted yet).',
      t2='If you pick the mirrored left half (concept B) in the iPad test, one reversible design works again.'),
 dict(t='Keys around each stick need a cut-out', lvl='Proposed', p=['keycaps_R', 'stick_cap_R', 'stick_R'], view=[0.3, -0.6, 1], explode=0,
      d=f'The rubber cap is about 7 mm across and sits where four keycaps meet. It would overlap them by {-c["R"]["stick_cap_to_uncut_caps"]:.1f} mm.',
      s=f'Those four caps share a hexagon opening 12.5 mm across flats (your accent pick, 29 December), its top and bottom points set on the gaps between keys. The rubber cap is {c["R"]["stick_cap_to_opening"]:.1f} mm clear of the opening all round. The stick itself passes the switch housings with {c["R"]["stick_rod_to_switch_flange"]:.2f} mm to spare.' +
        (' At 18 \u00d7 17 that is almost nothing: the stick has to sit exactly where drawn.' if narrow else '')),
 dict(t='The stick has to sit lower than the kit\u2019s stick is long', lvl='Solved in the model, needs the kit to confirm', p=['stick_R', 'stick_cap_R', 'tray_R'], view=[1, -0.3, 0.25], slice=['x', None],
      d='The sensor has to sit below the sockets and diodes under the board, so the stick has to reach 15 mm up from it to come level with the key tops.',
      s=f'The sensor sits on four short printed posts just above the floor (fixed by melting the post tips, no tiny screws), and the stick gets a {c["R"]["stick_extension"]:.1f} mm M2 extension; Sprintek\u2019s screw-on sticks are made to take extensions. The cap ends up {c["R"]["stick_cap_top_above_keys"]:.1f} mm above the key tops.',
      t2='holykeebs doesn\u2019t publish drawings or say which stick length it ships. The posts are easy to reprint once the kit is here.'),
 dict(t='Screws in the key field are tight', lvl='Fine at 19 mm' if not narrow else 'Doesn\u2019t fit at 18 \u00d7 17', p=['screws_R', 'switches_R'], view=[0.3, -0.5, 1],
      d=f'Two screws per half sit in the gap between rows, where nothing is above or below the board. The head clears the switch housings by {min(c["R"]["screw_head_to_housing"]):.2f} mm.',
      s='At 19 mm spacing that works.' if not narrow else 'At 18 \u00d7 17 the head would touch the housings. The board would need screws at the edges only plus printed supports under the key field.'),
 dict(t='The haptic driver is too tall for under the board', lvl='Solved in the model', p=['haptic_driver', 'haptic_motor', 'cover_R'], view=[-0.6, -0.8, 0.8],
      d='The Adafruit board is 4.6 mm tall; under the sockets there are only 3.7 mm.',
      s='It stands on the right board in the strip next to the keys, under the cover. The motor disc sticks to the board near the thumbs, so the tick comes through the keys.'),
 dict(t='The knob stands 9 mm above the keys', lvl='Proposed', p=['knob', 'encoder', 'cover_R'], view=[1, -0.4, 0.3], slice=['y', None],
      d='The encoder body and its threaded bushing are 11.5 mm tall above the board, and the knob has to clear the bushing\u2019s nut.',
      s=f'The nut clamps the cover, the shaft is cut to about 8 mm and the knob is 8 mm tall: its top is {R["knob_top"]-L["key_top"]:.1f} mm above the key tops. It clears the 8 and 9 keycaps by {R["knob_to_caps_plan"]:.1f} mm.',
      t2='Lower would need an encoder with a shorter bushing; none is picked yet.'),
 dict(t='Heights are estimates until we hold one switch', lvl='Open', p=['switches_R', 'keycaps_R'], view=[1, -0.5, 0.4],
      d='Kailh doesn\u2019t publish a readable drawing of the Choc v2 heights, and the keycaps are our own print. The model now leaves room for the full 2.8 mm press: switch stem 8 mm above the board, cap top 9.4 mm, so 18.5 mm from the desk to the key tops (the first version of this page said 16, which was too low for the key travel).',
      s='Approve the layout and parts here; the case and caps get their final heights from a switch in hand. They are printed, so nothing has to be re-ordered.'),
 dict(t='Hexagon accents on Escape and left click', lvl='Solved in the model, measure a switch first', p=['keycaps_L', 'switches_L'], view=[-0.5, -0.6, 0.5],
      d='Square against their neighbours, a hexagon point on the open edge (your pick, 29 December). Drawn as first proposed, the slanted sides passed inside the corners of the switch housing, leaving a side wall 0.3 mm thick.',
      s=f'The slants now sit 10.05 mm from the key centre (housing corner + 0.3 mm + a 1 mm wall), still at 60\u00b0, and the skirt on the slanted sides stops above the switch flange at full press. The point sticks out about 2.4 mm past a normal cap. Gaps to the next key: Escape {c["L"]["accent_gap"].get("Esc", 0):.2f} mm, left click {c["R"]["accent_gap"].get("L click", 0):.2f} mm, as between square caps.',
      t2='The 10.05 mm depends on the switch housing size, which is estimated: measure it on a real switch before printing these two caps.'),
 dict(t='Notification light: glow through a thin skin', lvl='Proposed', p=['led', 'cover_L', 'screen'], view=[0.2, -0.8, 0.9],
      d='The hidden hexagon only works if the light shows through the cover and the cover looks solid when it is off.',
      s='The cover is 0.6 mm thick over a 6 mm hexagon, printed in a light colour, with a diffused LED just under it. Print a small test piece first to set the thickness.'),
]
for p in probs:
    if p.get('slice') and p['slice'][1] is None:
        q = info['parts'][p['p'][0]]['c']; p['slice'][1] = q[0] if p['slice'][0] == 'x' else q[1]
info['problems'] = probs
info['pitch'] = PITCH; info['total'] = round(W); info['steps'] = steps; info['mesh'] = out; info['q'] = Q; info['off'] = [CX, CY, CZ]
info['bounds'] = [[round(a, 1) for a in lo], [round(a, 1) for a in hi]]
info['checks'] = chk; info['sizes'] = {k: v['size'] for k, v in c.items()}
p = os.path.join(HERE, f'../../site/review/model-{PITCH}.json')
os.makedirs(os.path.dirname(p), exist_ok=True)
json.dump(info, open(p, 'w'), separators=(',', ':'), ensure_ascii=False); print(PITCH, tris, 'triangles', round(W), 'g', os.path.getsize(p)//1024, 'KB')
