import html, os, sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from lim_geom import layout, KW, KH, P, PITCH
INK='#1E1F1D'; MUTE='#6b6b66'; CLAY='#B5653F'; PINE='#2F5D4A'
def key(x,y,lab,rot=0,sub='',w=KW,h=KH,acc=False):
    col=PINE if acc else INK
    fs=2.6 if len(lab)>2 else 4.2
    s=f'<g transform="translate({x:.2f},{y:.2f}) rotate({rot})"><rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" rx="1.6" fill="none" stroke="{col}" stroke-width="{0.45 if acc else 0.3}"/>'
    s+=f'<text x="0" y="{fs*0.35:.2f}" font-size="{fs}" text-anchor="middle" fill="{col}">{html.escape(lab)}</text>'
    if sub: s+=f'<text x="{w/2-1.6}" y="{h/2-1.6}" font-size="3" text-anchor="end" fill="{PINE}">{sub}</text>'
    return s+'</g>'
def half(side,lay):
    out=[]; xs=[]
    for x,y,w,h,rot,lab,acc,sub in lay['keys']:
        out.append(key(x,y,lab,rot,sub,w,h,acc)); xs+= [x-w/2-2,x+w/2+2]
    if lay['knob']:
        x,y=lay['knob']; xs+=[x-11,x+11]
        out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="10.5" fill="none" stroke="{PINE}" stroke-width="0.25" stroke-dasharray="1 1"/><circle cx="{x:.2f}" cy="{y:.2f}" r="0.9" fill="{PINE}"/><text x="{x:.2f}" y="{y-1.8:.2f}" font-size="2.6" font-weight="bold" text-anchor="middle" fill="{PINE}">Knob</text>')
    m=1 if side=='R' else -1
    for n,(x,y) in lay['spots'].items():
        lab=n if side=='R' else n+'\u2032'
        out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="2.6" fill="{CLAY}"/><text x="{x+3.2*m:.2f}" y="{y-2.2:.2f}" font-size="2.8" font-weight="bold" text-anchor="{"start" if m>0 else "end"}" fill="{CLAY}">{lab}</text>')
    if side=='R':
        sp=[k for k in lay['keys'] if k[5]=='Space'][0]; sx,sy=sp[0],sp[1]; dx,dy=lay['shift']
        out.append(f'<line x1="{sx:.2f}" y1="{sy:.2f}" x2="{sx+dx:.2f}" y2="{sy+dy:.2f}" stroke="{CLAY}" stroke-width="0.5"/><circle cx="{sx:.2f}" cy="{sy:.2f}" r="0.8" fill="{CLAY}"/><circle cx="{sx+dx:.2f}" cy="{sy+dy:.2f}" r="1.1" fill="none" stroke="{CLAY}" stroke-width="0.5"/>')
        for i,t in enumerate(['orange line: where the thumb goes',f'(about {abs(dx):.0f} mm out, {abs(dy):.0f} mm up) when the',"index finger moves from J to spot C"]):
            out.append(f'<text x="{sx-22:.2f}" y="{sy+24+3*i:.2f}" font-size="2.5" fill="{CLAY}">{t}</text>')
    return ''.join(out),min(xs),max(xs)
def sheet(num,title,lines,lth,rth,mirrored=False,arrows=False,wasd=False):
    W,H=279.4,215.9
    s=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}" font-family="Arial, Helvetica, sans-serif">'
    s+=f'<text x="10" y="13" font-size="6" font-weight="bold" fill="{INK}">Lim paper layout {num} ({"19 mm" if PITCH!="18x17" else "18 × 17 mm"}): {html.escape(title)}</text>'
    for i,t in enumerate(lines): s+=f'<text x="10" y="{20+i*4.6:.1f}" font-size="3.4" fill="{MUTE}">{html.escape(t)}</text>'
    oy=88
    gl,l0,l1=half('L',layout('L',lth,mirrored=mirrored,wasd=wasd))
    gr,r0,r1=half('R',layout('R',rth,arrows=arrows))
    lx=10-l0; rx=W-10-r1
    gap=(rx+r0)-(lx+l1)
    foot=f'<line x1="10" y1="{H-10}" x2="60" y2="{H-10}" stroke="{INK}" stroke-width="0.6"/><line x1="10" y1="{H-12}" x2="10" y2="{H-8}" stroke="{INK}" stroke-width="0.4"/><line x1="60" y1="{H-12}" x2="60" y2="{H-8}" stroke="{INK}" stroke-width="0.4"/><text x="63" y="{H-9}" font-size="3.2" fill="{INK}">50 mm: check this with a ruler. Print at 100 % (Actual size), never "Fit to page".</text></svg>'
    if gap>4:
        cut=((lx+l1)+(rx+r0))/2
        s+=f'<g transform="translate({lx:.2f},{oy})">{gl}</g><g transform="translate({rx:.2f},{oy})">{gr}</g>'
        s+=f'<line x1="{cut:.1f}" y1="50" x2="{cut:.1f}" y2="{H-12}" stroke="{MUTE}" stroke-width="0.3" stroke-dasharray="2 2"/><text x="{cut+1.5:.1f}" y="{H-12}" font-size="2.8" fill="{MUTE}">cut</text>'
        return [s+foot]
    # too wide for one page: one page per half, centred
    out=[]
    for name,g,x0,x1 in (('left half',gl,l0,l1),('right half',gr,r0,r1)):
        t=s.replace(f'{html.escape(title)}</text>',f'{html.escape(title)}, {name}</text>',1).replace('font-size="6" font-weight="bold"','font-size="4.6" font-weight="bold"',1)
        t+=f'<g transform="translate({(W-(x1-x0))/2-x0:.2f},{oy})">{g}</g>'
        out.append(t+foot)
    return out

stag='Rows: half a normal keyboard\u2019s stagger, so each row moves '+f'{0.25*P[0]:.1f}, {0.125*P[0]:.1f} and {0.25*P[0]:.1f}'+' mm sideways going down (\u00bc, \u215b and \u00bc of a key). Columns are straight.'
common=['Knob: dashed circle above 8 and 9 (decided), about 21 mm wide like a 5-cent coin.',
 'Orange dots: pointing-stick spots. C and C\u2032 (U I J K and E R D F) are your preference; A, B and D are there to compare. The real board opens a 1 to 2 mm gap around the stick.']
LT=['Bksp','Lower','Win/Mute','Raise']
S=[sheet(1,'familiar stagger on both halves, W A S D arrows, two clicks',[stag,'Sheet 1: both halves stagger the familiar way, lower rows to the right, like a laptop. Arrows: hold Lower, then W A S D (decided).','Right thumb: Space where it rests while typing; L click where it lands when you point (orange line), then R click.']+common,LT,['Enter','Space','L click','R click'],wasd=True),
   sheet(2,'left half mirrored, W A S D arrows, one click',[stag,'Sheet 2: the left half is mirrored (lower rows move left, the way the left hand reaches). The right half is the same as sheet 1.','Arrows: hold Lower, then W A S D (decided). Right thumb: Space, then one Click key where the thumb lands; right click is Lower + Click.']+common,LT,['Enter','Space','Click'],mirrored=True,wasd=True)]
PITCH_TXT=('Key pitch is 19 × 19 mm, normal keyboard spacing, for Choc v2 switches with low-profile MX-stem caps (about 18 mm).' if PITCH!='18x17' else 'Key pitch is 18 × 17 mm, Kailh Choc spacing, for Choc v1 switches with MBK caps.')
howto='''<div style="font:12pt/1.45 Arial,Helvetica,sans-serif;color:#1E1F1D;padding:14mm 16mm">
<h1 style="font-size:20pt;margin:0 0 4mm">Lim paper layouts ('''+('19 mm spacing' if PITCH!='18x17' else '18 × 17 mm spacing')+'''): how to try them</h1>
<p>There are two sheets, each with both halves at full size'''+(' (at 19 mm spacing each half gets its own page)' if PITCH!='18x17' else '')+'''. Both use half a normal keyboard's row stagger with straight columns. Sheet 1 staggers both halves the familiar laptop way. Sheet 2 mirrors the left half. Arrows are on W A S D while you hold Lower. The sheets also compare two click keys with one. Each sheet shows four stick spots per hand and the knob.</p>
<ol>
<li>Print '''+('pages 2 to 5 (one half per page)' if PITCH!='18x17' else 'pages 2 and 3')+''' at <b>100 % (Actual size)</b>, then measure the 50 mm bar. If it's off, the printer scaled the page.</li>
<li>'''+('Cut out each half.' if PITCH!='18x17' else 'Cut each sheet along the dashed line.')+''' Tape the halves to the desk or onto card, at your usual spacing and angle. Your MagSafe tents work too.</li>
<li>Rest your fingers on A S D F and J K L ;. Without looking, "type" a short email, a phone number and a few shortcuts: Ctrl+C, Ctrl+V and Ctrl+Z with your left hand, and Alt+F4 with F4 on a layer.</li>
<li><b>Stagger:</b> notice which sheet's left half feels natural for Z X C V and Q W E.</li>
<li><b>Stick spots:</b> put a push pin, a pencil eraser or a blob of Blu Tack on one orange dot at a time, and nudge it from the home row.</li>
<li><b>Clicks:</b> type with your thumb resting on Space, then move your index finger to the stick spot. Check whether your thumb lands on the green click key.</li>
<li><b>Knob:</b> put a 5-cent coin on the dashed circle and spin it with your middle finger.</li>
<li><b>Thumb keys:</b> draw a pencil arrow on any key to show where it should move. Paper can't show the sloped thumb caps; those come with the first printed caps.</li>
</ol>
<p><b>Answers we need</b> (one line each is fine):</p>
<ul>
<li>Left half: familiar stagger (sheet 1) or mirrored (sheet 2)</li>
<li>Stick spots: confirm C and C\u2032, or another</li>
<li>Clicks: two click keys or one, and does the thumb land on them?</li>
<li>Knob reach, and any key that felt wrong (a photo of your pencil marks is fine)</li>
</ul>
<p style="color:#6b6b66;font-size:10pt">'''+PITCH_TXT+''' Legends are only a guide, because every key is set in software. = [ ] \\ and ` sit on a layer (decided). / keeps its own key next to right Shift. No arrow keys: arrows are on W A S D (decided).</p></div>'''
doc='<!DOCTYPE html><html><head><meta charset="utf-8"><title>Lim paper layouts</title><style>@page{size:279.4mm 215.9mm;margin:0}body{margin:0}.pg{width:279.4mm;height:215.9mm;page-break-after:always;overflow:hidden}svg{display:block}</style></head><body>'
doc+='<div class="pg">'+howto+'</div>'+''.join(f'<div class="pg">{p}</div>' for sh in S for p in sh)+'</body></html>'
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),f'layouts-{PITCH}.html'),'w').write(doc)
