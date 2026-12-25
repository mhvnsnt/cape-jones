import sys,os,json,hashlib
sys.path.insert(0,'/home/hatch/workspace/cape-pantera-round7/pantera/tools')
sys.path.insert(0,'/home/hatch/workspace/cape-pantera-round8/pantera/tools')
import numpy as np
from glbkit import *
from evaluator import Eval,top4
from weight_pass import apply_pass
OUT='/home/hatch/workspace/cape-pantera-round8/pantera/out';os.makedirs(OUT,exist_ok=True)
ROUNDS,AMT=16,0.4
stats=[]
for name in ['classic','snow_leopard','crimson_rage','bronze']:
 src=f'/home/hatch/workspace/cape-pantera-round7/pantera/out/{name}_V5_king_skeleton.glb'
 v4src=f'/home/hatch/workspace/cape-pantera-round6/pantera/out/{name}_V4_thumb_wrist_fist.glb'
 ev=Eval(src);ev4=Eval(v4src)
 denses=apply_pass(ev,ROUNDS,AMT)
 restored=[]
 for i,(p,p4) in enumerate(zip(ev.prims,ev4.prims)):
  if 'Tail' in p['name']:
   assert p['name']==p4['name'] and np.allclose(p['P'],p4['P'])
   d=np.zeros_like(denses[i])
   for j,nm in enumerate(ev.jn):
    if nm in ev4.jn:d[:,j]=p4['dense'][:,ev4.jn.index(nm)]
   denses[i]=top4(d);restored.append(p['name'])
 js,b=load(src)
 changed=0;frozen_verts=0
 from weight_pass import frozen_mask
 for p,dense in zip(ev.prims,denses):
  idx=np.argsort(-dense,axis=1)[:,:4];Wn=np.take_along_axis(dense,idx,axis=1)
  Wn/=np.maximum(Wn.sum(1,keepdims=True),1e-9)
  patch_acc(js,b,p['prim']['attributes']['JOINTS_0'],idx)
  patch_acc(js,b,p['prim']['attributes']['WEIGHTS_0'],Wn)
  changed+=int((np.abs(dense-p['dense']).max(1)>1e-4).sum())
  frozen_verts+=int(frozen_mask(ev,p,p['dense']).sum())
 out=f'{OUT}/{name}_V6_warpfix.glb';save(js,b,out)
 # verify reload
 js2,b2=load(out);b2=bytes(b2)
 wsum=np.zeros(len(ev.jn));bad=0
 for node in js2['nodes']:
  if 'skin' not in node:continue
  for prim in js2['meshes'][node['mesh']]['primitives']:
   J=acc(js2,b2,prim['attributes']['JOINTS_0']).astype(int);Wt=acc(js2,b2,prim['attributes']['WEIGHTS_0']).astype(float)
   bad+=int((np.abs(Wt.sum(1)-1)>1e-3).sum())
   for k in range(4):np.add.at(wsum,J[:,k],Wt[:,k])
 sjs,sb=load(src);a=skin_verts(sjs,bytes(sb));c=skin_verts(js2,b2)
 rest=max(float(np.abs(a[k][0]-c[k][0]).max()) for k in a)
 st=dict(attire=name,src=src,out=out,bytes=os.path.getsize(out),
  sha256=hashlib.sha256(open(out,'rb').read()).hexdigest(),
  clips=len(js2.get('animations',[])),dead=[ev.jn[i] for i in range(len(ev.jn)) if wsum[i]<0.01],
  bad_wsum=bad,rest_max_diff_vs_V5_m=round(rest,6),changed_verts=changed,frozen_verts=frozen_verts,
  tail_restored_from_V4=restored,smooth_rounds=ROUNDS,smooth_amt=AMT)
 stats.append(st);print(st,flush=True)
json.dump(stats,open(f'{OUT}/build_stats.json','w'),indent=1)
