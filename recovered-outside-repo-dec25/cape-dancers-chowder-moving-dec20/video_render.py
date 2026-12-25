import importlib.util, os, sys, math, shutil
import numpy as np
from PIL import Image
ROOT=os.path.expanduser('~/workspace/cape-dancers-chowder-dec20')
OUT=os.path.expanduser('~/workspace/cape-dancers-chowder-moving-dec20/proof')
sys.path.insert(0,os.path.expanduser('~/workspace/cape-dance-cutscene-dec19'))
import dances
def load(n):
 spec=importlib.util.spec_from_file_location(n+'_rig_mv',f'{ROOT}/{n}/rig.py'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
RIGS={n:load(n) for n in ('velvet','roxie','sable')}
W,H,SW,NF=1280,720,640,36
lib=dances.LIBRARY['original-party-dance']
NEUTRAL_H={'velvet':(971,0.82),'roxie':(967,0.78),'sable':(940,0.92)}
LAYOUT=[('sable',300,470),('velvet',640,500),('roxie',980,530)]
WIDE={n:mod.chowder_pattern((W+440,H)) for n,mod in RIGS.items()}
shutil.rmtree(f'{OUT}/frames',ignore_errors=True); os.makedirs(f'{OUT}/frames')
for k in range(NF):
 beat=k/6.0; yy,xx=np.mgrid[0:H,0:W].astype(float); u=(yy/H)[...,None]
 img=np.array([70,26,86.])*(1-u)+np.array([38,14,58.])*u
 travel=95*math.sin(2*math.pi*k/NF)
 for name,cx,height in LAYOUT:
  mod=RIGS[name]; nh,ns=NEUTRAL_H[name]; scale=height/nh*ns
  base_p=tuple(mod.SPEC.get('pelvis_default',(540/0.82,1215/0.82-565)))
  py=660-(1207-ns*base_p[1])*(scale/ns)
  p=dances.dance_pose(beat,phase=lib['phases'][name],style=lib['styles'][name])
  pose=dances.retarget(mod,p,((SW/2+travel)/scale,py/scale))
  saved=mod.SPEC['scale']; mod.SPEC['scale']=scale
  dx=cx-SW//2; spots=WIDE[name][:,220+dx:220+dx+SW]
  c=mod.render_character(pose,canvas=(SW,H),spots=spots); mod.SPEC['scale']=saved
  full=np.zeros((H,W,4)); sx=max(-dx,0); ddx=max(dx,0); w=min(SW-sx,W-ddx)
  full[:,ddx:ddx+w]=c[:,sx:sx+w]; a=full[...,3:4]/255; img=full[...,:3]+img*(1-a)
 Image.fromarray(np.clip(img,0,255).astype(np.uint8)).save(f'{OUT}/frames/f{k:02d}.png')
 print('frame',k,'travel',round(travel),flush=True)
print('done')
