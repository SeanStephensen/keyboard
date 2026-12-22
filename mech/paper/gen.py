import math, html
P=(18.0,17.0); KW,KH=17.4,16.4
INK='#1E1F1D'; MUTE='#6b6b66'; CLAY='#B5653F'; PINE='#2F5D4A'
STAG={'mild':[1,1,3.5,2,-1.5,-1.5],'moderate':[2,2,7,4.5,-2.5,-2.5]}
R=[['6','Y','H','N'],['7','U','J','M'],['8','I','K',','],['9','O','L','.'],['0','P',';','/'],['Bksp','-',"'",'Shift']]
L=[['5','T','G','B'],['4','R','F','V'],['3','E','D','C'],['2','W','S','X'],['1','Q','A','Z'],['Esc','Tab','Ctrl','Shift']]
WASD={'W':'↑','A':'←','S':'↓','D':'→'}
SP={'A':((0,2),(1,2),(0,3),(1,3)),'B':((1,2),(2,2),(1,3),(2,3)),'C':((1,1),(2,1),(1,2),(2,2)),'D':((0,1),(1,1),(0,2),(1,2))}
def kc(c,r,st): return (c*P[0], r*P[1]-st[c])
def key(x,y,lab,rot=0,sub='',w=KW,h=KH,acc=False,small=False):
    col=PINE if acc else INK
    fs=2.6 if (len(lab)>2 or small) else 4.2
    s=f'<g transform="translate({x:.2f},{y:.2f}) rotate({rot})"><rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" rx="1.6" fill="none" stroke="{col}" stroke-width="{0.45 if acc else 0.3}"/>'
    s+=f'<text x="0" y="{fs*0.35:.2f}" font-size="{fs}" text-anchor="middle" fill="{col}">{html.escape(lab)}</text>'
    if sub: s+=f'<text x="{w/2-1.6}" y="{h/2-1.6}" font-size="3" text-anchor="end" fill="{PINE}">{sub}</text>'
    return s+'</g>'
def half(side,st,ox,oy,thumbs,clickbar=False,arrows=False,wasd=False):
    m=1 if side=='R' else -1; leg=R if side=='R' else L
    out=[]
    for c in range(6):
        for r in range(4):
            x,y=kc(c,r,st); lab=leg[c][r]
            sub=WASD.get(lab,'') if (wasd and side=='L') else ''
            out.append(key(ox+m*x,oy+y,lab,sub=sub))
    by=max(kc(c,3,st)[1] for c in range(6))
    ty=kc(0,3,st)[1]+(10 if clickbar else 0)
    tp=[(2,24,-24),(19,21,-12),(37,20,0),(55,20.5,5)]
    for i,lab in enumerate(thumbs):
        dx,dy,rt=tp[i]; acc=lab in('L click','R click','Click')
        if lab in('L click','Click'): dy-=3
        out.append(key(ox+m*dx,oy+ty+dy,lab,rot=m*rt,acc=acc))
    if side=='R' and 'Space' in thumbs:
        i0=thumbs.index('Space'); x0,y0=tp[i0][0],tp[i0][1]
        sx,sy=ox+x0,oy+ty+y0
        out.append(f'<line x1="{sx:.2f}" y1="{sy:.2f}" x2="{sx+9:.2f}" y2="{sy-9:.2f}" stroke="{CLAY}" stroke-width="0.5"/><polygon points="{sx+9:.2f},{sy-9:.2f} {sx+6.2:.2f},{sy-8.4:.2f} {sx+8.4:.2f},{sy-6.2:.2f}" fill="{CLAY}"/><circle cx="{sx:.2f}" cy="{sy:.2f}" r="0.8" fill="{CLAY}"/>')
        out.append(f'<text x="{sx-22:.2f}" y="{sy+24:.2f}" font-size="2.5" fill="{CLAY}">orange arrow: the thumb moves</text><text x="{sx-22:.2f}" y="{sy+27:.2f}" font-size="2.5" fill="{CLAY}">about 9 mm out and 9 mm up</text><text x="{sx-22:.2f}" y="{sy+30:.2f}" font-size="2.5" fill="{CLAY}">when pointing</text>')
    if clickbar:
        for dx,lab in((-6,'L'),(9,'M'),(24,'R')):
            out.append(key(ox+m*dx,oy+kc(0,3,st)[1]+13.5,lab,w=14,h=8,acc=True,small=True))
    if arrows:
        out.append(key(ox+m*80,oy+by+17,'↑'))
        for i,lab in enumerate(['←','↓','→']):
            out.append(key(ox+m*(62+i*18),oy+by+34,lab))
    if side=='R':
        for x,lab in ((45,'Knob'),):
            c0=int(x//18); c1=min(5,int((x+17.9)//18))
            top=min(kc(c0,0,st)[1],kc(c1,0,st)[1])-KH/2
            y=top-1.5-10.5
            out.append(f'<circle cx="{ox+x:.2f}" cy="{oy+y:.2f}" r="10.5" fill="none" stroke="{PINE}" stroke-width="0.25" stroke-dasharray="1 1"/><circle cx="{ox+x:.2f}" cy="{oy+y:.2f}" r="0.9" fill="{PINE}"/><text x="{ox+x:.2f}" y="{oy+y-1.8:.2f}" font-size="2.6" font-weight="bold" text-anchor="middle" fill="{PINE}">{lab}</text>')
    for n,ks in SP.items():
        xs=[kc(c,r,st) for c,r in ks]; x=sum(p[0] for p in xs)/4; y=sum(p[1] for p in xs)/4
        lab=n if side=='R' else n+'\u2032'
        out.append(f'<circle cx="{ox+m*x:.2f}" cy="{oy+y:.2f}" r="2.6" fill="{CLAY}"/><text x="{ox+m*x+ (3.2 if m>0 else -3.2):.2f}" y="{oy+y-2.2:.2f}" font-size="2.8" font-weight="bold" text-anchor="{"start" if m>0 else "end"}" fill="{CLAY}">{lab}</text>')
    return ''.join(out)
def sheet(num,title,lines,st,lth,rth,clickbar=False,arrows=False,wasd=False):
    W,H=279.4,215.9
    s=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}" font-family="Arial, Helvetica, sans-serif">'
    s+=f'<text x="10" y="13" font-size="6" font-weight="bold" fill="{INK}">Lim paper layout {num}: {html.escape(title)}</text>'
    for i,t in enumerate(lines): s+=f'<text x="10" y="{20+i*4.6:.1f}" font-size="3.4" fill="{MUTE}">{html.escape(t)}</text>'
    oy=84
    s+=half('L',STAG[st],109,oy,lth,wasd=wasd)
    s+=half('R',STAG[st],158,oy,rth,clickbar=clickbar,arrows=arrows)
    s+=f'<line x1="133.5" y1="45" x2="133.5" y2="{H-12}" stroke="{MUTE}" stroke-width="0.3" stroke-dasharray="2 2"/><text x="135" y="{H-12}" font-size="2.8" fill="{MUTE}">cut</text>'
    s+=f'<line x1="10" y1="{H-10}" x2="60" y2="{H-10}" stroke="{INK}" stroke-width="0.6"/><line x1="10" y1="{H-12}" x2="10" y2="{H-8}" stroke="{INK}" stroke-width="0.4"/><line x1="60" y1="{H-12}" x2="60" y2="{H-8}" stroke="{INK}" stroke-width="0.4"/><text x="63" y="{H-9}" font-size="3.2" fill="{INK}">50 mm: check this with a ruler. Print at 100 % (Actual size), never "Fit to page".</text>'
    return s+'</svg>'
st_m='Stagger: mild (columns move up 0, 1, 2, 3.5 mm from pinky to middle). Key pitch 18 × 17 mm (Choc spacing).'
st_s='Stagger: moderate (columns move up 0, 2, 4.5, 7 mm from pinky to middle). Key pitch 18 × 17 mm (Choc spacing).'
common=['Green dashed circle: the knob, above 8 and 9 (decided), about 21 mm wide like a 5-cent coin. Turned by the middle finger.',
 'Orange dots: pointing-stick spots to try. A low (ThinkPad-like), B centre, C upper (your lean), D inner high (Atlas). Left dots are the mirrors A\u2032 to D\u2032.',
 'The real board opens a 1 to 2 mm gap around the chosen stick spot. Legends are only a guide: every key is set in software.']
S=[sheet(1,'mild stagger, W A S D arrows, left and right click',[st_m,'Arrows: hold Lower and use W A S D (small green arrows). Right thumb: Space where it rests while typing; L click where it lands when your index','finger moves to the stick (one key out, 3 mm higher), then R click. Space and Backspace can swap sides in software if you retrain.']+common,'mild',['Bksp','Lower','Win/Mute','Raise'],['Enter','Space','L click','R click'],wasd=True),
   sheet(2,'moderate stagger, dedicated arrows, one click key',[st_s,'Arrows: four dedicated keys under the right half. Right thumb: Space, then one Click key where the thumb lands while pointing;','right click is Lower + Click. Auto mouse mode (software) can also turn thumb keys into clicks while the stick moves.']+common,'moderate',['Bksp','Lower','Win/Mute','Raise'],['Enter','Space','Click'],arrows=True)]
howto='''<div style="font:12pt/1.45 Arial,Helvetica,sans-serif;color:#1E1F1D;padding:14mm 16mm">
<h1 style="font-size:20pt;margin:0 0 4mm">Lim paper layouts: how to try them</h1>
<p>Two sheets, each with both halves at full size. Together they cover two stagger amounts, the two arrow options, two or one thumb click keys, four pointing-stick spots per hand and the knob above 8 and 9.</p>
<ol>
<li>Print pages 2 and 3 at <b>100 % (Actual size)</b>. Measure the 50 mm bar. If it's off, the printer scaled the page.</li>
<li>Cut each sheet along the dashed line. Tape the halves to the desk, or stick them to card, at your usual spacing and angle. Your MagSafe tent stands work too.</li>
<li>Rest your fingers on the home row (A S D F and J K L ;). Without looking, "type" a short email, a number and a few shortcuts (Ctrl+C, Alt+F4 with F4 on a layer).</li>
<li><b>Stick spots:</b> put a push pin, pencil eraser or blob of Blu Tack on one orange dot at a time. Nudge it with your index finger (right) and index or middle finger (left) from the home row. Note which spot needs the least hand movement.</li>
<li><b>Clicks:</b> type with your thumb resting on Space, then move your index finger to the stick spot you like. Does your thumb land on the green click key? On sheet 1, try left and right click; on sheet 2, one click key, with right click as Lower + Click.</li>
<li><b>Arrows:</b> on sheet 1, hold Lower with your left thumb and use W A S D. On sheet 2, reach for the dedicated arrows.</li>
<li><b>Knob:</b> put a 5-cent coin on the green circle above 8 and 9 and spin it with your middle finger. Is the reach comfortable for volume or zoom?</li>\n<li><b>Thumb keys:</b> mark any key with a pencil arrow showing where it should move. The paper can't show the sloped thumb keycaps; those come with the first printed caps.</li>
</ol>
<p><b>Answers we need</b> (one line each is fine):</p>
<ul>
<li>Stagger: mild, moderate, or in between?</li>
<li>Right stick spot (A, B, C or D) and left stick spot (A\u2032, B\u2032, C\u2032 or D\u2032)</li>
<li>Mouse clicks: two click keys or one, and does the thumb land on them?</li>
<li>Arrows: W A S D layer or dedicated keys</li>\n<li>Knob: comfortable where it is, or should it move a few millimetres?</li>
<li>Any key that felt wrong, with a photo of your pencil marks</li>
</ul>
<p style="color:#6b6b66;font-size:10pt">Key pitch is 18 × 17 mm (Kailh Choc spacing), so the real keycaps sit 0.6 mm apart. The click bar and the arrows are drawn as plain keys and their final shape comes later. Where a mark lands between two options, say so: the board can be tuned in steps of 0.5 mm.</p></div>'''
doc='<!DOCTYPE html><html><head><meta charset="utf-8"><title>Lim paper layouts</title><style>@page{size:279.4mm 215.9mm;margin:0}body{margin:0}.pg{width:279.4mm;height:215.9mm;page-break-after:always;overflow:hidden}svg{display:block}</style></head><body>'
doc+='<div class="pg">'+howto+'</div>'+''.join(f'<div class="pg">{s}</div>' for s in S)+'</body></html>'
open(__import__('os').path.join(__import__('os').path.dirname(__file__) or '.','layouts.html'),'w').write(doc)
