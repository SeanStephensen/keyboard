"""Copied from the hexagon-accents work (2026-12-30) for its plan outlines: plan() gives every cap outline, the thumb block and the knob spot.
Lim concepts with hexagon accents, 3D top view. python3 scene.py A esc full 1.0 48
Geometry from mech/lim_geom.py. Heights and case shape are illustrative; only plan sizes are real."""
import sys,math,os
sys.path.insert(0,os.environ.get('LIM','/tmp/pl/mech'))
from lim_geom import layout,KW,KH,P
from shapely.geometry import Polygon,Point,box as sbox
from shapely.ops import unary_union
from shapely import affinity as af
LT=['Bksp','Lower','Mute','Raise']
CON={'A':dict(th=['Enter','Space','L click','R click']),
     'B':dict(th=['Enter','Space','Click'],mir=True),
     'C':dict(th=['Enter','Space','L click','R click'],hinge=True)}
def hexa(afl,rot=0):   # afl = across flats, points up at rot 0
    r=afl/math.sqrt(3); return Polygon([(r*math.sin(math.radians(60*i+rot)),-r*math.cos(math.radians(60*i+rot))) for i in range(6)])
TILT=float(os.environ.get('TILT','15')); TSHIFT=2.0   # thumb plane falls away from the bottom row; 2 mm extra gap so tilted caps clear the row above when pressed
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
    six='six' in acc; flat='flat' in acc or ('combo' in acc and side=='R')
    tri=acc&{'tri','diag','row','quad'}; shp={}
    if tri:      # three nesting thumb keys; the resting key sits right below the index finger's home key (J / F)
        m=1 if side=='R' else -1; g=P[0]-KW; p=2*SLANT+g; t3=math.sqrt(3)
        x0=ks[25][0]; tilt='tilt' in acc; y0=3*P[1]+KH/2+g+KW/2+(TSHIFT if tilt else 0)+(2*SLANT/math.sqrt(3)-KW/2-1.0 if 'fullhex' in acc else 0)      # flush under the bottom row
        full=hexa(2*SLANT) if 'diag' not in tri else hexa(2*SLANT,30)
        cut=full.union(sbox(-SLANT,-KW/2,SLANT,0)).intersection(sbox(-30,-KW/2,30,30)) if 'diag' not in tri else full.intersection(sbox(-30,-KW/2,30,30))
        if 'fullhex' in acc: cut=full
        if 'tri' in tri: pos=[(-p/2*m,p*t3/2,full),(0,0,cut),(p*m,0,cut)]                 # inner low, rest, outer
        elif 'quad' in tri: x0=ks[3][0]-p/2*m; pos=[(-p/2*m,p*t3/2,full),(0,0,cut),(p*m,0,cut),(p/2*m,p*t3/2,full)]   # top pair either side of B / N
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
            p=(rr(af.translate(q,x,y),1.0 if i in shp or (side,col,row) in C6 else 2) if q is not None else rr(base[i],2)).difference(hole)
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
        def fair(g):
            cl=lambda g,r:g.buffer(r,quad_segs=int(r)).buffer(-r,quad_segs=int(r))
            m=1 if side=='R' else -1; big=300
            th=cl(unary_union([k['p'] for k in caps if k['thumb']]).buffer(5.5,quad_segs=12),70)          # thumb end without scallops
            xo=ks[20][0]; outb=sbox(xo,-big,big,big) if side=='R' else sbox(-big,-big,xo,big)
            parts=[g,th,cl(g.intersection(outb),110)]                                                     # outer edge without the row steps
            if side=='R': parts.append(cl(unary_union([g,th]).intersection(sbox(-big,-big,ks[3][0]-4,big)),95))   # inner edge: one long curve from the number row to the thumb keys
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
    return dict(caps=caps,case=f(shapes),spot=spot,scr=scr,knob=lay['knob'],mod=mod,thumbcase=unary_union(base[24:]).convex_hull.buffer(6) if c.get('hinge') and not mod else None,info=info,hole=hole,light=light)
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
    fnt=bpy.data.fonts.load('/mnt/project-files/branding/sen-fonts-2.2/sen-line/SenLine-Medium.ttf')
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
                if t<=0: continue
                f=min(t,L)/R; e=max(0,t-L)
                v.co.y=-(y0+R*math.sin(f)+e*math.cos(f))*S; v.co.z=(top+h-R*(1-math.cos(f))-e*math.sin(f))*S     # side walls stay upright
            bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bm.to_mesh(me); bm.free(); o.data=me
    TOP=14.3+(6.5 if 'fullhex' in acc else 5.5 if 'tilt' in acc and 'row' not in acc else 0); CT=TOP+4.2
    pl={s:plan(s,con,acc) for s in 'LR'}
    full=lambda p:unary_union([p['case'],p['mod'][1]]) if p['mod'] else p['case']
    lb,rb=full(pl['L']).bounds,full(pl['R']).bounds
    off={'L':-17-lb[2],'R':17-rb[0]}; cy=(min(lb[1],rb[1])+max(lb[3],rb[3]))/2
    A=set(acc.split('+')); focus={}; side=view.startswith('side')
    for s in 'LR':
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
        sheet=[]; rimo=prism(T(Polygon(p['case'].exterior) if 'six' in A else outer),-30 if 'bend' in A else 0 if 'six' in A else TOP-3,TOP,M['case'],1.2)[0]
        well=unary_union([c['p'].buffer(1.0,join_style=1) for c in mainc]+[p['hole']]).buffer(1).buffer(-1)
        if 'kring' in A and p['knob']:
            ch=prism(T(af.translate(rr(hexa(25,30),.8),*p['knob'])),TOP-1.8,TOP+5,M['well'])[0]; b=rimo.modifiers.new('k','BOOLEAN');b.object=ch;b.operation='DIFFERENCE';b.solver='EXACT';ch.hide_render=True
        for g in ([well] if well.geom_type=='Polygon' else well.geoms):
            cut=prism(T(Polygon(g.exterior)),TOP-1.8,TOP+5,M['well'])[0]; b=rimo.modifiers.new('c','BOOLEAN');b.object=cut;b.operation='DIFFERENCE';b.solver='EXACT';cut.hide_render=True
            sheet+=prism(T(Polygon(g.exterior)),TOP-2,TOP-1.2 if 'six' in A else TOP-1.7,M['case' if 'six' in A else 'well'])
        sheet.append(rimo)
        if p['mod']:      # the thumb block: same section as the case, tilted about the top edge of its keys
            fold,mp=p['mod']; th=[c for c in allcaps if c['thumb']]
            b0=prism(T(mp),-25,TOP,M['case'],1.2)[0]; w=unary_union([c['p'].buffer(1.0,join_style=1) for c in th]).buffer(1).buffer(-1)
            cut=prism(T(w),TOP-1.8,TOP+5,M['well'])[0]; b=b0.modifiers.new('c','BOOLEAN');b.object=cut;b.operation='DIFFERENCE';b.solver='EXACT';cut.hide_render=True
            tg+=[b0,cut]+prism(T(w),TOP-2,TOP-1.2,M['case'])
            tp=min(c['p'].bounds[1] for c in th)
        for c in p['caps']:
            col=M['pine'] if c['hex'] else M['cap']
            obs=prism(T(c['p']),TOP-.8,CT,col,.55)
            x,y=c['x']+off[s],c['y']-cy
            lx,ly=x,y
            ink=M['pap'] if c['hex'] else M['leg']; lab=c['lab']
            obs.append(text(lab,lx,ly,CT+.03,3.7 if len(lab)>1 else 5.6,ink,c['rot']))
            if c['thumb'] and not p['mod'] and 'bend' not in A and not CON[con].get('hinge'):
                a=math.radians(-c['rot']); ax=Vector((math.cos(a),math.sin(a),0)); o=Vector((x*S,-y*S,CT*S))
                turn(obs,Matrix.Translation(o)@Matrix.Rotation(math.radians(7),4,ax)@Matrix.Translation(-o))
            if c['thumb']: tg+=obs
            if lab=='Esc': focus['esc']=(x,-y)
            if lab in('L click','Click'): focus['click']=(x,-y)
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
        sx,sy=p['spot'][0]+off[s],p['spot'][1]-cy
        if s=='R': focus['stick']=(sx,-sy)
        prism(Point(sx,sy).buffer(2),TOP-2,CT-1,M['ink']); prism(Point(sx,sy).buffer(3.6,quad_segs=16),CT-1.8,CT+.9,M['ink'],1)
        if p['scr']:
            x,y=p['scr'][0]+off[s],p['scr'][1]-cy
            prism(rr(sbox(x-19.6,y-31.4,x+19.6,y+31.4),2),TOP-.5,TOP+.4,M['ink'],.3); prism(sbox(x-17.65,y-29.4,x+17.65,y+29.4),TOP,TOP+.45,M['lcd'])
            text('10:42',x,y-14,TOP+.5,10,M['ink']); text('Standup',x,y+3,TOP+.5,5.2,M['ink']); text('in 18 min',x,y+10,TOP+.5,5.2,M['ink'])
        if p['light']:
            x,y=p['light'][0]+off[s],p['light'][1]-cy; focus['light']=(x,-y+5)
            if 'lit' in A: prism(af.translate(rr(hexa(6),.3),x,y),TOP-.5,TOP+.03,M['glow'])
        if p['knob']:
            focus['bksp']=next((c['x']+off[s]-6,-(c['y']-cy)) for c in p['caps'] if c['lab']=='Bksp' and not c['thumb'])
            x,y=p['knob'][0]+off[s],p['knob'][1]-cy; focus['knob']=(x,-y)
            kn=af.translate(rr(hexa(18,30+24),1.2),x,y) if 'knob' in A else Point(x,y).buffer(10.5,quad_segs=24)
            prism(kn,TOP+(-1.2 if 'kring' in A else .6),TOP+9,M['ink'],.8)
    me=bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(M['desk'])
    def area(loc,size,p,col):
        d=bpy.data.lights.new('a','AREA');d.energy=p;d.size=size;d.color=col;o=bpy.data.objects.new('a',d);o.location=loc;o.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o)
    area((-3.5,3.2,4.2),1.6,170,(1,.97,.92)); area((4,-1.5,4),4,60,(.88,.94,1))
    W=bpy.data.worlds.new('W');sc.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(1,.98,.95,1);W.node_tree.nodes['Background'].inputs[1].default_value=.55
    cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;cam.sensor_fit='HORIZONTAL'
    if view=='full': mx=((lb[0]+off['L'])+(rb[2]+off['R']))/2*S;t=(mx,.02,.1);d=Vector((0,-3.4,8.2));cam.lens=82;X,Y=1800,820
    elif view=='join':
        f=focus['click']; t=Vector(((f[0]-32)*S,(f[1]+8)*S,.16)); d=Vector((-4.4,-3.6,3.4)); cam.lens=190; X,Y=1600,900
    elif side:
        f=focus['click']; t=Vector(((f[0]-14)*S,(f[1]+16)*S,.13)); d=Vector((-6,-1.6,1.15) if view=='side' else (-4.2,-5.2,2.6)); cam.lens=128; X,Y=1600,900
    else:
        f=focus[view];t=(f[0]*S,f[1]*S,.14);d=Vector((0,-3.2,4.6));cam.lens={'stick':200,'light':190}.get(view,165);X,Y=1000,750
    co.location=Vector(t)+d;co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    r=sc.render;r.resolution_x=int(X*q);r.resolution_y=int(Y*q);r.engine='CYCLES';sc.cycles.samples=smp;sc.cycles.use_denoising=True;sc.cycles.max_bounces=5
    sc.view_settings.view_transform='AgX';sc.view_settings.exposure=.45;sc.view_settings.look='AgX - Medium High Contrast';r.image_settings.file_format='JPEG';r.image_settings.quality=88
    if os.environ.get('LITBOX'): r.use_border=True;r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=.40,.49,.24,.37   # only the light
    r.filepath=f'/home/user/hexw/out/{con}_{acc.replace("+","-")}_{view}.jpg';bpy.ops.render.render(write_still=True)
