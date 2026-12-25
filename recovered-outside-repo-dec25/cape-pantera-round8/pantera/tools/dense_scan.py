import sys,json
sys.path.insert(0,'/home/hatch/workspace/cape-pantera-round7/pantera/tools')
sys.path.insert(0,'/home/hatch/workspace/cape-pantera-round8/pantera/tools')
import numpy as np
from glbkit import *
from evaluator import Eval

def dense(ev,samples=25):
 # concat prims
 P=np.vstack([p['P'] for p in ev.prims]);D=np.vstack([p['dense'] for p in ev.prims])
 off=np.cumsum([0]+[len(p['P']) for p in ev.prims])
 E=np.vstack([p['e']+off[i] for i,p in enumerate(ev.prims)]);RL=np.concatenate([p['rl'] for p in ev.prims])
 Ph=np.hstack([P,np.ones((len(P),1))])
 out={}
 for anim in ev.js['animations']:
  clip=anim['name'];dur=clip_duration(ev.js,ev.b,clip)
  worst=None
  for t in np.linspace(0,dur,samples):
   JM=ev.jm(clip,float(t))
   A=np.einsum('ij,jkl->ikl',D,JM)
   posed=np.einsum('ikl,il->ik',A,Ph)[:,:3]
   r=np.linalg.norm(posed[E[:,0]]-posed[E[:,1]],axis=1)/RL
   st=dict(t=round(float(t),3),p95=round(float(np.percentile(r,95)),3),
     max=round(float(r.max()),2),frac_gt1_5=round(float((r>1.5).mean()),4))
   if worst is None or st['p95']>worst['p95']:worst=st
   # track max separately
   if 'max_overall' not in out.get(clip,{}) or st['max']>out[clip]['max_overall']['max']:
    out.setdefault(clip,{})['max_overall']=st
  out[clip]['worst_p95']=worst
 return out

res={}
for label,path in [('classic_V6','/home/hatch/workspace/cape-pantera-round8/pantera/out/classic_V6_warpfix.glb'),
('crimson_rage_V6','/home/hatch/workspace/cape-pantera-round8/pantera/out/crimson_rage_V6_warpfix.glb'),
('classic_V5_current','/home/hatch/workspace/cape-pantera-round7/pantera/out/classic_V5_king_skeleton.glb')]:
 ev=Eval(path);res[label]=dense(ev)
 wp=max((v['worst_p95']['p95'],k) for k,v in res[label].items())
 wm=max((v['max_overall']['max'],k) for k,v in res[label].items())
 wf=max((v['worst_p95']['frac_gt1_5'],k) for k,v in res[label].items())
 print(label,'clips',len(res[label]),'worst p95',wp,'worst max',wm,'worst frac@worstp95',wf,flush=True)
 for k,v in sorted(res[label].items(),key=lambda kv:-kv[1]['worst_p95']['p95'])[:6]:
  print('  ',k,v)
json.dump(res,open('/home/hatch/workspace/cape-pantera-round8/pantera/dense_scan.json','w'),indent=1)
