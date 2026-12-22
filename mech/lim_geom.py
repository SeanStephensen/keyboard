"""Shared Lim key geometry (mm). Half-stagger rows, straight columns, no column stagger.
Coordinates are page-oriented (x right, y down), per half, origin at the inner number-row key."""
P=(18.0,17.0); KW,KH=17.4,16.4
# Row offsets going down: standard row stagger is 0.5, 0.25, 0.5 key; half of it is 0.25, 0.125, 0.25 key.
HALF_STAGGER=[0.0,0.25*P[0],0.375*P[0],0.625*P[0]]   # 0, 4.5, 6.75, 11.25 mm, cumulative
R=[['6','Y','H','N'],['7','U','J','M'],['8','I','K',','],['9','O','L','.'],['0','P',';','/'],['Bksp','-',"'",'Shift']]
L=[['5','T','G','B'],['4','R','F','V'],['3','E','D','C'],['2','W','S','X'],['1','Q','A','Z'],['Esc','Tab','Ctrl','Shift']]
WASD={'W':'↑','A':'←','S':'↓','D':'→'}
SP={'A':((0,2),(1,2),(0,3),(1,3)),'B':((1,2),(2,2),(1,3),(2,3)),'C':((1,1),(2,1),(1,2),(2,2)),'D':((0,1),(1,1),(0,2),(1,2))}
TP=[(-2.3, 26.6, -19.1), (17.1, 21.7, -9.6), (37.0, 20.0, 0.0), (56.9, 21.7, 9.6)]   # thumb keys on a 120 mm arc, 20 mm apart (no overlaps; checked with shapely, 0.5 mm min gap): outward offset, drop below bottom row, rotation
def layout(side,thumbs,mirrored=False,arrows=False,wasd=False,hinge=False):
    """Returns dict: keys [(x,y,w,h,rot,label,accent,sub)], spots {name:(x,y)}, knob (x,y) or None, shift (dx,dy)."""
    m=1 if side=='R' else -1
    d=1 if (side=='R' or not mirrored) else -1      # +1: lower rows move right on the page (familiar direction)
    s=[d*v for v in HALF_STAGGER]
    leg=R if side=='R' else L
    def kc(c,r): return (m*c*P[0]+s[r], r*P[1])
    keys=[]
    for c in range(6):
        for r in range(4):
            x,y=kc(c,r); lab=leg[c][r]
            sub=WASD.get(lab,'') if (wasd and side=='L') else ''
            keys.append((x,y,KW,KH,0,lab,False,sub))
    tp=[(-3, 26.0, -18), (17, 26.0, -18), (37, 26.0, -18), (57, 26.0, -18)] if hinge else TP
    for i,lab in enumerate(thumbs):
        dx,dy,rt=tp[i]
        if lab in('L click','Click'): dy-=3
        keys.append((m*dx+s[2],3*P[1]+dy,KW,KH,m*rt,lab,'lick' in lab,''))
    if arrows and side=='R':
        keys.append((4*P[0]+s[3],4*P[1]+1,KW,KH,0,'↑',False,''))
        for i,lab in enumerate(['←','↓','→']): keys.append(((3+i)*P[0]+s[3],5*P[1]+1,KW,KH,0,lab,False,''))
    spots={}
    for n,ks in SP.items():
        pts=[kc(c,r) for c,r in ks]; spots[n]=(sum(p[0] for p in pts)/4,sum(p[1] for p in pts)/4)
    knob=(2.5*P[0]+s[0], -KH/2-1.5-10.5) if side=='R' else None   # above the 8 and 9 keys
    jx,jy=kc(1,2); cx,cy=spots['C']
    return dict(keys=keys,spots=spots,knob=knob,shift=(cx-jx,cy-jy),stagger=s)
