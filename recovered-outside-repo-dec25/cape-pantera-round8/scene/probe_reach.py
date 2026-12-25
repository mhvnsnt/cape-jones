#!/usr/bin/env python3
"""Measure Pantera strike reach (leftmost alpha px rel. to figure centre in the
550px toon canvas) per clip/time, so scene spacing puts the striking limb ON
Jones at the contact frame. Also crimson leg-twist window scan."""
import os,sys,time,json
import numpy as np
ROOT=os.path.expanduser('~/workspace/cape-pantera-round8/scene')
sys.path.insert(0,ROOT)
from render3d import Model,decimate,render_figure,toon
PAN={
 'classic':'/home/hatch/workspace/cape-pantera-round7/pantera/out/classic_V5_king_skeleton.glb',
 'crimson_rage':'/home/hatch/workspace/cape-pantera-round7/pantera/out/crimson_rage_V5_king_skeleton.glb'}
YAW=-65.0
def measure(fig):
 a=np.asarray(fig)[...,3]>40
 ys,xs=np.nonzero(a)
 left=xs.min(); rows=np.nonzero(a[:,left:left+6].any(axis=1))[0]
 return dict(left_rel=int(left-275),right_rel=int(xs.max()-275),top=int(ys.min()),
             bottom=int(ys.max()),left_y=[int(rows.min()),int(rows.max())],
             width=int(xs.max()-xs.min()))
if __name__=='__main__':
 t0=time.time()
 classic=decimate(Model(PAN['classic']))
 print('load classic',round(time.time()-t0,1),'s clips:',sorted(classic.clips)[:40] if hasattr(classic,'clips') else '?')
 out={}
 for clip,tmax in [('neutral',1.2),('t3_light',1.0),('t3_medium',1.04),('t3_heavy',0.79),('t3_block',1.0),('win_a',2.1),('intro_b',2.2)]:
  rows=[]
  for i in range(13):
   t=tmax*i/12
   m=measure(toon(render_figure(classic,clip,t,YAW),'classic'))
   rows.append((round(t,2),m['left_rel'],m['left_y'],m['width']))
  out[clip]=rows
  print(clip,rows,flush=True)
 crim=decimate(Model(PAN['crimson_rage']))
 for clip,tmax in [('t3_medium',1.04),('t3_light',1.0),('neutral',1.2),('intro_b',2.2),('win_a',2.1)]:
  rows=[]
  for i in range(9):
   t=tmax*i/8
   m=measure(toon(render_figure(crim,clip,t,YAW),'crimson_rage'))
   rows.append((round(t,2),m['left_rel'],m['left_y'],m['width'],m['bottom']))
  print('crimson',clip,rows,flush=True)
 print('total',round(time.time()-t0,1),'s')
