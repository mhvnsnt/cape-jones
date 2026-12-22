#!/usr/bin/env python3
"""Gate copied pieces: border alpha 0 (masks: border value 0), no square-crop
straight runs: longest opaque run touching any image edge, and longest straight
horizontal/vertical alpha-boundary run as fraction of that dimension."""
import os, glob, json
import numpy as np
from PIL import Image
OUT=os.path.expanduser("~/workspace/cape-outfit-swap-dec21/outfits/")
def maxrun(b):
 m=c=0
 for v in b:
  c=c+1 if v else 0; m=max(m,c)
 return m
res={'checked':0,'border_pass':0,'border_fail':[],'straight_run_fail':[],'masks':0}
for f in sorted(glob.glob(OUT+'**/pieces/**/*.png',recursive=True)):
 im=Image.open(f); rel=os.path.relpath(f,OUT); res['checked']+=1
 if f.endswith('-mask.png'):
  a=np.asarray(im.convert('L')); res['masks']+=1
  border=max(a[0].max(),a[-1].max(),a[:,0].max(),a[:,-1].max())
 else:
  a=np.asarray(im.convert('RGBA'))[...,3]
  border=max(a[0].max(),a[-1].max(),a[:,0].max(),a[:,-1].max())
 if border==0: res['border_pass']+=1
 else: res['border_fail'].append({'file':rel,'border_max':int(border)})
 op=a>128
 edge=max(maxrun(op[0]),maxrun(op[-1]),maxrun(op[:,0]),maxrun(op[:,-1]))
 # straight boundary runs: rows/cols where boundary x/y constant over long span
 frac=0
 if op.any():
  for axis in (0,1):
   idx=np.where(op.any(axis=axis))[0]
   # first-opaque position per row/col
   first=np.argmax(op,axis=1-axis) if axis==0 else np.argmax(op,axis=0)
   valid=op.any(axis=1-axis) if axis==0 else op.any(axis=0)
   seq=first[valid]
   if len(seq)>10:
    same=np.concatenate(([True],np.diff(seq)==0)); frac=max(frac,maxrun(same)/len(seq))
 if edge>8 or frac>0.85:
  res['straight_run_fail'].append({'file':rel,'edge_opaque_run':int(edge),'straight_boundary_frac':round(float(frac),3),'size':list(im.size)})
res['verdict']='PASS border' if not res['border_fail'] else 'FAIL border'
json.dump(res,open(OUT+'proof/gate.json','w'),indent=1)
print(json.dumps({k:(v if not isinstance(v,list) else len(v)) for k,v in res.items()},indent=1))
for x in res['border_fail'][:20]: print('BORDER FAIL',x)
for x in res['straight_run_fail'][:30]: print('STRAIGHT',x)
