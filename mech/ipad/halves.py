"""Writes halves-<pitch>.json: each layout half as an SVG fragment with its bounds (mm). Usage: LIM_PITCH=19 python3 halves.py"""
import json, os, sys, io, contextlib
here=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(here,'..','paper')); sys.path.insert(0,os.path.join(here,'..'))
import gen
from lim_geom import layout, PITCH
LT=gen.LT
SHEETS=[(1,'familiar stagger, two clicks',dict(),['Enter','Space','L click','R click']),
        (2,'left half mirrored, one click',dict(mirrored=True),['Enter','Space','Click'])]
out=[]
for num,title,kw,rth in SHEETS:
    for side,th in (('L',LT),('R',rth)):
        lay=layout(side,th,wasd=(side=='L'),**({'mirrored':kw.get('mirrored',False)} if side=='L' else {}))
        g,x0,x1=gen.half(side,lay)
        import re
        g=re.sub(r'<text[^>]*>(orange line|\(about|index finger)[^<]*</text>','',g)   # the page explains the orange line instead
        ys=[k[1] for k in lay['keys']]; y0=min(ys)-12; y1=max(ys)+13
        if lay['knob']: y0=min(y0,lay['knob'][1]-13)
        out.append(dict(pitch=PITCH,sheet=num,title=title,side=side,svg=g,x0=x0,x1=x1,y0=y0,y1=y1))
json.dump(out,open(os.path.join(here,f'halves-{PITCH}.json'),'w'))
