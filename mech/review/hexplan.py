# Copied from the hexagon-accents work (scene8.py, 19 mm thumb keys close to the letter keys, owner 2026-12-30) for its plan outlines: plan() gives every cap outline, the case outline, the thumb block, the screen, the light board and the knob spot. Re-copy when that scene changes.
from shapely.geometry import MultiPoint
"""Lim concepts with hexagon accents, 3D top view. python3 scene.py A esc full 1.0 48
Geometry from mech/lim_geom.py. Heights and case shape are illustrative; only plan sizes are real."""
import sys,math,os
sys.path.insert(0,os.environ.get('LIM','/tmp/pl/mech'))
from lim_geom import layout,KW,KH,P
from shapely.geometry import Polygon,Point,box as sbox
from shapely.ops import unary_union
from shapely import affinity as af
SCR=os.environ.get('SCR','ref'); TURN=30 if os.environ.get('POS') else 0
PW,PH,AA,MT=26.6,30.3,23.04,1.8   # LS013B7DH03 glass, active area; top margin est., ribbon side gets the rest
LT=['Bksp','Lower','Mute','Raise']
CON={'A':dict(th=['Enter','Space','L click','R click']),
     'B':dict(th=['Enter','Space','Click'],mir=True),
     'C':dict(th=['Enter','Space','L click','R click'],hinge=True)}
def hexa(afl,rot=0):   # afl = across flats, points up at rot 0
    r=afl/math.sqrt(3); return Polygon([(r*math.sin(math.radians(60*i+rot)),-r*math.cos(math.radians(60*i+rot))) for i in range(6)])
TILT=float(os.environ.get('TILT','15')); TSHIFT=2.0   # thumb plane falls away from the bottom row; 2 mm extra gap so tilted caps clear the row above when pressed
THS=float(os.environ.get('THS','9.5')); THP=os.environ.get('THP','19.95')      # thumb hexagon: centre to side; distance between thumb switches (default: hexagon + normal key gap)
SLANT=10.05   # mm, key centre to slanted side: Choc v2 top-housing corner 8.75 (est.) + 0.3 clearance + 1.0 wall
def half(kind,w=KW,h=KH,A=SLANT):
    """Square beside its neighbours, true hexagon sides (60 degree) on the open edges."""
    W,H=w/2,h/2; t=math.sqrt(3); xs=(2*A-H)/t; ys=t*W                    # Escape slant: t*|x|+|y|=2A
    if kind=='left':   return Polygon([(W,-H),(W,H),(-xs,H),(-2*A/t,0),(-xs,-H)])
    if kind=='corner': return Polygon([(W,-H),(W,H),(-W,H),(-W,-(2*A-t*W)),(-xs,-H)])
    if kind=='flat':   return Polygon([(-W,-H),(W,-H),(W,2*A-t*W),(xs,H),(-xs,H),(-W,2*A-t*W)])
    if kind=='down':   return Polygon([(-W,-H),(W,-H),(W,(2*A-W)/t),(0,2*A/t),(-W,(2*A-W)/t)])
def escbig(dx=-1.0,dy=-.6,A=SLANT):
    """Regular hexagon, points up, all visible sides 2A/sqrt3 = 11.6 mm; only the lower right is filled square beside 1 and Tab."""
    h=af.translate(hexa(2*A),dx,dy); cell=sbox(-40,-40,KW/2,KH/2)
    return h.intersection(cell).union(sbox(0,0,KW/2,KH/2))
def corner(flat,A=SLANT):
    """Top-left corner key: regular hexagon (sides 11.6 mm) flush with the keys to its right and below, only the lower right filled square."""
    if flat: h=af.translate(hexa(2*A,30),-.6 if KH>17 else -1.0,KH/2-A)
    else:    h=af.translate(hexa(2*A),KW/2-A,-.6)
    return h.intersection(sbox(-40,-40,KW/2,KH/2)).union(sbox(0,0,KW/2,KH/2))
def outer(x,y,w,h,rot,others,sides,A=SLANT,gap=.55):
    """Square cap; each open side becomes half a hexagon (60 degree sides) when the point clears every other cap."""
    W,H=w/2,h/2; t=math.sqrt(3); big=40; got=[]
    halfs={'up':Polygon([(-big,(big-2*A)/t),(0,-2*A/t),(big,(big-2*A)/t),(big,big),(-big,big)]),'down':None,'left':Polygon([(-2*A/t,0),(-(2*A-big)/t,-big),(big,-big),(big,big),(-(2*A-big)/t,big)])}
    halfs['down']=af.scale(halfs['up'],1,-1,origin=(0,0)); halfs['right']=af.scale(halfs['left'],-1,1,origin=(0,0))
    ext={'up':(0,-1),'down':(0,1),'left':(-1,0),'right':(1,0)}; b=dict(x0=-W,y0=-H,x1=W,y1=H)
    put=lambda p:af.translate(af.rotate(p,rot,origin=(0,0)),x,y)
    for s in sides:
        q=dict(b); q[{'up':'y0','down':'y1','left':'x0','right':'x1'}[s]]*=2
        p=sbox(q['x0'],q['y0'],q['x1'],q['y1']).intersection(halfs[s])
        if min(o.distance(put(p)) for o in others)>=gap: got.append((s,q))
    c=dict(b)
    for s,q in got:
        k={'up':'y0','down':'y1','left':'x0','right':'x1'}[s]; c[k]=q[k]
    p=sbox(c['x0'],c['y0'],c['x1'],c['y1'])
    for s,_ in got: p=p.intersection(halfs[s])
    return put(p),[s for s,_ in got]
def skewhole(sp,dx,afl=12.5):
    r=afl/math.sqrt(3); return Polygon([(sp[0]+x,sp[1]+y) for x,y in((-dx,-r),(afl/2,-r/2),(afl/2,r/2),(dx,r),(-afl/2,r/2),(-afl/2,-r/2))])
def rr(p,r): return p.buffer(-r).buffer(r,quad_segs=6)
def biggest(cx,cy,rot,others,gap=.5):
    a=KH
    while a>10 and min(o.distance(af.translate(hexa(a,rot),cx,cy)) for o in others)<gap: a-=.05
    return a
def plan(side,con,acc):
    c=CON[con]; acc=set(acc.split('+'))
    light=None; CLK=2.6; lay=layout(side,LT if side=='L' else c['th'],mirrored=c.get('mir',False),hinge=c.get('hinge',False))
    ks=lay['keys']; caps=[]
    if os.environ.get('KN','dialhex') and side=='R': lay['knob']=None      # concept: knob leaves the back edge
    six='six' in acc; flat='flat' in acc or ('combo' in acc and side=='R')
    tri=acc&{'tri','diag','row','quad'}; shp={}
    if tri:      # three nesting thumb keys; the resting key sits right below the index finger's home key (J / F)
        m=1 if side=='R' else -1; g=P[0]-KW; p=float(THP) if THP else 2*THS+g; t3=math.sqrt(3)
        x0=ks[25][0]; tilt='tilt' in acc; y0=3*P[1]+KH/2+g+KW/2+(TSHIFT if tilt else 0)+(2*SLANT/math.sqrt(3)-KW/2-1.0 if 'fullhex' in acc else 0)      # flush under the bottom row
        full=hexa(2*THS) if 'diag' not in tri else hexa(2*SLANT,30)
        cut=full.union(sbox(-SLANT,-KW/2,SLANT,0)).intersection(sbox(-30,-KW/2,30,30)) if 'diag' not in tri else full.intersection(sbox(-30,-KW/2,30,30))
        if 'fullhex' in acc: cut=full
        if 'near' in acc: y0=3*P[1]+float(os.environ.get('THD','18.4'))      # points nest into the cut corners of the bottom row; limited by the gap between the two circuit boards
        if 'tri' in tri: pos=[(-p/2*m,p*t3/2,full),(0,0,cut),(p*m,0,cut)]                 # inner low, rest, outer
        elif 'quad' in tri: x0=ks[3][0]+(m*(P[0]/2-p) if 'near' in acc else -p/2*m); pos=[(-p/2*m,p*t3/2,full),(0,0,cut),(p*m,0,cut),(p/2*m,p*t3/2,full)]   # top pair either side of B / N
        elif 'row' in tri: pos=[(-p*m,0,cut),(0,0,cut),(p*m,0,cut)]
        else: pos=[(-p*t3/2*m,p,full),(0,p/2,full),(p*t3/2*m,0,cut)]
        labs=['Enter','Space','L click'] if side=='R' else ['Mute','Lower','Raise']
        if 'quad' in tri: labs=['Enter','Space','L click','R click'] if side=='R' else ['Mute','Raise','Lower','Bksp']   # B sits 9.5 mm further in than N, so the left thumb rests on the outer key
        ks[24:]=[(x0+dx,y0+dy,KW,KH,0,lb,False,'') for (dx,dy,_),lb in zip(pos,labs)]
        for i in range(len(pos)): shp[24+i]=pos[i][2]
    if six:
        cb=corner(flat).bounds; gx,gy=-cb[0]-KW/2,-cb[1]-KH/2      # how far the hexagons reach past a normal cap
        if 'nohex' in acc or ('onlyesc' in acc and side=='R'): gx=gy=0   # nothing to line up with
        if lay['knob']: lay['knob']=(lay['knob'][0],lay['knob'][1]-gy-(2.5 if 'kring' in acc else 0))     # hexagon recess needs a 1.2 mm wall beside the 8 and 9 keys
        info={'reach':(round(gx,2),round(gy,2))}
    if acc&{'equal','edge'}:   # left click moves 2.6 mm towards the user, its neighbours 1.2 mm aside
        ii=[i for i,k in enumerate(ks) if k[5] in('L click','Click')]
        if 'edge' in acc and not ii and KH<17:
            x0=ks[26][0]
            for j in range(24,len(ks)): k=ks[j]; ks[j]=(x0+(k[0]-x0)*1.09,)+tuple(k[1:])
        for i in ii:
            tight=KH<17
            if 'edge' in acc:
                SP=1.0 if not tight else 1.09          # at 18 x 17 the thumb fan needs about 2 mm more per key
                x0=ks[25][0]
                for j in range(24,len(ks)): k=ks[j]; ks[j]=(x0+(k[0]-x0)*SP,)+tuple(k[1:])
            m=0 if 'edge' in acc else 2.6 if tight else 1.2
            for j,(ddx,ddy) in((i,(0,CLK)),(i-1,(-m,0)),(i-2,(-m if tight else 0,0)),(i+1,(m,0))):
                if 24<=j<len(ks): k=ks[j]; a=math.radians(k[4]); ks[j]=(k[0]+ddx,k[1]+ddy)+tuple(k[2:])
    base=[af.translate(af.rotate(sbox(-w/2,-h/2,w/2,h/2),rot,origin=(0,0)),x,y) for x,y,w,h,rot,*_ in ks]
    spot=lay['spots']['C']; info=info if six else {}
    sg=lay['stagger']; dx=(sg[2]-sg[1])/2; hole=skewhole(spot,dx) if 'hstick' in acc else af.translate(hexa(12.5),*spot) if 'stick' in acc else Point(spot).buffer(5.2)
    thx={}
    if 'edge' in acc:
        for i in range(24,len(ks)):
            x,y,w,h,rot=ks[i][:5]; thx[i]=af.translate(af.rotate(hexa(2*SLANT),rot,origin=(0,0)),x,y)
    lay_sx=max(k[0]+k[2]/2 for k in ks if abs(k[1]-30)<58.8/2+KH/2)+5+35.3/2 if side=='L' else 0
    for i,(x,y,w,h,rot,lab,ac,sub) in enumerate(ks):
        thumb=i>=24; hx=(lab=='Esc' and 'esc' in acc) or (lab in('L click','Click') and 'click' in acc)
        hf='left' if lab=='Esc' and not c.get('mir') else 'corner' if lab=='Esc' else 'down'
        if 'soft' in acc: hf={'left':'corner','down':'flat'}.get(hf,hf)
        if (lab=='Esc' and 'hesc' in acc) or (lab in('L click','Click') and 'hclick' in acc):
            hx=True; p=rr(af.translate(af.rotate(half(hf),rot,origin=(0,0)),x,y),1.0)
            info[lab]=(hf,round(min(b.distance(p) for j,b in enumerate(base) if j!=i),2),round(min(base[i].distance(b) for j,b in enumerate(base) if j!=i),2))
        elif 'equal' in acc and lab in('Esc','L click','Click'):
            hx=True; p=rr(af.translate(escbig(),x,y) if lab=='Esc' else af.translate(af.rotate(hexa(2*SLANT),rot,origin=(0,0)),x,y),.8)
            info[lab]=round(min(b.distance(p) for j,b in enumerate(base) if j!=i),2)
        elif six:
            col,row=(i//4,i%4); hx=lab=='Esc'; q=None
            C6={('L',5,0):(1,1),('L',0,0):(-1,1),('L',5,3):(1,-1),('R',0,0):(1,1),('R',5,0):(-1,1),('R',5,3):(-1,-1)}
            if 'nohex' in acc: C6={}
            elif 'onlyesc' in acc: C6={k:v for k,v in C6.items() if k==('L',5,0)}
            elif 'four' in acc: C6={k:v for k,v in C6.items() if k[1:]!=(0,0)}      # 5 and 6 stay square, level with the row
            if not thumb and (side,col,row) in C6: q=af.scale(corner(flat),*C6[(side,col,row)],origin=(0,0))
            elif not thumb and row==0: q=sbox(-w/2,-h/2-gy,w/2,h/2)
            elif not thumb and col==5 and 'onlyesc' not in acc: q=sbox(-w/2-(gx if side=='L' else 0),-h/2,w/2+(gx if side=='R' else 0),h/2)
            if i in shp: q=shp[i]
            elif 'soft4' in acc and (side,col,row) in C6:      # rounder hexagon corners, square side unchanged
                fx,fy=C6[(side,col,row)]; q=rr(q,4.5).union(rr(af.scale(sbox(-3,-3,KW/2,KH/2),fx,fy,origin=(0,0)),1.2))
            if not thumb and (col==0 or (col==1 and row==3 and 'near' in acc) or (col==5 and 'cutout' in acc)):      # cut corners: each cut is exactly the side of the 20.1 mm hexagon round the key
                L=side=='L'; w1=-1 if L else 1; c30,s30=math.cos(math.pi/6),.5; ns=[]     # w1: towards the outside of the half
                if 'cut56' in acc and row==0: ns.append((-w1*c30,-s30))                    # top corner at the inner edge
                if 'cutout' in acc and col==5: ns.append((-c30,s30) if L else (c30,-s30))      # outer column: the same two corners on both halves
                if 'cutall' in acc and col==0 and not ('nosteep' in acc and not L and row==3): ns.append((c30,-s30) if L else (-c30,s30))             # the corners that stick out: top right / bottom left
                if 'near' in acc and row==3 and col<2: ns+=[(s30,c30),(-s30,c30)] if col==0 else [(-w1*s30,c30)]      # both bottom corners of B and N, one of V and M
                elif 'cutb' in acc and row==3: ns.append((-w1*s30,c30))                      # parallel to the thumb hexagon beside it
                q0=q if q is not None else sbox(-w/2,-h/2,w/2,h/2)
                for nx,ny in ns:
                    big=60; tx,ty=-ny,nx; q0=q0.intersection(Polygon([(nx*SLANT+tx*big,ny*SLANT+ty*big),(nx*SLANT-tx*big,ny*SLANT-ty*big),(nx*(SLANT-big)-tx*big,ny*(SLANT-big)-ty*big),(nx*(SLANT-big)+tx*big,ny*(SLANT-big)+ty*big)]))
                if ns: q=q0; info.setdefault('cuts',{})[lab]=round(w*h-q0.area,1)
            p=(rr(af.translate(q,x,y),1.0 if i in shp or (not thumb and (col==0 or (col==1 and row==3 and 'near' in acc) or (col==5 and 'cutout' in acc)) and acc&{'cutout','cut56','cutall','cutb','near'}) or (side,col,row) in C6 else 2) if q is not None else rr(base[i],2)).difference(hole)
        elif 'edge' in acc:
            hx=lab=='Esc' or lab in('L click','Click')
            col,row=(i//4,i%4); inn=(side=='L'); big=lambda fx,fy:af.translate(af.scale(escbig(),fx,fy,origin=(0,0)),x,y)
            if thumb: p=thx[i]                                           # thumb keys: complete regular hexagons
            elif row in(0,3) and (col==5 or (col==0 and side=='R')):      # corners: equal sides, squared only where keys meet
                p=big((1 if side=='L' else -1) if col==5 else 1,1 if row==0 else -1)
            else:
                sides=('up',) if row==0 else ('down',) if row==3 else ()
                sides+=(('left',) if side=='L' else ('right',)) if col==5 else ('left',) if (col==0 and side=='R') else ()
                oth=[thx.get(j,b) for j,b in enumerate(base) if j!=i]+([Point(lay['knob']).buffer(10.5)] if side=='R' else [])
                p,_=outer(x,y,w,h,rot,oth,sides)
            p=rr(p,1.0).difference(hole)
        elif hx:
            a=biggest(x,y,rot,[b for j,b in enumerate(base) if j!=i]); info[lab]=round(a,2)
            p=rr(af.translate(hexa(a,rot),x,y),.7)
        else:
            p=rr(base[i],2).difference(hole)
        caps.append(dict(p=p,x=x,y=y,rot=rot,lab=lab,thumb=thumb,hex=hx))
    shapes=list(base); scr=None
    if side=='L':
        sy=30-(3 if 'quad' in acc and KH<17 else 0);     # at 18 x 17 the screen moves up 3 mm to clear the thumb keys
        inner=[k for k in ks if abs(k[1]-sy)<58.8/2+KH/2]; sx=max(k[0]+k[2]/2 for k in inner)+5+35.3/2+(gx if six and c.get('mir') else 0)
        scr=(sx,sy); shapes.append(sbox(sx-19.65,sy-31.4,sx+19.65,sy+31.4+5)); light=(sx,sy+31.4+5.2)
    pan=None
    inner=(max(k[0]+k[2]/2 for k in ks[:24])+1) if side=='L' else (min(k[0]-k[2]/2 for k in ks[:24])-1)
    yt,yb=-KH/2-1,3*P[1]+KH/2-1
    def panel(cx,cy,ribbon):
        e=PH-AA-MT; m=(PW-AA)/2; h=AA/2
        d={'L':m,'R':m,'U':m,'D':m}
        op={'L':'R','R':'L','U':'D','D':'U'}; d[op[ribbon]]=MT; d[ribbon]=e
        return (cx,cy),sbox(cx-h-d['L'],cy-h-d['U'],cx+h+d['R'],cy+h+d['D'])
    if SCR!='ref' and side=='L':
        shapes.pop(); scr=None
        wide=SCR in 'AD'
        if wide: shapes.append(sbox(inner,yt,inner+.7+PW,yb))
        lx=inner+.7+PW/2; light=(lx,yb-7) if wide else None
        if SCR=='A': pan=panel(lx,1.5*P[1],'U')
        if SCR=='D': pan=panel(lx,yb-1-MT-AA/2,'U'); light=(lx,yb-1-PH-8)
        if SCR in 'FGH': pan=panel((P[0]*.25+KW/2+48.5)/2,.5*P[1],'D'); light=(pan[0][0],pan[1].bounds[3]+(14.2 if KH>17 else 13.2))
        if SCR in 'BE': light=(-2.5*P[0]+PW/2+4.6,-KH/2-6.0-PW/2)
        if SCR in 'BE': pan=panel(-2.5*P[0],-KH/2-6.0-PW/2,'L')
    if os.environ.get('POS') and side=='L':      # window centre x,y, glass shift right, light board centre x,y; ribbon side towards the number row
        a_=[float(v) for v in os.environ['POS'].split(',')]; q_=panel(a_[0]+a_[2],a_[1],'U'); pan=((a_[0],a_[1]),q_[1]); light=(a_[3],a_[4])
    if SCR=='C' and side=='R': light=(.75*P[0]+PW/2+4.6,-KH/2-6.0-PW/2); pan=panel(.75*P[0],-KH/2-6.0-PW/2,'L')
    if pan:
        shapes.extend([] if SCR in 'FGH' else [pan[1].union(af.translate(hexa(6),*light)) if SCR in 'BE' else pan[1]]); pan=pan+(af.translate(hexa(AA*math.sqrt(3)/2),*pan[0]) if SCR in 'DEH' else rr(sbox(pan[0][0]-AA/2,pan[0][1]-AA/2,pan[0][0]+AA/2,pan[0][1]+AA/2),1.2),)
    if lay['knob']: shapes.append(af.translate(hexa(24.6,30),*lay['knob']) if 'kcase' in acc else Point(lay['knob']).buffer(12))
    f=lambda s:rr(unary_union([q.buffer(1,join_style=2) for q in s]).buffer(9).buffer(-4),0.1)
    mod=None
    if six:
        tl='tilt' in acc and 'bend' not in acc; shapes=[k['p'] for k in caps if not(tl and k['thumb'])]+[q for q in shapes if q not in base]
        f=lambda s:unary_union(s).buffer(14,quad_segs=10).buffer(-8.5,quad_segs=10).simplify(.06)
        if 'kcase' in acc and lay['knob']:      # crisp hexagon round the knob
            kx=af.translate(rr(hexa(35.5,30),1.8),*lay['knob']); g0=f; f=lambda s:g0([q for q in s if not q.equals(shapes[-1])]).union(kx).buffer(3).buffer(-3).simplify(.04)
        if tl:
            fold=3*P[1]+KH/2+.5; mod=(fold,f([k['p'] for k in caps if k['thumb']]).intersection(sbox(-200,fold,300,300)))
    if 'bend' in acc:      # one sheet: wide fillets where the thumb block leaves the body
        if 'strip' in acc and side=='R': shapes.insert(0,sbox(min(k[0]-k[2]/2 for k in ks[:4])-25+5.5,-KH/2,20,3*P[1]+KH/2))      # room for the controller board: 25 mm from the 6 key to the case edge
        def fair(g):
            cl=lambda g,r:g.buffer(r,quad_segs=int(r)).buffer(-r,quad_segs=int(r))
            m=1 if side=='R' else -1; big=300
            th=cl(unary_union([k['p'] for k in caps if k['thumb']]).buffer(5.5,quad_segs=12),70)          # thumb end without scallops
            if (THS,THP)!=(10.05,None):      # smaller thumb keys: the two sides of the case stay where the screen, lights and boards need them
                m=1 if side=='R' else -1; p0=2*SLANT+P[0]-KW; e=ks[3][0]+m*(P[0]/2-1.5*p0)-m*(SLANT+5.5); yk=ks[24 if side=='R' else 24][1]
                th=cl(th.union(sbox(min(e,e+m*12),yk-8,max(e,e+m*12),yk+3)),28)
            xo=ks[20][0]; outb=sbox(xo,-big,big,big) if side=='R' else sbox(-big,-big,xo,big)
            parts=[g,th,cl(g.intersection(outb),110)]                                                     # outer edge without the row steps
            if 'strout' in acc: parts.append(unary_union([k['p'].buffer(5.5,quad_segs=12) for k in caps[20:24]]).convex_hull)      # outer edge as one straight line
            if side=='R': parts.append(cl(unary_union([g,th]).intersection(sbox(-big,-big,ks[3][0]-4,big)),95))   # inner edge: one long curve from the number row to the thumb keys
            if side=='L' and SCR in 'BCE': parts.append(cl(unary_union([g,th]).intersection(sbox(ks[3][0]+4,-big,big,big)),95))
            if SCR in 'FGH':      # one straight inner edge down to the thumb keys
                xe=th.bounds[2] if side=='L' else th.bounds[0]; yv=ks[27 if side=='L' else 24][1]; top=ks[0][1]-KH/2-5.5-(gy if side=='L' else 0)
                if SCR in 'FH' or side=='L': parts.append(sbox(min(xe,0),top,max(xe,0),yv))
                else: parts.append(unary_union([sbox(ks[0][0]-KW/2-5.5,top,0,0),sbox(ks[3][0]-KW/2-5.5,40,10,ks[3][1]+KH/2),th.intersection(sbox(-big,-big,ks[24][0],yv+4))]).convex_hull)
            h=cl(unary_union(parts),28)
            return max(getattr(h,'geoms',[h]),key=lambda q:q.area).buffer(-6,quad_segs=16).buffer(6,quad_segs=16)
        g1=f; f=lambda s:fair(g1(s)).simplify(.04)
        if acc&{'kflat','kpoint'} and lay['knob']:      # hexagon round the knob that ends at its side flats, running into the case
            kx,ky=lay['knob']; t3=math.sqrt(3); low=ky+14; g2=f
            if 'kflat' in acc: a=17.0; w=a/t3; bump=Polygon([(kx-w,ky-a),(kx+w,ky-a),(kx+w+(low-ky+a)/t3,low),(kx-w-(low-ky+a)/t3,low)])
            else: a=16.5; bump=Polygon([(kx,ky-2*a/t3),(kx+a,ky-a/t3),(kx+a,low),(kx-a,low),(kx-a,ky-a/t3)])
            f=lambda s:g2(s[:-1]).union(rr(bump,3)).buffer(9,quad_segs=16).buffer(-9,quad_segs=16).simplify(.03)
    if 'equal' in acc: shapes=shapes+[k['p'] for k in caps]
    if 'edge' in acc:      # the case follows the zigzag at an even margin
        shapes=[k['p'].buffer(1) for k in caps]+[q for q in shapes if q not in base]
        f=lambda s:unary_union([unary_union(s).buffer(1.2).buffer(-1.2)]).buffer(5,quad_segs=8).buffer(3).buffer(-3).simplify(.02)
    ps=[k['p'] for k in caps]; info['min gap']=round(min(a.distance(b) for n,a in enumerate(ps) for b in ps[:n]),2)
    sq=lambda k:af.translate(af.rotate(sbox(-6.4,-6.4,6.4,6.4),k['rot'],origin=(0,0)),k['x'],k['y'])
    info['switch margin']=round(min(k['p'].exterior.distance(sq(k)) if k['p'].geom_type=='Polygon' and k['p'].contains(sq(k)) else 9 if not k['hex'] and not 'edge' in acc and not six else -1 for k in caps if k['p'].distance(Point(spot))>6.6),2)
    if lay['knob']: info['knob gap']=round(min(q.distance(Point(lay['knob']).buffer(10.5)) for q in ps),2)
    if scr: info['screen gap']=round(min(q.distance(sbox(scr[0]-19.6,scr[1]-31.4,scr[0]+19.6,scr[1]+31.4)) for q in ps),2)
    if pan:
        info['glass to caps']=round(min(q.distance(pan[1]) for q in ps),2)
        if lay['knob']: info['glass to knob']=round(pan[1].distance(Point(lay['knob']).buffer(10.5)),2)
        if light: info['glass to light']=round(pan[1].distance(af.translate(hexa(6),*light)),2)
        info['glass to case edge']=round(f(shapes).exterior.distance(pan[1]),2)
        if mod: info['glass to thumb block']=round(mod[1].distance(pan[1]),2)
    cb_=f(shapes).bounds; info['case w x d']=(round(cb_[2]-cb_[0],1),round(cb_[3]-cb_[1],1))
    out_=dict(pan=pan,caps=caps,case=f(shapes),spot=spot,scr=scr,knob=lay['knob'],mod=mod,thumbcase=unary_union(base[24:]).convex_hull.buffer(6) if c.get('hinge') and not mod else None,info=info,hole=hole,light=light)
    if os.environ.get('BKS') and side=='R':      # Backspace with a true hexagon point outwards; the case outline stays as it is
        for k in caps:
            if k['lab']=='Bksp' and not k['thumb']: k['p']=rr(af.translate(af.scale(half('left'),-1,1,origin=(0,0)),k['x'],k['y']),1.0)
    return out_
if __name__=='__main__' and sys.argv[1]=='info':
    for con in 'ABC':
        for s in 'LR': print(con,s,plan(s,con,sys.argv[2] if len(sys.argv)>2 else 'hesc+hclick+hstick')['info'])
    sys.exit()
if __name__=='__main__':
    con,acc,view,q,smp=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]),int(sys.argv[5])
    import bpy
    from mathutils import Vector,Matrix
    S=.01
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
    def lin(h): 
        v=[int(h[i:i+2],16)/255 for i in(1,3,5)]; return [c/12.92 if c<=.04045 else((c+.055)/1.055)**2.4 for c in v]
    def mat(n,col,r=.6,e=0):
        m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*lin(col),1);b.inputs['Roughness'].default_value=r;return m
    M=dict(case=mat('case','#B9B4A8',.7),cap=mat('cap','#EFECE4',.6),mod=mat('mod','#EFECE4',.6),ink=mat('ink','#1E1F1D',.55),pine=mat('pine','#2F5D4A',.6),leg=mat('leg','#55564F',.8),pap=mat('pap','#F3F0E8',.8),lcd=mat('lcd','#C9CFC8',.35),desk=mat('desk','#A9A294',.75),well=mat('well','#3A3A37',.9))
    M.update(clay=mat('clay','#B5653F',.6),oak=mat('oak','#C9A877',.6),frost=mat('frost','#B4CCD8',.6))
    g=bpy.data.materials.new('glow');g.use_nodes=True;b=g.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*lin('#D6B43E'),1);b.inputs['Emission Color'].default_value=(*lin('#E8A200'),1);b.inputs['Emission Strength'].default_value=.75;M['glow']=g
    def prism(poly,z0,z1,m,bev=0,taper=0):
        import mathutils
        polys=[poly] if poly.geom_type=='Polygon' else list(poly.geoms); obs=[]
        for p in polys:
            pts=list(p.exterior.simplify(.02).coords)[:-1]
            if Polygon(pts).exterior.is_ccw: pts=pts[::-1]     # y flips, so this makes it ccw in Blender
            n=len(pts); top=p.buffer(-taper) if taper else p
            v=[(x*S,-y*S,z0*S) for x,y in pts]+[(x*S,-y*S,z1*S) for x,y in pts]
            fs=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
            me=bpy.data.meshes.new('p');me.from_pydata(v,[],fs);me.validate();o=bpy.data.objects.new('p',me);sc.collection.objects.link(o);me.materials.append(m)
            if bev:
                b=o.modifiers.new('b','BEVEL');b.width=bev*S;b.segments=4;b.limit_method='ANGLE';b.angle_limit=math.radians(50)
            obs.append(o)
        return obs
    fnt=bpy.data.fonts.load('/mnt/project-files/branding/sen-fonts-2.3/sen-line/SenLine-Medium.ttf')
    def text(s,x,y,z,size,m,rot=0):
        c=bpy.data.curves.new('t','FONT');c.body=s;c.font=fnt;c.size=size*S;c.align_x='CENTER';c.align_y='CENTER';c.materials.append(m)
        o=bpy.data.objects.new('t',c);o.location=(x*S,-y*S,z*S);o.rotation_euler=(0,0,-math.radians(rot));sc.collection.objects.link(o);return o
    def turn(obs,M4):
        for o in obs: bpy.context.view_layer.update(); o.matrix_world=M4@o.matrix_world
    RB=30.0      # mm, bend radius of the case's top surface
    def bend(obs,y0,L,R,top):
        import bmesh
        bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
        new=[bpy.data.meshes.new_from_object(o.evaluated_get(dg)) for o in obs]
        for o,me in zip(obs,new):
            o.modifiers.clear(); bm=bmesh.new(); bm.from_mesh(me)
            for i in range(17):
                bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,-(y0+L*i/16)*S,0),plane_no=(0,1,0),dist=1e-7)
            for v in bm.verts:
                t=-v.co.y/S-y0; h=v.co.z/S-top
                if t<=0:
                    if not TH: v.co.z=max(0,v.co.z)
                    continue
                f=min(t,L)/R; e=max(0,t-L)
                if TH:      # true sheet bend: every depth turns about the same centre
                    v.co.y=-(y0+(R+h)*math.sin(f)+e*math.cos(f))*S; v.co.z=(top-R+(R+h)*math.cos(f)-e*math.sin(f))*S; continue
                v.co.y=-(y0+R*math.sin(f)+e*math.cos(f))*S; v.co.z=max(0,(top+h-R*(1-math.cos(f))-e*math.sin(f))*S)     # side walls stay upright
            bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bm.to_mesh(me); bm.free(); o.data=me
    RV=float(os.environ.get('RV','4.2' if os.environ.get('FORM','block')=='block' else '2.7'))
    TOP=14.3+(((4.7 if TILT==12 else 6.8)-(.8 if 'near' in acc else 0)) if 'fullhex' in acc else 5.5 if 'tilt' in acc and 'row' not in acc else 0); CT=TOP+RV
    FORM=os.environ.get('FORM','block'); TH=0 if FORM=='block' else float(os.environ.get('TH','13.6'))
    if FORM=='block': TOP=21.4; CT=TOP+RV
    if FORM=='base': TOP=TH+float(os.environ.get('FOOT','11.4')); CT=TOP+RV
    if FORM=='off': TOP=TH+float(os.environ.get('FOOT','11.4'))+22; CT=TOP+RV
    if FORM=='stand': TOP+=float(os.environ.get('UP','45')); CT=TOP+RV
    if FORM in('mag','magoff','fold','shut','pos1','tent','bare') : TOP=20.3; CT=TOP+RV
    pl={s:plan(s,con,acc) for s in 'LR'}
    full=lambda p:unary_union([p['case'],p['mod'][1]]) if p['mod'] else p['case']
    lb,rb=full(pl['L']).bounds,full(pl['R']).bounds
    off={'L':-17-lb[2],'R':17-rb[0]}; cy=(min(lb[1],rb[1])+max(lb[3],rb[3]))/2
    A=set(acc.split('+')); focus={}; side=view.startswith('side') or view in('under','corner','footc','ringc','innerc')
    HALF={}; REST=[]
    for s in 'LR':
        before=set(bpy.data.objects)
        if (side or view=='join') and s=='L': continue
        p=pl[s]; T=lambda g:af.translate(g,off[s],-cy); tg=[]; allcaps=p['caps']
        if p['mod']: p=dict(p,case=max(getattr(p['case'].difference(p['mod'][1]),'geoms',[p['case'].difference(p['mod'][1])]),key=lambda g:g.area))
        mainc=[c for c in allcaps if not(p['mod'] and c['thumb'])]
        body=p['case'].difference(unary_union([c['p'].buffer(1.0) for c in mainc]+[p['hole'].buffer(.5)]).buffer(.8).buffer(-.8))
        if 'six' not in A: prism(T(p['case']),0,TOP-1.2,M['case'],2)
        # raised rim round the keys, so caps sit in a shallow well
        ring=body if body.geom_type=='Polygon' else max(body.geoms,key=lambda g:g.area)
        outer=Polygon(ring.exterior)
        import bmesh
        sheet=[]; rimo=prism(T(Polygon(p['case'].exterior) if 'six' in A else outer),TOP-TH if TH else -30 if 'bend' in A else 0 if 'six' in A else TOP-3,TOP,M['case'],1.2)[0]
        well=unary_union([c['p'].buffer(1.0,join_style=1) for c in mainc]+[p['hole']]).buffer(1).buffer(-1)
        if 'kring' in A and p['knob']:
            ch=prism(T(af.translate(rr(hexa(25,30),.8),*p['knob'])),TOP-1.8,TOP+5,M['well'])[0]; b=rimo.modifiers.new('k','BOOLEAN');b.object=ch;b.operation='DIFFERENCE';b.solver='EXACT';ch.hide_render=True
        for g in ([well] if well.geom_type=='Polygon' else well.geoms):
            cut=prism(T(Polygon(g.exterior)),TOP-1.8,TOP+5,M['well'])[0]; b=rimo.modifiers.new('c','BOOLEAN');b.object=cut;b.operation='DIFFERENCE';b.solver='EXACT';cut.hide_render=True
            sheet+=prism(T(Polygon(g.exterior)),TOP-2,TOP-1.2 if 'six' in A else TOP-1.7,M['case' if 'six' in A else 'well'])
        sheet.append(rimo)
        if p['pan']:
            wp=T(p['pan'][2]); cut=prism(wp,TOP-.9,TOP+5,M['case'])[0]; b=rimo.modifiers.new('c','BOOLEAN');b.object=cut;b.operation='DIFFERENCE';b.solver='EXACT';cut.hide_render=True
            prism(wp.buffer(.3),TOP-1.2,TOP-.85,M['lcd']); x,y=p['pan'][0][0]+off[s],p['pan'][0][1]-cy; hx=SCR in 'DE'
            pts=list(wp.buffer(.3).exterior.coords)[:-1]; ar=AA+.6
            me=bpy.data.meshes.new('lcd'); me.from_pydata([(a*S,-b*S,(TOP-.84)*S) for a,b in pts],[],[tuple(range(len(pts)))[::-1]]); uv=me.uv_layers.new()
            for lp in me.loops: a,b=pts[lp.vertex_index]; uv.data[lp.index].uv=((a-x)/AA+.5,.5-(b-y)/AA)
            ob=bpy.data.objects.new('lcd',me); sc.collection.objects.link(ob)
            mt=bpy.data.materials.new('px'); mt.use_nodes=True; nt=mt.node_tree; bs=nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value=.4
            im=nt.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(os.path.abspath(os.environ.get('ART','sq1')+'.png')); im.extension='EXTEND'; mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'
            mx.inputs[6].default_value=(*lin('#26282A'),1); mx.inputs[7].default_value=(*lin('#C9CFC8'),1); nt.links.new(im.outputs['Color'],mx.inputs[0]); nt.links.new(mx.outputs[2],bs.inputs['Base Color']); me.materials.append(mt)
        if p['mod']:      # the thumb block: same section as the case, tilted about the top edge of its keys
            fold,mp=p['mod']; th=[c for c in allcaps if c['thumb']]
            b0=prism(T(mp),-25,TOP,M['case'],1.2)[0]; w=unary_union([c['p'].buffer(1.0,join_style=1) for c in th]).buffer(1).buffer(-1)
            cut=prism(T(w),TOP-1.8,TOP+5,M['well'])[0]; b=b0.modifiers.new('c','BOOLEAN');b.object=cut;b.operation='DIFFERENCE';b.solver='EXACT';cut.hide_render=True
            tg+=[b0,cut]+prism(T(w),TOP-2,TOP-1.2,M['case'])
            tp=min(c['p'].bounds[1] for c in th)
        for c in p['caps']:
            nm=c['lab']; LAY=os.environ.get('LAY','')
            hue='pine' if nm=='Esc' or (c['hex'] and not LAY) else 'cap'
            if LAY and nm=='L click': hue='clay'
            if 'thumbs' in LAY and c['thumb'] and nm!='L click': hue='frost'
            if 'outer' in LAY and not c['thumb'] and nm in('Tab','Ctrl','Shift','-',"'",'Bksp'): hue='oak'
            if 'layer' in LAY and nm in('Lower','Raise'): hue='frost'
            if 'rc' in LAY and nm=='R click': hue='oak'
            CC=dict(q.split(':') for q in os.environ.get('CC','').split(',') if q)      # colour study: group:#hex
            if CC:
                grp=[g for g,ks in dict(lower=['Lower'],raise_=['Raise'],click=['L click'],altwin=['Bksp','Mute'] if c['thumb'] else [],shift=['Shift'],ctrl=['Ctrl'],edge=['Esc','Tab','Ctrl','Shift','Bksp','-',"'"] if not c['thumb'] else [],mark=['3','8'],bk=['Bksp'] if not c['thumb'] else [],num=list('1234567890'),wasd=list('WASD'),arrow=['S']).items() if nm in ks and g.strip('_') in CC]; grp=grp[0].strip('_') if grp else 'cap'
                hx=CC[grp]; hue='cc'+hx
                if hue not in M: M[hue]=mat(hue,hx,.62)
            col=M[hue]
            obs=prism(T(c['p']),TOP-.8,CT,col,.55)
            x,y=c['x']+off[s],c['y']-cy
            lx,ly=x,y
            ink=M['pap'] if hue=='pine' else M['ink'] if hue!='cap' else M['leg']; lab=c['lab']
            if nm in 'FJ' and not c['thumb']:      # how the home keys feel: line, notch in the inner edge, or a fold
                focus['home'+nm]=(x,-y); HM=os.environ.get('HOME_','line'); inn=1 if nm=='F' else -1
                if HM=='line': obs+=prism(af.translate(rr(sbox(-2.5,-.6,2.5,.6),.59),x,y+5.6),CT-.2,CT+.5,col,.3)
                if HM=='notch':      # an open hexagon corner, 0.8 mm deep in the top only
                    e=max(abs(c['p'].bounds[0]-c['x']),abs(c['p'].bounds[2]-c['x'])); d=2.8; h=d*math.sqrt(3)
                    v=Polygon([(e-d,0),(e+2,-h-2*math.sqrt(3)),(e+2,h+2*math.sqrt(3))]); v=rr(v,.6)
                    ck=prism(af.translate(af.scale(v,inn,1,origin=(0,0)),x,y),CT-.8,CT+3,col)[0]; ck.hide_render=True
                    b=obs[0].modifiers.new('n','BOOLEAN'); b.object=ck; b.operation='DIFFERENCE'; b.solver='EXACT'; tg_=ck; NCK=globals().setdefault('NCK',[]); NCK.append(ck)
                    b=obs[0].modifiers.new('nb','BEVEL'); b.width=.22*S; b.segments=3; b.limit_method='ANGLE'; b.angle_limit=math.radians(50)
                if HM=='fold':       # the front third rises like a creased sheet, echoing the bend in the case
                    pc=T(c['p']).buffer(.015); y1=pc.bounds[3]; yc=y+2.2; g=pc.intersection(sbox(x-15,yc,x+15,y1+1)); qq=list(g.exterior.simplify(.01).coords)[:-1]
                    if Polygon(qq).exterior.is_ccw: qq=qq[::-1]
                    n=len(qq); zt=lambda yy: CT+.8*(yy-yc)/(y1-yc)
                    me=bpy.data.meshes.new('f'); me.from_pydata([(a_*S,-b_*S,(TOP-.8)*S) for a_,b_ in qq]+[(a_*S,-b_*S,zt(b_)*S) for a_,b_ in qq],[],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)]); me.validate()
                    o=bpy.data.objects.new('f',me); sc.collection.objects.link(o); me.materials.append(col); b=o.modifiers.new('b','BEVEL'); b.width=.4*S; b.segments=4; b.limit_method='ANGLE'; b.angle_limit=math.radians(50); obs.append(o)
            if os.environ.get('LBL'):      # reference picture: every key named, thumb keys too; second function underneath
                nw=dict(Lower='Arrows',Raise='F keys',Mute='Win',Bksp='Alt').get(nm,nm) if c['thumb'] else nm; nw={'L click':'Click','R click':'R click','Bksp':'Bksp'}.get(nw,nw)
                sub={'1':'F1','2':'F2','3':'F3','4':'F4','5':'F5','6':'F6','7':'F7','8':'F8','9':'F9','0':'F10','W':'up','A':'left','S':'down','D':'right','Ctrl':'tap: Caps'}.get(nm,'')
                obs.append(text(nw,lx,ly-(1.6 if sub else 0),CT+.04,4.2 if len(nw)>1 else 6.2,M['ink']))
                if sub: obs.append(text(sub,lx,ly+(3.3 if nm in 'WASD' else 3.8),CT+.04,3.7 if nm!='Ctrl' else 3.0,M['ink']))
            elif not(LAY and c['thumb']) and not os.environ.get('BLANK'): obs.append(text(lab,lx,ly,CT+.03,3.7 if len(lab)>1 else 5.6,ink,c['rot']))
            if c['thumb'] and not p['mod'] and 'bend' not in A and not CON[con].get('hinge'):
                a=math.radians(-c['rot']); ax=Vector((math.cos(a),math.sin(a),0)); o=Vector((x*S,-y*S,CT*S))
                turn(obs,Matrix.Translation(o)@Matrix.Rotation(math.radians(7),4,ax)@Matrix.Translation(-o))
            if c['thumb']: tg+=obs
            if lab=='Esc': focus['esc']=(x,-y)
            if lab=='Bksp' and s=='R': focus['bksp']=(x,-y)
            if lab in('L click','Click'): focus['click']=(x,-y)
        if FORM in('mag','magoff','fold','shut','pos1','tent','bare') or os.environ.get('MARK'):
            zb=TOP-TH; oc=max((c for c in p['caps'] if not c['thumb'] and c['y']>2.5*P[1]),key=lambda c:(1 if s=='R' else -1)*c['x'])
            fx,fy=oc['x']+off[s],oc['y']-cy+(-3 if s=='R' else 3); focus['foot'+s]=(fx,-fy,zb)
            box_=lambda a,b,c,d:sbox(fx+a,fy+b,fx+c,fy+d)
            sg=1 if s=='R' else -1
            kn_=bool(os.environ.get('KN','dialhex')); A1=(oc['x']+off[s]-3*sg,(47 if s=='R' and not kn_ else 56)-cy); A2=((-15.7 if s=='R' else -3.5)+off[s],(-7.0 if s=='R' and kn_ else -3.5)-cy)
            REC=os.environ.get('REC')
            def ramp(cx,cy_,dx,dy,w,a,b,dep):      # wedge cut: full depth at a, zero at b, along (dx,dy)
                nx,ny=-dy,dx; P_=lambda t,v,z:((cx+dx*t+nx*v)*S,-(cy_+dy*t+ny*v)*S,z*S)
                vs_=[P_(0,-w/2,zb-1),P_(0,w/2,zb-1),P_(b+1,w/2,zb-1),P_(b+1,-w/2,zb-1),P_(0,-w/2,zb+dep),P_(0,w/2,zb+dep),P_(a,w/2,zb+dep),P_(a,-w/2,zb+dep),P_(b+1,w/2,zb-dep/(b-a)),P_(b+1,-w/2,zb-dep/(b-a))]
                fs_=[(0,1,2,3),(4,5,6,7),(6,7,9,8),(0,1,5,4),(2,3,9,8),(1,2,8,6,5),(0,3,9,7,4)]
                me=bpy.data.meshes.new('w'); me.from_pydata(vs_,[],fs_); o=bpy.data.objects.new('w',me); sc.collection.objects.link(o); me.materials.append(M['case']); import bmesh as bm_; b_=bm_.new(); b_.from_mesh(me); bm_.ops.recalc_face_normals(b_,faces=b_.faces); b_.to_mesh(me); b_.free(); o.hide_render=True; return o
            if REC and FORM in('pos1','tent','bare'):
                fx,fy=A1 if FORM=='pos1' else A2; focus['foot'+s]=(fx,-fy,zb); rcc=(p['spot'][0]+off[s]-(5 if s=='L' else 0),p['spot'][1]-cy); focus['ring'+s+'x']=(rcc[0],-rcc[1])
                CUTS=[prism(rr(sbox(A1[0]-7.2,A1[1]-5.7,A1[0]+7.2,A1[1]+5.7),1.1),zb-3,zb+.4,M['case'])[0],ramp(A1[0],A1[1],0,-1,14.4,5,11.5,.4),
                      prism(rr(sbox(A2[0]-3.2,A2[1]-7.2,A2[0]+3.2,A2[1]+7.2),1.1),zb-3,zb+.4,M['case'])[0],ramp(A2[0],A2[1],sg,0,14.4,2.5,9,.4)]
                for ck in CUTS: ck.hide_render=True
                if FORM!='bare': prism(rr(box_(-7,-5.5,7,5.5) if FORM=='pos1' else box_(-3,-7,3,7),1),zb-14,zb+.35,M['leg'],.4)
            elif FORM in('pos1','tent','bare'):
                CUTS=[]
                for q9 in(A1,A2):
                    ck=prism(Point(q9).buffer(3.2,quad_segs=16),zb-3,zb+.25,M['well'])[0]; ck.hide_render=True; CUTS.append(ck)
                    prism(Point(q9).buffer(3.1,quad_segs=16),zb+.1,zb+1,M['leg'])
                fx,fy=A1 if FORM=='pos1' else A2; focus['foot'+s]=(fx,-fy,zb)
                prism(rr(box_(-7,-5.8,7,5.8) if FORM=='pos1' else box_(-3.2,-7,3.2,7),1),zb-14,zb,M['leg'],.4)
            elif FORM in('fold','shut'):
                ck=prism(rr(box_(-8.6,-6,8.6,5.4),.8).union(Point(fx,fy-6).buffer(4.5)),zb-3,zb+2.5,M['well'])[0]; ck.hide_render=True; CUTS=[ck]
                pad=prism(rr(box_(-8,-5,8,4.8),.6),zb+.05,zb+2.3,M['leg'],.4) if FORM=='shut' else prism(box_(-8,2.4,8,4.6),zb-9,zb+2,M['leg'],.4)
                FEET_=pad
            else:
                ck=prism(Point(fx,fy).buffer(3.2,quad_segs=16),zb-3,zb+.25,M['well'])[0]; ck.hide_render=True; CUTS=[ck]
                dz=-16 if FORM=='magoff' else 0
                FEET_=(prism(Point(fx,fy).buffer(3.1,quad_segs=16),zb+.1,zb+1,M['leg'])+prism(Point(fx,fy).buffer(7,quad_segs=24),zb-9+dz,zb+dz,M['leg'],.5)+prism(Point(fx,fy).buffer(3.1,quad_segs=16),zb+dz-.1,zb+dz+.2,M['lcd']))
            cring=prism(T(Point(0,0)).buffer(.01),0,.1,M['well']); [bpy.data.objects.remove(o) for o in cring]
            rcc=(p['spot'][0]+off[s]-(5 if s=='L' else 0),p['spot'][1]-cy)
            rg=prism(Point(rcc).buffer(28,quad_segs=32).difference(Point(rcc).buffer(23,quad_segs=32)).buffer(0),zb-3,zb+.4,M['well']) if 0 else []
            if REC:
                rk=prism(Point(rcc).buffer(28.3,quad_segs=48),zb-3,zb+.6,M['case'])[0]; rk.hide_render=True; CUTS+=[rk,ramp(rcc[0],rcc[1],sg,0,56.6,20,42,.6)]
            else: rk=prism(Point(rcc).buffer(28.3,quad_segs=32),zb-3,zb+.6,M['well'])[0]; rk.hide_render=True; CUTS.append(rk)
            pl_=[] if REC else prism(Point(rcc).buffer(28,quad_segs=32),zb+.15,zb+1,M['leg'])+prism(Point(rcc).buffer(22.5,quad_segs=32),zb+.05,zb+.5,M['case'])
            for ck in CUTS:
                b=rimo.modifiers.new('u','BOOLEAN'); b.object=ck; b.operation='DIFFERENCE'; b.solver='EXACT'
        if 'bend' in A:
            yc=3*P[1]+KH/2+1.6-cy; th=math.radians(TILT); y0=yc-RB*math.tan(th/2); L=RB*th
            bend(sheet,y0,L,RB,TOP)
            o=Vector((0,-yc*S,TOP*S)); turn(tg,Matrix.Translation(o)@Matrix.Rotation(th,4,'X')@Matrix.Translation(-o))
        if p['mod']:
            o=Vector((0,-(tp-cy)*S,CT*S)); turn(tg,Matrix.Translation(o)@Matrix.Rotation(math.radians(TILT),4,'X')@Matrix.Translation(-o))
        if p['thumbcase']:
            tc=[c for c in p['caps'] if c['thumb']]
            tg+=prism(T(p['thumbcase'].buffer(-1)),TOP-9,TOP-.6,M['case'],1.2)
            a=math.radians(-tc[0]['rot']); ax=Vector((math.cos(a),math.sin(a),0))
            m=tc[1]; o=Vector(((m['x']+off[s])*S,-(m['y']-cy)*S,TOP*S))+Vector((math.sin(a),-math.cos(a),0))*(-9*S)
            turn(tg,Matrix.Translation(Vector((0,0,1.5*S)))@Matrix.Translation(o)@Matrix.Rotation(math.radians(-16),4,ax)@Matrix.Translation(-o))
        rc=(p['spot'][0]+off[s]-(5 if s=='L' else 0),p['spot'][1]-cy); focus['ring'+s]=rc
        HALF[s]=(before,sheet,rimo)
        if FORM in('base','off'):      # removable foot that sits on the ring: the body's outline without the thumb end, set back 9 mm
            b_=T(p['case']).intersection(sbox(-300,-300,300,3*P[1]+KH/2-cy+1)).buffer(-14).buffer(6,quad_segs=12); b_=max(getattr(b_,'geoms',[b_]),key=lambda g:g.area)
            if os.environ.get('OFF') is None: (prism(b_,0,TOP-TH+.2,M['leg'],1) if FORM=='base' else prism(b_,0,float(os.environ.get('FOOT','11.4')),M['leg'],1))
        if FORM=='stand':
            prism(Point(rc).buffer(29,quad_segs=24),TOP-TH-7,TOP-TH,M['leg'],1); prism(Point(rc).buffer(7,quad_segs=16),4,TOP-TH-6,M['leg']); prism(Point(rc).buffer(38,quad_segs=24),0,5,M['leg'],1.2)
        sx,sy=p['spot'][0]+off[s],p['spot'][1]-cy
        if s=='R': focus['stick']=(sx,-sy)
        prism(Point(sx,sy).buffer(2),TOP-2,CT-1,M['ink']); prism(Point(sx,sy).buffer(3.6,quad_segs=16),CT-1.8,CT+.9,M['ink'],1)
        if p['scr']:
            x,y=p['scr'][0]+off[s],p['scr'][1]-cy
            prism(rr(sbox(x-19.6,y-31.4,x+19.6,y+31.4),2),TOP-.5,TOP+.4,M['ink'],.3); prism(sbox(x-17.65,y-29.4,x+17.65,y+29.4),TOP,TOP+.45,M['lcd'])
            text('10:42',x,y-14,TOP+.5,10,M['ink']); text('Standup',x,y+3,TOP+.5,5.2,M['ink']); text('in 18 min',x,y+10,TOP+.5,5.2,M['ink'])
        if p['light']:
            x,y=p['light'][0]+off[s],p['light'][1]-cy; focus['light']=(x,-y+5)
            cells=[(x+dx,y+dy) for dx,dy in [(0,0)]+[(8*math.cos(math.radians(60*i+TURN)),8*math.sin(math.radians(60*i+TURN))) for i in range(6)]]; N_=int(os.environ.get('NL','1'))
            for qq in ([] if 'lit' not in A else cells[:1] if N_==1 else cells): prism(af.translate(rr(hexa(6.2,TURN),.4),*qq),TOP-.5,TOP+.03,M['glow'])
            focus['cells']=(p['pan'][0][0]*.5+p['light'][0]*.5+off[s]-4,-((p['pan'][0][1]+p['light'][1])/2-cy)); CELLS=[list(af.translate(rr(hexa(6.2,TURN),.4),*qq).exterior.coords) for qq in cells]
        KN=os.environ.get('KN','dialhex')
        if KN and s=='R':      # concept: control in the inner strip beside H and N
            kx,ky=[float(v) for v in os.environ.get('KP','-9.8,56.8').split(',')]; kx+=off[s]; ky-=cy; KT=CT+float(os.environ.get('KH','2.7')); focus['newk']=(kx,-ky)
            def hole(sh,dep=3):
                ch=prism(sh,TOP-dep,TOP+5,M['well'])[0]; b=rimo.modifiers.new('k','BOOLEAN'); b.object=ch; b.operation='DIFFERENCE'; b.solver='EXACT'; ch.hide_render=True
            if KN in('dial','dialhex'):
                R0=float(os.environ.get('KR','8.75')); sh=Point(kx,ky).buffer(R0,quad_segs=40) if KN=='dial' else af.translate(rr(hexa(2*R0,0),1.2),kx,ky)
                ch=prism(Point(kx,ky).buffer(float(os.environ.get('KW_','10.2')),quad_segs=48),TOP-.6,TOP+5,M['case'])[0]; b=rimo.modifiers.new('k','BOOLEAN'); b.object=ch; b.operation='DIFFERENCE'; b.solver='EXACT'; ch.hide_render=True      # shallow well so the push click clears the case
                prism(Point(kx,ky).buffer(4),TOP-1.1,TOP+.7,M['well'],0); prism(sh,TOP+.6,KT,M['ink'],.7)
            if KN=='roller':
                rw,rl,wr=4.5,0,float(os.environ.get('WR','7')); zc=KT-wr; hl=math.sqrt(max(1,wr*wr-(TOP-zc)**2))+1.0
                hole(rr(sbox(kx-rw-.8,ky-hl,kx+rw+.8,ky+hl),1.2),6)
                bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=wr*S,depth=2*rw*S,location=(kx*S,-ky*S,zc*S),rotation=(0,math.pi/2,0)); o=bpy.context.object; o.data.materials.append(M['ink']); bv=o.modifiers.new('b','BEVEL'); bv.width=.8*S; bv.segments=3
                for i in range(20):
                    a=2*math.pi*i/20; bpy.ops.mesh.primitive_cube_add(size=1,location=(kx*S,(-ky+wr*math.cos(a))*S,(zc+wr*math.sin(a))*S),rotation=(a,0,0)); g=bpy.context.object; g.scale=(1.7*rw*S,.5*S,.7*S); g.hide_render=True
                    b=o.modifiers.new('g','BOOLEAN'); b.object=g; b.operation='DIFFERENCE'; b.solver='EXACT'
            if KN=='pads':
                for dy in (-8.6,8.6): hole(af.translate(rr(hexa(16,0),1.0),kx,ky+dy),.4)
        if p['knob']:
            focus['bksp']=next((c['x']+off[s]-6,-(c['y']-cy)) for c in p['caps'] if c['lab']=='Bksp' and not c['thumb'])
            x,y=p['knob'][0]+off[s],p['knob'][1]-cy; focus['knob']=(x,-y)
            kn=af.translate(rr(hexa(18,30+24),1.2),x,y) if 'knob' in A else Point(x,y).buffer(10.5,quad_segs=24)
            prism(kn,TOP+(-1.2 if 'kring' in A else .6),TOP+9,M['ink'],.8)
    for s_ in 'LR':
        p=pl[s_]; c=p['pan'][0] if p['pan'] else p['scr']
        if c: focus['screen']=(c[0]+off[s_],-(c[1]-cy)-(24 if SCR in 'BCE' else -14 if SCR in 'FGH' else 0))
    bpy.context.view_layer.update()
    vs=[o.matrix_world@v.co for o in sc.objects if o.type=='MESH' and not o.hide_render for v in o.data.vertices]; print('ZMIN mm',round(min(v.z for v in vs)*100,2),'ZMAX',round(max(v.z for v in vs)*100,2),'TOP',TOP,'CT',CT)
    CUTD=float(os.environ.get('CUTD','.5'))
    seen=set()
    for s in ([k for k in HALF] if FORM in('thin','mag','magoff','fold','shut','pos1','tent','bare') else []):
        rimo=HALF[s][2]; bpy.context.view_layer.update()
        nxt=[k for k in HALF if k!=s and k>s]; mine=[o for o in sc.objects if o not in seen and o.type!='CAMERA' and (not nxt or (o.matrix_world@Vector(o.bound_box[0])).x<0)]; seen|=set(mine)
        import numpy as np
        V=np.array([tuple(rimo.matrix_world@v.co) for v in rimo.data.vertices]); zz=(TOP-TH)*S; bot=V[V[:,2]<zz+1e-5]; flat=bot[abs(bot[:,2]-zz)<1e-5]
        sg=1 if s=='R' else -1; PL={}
        def plane(u,n):
            d=(bot[:,:2]-u)@n; dr=zz-bot[:,2]; m=(dr>1e-4)&(d>.05); k=(dr[m]/d[m]).max(); N=Vector((k*n[0],k*n[1],1)).normalized(); return Vector((u[0],u[1],zz)),N,math.degrees(math.atan(k))
        PL['pos1']=plane(np.array([0,flat[:,1].max()]),np.array([0.,-1.]))
        hc=list(MultiPoint([tuple(q) for q in flat[:,:2]]).convex_hull.simplify(1e-4).exterior.coords); xm=flat[:,0].mean()
        e=max(((a,b) for a,b in zip(hc,hc[1:]) if sg*((a[0]+b[0])/2-xm)>.4 and abs(a[1]-b[1])>abs(a[0]-b[0])),key=lambda e:math.dist(*e))
        n=np.array([e[1][1]-e[0][1],-(e[1][0]-e[0][0])]); n/=np.linalg.norm(n); n=-n if n[0]*sg>0 else n
        PL['tent']=plane(np.array(e[0]),n); print(s,{k:round(v[2],2) for k,v in PL.items()})
        cutters=[]
        for k_ in ('pos1','tent'):
            pt,N,_=PL[k_]; ck=prism(sbox(-400,-400,400,400),-30,0,M['case'])[0]; ck.hide_render=True; seen.add(ck)
            ck.matrix_world=Matrix.Translation(pt+N*CUTD*S)@Vector((0,0,1)).rotation_difference(N).to_matrix().to_4x4(); cutters.append(ck)
        pt,N,_=PL['tent' if FORM in('tent','bare') else 'pos1']; Q_=N.rotation_difference(Vector((0,0,1))).to_matrix().to_4x4()
        R_=Matrix.Translation((pt.x,pt.y,-CUTD*S))@Q_@Matrix.Translation(-pt); mine=mine+cutters
        for o in mine:
            if o.parent is None: o.matrix_world=R_@o.matrix_world
        bpy.context.view_layer.update()
        if 'foot'+s in focus:
            f=focus['foot'+s]; q_=R_@Vector((f[0]*S,f[1]*S,f[2]*S)); print(s,'underside height at foot',round(q_.z*100,2))
        act=cutters[1 if FORM in('tent','bare') else 0]
        for o in mine:
            if o.type=='MESH' and o.data.materials and o.data.materials[0]==M['leg'] and FORM!='magoff' and not o.hide_render:
                b=o.modifiers.new('f','BOOLEAN'); b.object=act; b.operation='DIFFERENCE'; b.solver='EXACT'
        for ck in cutters:
            b=rimo.modifiers.new('f','BOOLEAN'); b.object=ck; b.operation='DIFFERENCE'; b.solver='EXACT'
        bpy.context.view_layer.update()
        ev=rimo.evaluated_get(bpy.context.evaluated_depsgraph_get()); me_=ev.to_mesh(); W_=[rimo.matrix_world@v.co for v in me_.vertices]
        for ck,nm in zip(cutters,('pos1','tent')):
            Mi=ck.matrix_world.inverted(); on=[Mi@v for v in W_]; on=[(v.x*100,v.y*100) for v in on if abs(v.z)<3e-5]; c_=sum(p_[0] for p_ in on)/max(1,len(on))
            from shapely.geometry import LineString
            big=MultiPoint(on).convex_hull; 
            grp=[]; pts_=set(on)
            while pts_:
                q0=[pts_.pop()]; k=0
                while k<len(q0):
                    nb=[p_ for p_ in pts_ if math.dist(p_,q0[k])<(9 if nm=='pos1' else 9)]; [pts_.discard(p_) for p_ in nb]; q0+=nb; k+=1
                grp.append(q0)
            faces=[[tuple((Mi@(rimo.matrix_world@me_.vertices[i_].co))[:2]) for i_ in f.vertices] for f in me_.polygons if all(abs((Mi@(rimo.matrix_world@me_.vertices[i_].co)).z)<3e-5 for i_ in f.vertices)]
            U=unary_union([Polygon([(x*100,y*100) for x,y in f]).buffer(.01) for f in faces if len(f)>2])
            for gg in getattr(U,'geoms',[U]):
                if gg.area<3: continue
                bb=gg.bounds; print(s,nm,'flat w x d',round(bb[2]-bb[0],1),round(bb[3]-bb[1],1))
                hs=gg.buffer(-.7); hs=max(getattr(hs,'geoms',[hs]),key=lambda q:q.area)
                if hs.area>1:
                    st=prism(af.scale(Polygon(hs.exterior),1,-1,origin=(0,0)),-.35,.01,M['well'],0); seen|=set(st)
                    for o in st: o.matrix_world=ck.matrix_world@o.matrix_world
    if view not in('under','footc','ringc','innerc'): bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,-.0035 if FORM in('thin','mag','magoff','fold','shut','pos1','tent','bare') else 0)); bpy.context.object.data.materials.append(M['desk'])
    def area(loc,size,p,col):
        d=bpy.data.lights.new('a','AREA');d.energy=p;d.size=size;d.color=col;o=bpy.data.objects.new('a',d);o.location=loc;o.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o)
    area((-3.5,3.2,4.2),1.6,170,(1,.97,.92)); area((4,-1.5,4),4,60,(.88,.94,1))
    W=bpy.data.worlds.new('W');sc.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(1,.98,.95,1);W.node_tree.nodes['Background'].inputs[1].default_value=.55
    cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;cam.sensor_fit='HORIZONTAL'
    if view=='full': mx=((lb[0]+off['L'])+(rb[2]+off['R']))/2*S;t=(mx,.02,.1);d=Vector((0,-3.4,8.2));cam.lens=82;X,Y=1800,820
    elif view=='join':
        f=focus['click']; t=Vector(((f[0]-32)*S,(f[1]+8)*S,.16)); d=Vector((-4.4,-3.6,3.4)); cam.lens=190; X,Y=1600,900
    elif view in('kclose','klow','bclose','homeF','homeJ'):
        f=focus.get('newk') or focus['knob']; sc.camera=co
        if view[:4]=='home':
            f=focus[view]; q0=Vector((f[0]*S,f[1]*S,.2)); k_=1 if view=='homeJ' else -1
            for o_ in sc.objects:
                if o_.type=='LIGHT': o_.data.energy*=.45
            d_=bpy.data.lights.new('low','AREA'); d_.energy=22; d_.size=.35; d_.color=(1,.96,.9); lo_=bpy.data.objects.new('low',d_); lo_.location=q0+Vector((.5*k_,2.6,.75)); lo_.rotation_euler=(q0-lo_.location).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(lo_)
            f=focus[view]; t=Vector((f[0]*S,(f[1]-1)*S,.18)); d=Vector((-2.2 if view=='homeJ' else 2.2,-4.0,2.7)); cam.lens=520; X,Y=1300,900
        elif view=='bclose': f=focus['bksp']; t=Vector(((f[0]-6)*S,(f[1]-9)*S,.18)); d=Vector((1.3,-3.6,4.2)); cam.lens=190; X,Y=1300,900
        elif view=='kclose': t=Vector(((f[0]+14)*S,(f[1]+0)*S,.18)); d=Vector((-1.6,-4.2,4.0)); cam.lens=150; X,Y=1300,900
        else: xr=(lb[0]+off['L'])*S; t=Vector(((off['R']+36)*S,0,.17)); d=Vector((-3.2,-9,1.7)); cam.lens=150; X,Y=1700,560
    elif view=='sideelev':      # true side elevation of the right half, seen from its inner edge
        t=Vector((0,0,.42)); d=Vector((-9,0,0)); cam.type='ORTHO'; cam.ortho_scale=1.9; X,Y=1900,1000
    elif view=='under':
        f=focus['footR']; sc.camera=co; t=Vector((.92,-.03,.06)); d=Vector((2.0,-3.0,-5.6)); cam.lens=108; X,Y=1500,1150; area((3,-3,-5),3,150 if not os.environ.get('REC') else 45,(1,.98,.95)); os.environ.get('REC') and area((-6,3,-1.0),.5,230,(1,.98,.95))
    elif view=='frontelev':
        t=Vector((((lb[0]+off['L'])+(rb[2]+off['R']))/2*S,0,.25)); d=Vector((0,-9,0)); cam.type='ORTHO'; cam.ortho_scale=3.6; X,Y=1900,420
    elif view=='frontlow':
        t=Vector((((lb[0]+off['L'])+(rb[2]+off['R']))/2*S,-.05,.1)); d=Vector((0,-8,2.0)); cam.lens=84; X,Y=1900,640
    elif view in('ringc','innerc'):
        W.node_tree.nodes['Background'].inputs[1].default_value=.42
        f=focus['ringRx'] if view=='ringc' else focus['footR']; t=Vector(((f[0]+(9 if view=='ringc' else 6))*S,f[1]*S,.05)); d=Vector((2.0,-3.0,-5.6)); cam.lens=190 if view=='ringc' else 330; X,Y=1200,800; area((3,-3,-5),3,40,(1,.98,.95)); area((-6,3,-1.0),.5,260,(1,.98,.95))
    elif view=='footc':
        f=focus['footR']; t=Vector(((f[0]-8)*S,(f[1]+2)*S,.05)); d=Vector((2.6,-4.4,-3.6)); cam.lens=250; X,Y=1200,800; area((3,-3,-5),3,150,(1,.98,.95))
    elif view=='corner':
        f=focus['footR']; t=Vector(((f[0]-34)*S,(f[1]+8)*S,.10)); d=Vector((3.6,-5.6,.7)); cam.lens=165; X,Y=1500,700
    elif view=='sidelow':
        f=focus['click']; t=Vector(((f[0]+14)*S,(f[1]+22)*S,(TOP-9)*S)); d=Vector((-4.6,-5.2,.85)); cam.lens=100; X,Y=1600,800
    elif side:
        f=focus['click']; t=Vector(((f[0]-14)*S,(f[1]+16)*S,.13)); d=Vector((-6,-1.6,1.15) if view=='side' else (-4.2,-5.2,2.6)); cam.lens=128; X,Y=1600,900
    else:
        f=focus[view];t=(f[0]*S,f[1]*S,.14);d=Vector((0,-3.2,4.6));cam.lens={'stick':200,'light':190,'screen':88,'cells':128}.get(view,165);X,Y=1000,750
    co.location=Vector(t)+d;co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    r=sc.render;r.resolution_x=int(X*q);r.resolution_y=int(Y*q);r.engine='CYCLES';sc.cycles.samples=smp;sc.cycles.use_denoising=True;sc.cycles.max_bounces=5
    sc.view_settings.view_transform='AgX';sc.view_settings.exposure=.45;sc.view_settings.look='AgX - Medium High Contrast';r.image_settings.file_format='JPEG';r.image_settings.quality=88
    if os.environ.get('LITBOX'): r.use_border=True;r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=.40,.49,.24,.37   # only the light
    if os.environ.get('REC') and side and view!='sideelev':
        from bpy_extras.object_utils import world_to_camera_view as wc2; bpy.context.view_layer.update()
        ox,oy=off['R'],-cy; pp=dict(ringc=(pl['R']['spot'][0]+ox,pl['R']['spot'][1]-cy),rampend=(pl['R']['spot'][0]+42+ox,pl['R']['spot'][1]-cy),edge=(116+ox,28.6-cy),a1=(104.2+ox,47-cy),a1e=(104.2+ox,35.5-cy),a2=(-15.7+ox,-3.5-cy),a2e=(-6.7+ox,-3.5-cy))
        print('PT spot',pl['R']['spot'],pl['L']['spot'])
        for k_,(x_,y_) in pp.items():
            v_=wc2(sc,co,R_@Vector((x_*S,-y_*S,(TOP-TH)*S))); print('PT',view,FORM,k_,round(v_.x*X),round((1-v_.y)*Y))
    r.filepath=f'/home/user/hexw/out/{os.environ["OUT"]}.jpg'
    if view=='cells':
        import json; from bpy_extras.object_utils import world_to_camera_view as wc; bpy.context.view_layer.update()
        json.dump([[[round(1000*v.x,1),round(750*(1-v.y),1)] for v in (wc(sc,co,Vector((a*S,-b*S,TOP*S))) for a,b in c)] for c in CELLS],open('out/cells.json','w'))
    bpy.ops.render.render(write_still=True)
