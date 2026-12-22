"""Top-view concept pictures for the Lim concept review. Writes concepts.html (SVG inline)."""
import math, html, os
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
import sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from lim_geom import layout, KW, KH, P
INK='#1E1F1D'; MUTE='#6b6b66'; CLAY='#B5653F'; PINE='#2F5D4A'; OAK='#C9A877'; PAPER='#F3F0E8'; FROST='#B4CCD8'
def rect(x,y,w,h,rot):
    a=math.radians(rot); ca,sa=math.cos(a),math.sin(a)
    return Polygon([(x+dx*ca-dy*sa,y+dx*sa+dy*ca) for dx,dy in((-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2))])
def half(side,c):
    lay=layout(side,c['thumbs'][side],mirrored=c.get('mirrored',False),arrows=c.get('arrows',False),hinge=c.get('hinge',False))
    keys=[(k[0],k[1],k[2],k[3],k[4],k[5],k[6]) for k in lay['keys']]
    shapes=[rect(k[0],k[1],k[2],k[3],k[4]) for k in keys]
    extra=[]
    sc=c['screen']
    if sc['side']==side:
        sw,sh=sc['w'],sc['h']; sy=sc['y']
        # upright on the inner edge: clear the inner keys it sits beside
        inner=[k for k in keys if abs(k[1]-sy)<sh/2+KH/2]
        if sc.get('inner'):
            sx=max(k[0]+k[2]/2 for k in inner)+3+sw/2+2
        else:
            sx=sc['x']
        shapes.append(rect(sx,sy,sw+4,sh+4,0)); extra.append(('screen',sx,sy,sw,sh))
    if lay['knob'] and c.get('knob'):
        kx,ky=lay['knob']; shapes.append(Point(kx,ky).buffer(12)); extra.append(('knob',kx,ky))
    return keys,shapes,extra,lay['spots'][c['stick']]
def draw(c,scale=1.0):
    parts=[]; allshapes=[]
    halves=[]
    for side in('L','R'):
        keys,shapes,extra,stick=half(side,c)
        case=unary_union([s.buffer(1.0,join_style=2) for s in shapes]).buffer(9,join_style=1).buffer(-4,join_style=1)
        halves.append((side,keys,case,extra,stick))
    # place halves: left at origin, right shifted by gap
    lminx,_,lmaxx,_=halves[0][2].bounds; rminx,_,rmaxx,_=halves[1][2].bounds
    gap=34; offL=-lminx+8; offR=offL+lmaxx+gap-rminx
    miny=min(h[2].bounds[1] for h in halves); maxy=max(h[2].bounds[3] for h in halves)
    W=offR+rmaxx+8; H=maxy-miny+16; oy=-miny+8
    s=f'<svg viewBox="0 0 {W:.1f} {H:.1f}" xmlns="http://www.w3.org/2000/svg" font-family="Arial, Helvetica, sans-serif" role="img">'
    for (side,keys,case,extra,stick),ox in zip(halves,(offL,offR)):
        pts=' '.join(f'{x+ox:.1f},{y+oy:.1f}' for x,y in case.exterior.coords)
        s+=f'<polygon points="{pts}" fill="{OAK}" fill-opacity="0.28" stroke="{INK}" stroke-width="0.6"/>'
        for e in extra:
            if e[0]=='screen':
                _,x,y,w,h=e
                s+=f'<rect x="{x+ox-w/2-2:.1f}" y="{y+oy-h/2-2:.1f}" width="{w+4}" height="{h+4}" rx="2" fill="{INK}"/>'
                s+=f'<rect x="{x+ox-w/2:.1f}" y="{y+oy-h/2:.1f}" width="{w}" height="{h}" fill="{FROST}"/>'
                s+=f'<text x="{x+ox:.1f}" y="{y+oy-3:.1f}" font-size="{min(6.5,w/4):.1f}" text-anchor="middle" fill="{INK}">10:42</text><text x="{x+ox:.1f}" y="{y+oy+6:.1f}" font-size="{min(3.6,w/8.5):.1f}" text-anchor="middle" fill="{INK}">{'Standup 18 min' if w<30 else 'Standup in 18 min'}</text>'
            else:
                _,x,y=e
                s+=f'<circle cx="{x+ox:.1f}" cy="{y+oy:.1f}" r="10.5" fill="{INK}"/><circle cx="{x+ox:.1f}" cy="{y+oy:.1f}" r="9.4" fill="none" stroke="{OAK}" stroke-width="0.5"/>'
        for x,y,w,h,rot,lab,acc in keys:
            col=PINE if acc else INK
            fs=2.4 if len(lab)>2 else 4
            s+=f'<g transform="translate({x+ox:.1f},{y+oy:.1f}) rotate({rot})"><rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" rx="2" fill="{PAPER}" stroke="{col}" stroke-width="{0.6 if acc else 0.35}"/><text y="{fs*0.35:.2f}" font-size="{fs}" text-anchor="middle" fill="{col}">{html.escape(lab)}</text></g>'
        s+=f'<circle cx="{stick[0]+ox:.1f}" cy="{stick[1]+oy:.1f}" r="3" fill="{CLAY}"/>'
    return s+'</svg>'
def sizes(c):
    out=[]
    for side in('L','R'):
        keys,shapes,extra,stick=half(side,c)
        case=unary_union([s.buffer(1.0,join_style=2) for s in shapes]).buffer(9,join_style=1).buffer(-4,join_style=1)
        x0,y0,x1,y1=case.bounds; out.append(f'{side} {x1-x0:.0f} x {y1-y0:.0f} mm')
    return ', '.join(out)
SCREEN_TOP={'side':'L','x':27,'y':-46,'w':58.8,'h':35.3}
LT=['Bksp','Lower','Win/Mute','Raise']
SCREEN_IN={'side':'L','inner':True,'y':30,'w':35.3,'h':58.8}
C=[
 dict(name='A. Quiet slab',tag='Recommended',stick='C',knob=True,thumbs={'L':LT,'R':['Enter','Space','L click','R click']},screen=SCREEN_IN,
      text=['Half row stagger, both halves the familiar way (lowest learning curve). Arrows on W A S D while you hold Lower.','Right thumb: Space while typing, L click where it lands when you point, then R click.','2.7 in front-lit screen upright on the left half\u2019s inner edge. Fallback: 1.28 in in the same spot. Knob above 8 and 9 (decided).','Sticks at your preferred spots, U I J K and E R D F.'],cost='about CAD 415 (about 380 with the 1.28 in fallback)'),
 dict(name='B. Mirrored left',tag='Most ergonomic left hand',stick='C',knob=True,mirrored=True,thumbs={'L':LT,'R':['Enter','Space','Click']},screen=SCREEN_IN,
      text=['Half row stagger, with the left half mirrored to match how the left hand reaches. Z sits 4.5 mm left of A, where a laptop puts it about 9.5 mm right, so Ctrl+Z/X/C/V need relearning.','Arrows on W A S D (decided). One click key; right click is Lower + Click.','Same screen, knob and stick spots as A.'],cost='about CAD 415'),
 dict(name='C. Tilted thumbs',tag='Fallback for the thumb angle',stick='C',knob=True,hinge=True,thumbs={'L':LT,'R':['Enter','Space','L click','R click']},screen=SCREEN_IN,
      text=['As A, but the thumb row is tented up toward the thumb like the Moonlander, in case sloped caps aren\u2019t enough. Clicks tilt with it.','Same screen, knob and stick spots as A.'],cost='about CAD 460-480 (tilt +40-60)'),
]
cards=''
for c in C:
    rec=' rec' if c['tag']=='Recommended' else ''
    cards+=f'<section class="opt{rec}"><h2>{html.escape(c["name"])}</h2><p class="tag">{html.escape(c["tag"])}</p>{draw(c)}<ul>'+''.join(f'<li>{html.escape(t)}</li>' for t in c['text'])+f'</ul><p class="cost">Rev A: {html.escape(c["cost"])}. Case: {sizes(c)} (left, right; including screen and knob)</p></section>'
page=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Lim: concepts</title>
<style>:root{{--bg:#F3F0E8;--ink:#1E1F1D;--mute:#62665f;--line:#d9d6cc;--acc:#2F5D4A}}*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 Arial,Helvetica,sans-serif}}main{{max-width:1180px;margin:0 auto;padding:24px 16px 40px}}h1{{font-size:28px;margin:0 0 4px}}.lead{{color:var(--mute);margin:0 0 18px;max-width:75ch}}.opt{{background:#fff;border:1px solid var(--line);border-radius:6px;padding:16px;margin:0 0 16px}}.opt.rec{{border:2px solid var(--acc)}}.opt h2{{font-size:20px;margin:0}}.tag{{color:var(--acc);font-weight:bold;font-size:14px;margin:0 0 6px}}svg{{width:100%;height:auto;display:block;margin:6px 0 10px}}ul{{margin:0;padding-left:18px}}.cost{{margin:8px 0 0;font-weight:bold}}.foot{{color:var(--mute);font-size:14px;max-width:85ch}}</style></head><body><main>
<h1>Lim: three concepts</h1><p class="lead">Top views at the same scale, drawn from the same geometry as the paper layouts: half a normal keyboard\u2019s row stagger, straight columns. Orange dot: pointing stick. Green: mouse clicks and the mute key. Thumb keycaps are sloped toward the thumb in all three (not visible from above). Dark circle: the pressable knob, low and wide, above 8 and 9 (decided 2026-12-22). Every key, the knob and the screen are set in software, so legends are only examples. Rev A costs include both sticks and the front-lit screen.</p>
{cards}
<p class="foot">Shared by all three: a front-lit 2.7 in Sharp memory LCD (1.28 in as the fallback), sloped thumb keycaps, two pointing sticks, a plain pressable knob, a mute key with its light, silent Choc switches, printed case with a flat MagSafe-compatible base. Mix and match is fine: any stagger direction, stick spot or click option can go with any screen place. The paper test in January settles the stagger direction, stick spots and clicks. Arrows are on W A S D (decided). This review settles the thumb style and which concept leads. Design checks: concept C's tilted thumb row adds parts and screws (repairable, but more to source). A and B use only standard parts. IP: "TrackPoint" is a Lenovo trademark, so we say "pointing stick". The Atlas is open hardware, and C borrows only the idea of a high stick.</p>
</main></body></html>'''
open(os.path.join(os.path.dirname(__file__) or '.','concepts.html'),'w').write(page)
