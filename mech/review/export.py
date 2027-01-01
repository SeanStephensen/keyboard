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
      d='One reversible board only works if the halves are mirror images. The familiar stagger on both halves isn\u2019t, and the screen, knob and controllers sit in different spots.',
      s='Two board designs, left and right, each with a break-off thumb tab. JLCPCB charges per design, about CAD 10\u201320 more (not quoted yet).'),
 dict(t='Only 4.1 mm under the board in the thin sheet', lvl='Solved in the model', p=['controller_L', 'controller_R', 'stick_driver_L', 'usbc_L'], view=[0.2, -0.6, 1], explode=1,
      d='The thin case is 13.6 mm from top to bottom. Under the board that leaves 4.1 mm, and the sockets already take most of it.',
      s='Flat parts go under the board in key-free spots: the KB2040 controllers on short headers, and the left stick driver. Taller parts go on top under the skin: the USB-C boards, the right stick driver and the screen connector.'),
 dict(t='The computer plug would hit the desk', lvl='Solved in the model', p=['host_usbc', 'tray_L', 'cover_L'], view=[0, 1, 0.3],
      d='A socket under the board would sit about 4.4 mm up, so a 7 mm plug would touch the desk.',
      s='A small USB-C board sits on top of the left board under the skin, with its socket in the back wall about 10.7 mm up, wired to the KB2040\u2019s USB pads.'),
 dict(t='Keys around each stick need a cut-out', lvl='Proposed', p=['keycaps_R', 'stick_cap_R', 'stick_R'], view=[0.3, -0.6, 1], explode=0,
      d=f'The rubber cap is about 7 mm across and sits where four keycaps meet. It would overlap them by {-c["R"]["stick_cap_to_uncut_caps"]:.1f} mm.',
      s=f'Those four caps share a hexagon opening 12.5 mm across flats. The rubber cap is {c["R"]["stick_cap_to_opening"]:.1f} mm clear of it all round, and the stick passes the switch housings with {c["R"]["stick_rod_to_switch_flange"]:.2f} mm to spare.' +
        (' At 18 \u00d7 17 that is almost nothing: the stick has to sit exactly where drawn.' if narrow else '')),
 dict(t='The 11.5 mm stick doesn\u2019t fit the thin case', lvl='Needs one answer from holykeebs', p=['stick_R', 'stick_cap_R', 'tray_R'], view=[1, -0.3, 0.25], slice=['x', None],
      d='Sprintek\u2019s datasheet says the 11.5 mm stick (SK8707-01-005) needs an extension of at least 4 mm. Under the sockets that puts the cap about 3.5 mm above the keys. holykeebs doesn\u2019t say which version it ships.',
      s=f'Use the 9.5 mm stick (-006) with Sprintek\u2019s 4 mm extension (109-00091): the sensor sits 0.6 mm over the floor on four printed posts and the cap ends {c["R"]["stick_cap_top_above_keys"]:.1f} mm above the keys. The black cap\u2019s height isn\u2019t published, so order 4 and 4.5 mm extensions (USD 0.50 each) and pick on the desk.',
      t2='Ask holykeebs which version it ships, and whether it can ship the -006. If not, Sprintek sells the sensor alone (USD 28.55 to 32.83), but then our board needs the 5 V PS/2 parts the holykeebs adapter has.'),
 dict(t='MagSafe ring hidden inside', lvl='Proposed', p=['magsafe_L', 'magsafe_R', 'tray_L'], view=[0, -0.3, -1], explode=1,
      d='The ring (54 \u00d7 46 \u00d7 1.5 mm) and a 0.6 mm skin under it have to fit below the sockets, and nothing deeper than a socket can sit over it.',
      s='0.6 mm recess outside, 0.6 mm skin, then the ring: 2.7 mm in all, 0.8 mm under the sockets for glue. The ring is centred near the stick so the stick sensor sits in its hole, clear of the screw posts and feet.',
      t2='The recess size waits for your measurement of the stand.'),
 dict(t='One desk foot, two spots', lvl='Proposed', p=['foot_magnets_L', 'foot_magnets_R', 'tray_L'], view=[-0.4, -0.5, -1], explode=1,
      d='On a desk each half rests on two edges and needs a foot at one corner. The foot has to be the right height for both spots.',
      s='Measured in the model: flat use (outer front corner) needs 6.1\u20136.4 mm, tented (inner back corner) about 11.5 mm. A 14 \u00d7 12 \u00d7 6.6 mm block with a magnet does both: lying flat in one, on its side in the other. Each spot has a 6 \u00d7 1.5 mm magnet behind a 0.6 mm skin.'),
 dict(t='Screws in the key field are tight', lvl='Fine at 19 mm' if not narrow else 'Tight at 18 \u00d7 17', p=['screws_R', 'switches_R'], view=[0.3, -0.5, 1],
      d=f'Two screws per half sit in the gap between rows. The head clears the switch housings by {min(c["R"]["screw_head_to_housing"]):.2f} mm.',
      s='At 19 mm spacing that works.' if not narrow else 'At 18 \u00d7 17 it is very close: check it on the first print.'),
 dict(t='Plugs didn\u2019t reach all the way in', lvl='Fixed in the model', p=['plug_host', 'plug_link_L', 'plug_link_R', 'host_usbc', 'usbc_L', 'usbc_R', 'floor_L', 'floor_R'], view=[0.4, -0.6, 0.6], explode=0,
      d='With the cables drawn in, all three USB-C sockets sat 1.0 to 1.8 mm behind the outside of the wall, and a normal plug body can\u2019t enter the wall opening, so many plugs would not click fully home.',
      s='Each socket now sits 0.3 mm inside the wall. The two link boards stick 1.2 mm into a pocket in the wall, and the right socket sits on a small board tab. The two sockets that rise with the board pass through a notch in the wall, which a filler on the floor plate closes, so the wall looks whole. The foot, cables and MagSafe ring are all in the model and the fit check is clean. Earlier sockets: LIM_SOCKFIX=0.'),
 dict(t='Serial label was in the MagSafe slide path', lvl='Moved', p=['floor_L', 'floor_R', 'magsafe_L', 'magsafe_R'], view=[0.3, -0.6, -1], explode=0,
      d='Both hexagon labels sat where a MagSafe mount or the carrying case ring slides out towards the outer edge, so they would get scuffed.',
      s='Left label now at the inner front, 12.8 mm clear of the slide path, with 2.0 mm of floor under its 0.3 mm recess. Right label at the inner middle beside the back foot spot, 1.9 mm clear of the MagSafe recess and the foot recess, with 1.2 mm of floor (the controller pocket is above it). The right half cannot use the left spot because the knob board sits there. Both stay at least 6 mm from every edge, so the case rails and the desk flats miss them.'),
 dict(t='Desk foot: magnets and rubber', lvl='Proposed, drawn', p=['desk_foot_L', 'foot_discs_L', 'foot_rubber_long_L', 'foot_rubber_short_L', 'foot_magnets_L'], view=[0.3, -0.8, -0.8], explode=1,
      d='The foot is printed, so it needs magnets and grip added cleanly.',
      s='Two disc magnets glue into pockets 0.2 mm wider and 0.1 mm deeper than the disc. Two rubber pieces, cut with a printed template, drop into pockets whose rim hides the cut edges, and stand 0.2 mm proud. At least 0.8 mm of plastic is left between the rubber and magnet pockets. The recesses in the case are now 14.4 \u00d7 12.6 (outer front) and 7.5 \u00d7 14.4 mm (inner back). The case edges that rest on the desk (the 0.5 mm flats) stay bare: 1/16 in rubber there would leave only 0.4 mm of floor. If they slip on the first print, 1/32 in rubber would leave 1.2 mm.'),
 dict(t='A light under every key', lvl='Owner added it, hand soldered', p=['key_lights_L', 'key_lights_R', 'thumb_key_lights_L', 'thumb_key_lights_R', 'keycaps_R'], view=[0.3, -0.6, -1], explode=1,
      d='The owner wants a soft colour tint on every key, like his current keyboard.',
      s='56 SK6812 MINI-E lights fit from under the boards, each 4.7 mm from its key centre on the side away from the socket, shining up through a 3.4 \u00d7 3.0 mm hole. All are clear of the sockets, diodes, sticks, controllers and floor. All caps are now white with 1.0 mm tops; under the F/J folds and the thumb dips the old 1.4 mm top stays, so at least 0.7 mm is left over every switch. Open: the light body is 1.78 mm tall, so it may stand 0.18 mm above the board under the switch base; check on a switch in hand. Earlier version: LIM_LIGHTS=0.'),
 dict(t='Key shapes that help the fingers find home', lvl='Owner picked the shapes', p=['keycaps_L', 'keycaps_R', 'thumb_keycaps_L', 'thumb_keycaps_R', 'knob'], view=[0.3, -0.7, 0.9], explode=0,
      d='F and J needed a bump, the thumbs got lost on the cluster, Escape was plain, and the knob corners felt sharp.',
      s='F and J stay level, with the far edge folded down 15\u00b0 from a crease 4.8 mm past the centre. Each thumb cap folds down 15\u00b0 at the corners where three thumb keys meet. Escape is red with its top left corner cut to match the bottom left. The knob corners are rounded 2.5 mm. At least 0.7 mm of plastic is left over every switch, and nothing touches when the keys are pressed. Earlier shapes: LIM_SHAPES=0.'),
 dict(t='Red mute button by the knob; the haptic tick goes', lvl='Proposed, owner traded the haptics for it', p=['mute_cap', 'mute_switch_R', 'usbc_R', 'knob', 'shell_R'], view=[0.6, -0.6, 1], explode=1,
      d='The owner wants a one-press mic mute for meetings: a small round red button up and to the left of the knob, on the hexagon line. The right link board sat right under that spot.',
      s='An 8 mm red printed cap, 0.5 mm proud of the skin, on an Omron B3F-1000 switch, 18 mm from the knob centre: the knob points stay 4.1 mm clear through a full turn and 3.6 mm of skin is left between the well and the button. Its flange sits under the skin, flat on the wall side, so it can\u2019t turn or fall out. It is a normal key, mute by default and remappable. The haptic driver and motor are gone (the owner offered them), and the right link board became a GCT USB4085 socket on the main board, in the inner wall near the back. Backspace now has a hexagon point on its outer side. Earlier design: LIM_MUTE=0.'),
 dict(t='Knob moved down beside N and Space', lvl='Proposed, owner picked the spot', p=['knob', 'scroll_enc_R', 'scroll_board_R', 'shell_R'], view=[1, -0.4, 0.3], slice=['y', None],
      d='The knob sat on a bump behind 8 and 9 and stood 7.6 mm above the keys, with the encoder on the board top.',
      s=f'The hexagon knob now sits beside N and Space, above the bend; the bump is gone. The encoder rides low on its own small board (a break-off tab of the right board) hung on two brass spacers, so the knob top is {R["knob_top"]-L["key_top"]:.1f} mm above the key tops and {R["knob_to_caps_plan"]:.1f} mm clear of the nearest caps in plan through a full turn (about 1.1 mm in 3D, as the thumb caps tilt away). The computer board and stick driver moved up the inner strip to make room. The encoder body and bushing heights are guessed; there is 1.2 mm to spare.'),
 dict(t='Smaller thumb keys, closer to the letter keys', lvl='Solved in the model', p=['thumb_keycaps_L', 'thumb_keycaps_R', 'thumb_board_L', 'pcb_L'], view=[0.2, -1, 0.6],
      d='Your pick on 30 December: 19 mm hexagon thumb caps, the top pair 1.2 mm closer to the bottom row. That alone left only 0.7 mm between the main board and the thumb tab.',
      s=f'Both boards lose 0.5 mm at the bend (main front edge 7.55 mm past the bottom row centres, thumb tab back edge 7.0 mm behind the top thumb centres), bringing the gap back to {L["thumb_board_to_main_board"]:.2f} mm. Caps clear the bottom row by {L["thumb_cap_to_bottom_row"]:.2f} mm, {L["thumb_cap_pressed_to_bottom_row"]:.2f} mm pressed. One bottom-row diode moves 1.5 mm in, and each thumb tab goes in square to its own surface.'),
 dict(t='Heights are estimates until we hold one switch', lvl='Open', p=['switches_R', 'keycaps_R', 'key_lights_R'], view=[1, -0.5, 0.4],
      d=f'Kailh doesn\u2019t publish a readable drawing of the Choc v2 heights, and the keycaps are our own print. The model allows the full 2.8 mm press; key tops are {L["key_top"]:.1f} mm above the desk.',
      s='The case and caps get their final heights from a switch in hand. They are printed, so nothing has to be re-ordered. Also measure on that switch, before the board order: whether its base leaves room for a key light standing up to 0.18 mm above the board.'),
 dict(t='Hidden lights glow through a thin skin', lvl='Proposed', p=['light_board', 'cover_L', 'screen'], view=[0.2, -0.8, 0.9],
      d='The seven lights only work if they show through the skin and the skin looks solid when they are off.',
      s='0.6 mm thin spots over each light, printed in a light colour. Print a small test piece first to set the thickness.'),
 dict(t='The screen cable ties the skin to the board', lvl='Proposed fix, drawn', p=['screen', 'zif', 'cover_L'], view=[0.2, -0.8, 0.9], explode=1,
      d='The screen sits in a pocket in the skin, but its short cable latches into a connector on the board under the skin. The skin can\u2019t come off for a repair without reaching under it to open the latch.',
      s='The screen sits in a small printed frame on the board (two pegs melted under the board), with the skin\u2019s hexagon window just above it. The shell then lifts off freely. The frame stops short of the computer socket, the screws and the light disc.'),
 dict(t='The thumb tab has nothing holding it down', lvl='Proposed fix, drawn', p=['thumb_board_L', 'thumb_board_R', 'tray_L'], view=[0.2, -1, 0.4],
      d='The main boards are screwed to posts, but the thumb tabs only rest on the bent part. Typing on the thumb keys would rock them.',
      s='Two brass spacers join each thumb tab to its thumb plate (the same parts as the main board), and two short ribs under the skin stop the tab lifting. No snap-fit lip, so it carries over to a wood shell.'),
 dict(t='A plug would push the USB-C boards in', lvl='Proposed fix', p=['usbc_L', 'usbc_R', 'host_usbc'], view=[0.4, -0.6, 0.8],
      d='The three USB-C boards sit on top of the main boards under the skin. Nothing stops them sliding inwards when a cable goes in.',
      s='The left link board is screwed to two bosses in the shell, so a plug pushes against the shell. The right link is now a socket soldered straight onto the main board, held by its four shell stakes, with its face in the inner wall. The computer one is screwed to the main board on 2 mm nylon spacers and slides up a hidden groove inside the back wall as the board goes in; on the way in it would otherwise have hit the screen glass.'),
 dict(t='The 5 V parts talk to a 3.3 V controller', lvl='Proposed fix', p=['light_board', 'stick_L', 'controller_L'], view=[0.2, -0.8, 0.9],
      d='The KB2040 runs at 3.3 V. The seven lights want a 5 V signal, and the stick sensor speaks PS/2 at 5 V.',
      s='One TI SN74AHCT125N (through-hole, about CAD 1) on the left board for the lights. For the sticks, check the holykeebs adapter first; if it doesn\u2019t shift levels, two BSS138 transistors per stick on our board.'),
 dict(t='The boot button faces the floor', lvl='Firmware fix', p=['controller_L', 'controller_R'], view=[0, -0.4, -1],
      d='With the KB2040s upside down under the boards, their reset and boot buttons can\u2019t be reached once a half is closed.',
      s='Flash the firmware before closing (step 3), then update it with a key combination that jumps to the boot loader (QMK\u2019s QK_BOOT). No part needed.'),
]
if narrow:
    probs.append(dict(t='At 18 \u00d7 17 the left USB-C boards don\u2019t fit', lvl='Open, only if you pick 18 \u00d7 17', p=['usbc_L', 'host_usbc', 'light_board', 'screen'], view=[0.3, -0.5, 1],
      d='The computer socket board runs into the 5 key and the screen glass; the link board needs 14.2 mm where 10.7 mm is left beside the lights.',
      s='A through-hole USB-C socket soldered straight onto the board edge (GCT USB4085-GF-A, DigiKey.ca) takes about 9 \u00d7 7.5 mm instead of 20 \u00d7 14. Size, stock and price not confirmed yet.'))
for p in probs:
    if p.get('slice') and p['slice'][1] is None:
        q = info['parts'][p['p'][0]]['c']; p['slice'][1] = q[0] if p['slice'][0] == 'x' else q[1]

G = sorted({(info['parts'][k]['n'].replace(', left', '').replace(', right', ''), info['parts'][k].get('basisNote', '')) for k in info['parts'] if info['parts'][k].get('basis') == 'guessed'})
info['notes'] = [
 dict(h='How to make the case: printing', p='A floor tray and a separate skin can\u2019t print well, because both pieces bend 15\u00b0 downwards, so one end would hang below the print bed. The model now draws the proposed split instead (not approved yet), three printed pieces per half:',
      li=['Top shell: skin and side walls in one piece across the bend, printed top face up, with supports only inside where nobody sees them. Fine layers (about 0.1 mm) over the bend so it reads as one smooth sheet. No visible seam on top.',
          'Main floor plate and thumb floor plate: flat, printed outside face up, so the MagSafe recess, foot recesses and ramps come out clean. They meet under the bend, where only the desk sees the joint.',
          'The plates are 2.3 mm and flat inside, so nothing sticks out of the face on the bed. Brass M2 \u00d7 3 spacers replace the printed posts: screwed to the board from the top and to the plate from below with flush countersunk screws. The stick sensor sits in a pocket in the plate. Two skin posts hold the shell to the board.',
          'Seams: none on top or on the sides; the shell runs unbroken over the bend. Underneath, a 0.2 mm line runs 2.5 mm in from the edge all round where each plate meets the walls, one line under the bend where the main and thumb plates meet, and the flush screw heads. None of them show from above or the sides.',
          'Material: PETG (recycled if the printer allows). The 1.2 mm skin and floor are 6 layers; the 0.6 mm spots over the lights, ring and magnets are 3 layers, enough for glue and light, not for pressing on. Print one test coupon first: a light spot, a magnet pocket and a 15\u00b0 bend.',
          'Size: each half is under 160 \u00d7 110 mm and about 25 mm tall, so any printer with a 180 mm bed works.',
          'Who: the friend\u2019s printer (model still unknown), True North Studios in Kelowna (takes files by email, PETG), Solidyn in Kelowna, or the Vernon library\u2019s Bambu X1C (PLA only, reopens 2 January). About 80 g of plastic for both halves.']),
 dict(h='Later: wood or metal', p='The proposed split already allows it: everything you see is in the top shell, and the floor can stay printed or become aluminium.',
      li=['Wood top shell: CNC-milled from a block about 30 mm thick (the top, the bend and the inside pocket from below). The skin has to grow from 1.2 to about 2.5 mm to survive around the key openings, so the keys sit about 1.3 mm higher. Light maple or birch still lets the seven lights glow through 0.5 to 0.8 mm. Wood can\u2019t take snap-fits, so every fixing is a screw into an insert. Allow for it now: keep the skin thickness a setting (done) and use no snap-fits.',
          'Bent metal top: laser-cut aluminium bent 15\u00b0 is the literal bent sheet. The lights need small holes with a diffuser behind, the screen a cut window, and the MagSafe ring still works through an aluminium or printed floor.',
          'Neither is needed for Rev A. Cost for a one-off milled pair is not quoted yet.']),
 dict(h='Where the sizes come from', p='Every size that sets the case is marked on its part card. These are still guesses, each to check on the real part before the case is printed:',
      rows=[['Part', 'Why it\u2019s a guess']] + [[n, w] for n, w in G]),
 dict(h='Parts total against the limit', p='You raised the limit to about CAD 480 on 30 December. Changes since the last total (about 485 landed, 26 December), estimates in CAD:',
      rows=[['Change', 'CAD'], ['Three KB2040 controllers instead of three Picos', '+17'], ['1.28 in screen instead of 2.7 in', '\u221227'],
            ['Seven-light Jewel and its level shifter instead of one LED', '+7'], ['A fourth USB-C board (computer socket)', '+4'],
            ['Foot magnets', '+8 (est.)'], ['Black stick caps and extensions from Sprintek, shipping unknown', '+23 (est.)'],
            ['Total before the 31 December changes', 'about 515'],
            ['Haptic driver and motor out (mute button instead)', '\u221212 (est.)'], ['Mute switch and printed red cap', '+1'],
            ['Right link: USB4085 socket on the board instead of a USB-C board', '\u22125'], ['56 key lights, with spares', '+40 (est.)'],
            ['Foot: narrow magnets and a rubber sheet, with shipping', '+12 (est.)'],
            ['New total', 'about 550'], ['With slow board shipping and no spares', 'about 515'], ['Proposed split: brass spacers and screws (kit)', 'about +5, within the kit estimate']]),
]
if narrow:
    info['notes'].insert(0, dict(h='What changes at 18 \u00d7 17', li=['The left USB-C boards don\u2019t fit (see the last problem).', f'Thumb caps clear the bottom row by {L["thumb_cap_pressed_to_bottom_row"]:.2f} mm pressed, the stick passes the switches by {L["stick_rod_to_switch_flange"]:.2f} mm, so everything has to sit exactly where drawn.', 'The controllers and stick driver move to hand-set spots.']))
info['problems'] = probs
info['pitch'] = PITCH; info['total'] = round(W); info['steps'] = steps; info['mesh'] = out; info['q'] = Q; info['off'] = [CX, CY, CZ]
info['bounds'] = [[round(a, 1) for a in lo], [round(a, 1) for a in hi]]
info['checks'] = chk; info['sizes'] = {k: v['size'] for k, v in c.items()}
p = os.path.join(HERE, f'../../site/review/model-{PITCH}.json')
os.makedirs(os.path.dirname(p), exist_ok=True)
json.dump(info, open(p, 'w'), separators=(',', ':'), ensure_ascii=False); print(PITCH, tris, 'triangles', round(W), 'g', os.path.getsize(p)//1024, 'KB')
