"""Builds the iPad versions of the Lim paper layouts from halves-19.json and halves-18x17.json:
- out/index.html: one page, calibrated once against a bank card, then each half at true size, taps do nothing.
- out/png/*.png: 2360 x 1640 px images at 264 ppi (true size when shown full screen on an 11 in iPad or iPad Air), each with a bank-card outline to check the zoom."""
import json, os, html
here=os.path.dirname(os.path.abspath(__file__)); os.makedirs(os.path.join(here,'out','png'),exist_ok=True)
INK='#1E1F1D'; PAPER='#F3F0E8'; MUTE='#6b6b66'; PINE='#2F5D4A'; CLAY='#B5653F'
H=[h for p in ('19','18x17','hex') for h in json.load(open(os.path.join(here,f'halves-{p}.json')))]
def lab(h): return f"{ {'19':'19 mm','18x17':'18 × 17 mm','hex':'hexagon 19 mm'}[h['pitch']] } · sheet {h['sheet']} ({h['title']}) · {'left' if h['side']=='L' else 'right'} half"
def frag(h,pad=4):
    w=h['x1']-h['x0']+2*pad; ht=h['y1']-h['y0']+2*pad
    return w,ht,f'<g transform="translate({pad-h['x0']:.2f},{pad-h['y0']:.2f})">{h["svg"]}</g>'
CARD=(85.6,53.98)
# ---------- PNGs: canvas = 2360 x 1640 px at 264 ppi ----------
PPMM=264/25.4; CW,CH=2360/PPMM,1640/PPMM
pngs=[]
for h in H:
    w,ht,g=frag(h)
    gx=1; gy=(CH-ht)/2+4
    cx=CW-CARD[0]-2; cy=CH-CARD[1]-12
    if h['pitch']=='hex' and not (h['sheet']==2 and h['side']=='L'): cy=16   # hex halves: the top right corner is empty (mirrored left: bottom right)
    s=f'<svg xmlns="http://www.w3.org/2000/svg" width="{2360}" height="{1640}" viewBox="0 0 {CW:.3f} {CH:.3f}" font-family="Arial, Helvetica, sans-serif"><rect width="100%" height="100%" fill="#fff"/>'
    s+=f'<text x="8" y="7" font-size="3.4" font-weight="bold" fill="{INK}">Lim {html.escape(lab(h))}</text>'
    leg=('Trial only: same QWERTY letters, hexagon keys on a 19 mm grid. Orange dots: stick spots, where three keys meet. Dashed circle: knob.' if h['pitch']=='hex' else 'Orange dots: stick spots (C and C\u2032 are your pick). Orange line: where the thumb moves from Space when you point. Dashed circle: knob. Arrows: hold Lower + W A S D.')
    s+=f'<text x="8" y="12" font-size="2.7" fill="{MUTE}">{leg}</text>'
    s+=f'<g transform="translate({gx},{gy:.2f})">{g}</g>'
    s+=f'<rect x="{cx:.2f}" y="{cy:.2f}" width="{CARD[0]}" height="{CARD[1]}" rx="3.2" fill="none" stroke="{PINE}" stroke-width="0.4" stroke-dasharray="2 1.5"/>'
    for i,t in enumerate(['Size check: lay a bank card here.','If it doesn\u2019t match, pinch to zoom until it does.','Full screen on an 11 in iPad, it should already match.']):
        s+=f'<text x="{cx+3:.2f}" y="{cy+8+i*4.2:.2f}" font-size="2.9" fill="{PINE}">{t}</text>'
    s+='</svg>'
    name=f"lim-{h['pitch']}-sheet{h['sheet']}-{'left' if h['side']=='L' else 'right'}"
    pngs.append((name,s))
# ---------- page ----------
views=[]
for h in H:
    w,ht,g=frag(h)
    views.append(dict(p=h['pitch'],s=h['sheet'],side=h['side'],label=lab(h),w=w,h=ht,svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {ht:.2f}" font-family="Arial, Helvetica, sans-serif">{g}</svg>'))
page=open(os.path.join(here,'page.html')).read().replace('/*VIEWS*/[]',json.dumps(views))
open(os.path.join(here,'out','index.html'),'w').write(page)
json.dump(pngs,open(os.path.join(here,'out','pngs.json'),'w'))
