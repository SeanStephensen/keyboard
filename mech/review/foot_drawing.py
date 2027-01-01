"""One-page desk foot drawing (sizes, pieces, template, steps, parts). Run: python3 foot_drawing.py"""
import sys,os,math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ['LIM_PITCH']='19'
import model, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP, Rectangle, Circle
A,B,C,D=model.foot_section(); info=model.foot_solids(0,0,0.35)['info']
fig=plt.figure(figsize=(11,8.5)); fig.suptitle('Lim desk foot: parts, sizes and how to make it (one per half)',fontsize=14,x=0.03,ha='left')
ink='#222'; blue='#3e6f8e'; rub='#444'
ax=fig.add_axes([0.03,0.42,0.36,0.48]); ax.set_aspect('equal'); ax.axis('off'); ax.set_title('Section, lying (outer front spot)',fontsize=10,loc='left')
sec=[(u,-v) for u,v in (A,B,C,D)]
ax.add_patch(MP(sec,closed=True,fc='#e9e6df',ec=ink,lw=1.2))
ax.add_patch(Rectangle((B[0]/2-3.275,-1.7),6.55,1.7,fc='white',ec=blue,lw=1)); ax.annotate('pocket 6.55 × 1.7 deep for the 6.35 × 1.59 magnet',(B[0]/2,-0.9),(B[0]/2,3.0),ha='center',fontsize=7.5,color=blue,arrowprops=dict(arrowstyle='-',color=blue,lw=.6))
ax.add_patch(Rectangle((0,-D[1]/2-2.6),1.8,5.2,fc='white',ec=blue,lw=1)); ax.annotate('pocket 5.2 × 1.6 deep\nfor the 5 × 1.5 magnet',(0.9,-D[1]/2-2.0),(-5.5,-9.5),fontsize=7.5,color=blue,arrowprops=dict(arrowstyle='-',color=blue,lw=.6))
for f,(r0,r1) in zip(model.foot_pieces(),((2.0,1.6),(0.8,1.6))):
    p,e,L,n=f['p'],f['e'],f['L'],f['n']; dep=model.RUB_T-model.RUB_PROUD
    P=lambda s,t:(p[0]+e[0]*s+n[0]*t,-(p[1]+e[1]*s+n[1]*t))
    ax.add_patch(MP([P(r0,-0.2),P(L-r1,-0.2),P(L-r1,dep),P(r0,dep)],closed=True,fc=rub,ec=rub))
ax.annotate('',(0,1.2),(B[0],1.2),arrowprops=dict(arrowstyle='<->',lw=.8)); ax.text(B[0]/2,1.5,f'{B[0]:.1f} (wide magnet face, against the case)',ha='center',fontsize=8)
ax.annotate('',(-1.2,0),(-1.2,-D[1]),arrowprops=dict(arrowstyle='<->',lw=.8)); ax.text(-1.6,-D[1]/2,f'{D[1]:.1f}\nnarrow\nface',ha='right',va='center',fontsize=8)
ax.annotate('',(B[0]+1.4,0),(B[0]+1.4,-6.6),arrowprops=dict(arrowstyle='<->',lw=.8)); ax.text(B[0]+1.8,-3.3,'6.6 lying\n(centre, with\nrubber)',fontsize=8,va='center')
ax.text(B[0]/2,-D[1]-1.4,'desk faces slope 5°; rubber 1.59 thick,\n0.2 proud of a printed rim',ha='center',fontsize=8)
ax.text(B[0]/2,-D[1]-3.6,'Standing (inner back spot, narrow face up): 11.9 high',ha='center',fontsize=8)
ax.set_xlim(-6,19); ax.set_ylim(-12,4)
ax2=fig.add_axes([0.42,0.55,0.26,0.33]); ax2.set_aspect('equal'); ax2.axis('off'); ax2.set_title('Rubber pieces (one of each per foot)',fontsize=10,loc='left')
pcs=info['pieces']
ax2.add_patch(Rectangle((0,5),pcs[0][0],pcs[0][1],fc=rub)); ax2.text(pcs[0][0]/2,5+pcs[0][1]+0.8,f'{pcs[0][0]} × {pcs[0][1]} mm, long face',ha='center',fontsize=8)
ax2.add_patch(Rectangle((0,0),pcs[1][0],pcs[1][1],fc=rub)); ax2.text(pcs[1][0]/2,-1.6,f'{pcs[1][0]} × {pcs[1][1]} mm, short face',ha='center',fontsize=8)
ax2.set_xlim(-2,16); ax2.set_ylim(-3,15)
ax3=fig.add_axes([0.70,0.55,0.27,0.33]); ax3.set_aspect('equal'); ax3.axis('off'); ax3.set_title('Printed cutting template, 1.2 mm',fontsize=10,loc='left')
ax3.add_patch(Rectangle((0,0),30,20,fc='#e9e6df',ec=ink)); ax3.add_patch(Rectangle((3,9),pcs[0][0],pcs[0][1],fc='white',ec=ink)); ax3.add_patch(Rectangle((3,3),pcs[1][0],pcs[1][1],fc='white',ec=ink))
ax3.text(17.5,12,'lay on the rubber,\ncut along the\nwindow edges',fontsize=7.5,va='center'); ax3.set_xlim(-1,31); ax3.set_ylim(-1,21)
t=fig.add_axes([0.42,0.05,0.55,0.46]); t.axis('off')
steps=['Print the foot in PETG, wide magnet face down on the bed, 0.2 mm layers. Print the cutting template.',
 'Glue the 4 case magnets first (two spots per half), all with the same pole facing out.',
 'Let a foot magnet snap onto the outer front spot and mark its outside face: that face goes into the foot.',
 'Lightly sand each pocket, one drop of super glue or 5-minute epoxy,\n    press the disc in flush, hold 30 s. One disc at a time.',
 'Cut the rubber with a fresh knife along the template windows, 2 pieces per foot.',
 'Wipe the rubber pockets with alcohol, peel the backing, press each piece in. The rim hides the edges.',
 'Check the foot snaps to both spots on both halves and neither half rocks.']
t.text(0,1,'Steps',fontsize=11,va='top',weight='bold'); y=0.92
for i,s in enumerate(steps): t.text(0,y,f'{i+1}. {s}',fontsize=8.5,va='top',wrap=True); y-=0.085
t.text(0,0.28,'Parts (ordering is on hold)',fontsize=11,va='top',weight='bold')
parts=['Printed foot, PETG, about 1 g each (MECH008)','Magnet, wide face: Radial Magnets 9146, 6.35 × 1.59 N52, DigiKey.ca 469-9146-ND','Magnet, narrow face: 5 × 1.5 mm N52 disc, part still to pick','Rubber: Rubber-Cal 33-P007-062, 1/16 in adhesive-backed black, 6 × 6 in (US; Canadian source to confirm)','Super glue or 5-minute epoxy, fine sandpaper, craft knife, alcohol wipe']
y=0.2
for p in parts: t.text(0,y,'• '+p,fontsize=8.5,va='top'); y-=0.05
fig.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'lim-desk-foot.png'),dpi=150); print('ok')
