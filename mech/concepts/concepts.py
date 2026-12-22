"""Top-view concept pictures for the Lim concept review. Writes concepts.html (SVG inline)."""
import math, html, os
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
P=(18.0,17.0); KW,KH=17.4,16.4
INK='#1E1F1D'; MUTE='#6b6b66'; CLAY='#B5653F'; PINE='#2F5D4A'; OAK='#C9A877'; PAPER='#F3F0E8'; FROST='#B4CCD8'
STAG={'mild':[1,1,3.5,2,-1.5,-1.5],'moderate':[2,2,7,4.5,-2.5,-2.5]}
R=[['6','Y','H','N'],['7','U','J','M'],['8','I','K',','],['9','O','L','.'],['0','P',';','/'],['Bksp','-',"'",'Shift']]
L=[['5','T','G','B'],['4','R','F','V'],['3','E','D','C'],['2','W','S','X'],['1','Q','A','Z'],['Esc','Tab','Ctrl','Shift']]
SP={'A':((0,2),(1,2),(0,3),(1,3)),'B':((1,2),(2,2),(1,3),(2,3)),'C':((1,1),(2,1),(1,2),(2,2)),'D':((0,1),(1,1),(0,2),(1,2))}
def kc(c,r,st): return (c*P[0], r*P[1]-st[c])
def rect(x,y,w,h,rot):
    a=math.radians(rot); ca,sa=math.cos(a),math.sin(a)
    return Polygon([(x+dx*ca-dy*sa,y+dx*sa+dy*ca) for dx,dy in((-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2))])
def half(side,c):
    """Returns (svg parts, shapely shapes) in local coords: inner column at x=0, mirrored for L."""
    m=1 if side=='R' else -1; st=STAG[c['stagger']]; leg=R if side=='R' else L
    keys=[]  # (x,y,w,h,rot,label,accent)
    for ci in range(6):
        for r in range(4):
            x,y=kc(ci,r,st); lab=leg[ci][r]
            keys.append((m*x,y,KW,KH,0,lab,False))
    by=max(kc(ci,3,st)[1] for ci in range(6)); b0=kc(0,3,st)[1]
    cb=c.get('clickbar') and side=='R'
    ty=b0+(10 if cb else 0)
    th=c['thumbs'][side]
    if c.get('hinge'):
        tp=[(4,27,-18),(22,26,-18),(40,26,-18),(58,26.5,-18)]
    else:
        tp=[(2,24,-24),(19,21,-12),(37,20,0),(55,20.5,5)]
    for i,lab in enumerate(th):
        dx,dy,rt=tp[i]
        if lab in('L click','Click'): dy-=3
        keys.append((m*dx,ty+dy,KW,KH,m*rt,lab,'lick' in lab))
    if cb:
        for dx,lab in((-6,'L'),(9,'M'),(24,'R')): keys.append((dx,b0+13.5,14,8,0,lab,True))
    if c.get('arrows') and side=='R':
        keys.append((80,by+17,KW,KH,0,'↑',False))
        for i,lab in enumerate(['←','↓','→']): keys.append((62+i*18,by+34,KW,KH,0,lab,False))
    if side=='L' and c.get('mute'):
        keys=[k if k[5]!=c['mute'] else (k[0],k[1],k[2],k[3],k[4],k[5]+'/Mute',True) for k in keys]
    shapes=[rect(k[0],k[1],k[2],k[3],k[4]) for k in keys]
    extra=[]
    sc=c['screen']
    if sc['side']==side:
        sx,sy,sw,sh=sc['x']*m,sc['y'],sc['w'],sc['h']
        shapes.append(rect(sx,sy,sw+4,sh+4,0)); extra.append(('screen',sx,sy,sw,sh))
    kn=c['knob']
    if kn and kn['side']==side:
        kx,ky=kn['x']*m,kn['y']; shapes.append(Point(kx,ky).buffer(12)); extra.append(('knob',kx,ky))
    sp=c['stick']; xs=[kc(a,b,st) for a,b in SP[sp]]
    stick=(m*sum(p[0] for p in xs)/4,sum(p[1] for p in xs)/4)
    return keys,shapes,extra,stick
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
SCREEN_TOP={'side':'L','x':27,'y':-46,'w':58.8,'h':35.3}
LT=['Bksp','Lower','Win/Mute','Raise']
C=[
 dict(name='A. Quiet slab',tag='Recommended',stagger='mild',stick='C',thumbs={'L':LT,'R':['Enter','Space','L click','R click']},
      screen={'side':'L','x':-33,'y':12,'w':35.3,'h':58.8},knob={'side':'R','x':45,'y':-23.7},
      text=['Mild stagger. Arrows on W A S D while you hold Lower.','Right thumb: Space while typing, L click where it lands when you point, then R click.','2.7 in front-lit screen upright on the left half\u2019s inner edge (off the shelf). Fallback: 1.28 in square screen in the same spot. Knob above 8 and 9 (decided).','Sticks at your preferred spots, U I J K and E R D F.'],cost='about CAD 415 (about 380 with the 1.28 in fallback)'),
 dict(name='B. Big screen, real arrows',tag='Most on screen',stagger='moderate',stick='C',arrows=True,thumbs={'L':LT,'R':['Enter','Space','Click']},
      screen=SCREEN_TOP,knob={'side':'R','x':45,'y':-27.2},
      text=['Moderate stagger. Dedicated arrow keys (inverted T).','One click key where the thumb lands; right click is Lower + Click.','2.7 in front-lit screen above the left index keys. Knob above 8 and 9 (decided).','Same stick spots as A.'],cost='about CAD 420'),
 dict(name='C. Tilted thumbs',tag='Fallback for the thumb angle',stagger='mild',stick='C',hinge=True,thumbs={'L':LT,'R':['Enter','Space','L click','R click']},
      screen={'side':'L','x':-33,'y':12,'w':35.3,'h':58.8},knob={'side':'R','x':45,'y':-23.7},
      text=['Mild stagger. Arrows on W A S D.','Thumb row tented up toward the thumb like the Moonlander, if sloped caps aren\u2019t enough. Clicks tilt with it.','2.7 in screen upright on the inner edge (the spot you liked). Knob above 8 and 9 (decided).','Same stick spots as A.'],cost='about CAD 460-480 (tilt +40-60)'),
]
cards=''
for c in C:
    rec=' rec' if c['tag']=='Recommended' else ''
    cards+=f'<section class="opt{rec}"><h2>{html.escape(c["name"])}</h2><p class="tag">{html.escape(c["tag"])}</p>{draw(c)}<ul>'+''.join(f'<li>{html.escape(t)}</li>' for t in c['text'])+f'</ul><p class="cost">Rev A: {html.escape(c["cost"])}</p></section>'
page=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Lim: concepts</title>
<style>:root{{--bg:#F3F0E8;--ink:#1E1F1D;--mute:#62665f;--line:#d9d6cc;--acc:#2F5D4A}}*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 Arial,Helvetica,sans-serif}}main{{max-width:1180px;margin:0 auto;padding:24px 16px 40px}}h1{{font-size:28px;margin:0 0 4px}}.lead{{color:var(--mute);margin:0 0 18px;max-width:75ch}}.opt{{background:#fff;border:1px solid var(--line);border-radius:6px;padding:16px;margin:0 0 16px}}.opt.rec{{border:2px solid var(--acc)}}.opt h2{{font-size:20px;margin:0}}.tag{{color:var(--acc);font-weight:bold;font-size:14px;margin:0 0 6px}}svg{{width:100%;height:auto;display:block;margin:6px 0 10px}}ul{{margin:0;padding-left:18px}}.cost{{margin:8px 0 0;font-weight:bold}}.foot{{color:var(--mute);font-size:14px;max-width:85ch}}</style></head><body><main>
<h1>Lim: three concepts</h1><p class="lead">Top views at the same scale, drawn from the paper-layout geometry. Orange dot: pointing stick. Green: mouse clicks and the mute key. Thumb keycaps are sloped toward the thumb in all three (not visible from above). Dark circle: the pressable knob, low and wide, above 8 and 9 (decided 2026-12-22). Every key, the knob and the screen are set in software, so legends are only examples. Rev A costs include both sticks and the front-lit screen.</p>
{cards}
<p class="foot">Shared by all three: a front-lit Sharp memory LCD (1.28 or 2.7 in), sloped thumb keycaps, two pointing sticks, a plain pressable knob, a mute key with its light, silent Choc switches, printed case with a flat MagSafe-compatible base. Mix and match is fine: any stagger, stick spot, arrow or click option can go with any screen place. The paper test in January settles stagger, stick spots, clicks and arrows. This review settles the screen size and place. Design checks: concept C's tilted thumb row adds parts and screws (repairable, but more to source). A and B use only standard parts. IP: "TrackPoint" is a Lenovo trademark, so we say "pointing stick". The Atlas is open hardware, and C borrows only the idea of a high stick.</p>
</main></body></html>'''
open(os.path.join(os.path.dirname(__file__) or '.','concepts.html'),'w').write(page)
