"""Hexagon-key trial for the iPad spacing test. Writes halves-hex.json in the same format as halves.py.
Our own geometry, drawn from scratch: a plain hex grid (pointy-top hexagons, 19.05 mm across flats, rows 0.866 x 19.05 = 16.5 mm apart,
each row shifted half a key). No files or dimensions are taken from other hex keyboards (the Mantis repo is GPL-3.0).
Letters stay in QWERTY order; only the shape and stagger change."""
import json, math, os, sys, html
here=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(here,'..'))
os.environ['LIM_PITCH']='19'
from lim_geom import R, L, WASD
INK='#1E1F1D'; CLAY='#B5653F'; PINE='#2F5D4A'
P=19.05; RY=P*math.sqrt(3)/2; F=18.1          # pitch across flats, row pitch, cap across flats (about 1 mm gap)
RAD=F/math.sqrt(3)                             # centre to corner
def hexagon(x,y,lab,sub='',acc=False):
    col=PINE if acc else INK
    pts=' '.join(f'{x+RAD*math.cos(math.radians(90+60*i)):.2f},{y+RAD*math.sin(math.radians(90+60*i)):.2f}' for i in range(6))
    fs=2.6 if len(lab)>2 else 4.2
    s=f'<polygon points="{pts}" fill="none" stroke="{col}" stroke-width="{0.45 if acc else 0.3}" stroke-linejoin="round"/>'
    s+=f'<text x="{x:.2f}" y="{y+fs*0.35:.2f}" font-size="{fs}" text-anchor="middle" fill="{col}">{html.escape(lab)}</text>'
    if sub: s+=f'<text x="{x+5:.2f}" y="{y+6:.2f}" font-size="3" text-anchor="middle" fill="{PINE}">{sub}</text>'
    return s
def half(side,thumbs,mirrored=False):
    m=1 if side=='R' else -1
    d=1 if (side=='R' or not mirrored) else -1
    leg=R if side=='R' else L
    def kc(c,r): return (m*c*P+d*0.5*P*r, r*RY)
    out=[]; xs=[]; ys=[]; cen={}
    for c in range(6):
        for r in range(4):
            x,y=kc(c,r); lab=leg[c][r]; cen[lab]=(x,y)
            out.append(hexagon(x,y,lab,WASD.get(lab,'') if side=='L' else '')); xs+=[x-P/2,x+P/2]; ys.append(y)
    # thumb row: the next hex row, four cells nearest the inner edge
    base=[kc(c,4) for c in (-1,0,1,2)] if side=='R' else [kc(c,4) for c in (2,1,0,-1)]
    base=sorted(base,key=lambda p:p[0]*m)
    for (x,y),lab in zip(base,thumbs):
        out.append(hexagon(x,y,lab,acc='lick' in lab)); xs+=[x-P/2,x+P/2]; ys.append(y)
    # stick spots: three keys meet at each corner of a hex grid
    trip={'R':{'C1':('U','I','J'),'C2':('I','J','K')},'L':{'C1\u2032':('E','R','D'),'C2\u2032':('R','D','F')}}[side]
    for n,ks in trip.items():
        x=sum(cen[k][0] for k in ks)/3; y=sum(cen[k][1] for k in ks)/3
        out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="2.6" fill="{CLAY}"/><text x="{x+3.2*m:.2f}" y="{y-2.2:.2f}" font-size="2.8" font-weight="bold" text-anchor="{"start" if m>0 else "end"}" fill="{CLAY}">{n}</text>')
    if side=='R':
        x=(cen['8'][0]+cen['9'][0])/2; y=-RAD-1.5-10.5
        out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="10.5" fill="none" stroke="{PINE}" stroke-width="0.25" stroke-dasharray="1 1"/><circle cx="{x:.2f}" cy="{y:.2f}" r="0.9" fill="{PINE}"/><text x="{x:.2f}" y="{y-1.8:.2f}" font-size="2.6" font-weight="bold" text-anchor="middle" fill="{PINE}">Knob</text>')
        y0=y-13
    else: y0=min(ys)-13
    return ''.join(out),min(xs),max(xs),y0,max(ys)+13
LT=['Bksp','Lower','Win/Mute','Raise']
SHEETS=[(1,'hexagon keys, familiar direction',False,['Enter','Space','L click','R click']),
        (2,'hexagon keys, left half mirrored',True,['Enter','Space','Click'])]
out=[]
for num,title,mir,rth in SHEETS:
    for side,th in (('L',LT),('R',rth)):
        g,x0,x1,y0,y1=half(side,th,mirrored=mir)
        out.append(dict(pitch='hex',sheet=num,title=title,side=side,svg=g,x0=x0,x1=x1,y0=y0,y1=y1))
json.dump(out,open(os.path.join(here,'halves-hex.json'),'w'))
for h in out: print(h['sheet'],h['side'],round(h['x1']-h['x0']),round(h['y1']-h['y0']))
