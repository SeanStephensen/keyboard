"""One-page desk foot drawing (sizes, rim, pieces, template, steps with pictures, parts). Run: python3 foot_drawing.py"""
import sys, os, math, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ['LIM_PITCH'] = '19'
import model, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP, Rectangle, Circle, FancyArrowPatch
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

A, B, C, D = model.foot_section(); F = model.foot_solids(0, 0, 0.35); info = F['info']
RIMS = ((2.7, 1.6), (model.RUB_RIM, 1.6)); DEP = model.RUB_T - model.RUB_PROUD; L_ = model.FOOT_L
NAR_V = 3.3; pcs = info['pieces']
ink, dimc, mag, rub, plast = '#222', '#555', '#4a7190', '#3a3a3a', '#e6e2d9'
fig = plt.figure(figsize=(17, 11))
fig.text(0.02, 0.965, 'Lim desk foot: sizes, parts and how to make it', fontsize=17, weight='bold')
fig.text(0.02, 0.94, 'One foot per half. All sizes in mm. Printed in PETG; the rubber sits in a pocket with a printed rim, so no cut edge shows.', fontsize=10.5)

def dim(ax, p, q, off, txt, side=1, fs=8.5, rot=None):
    """Dimension line from p to q, pushed 'off' along the normal, text in the middle."""
    p, q = np.array(p, float), np.array(q, float); d = q - p; n = np.array([-d[1], d[0]]) / np.linalg.norm(d) * side
    a, b = p + n*off, q + n*off
    for s, e in ((p, a), (q, b)): ax.plot(*zip(s + n*0.3*np.sign(off), e + n*0.4*np.sign(off)), color=dimc, lw=0.5)
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle='<->', mutation_scale=7, color=dimc, lw=0.7))
    m = (a + b)/2 + n*0.55*np.sign(off); ang = math.degrees(math.atan2(d[1], d[0])) if rot is None else rot
    if ang > 90: ang -= 180
    if ang < -90: ang += 180
    ax.text(*m, txt, fontsize=fs, ha='center', va='center', rotation=ang, color=ink, bbox=dict(fc='white', ec='none', pad=0.5))

def section(ax, flip=1, rubber=True, discs=True, pockets=True, fc=plast):
    """The foot cross-section in page coordinates (x = u, y = -v)."""
    S = lambda u, v: (u, -v*flip)
    ax.add_patch(MP([S(*p) for p in (A, B, C, D)], closed=True, fc=fc, ec=ink, lw=1.1))
    if pockets:
        ax.add_patch(Rectangle(S(B[0]/2 - 3.275, 1.7 if flip > 0 else 0), 6.55, 1.7, fc='white', ec=mag, lw=0.8))
        ax.add_patch(Rectangle(S(-0.0, NAR_V + 2.48 if flip > 0 else NAR_V - 2.48), 1.69, 4.96, fc='white', ec=mag, lw=0.8))
    if discs:
        ax.add_patch(Rectangle(S(B[0]/2 - 3.175, 1.59 if flip > 0 else 0), 6.35, 1.59, fc=mag, ec=mag))
        ax.add_patch(Rectangle(S(0, NAR_V + 2.38 if flip > 0 else NAR_V - 2.38), 1.59, 4.76, fc=mag, ec=mag))
    for f, (r0, r1) in zip(model.foot_pieces(), RIMS):
        p, e, L, n = f['p'], f['e'], f['L'], f['n']
        P = lambda s, t: S(p[0] + e[0]*s + n[0]*t, p[1] + e[1]*s + n[1]*t)
        ax.add_patch(MP([P(r0, 0), P(L - r1, 0), P(L - r1, DEP), P(r0, DEP)], closed=True, fc='white', ec=ink, lw=0.6))
        if rubber: ax.add_patch(MP([P(r0+0.1, -0.2), P(L-r1-0.1, -0.2), P(L-r1-0.1, DEP), P(r0+0.1, DEP)], closed=True, fc=rub, ec=rub))

# ---- 1. section with every size -------------------------------------------------------------------------------
ax = fig.add_axes([0.02, 0.47, 0.34, 0.44]); ax.set_aspect('equal'); ax.axis('off')
ax.set_title('1  Cross-section, as it lies at the outer front spot', fontsize=11, loc='left')
section(ax)
dim(ax, (0, 0), (B[0], 0), -1.6, f'{B[0]:.1f}  wide magnet face (against the case)', side=-1)
dim(ax, (0, 0), (0, -D[1]), 1.8, f'{D[1]:.1f}  narrow face', side=-1, rot=90)
dim(ax, (B[0]/2 - 3.275, 0), (B[0]/2 + 3.275, 0), 3.2, 'pocket 6.55, 1.7 deep', side=-1, fs=7.5)
dim(ax, (0, 0), (B[0]/2, 0), 4.9, '6.0 to magnet centre', side=-1, fs=7.5)
ax.annotate('pocket 4.96, 1.69 deep;\nmagnet centre 3.3 below\nthe wide face', (0.85, -NAR_V), (-9.2, -NAR_V + 2.2), fontsize=7.5, color=mag,
            arrowprops=dict(arrowstyle='-', color=mag, lw=0.6))
ax.annotate('', (B[0] + 2.6, 0), (B[0] + 2.6, -6.6), arrowprops=dict(arrowstyle='<->', color=dimc, lw=0.7))
ax.text(B[0] + 3.0, -3.3, '6.6 lift\nlying', fontsize=8, va='center')
ax.text(-9.2, -12.0, 'desk faces slope 5°\n(the case tilts 5°)', fontsize=7.5, va='center', color=dimc)
fl = model.foot_pieces()
ax.annotate('rubber, long face', (5.5, -6.95), (1.5, -10.6), fontsize=7.5, arrowprops=dict(arrowstyle='-', lw=0.6))
ax.annotate('rubber, short face\n(used standing)', (11.6, -4.0), (14.6, -11.0), fontsize=7.5, arrowprops=dict(arrowstyle='-', lw=0.6))
ax.annotate('rim 2.7: keeps 0.9 of\nplastic next to the magnet', (2.0, -6.6), (-9.2, -9.4), fontsize=7.5, arrowprops=dict(arrowstyle='-', lw=0.6))
ax.set_xlim(-10, 20); ax.set_ylim(-12.5, 6.5)

# ---- 2. rim detail ----------------------------------------------------------------------------------------------
ax = fig.add_axes([0.37, 0.70, 0.17, 0.21]); ax.set_aspect('equal'); ax.axis('off')
ax.set_title('2  Rim detail (5× scale)', fontsize=11, loc='left')
ax.add_patch(MP([(0, 0), (6, 0), (6, 3), (0, 3)], closed=True, fc=plast, ec='none'))
ax.add_patch(Rectangle((1.6, 0), 4.4, DEP, fc='white', ec=ink, lw=0.6)); ax.add_patch(Rectangle((1.7, -0.2), 4.3, model.RUB_T, fc=rub))
ax.plot([0, 1.6, 1.6], [0, 0, DEP], color=ink, lw=0.9); ax.plot([0, 6], [-0.2, -0.2], color=mag, lw=0.6, ls='--')
ax.text(0.0, -0.75, 'desk', fontsize=7.5, color=mag)
ax.annotate('', (-0.4, 0), (-0.4, DEP), arrowprops=dict(arrowstyle='<->', color=dimc, lw=0.6)); ax.text(-0.6, DEP/2, f'pocket\n{DEP:.2f} deep', ha='right', va='center', fontsize=7.5)
ax.annotate('', (6.4, -0.2), (6.4, 0), arrowprops=dict(arrowstyle='<->', color=dimc, lw=0.6)); ax.text(6.6, -0.35, '0.2 proud: only the\nrubber touches', fontsize=7.5, va='center')
ax.annotate('', (6.4, -0.2), (6.4, model.RUB_T - 0.2), arrowprops=dict(arrowstyle='<->', color=dimc, lw=0.6)); ax.text(6.6, 1.0, f'rubber {model.RUB_T}', fontsize=7.5, va='center')
ax.text(-3.4, 2.6, 'printed rim (hides the edge)', fontsize=7.5); ax.text(2.0, -0.85, '0.1 gap each side', fontsize=7)
ax.set_xlim(-3.5, 11); ax.set_ylim(-1.2, 3.2)

# ---- 3. desk faces seen straight on -----------------------------------------------------------------------------
ax = fig.add_axes([0.37, 0.43, 0.20, 0.25]); ax.set_aspect('equal'); ax.axis('off')
ax.set_title('3  The two desk faces, seen straight on', fontsize=11, loc='left')
y0 = 0
for f, (r0, r1), nm, (pl, pw) in zip(fl, RIMS, ('long face (lying)', 'short face (standing)'), pcs):
    W = f['L']; ax.add_patch(Rectangle((0, y0), L_, W, fc=plast, ec=ink, lw=0.9))
    ax.add_patch(Rectangle((model.RUB_RIM, y0 + r0), L_ - 2*model.RUB_RIM, W - r0 - r1, fc='white', ec=ink, lw=0.5))
    ax.add_patch(Rectangle((model.RUB_RIM + 0.1, y0 + r0 + 0.1), pl, pw, fc=rub))
    ax.text(L_ + 0.8, y0 + W/2, f'{nm}\nface {L_:.0f} × {W:.1f}\npocket {L_-2*model.RUB_RIM:.1f} × {W-r0-r1:.1f}\nrubber {pl} × {pw}\nrims {model.RUB_RIM} at the ends,\n{r0} and {r1} at the sides', fontsize=7.5, va='center')
    y0 += W + 3.2
dim(ax, (0, y0 - 3.2), (L_, y0 - 3.2), 1.2, f'{L_:.0f} long', side=1)
ax.set_xlim(-0.5, 27); ax.set_ylim(-1, y0 + 0.5)

# ---- 4. finished foot ---------------------------------------------------------------------------------------------
ax = fig.add_axes([0.60, 0.44, 0.38, 0.48], projection='3d'); ax.set_title('4  Finished foot (desk faces up, as you would see it in your hand)', fontsize=11, loc='left')
ld = np.array([0.4, -0.5, 0.75]); ld /= np.linalg.norm(ld)
def subdiv(T, m=0.45):
    """Split triangles on their longest edge until every edge is under m, so the painter's sort draws them right."""
    out = []
    while len(T):
        e = np.stack([np.linalg.norm(T[:, 1]-T[:, 0], axis=1), np.linalg.norm(T[:, 2]-T[:, 1], axis=1), np.linalg.norm(T[:, 0]-T[:, 2], axis=1)], 1)
        ok = e.max(1) < m; out.append(T[ok]); T = T[~ok]; e = e[~ok]
        if not len(T): break
        k = e.argmax(1); T = np.stack([np.roll(T[i], -k[i], axis=0) for i in range(len(T))])
        mid = (T[:, 0] + T[:, 1]) / 2
        T = np.concatenate([np.stack([T[:, 0], mid, T[:, 2]], 1), np.stack([mid, T[:, 1], T[:, 2]], 1)])
    return np.concatenate(out)
def mesh(shape, col, flipz=True):
    v, t = shape.tessellate(0.03); V = np.array([(p.X, p.Y, p.Z) for p in v])
    if flipz: V[:, 2] = -V[:, 2]; V[:, 1] = -V[:, 1]
    tris = subdiv(V[np.array(t)]); n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9
    sh = 0.55 + 0.45*np.clip(np.abs(n @ ld), 0, 1); base = np.array(matplotlib.colors.to_rgb(col))
    ALL.append((tris, np.clip(base[None]*sh[:, None], 0, 1)))
    return V
ALL = []
V = mesh(F['body'], '#eeeae2', False)
for r in F['rubber']: mesh(r, '#2b2b2b', False)
ax.add_collection3d(Poly3DCollection(np.concatenate([t_ for t_, _ in ALL]), facecolors=np.concatenate([c_ for _, c_ in ALL]), edgecolors=np.concatenate([c_ for _, c_ in ALL]), linewidths=0.3))
c = V.mean(0); span = 9
ax.set_xlim(c[0]-span, c[0]+span); ax.set_ylim(c[1]-span, c[1]+span); ax.set_zlim(c[2]-span, c[2]+span)
ax.set_box_aspect((1, 1, 1)); ax.view_init(elev=-32, azim=55); ax.axis('off')
fig.text(0.62, 0.455, 'Only black rubber meets the desk; a 0.8 to 2.7 mm printed rim frames each piece, so no cut edge is visible.', fontsize=8.5, color=dimc)

# ---- 5. template and pieces --------------------------------------------------------------------------------------
ax = fig.add_axes([0.02, 0.24, 0.22, 0.20]); ax.set_aspect('equal'); ax.axis('off')
ax.set_title('5  Printed cutting template (MECH009), 1.2 thick', fontsize=11, loc='left')
TW, TH = 34, 24; ax.add_patch(Rectangle((0, 0), TW, TH, fc=plast, ec=ink))
w1 = (4, 13); w2 = (4, 5)
ax.add_patch(Rectangle(w1, pcs[0][0], pcs[0][1], fc='white', ec=ink)); ax.add_patch(Rectangle(w2, pcs[1][0], pcs[1][1], fc='white', ec=ink))
ax.text(w1[0] + pcs[0][0]/2, w1[1] + pcs[0][1]/2, f'{pcs[0][0]} × {pcs[0][1]}', ha='center', va='center', fontsize=7.5)
ax.text(w2[0] + pcs[1][0]/2, w2[1] + pcs[1][1]/2, f'{pcs[1][0]} × {pcs[1][1]}', ha='center', va='center', fontsize=7)
ax.text(18.5, 13.5, 'windows are the\nexact piece size;\n4 from the left and\nbottom edges,\n1.7 apart', fontsize=7.5, va='center')
dim(ax, (0, 0), (TW, 0), -1.5, f'{TW}', side=1); dim(ax, (TW, 0), (TW, TH), -1.5, f'{TH}', side=1)
ax.set_xlim(-2, 38); ax.set_ylim(-4, 26)

# ---- 6. parts ----------------------------------------------------------------------------------------------------
t = fig.add_axes([0.26, 0.24, 0.72, 0.19]); t.axis('off')
t.text(0, 1, '6  Parts per keyboard (two feet). Ordering is on hold.', fontsize=11, va='top')
rows = [('2', 'Printed foot (MECH008)', 'PETG, about 1 g each, printed wide magnet face down, 0.2 mm layers, 100% infill'),
        ('1', 'Printed cutting template (MECH009)', 'PETG or PLA, 34 × 24 × 1.2'),
        ('2', 'Magnet, wide face: 6.35 × 1.59 (1/4 × 1/16 in) N52 disc', 'Radial Magnets 9146, DigiKey.ca 469-9146-ND (the same part as the case magnets)'),
        ('2', 'Magnet, narrow face: 4.76 × 1.59 (3/16 × 1/16 in) disc', 'K&J Magnetics D31 (N42, ships to Canada); or Radial Magnets 8189, DigiKey.ca 469-1059-ND (N35, none in stock today)'),
        ('1', 'Rubber: 1/16 in (1.59) adhesive-backed black neoprene, 50 to 70A', 'Rubber-Cal 33-P007-062, 6 × 6 in; any 1/16 in peel-and-stick neoprene sheet works. One sheet makes hundreds of pieces'),
        ('-', 'Shop supplies', 'Super glue (or 5-minute epoxy), 400 grit sandpaper, fresh craft knife, steel rule, alcohol wipe, calipers')]
y = 0.80
for q, n_, s in rows:
    t.text(0.0, y, q, fontsize=9, va='top'); t.text(0.02, y, n_, fontsize=9, va='top'); t.text(0.43, y, s, fontsize=8.5, va='top', color=dimc); y -= 0.13

# ---- 7. steps with pictures -------------------------------------------------------------------------------------
fig.text(0.02, 0.215, '7  How to make it', fontsize=11)
steps = ['Print the foot and template. Measure the rubber: if it is not 1.5 to 1.7 thick, the pocket depth changes.',
         'Glue the case magnets first (two spots per half), all with the same pole facing out.',
         'Let a foot magnet snap onto its case spot. Mark its top with a pen: the marked face goes into the foot.',
         'Sand the pocket lightly, add one drop of glue, press the disc in flush, marked face first. Hold 30 s. One disc at a time.',
         'Lay the template on the rubber (backing side down) and cut along the window edges with a fresh blade.',
         'Wipe the rubber pockets with alcohol, peel the backing, press each piece in with a fingertip for 10 s.',
         'Check: the foot snaps to both spots on both halves, and neither half rocks on the desk.']
W7 = 0.955/len(steps)
for i, s in enumerate(steps):
    ax = fig.add_axes([0.02 + i*W7, 0.075, W7 - 0.01, 0.13]); ax.set_aspect('equal'); ax.axis('off')
    if i == 0:
        section(ax, flip=-1, rubber=False, discs=False); ax.plot([-3, 15], [0, 0], color=ink, lw=2); ax.text(6, -1.6, 'bed', ha='center', fontsize=7)
        ax.set_xlim(-3, 15); ax.set_ylim(-3, 9)
    elif i == 1:
        ax.add_patch(Rectangle((-8, -2), 16, 2.3, fc=plast, ec=ink)); ax.add_patch(Rectangle((-3.2, -0.3), 6.35, 0.3, fc=mag))
        ax.text(0, 1.2, 'N', ha='center', fontsize=9, color=mag, weight='bold'); ax.text(0, -4, 'case floor, underside', ha='center', fontsize=7)
        ax.set_xlim(-9, 9); ax.set_ylim(-5, 4)
    elif i == 2:
        ax.add_patch(Rectangle((-8, -2), 16, 2.3, fc=plast, ec=ink)); ax.add_patch(Rectangle((-3.2, 0.3), 6.35, 1.59, fc=mag))
        ax.plot([3.5, 6.5], [2.1, 4.2], color='#a33', lw=2.2); ax.plot([-1, 1], [1.95, 1.95], color='#a33', lw=3)
        ax.text(0, -4, 'mark the top face', ha='center', fontsize=7); ax.set_xlim(-9, 9); ax.set_ylim(-5, 5)
    elif i == 3:
        section(ax, flip=-1, rubber=False, discs=False); ax.add_patch(Rectangle((B[0]/2 - 3.175, -4.2), 6.35, 1.59, fc=mag)); ax.plot([B[0]/2-1, B[0]/2+1], [-2.56, -2.56], color='#a33', lw=3)
        ax.annotate('', (B[0]/2, -0.2), (B[0]/2, -2.5), arrowprops=dict(arrowstyle='->', lw=1)); ax.set_xlim(-3, 15); ax.set_ylim(-6, 8)
    elif i == 4:
        ax.add_patch(Rectangle((-1, -1), 20, 13, fc=rub)); ax.add_patch(Rectangle((0, 0), 17, 11, fc=plast, ec=ink, alpha=0.9))
        ax.add_patch(Rectangle((2, 5.5), pcs[0][0], pcs[0][1]*0.6, fc=rub)); ax.add_patch(Rectangle((2, 1.5), pcs[1][0], pcs[1][1]*0.8, fc=rub))
        ax.plot([15.5, 18.5], [6, 10.5], color='#888', lw=2); ax.set_xlim(-2, 20); ax.set_ylim(-2, 13)
    elif i == 5:
        section(ax, rubber=False); f = fl[0]; p, e, L, n = f['p'], f['e'], f['L'], f['n']
        P = lambda s_, t_: (p[0] + e[0]*s_ + n[0]*t_, -(p[1] + e[1]*s_ + n[1]*t_) - 2.6)
        ax.add_patch(MP([P(2.8, -0.2), P(L - 1.7, -0.2), P(L - 1.7, DEP), P(2.8, DEP)], closed=True, fc=rub))
        ax.annotate('', (6, -7.2), (6, -9.0), arrowprops=dict(arrowstyle='->', lw=1)); ax.set_xlim(-3, 15); ax.set_ylim(-11, 3)
    else:
        ax.plot([-10, 24], [0, 0], color=ink, lw=1.5); ax.text(-9, -2.2, 'desk', fontsize=7)
        ax.add_patch(Rectangle((-8, 6.6), 30, 3.0, fc=plast, ec=ink)); ax.add_patch(Rectangle((2, 0.2), B[0], 6.4, fc='#eeeae2', ec=ink))
        ax.add_patch(Rectangle((2.2, 0), B[0] - 0.4, 0.2, fc=rub)); ax.text(7, 11, 'case', ha='center', fontsize=7)
        ax.set_xlim(-10, 24); ax.set_ylim(-3, 13)
    fig.text(0.02 + i*W7, 0.065, textwrap.fill(f'{i+1}. ' + s, 34), fontsize=7.6, va='top', ha='left')
fig.text(0.02, 0.006, 'Lim (K1) review model, desk foot MECH008. Sizes from the fit-checked 3D model; rubber and magnet sizes from the listings named above.', fontsize=8, color=dimc)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'lim-desk-foot.png')
fig.savefig(out, dpi=130); print('ok', out)
