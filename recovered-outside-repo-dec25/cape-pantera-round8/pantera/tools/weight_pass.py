import sys
sys.path.insert(0,'/home/hatch/workspace/cape-pantera-round7/pantera/tools')
sys.path.insert(0,'/home/hatch/workspace/cape-pantera-round8/pantera/tools')
import numpy as np
from evaluator import Eval,top4

FROZEN_MESH=('finger','eye','Modelhead','teeth')  # curl-perfect + rigid head parts untouched
def frozen_mask(ev,pr,dense):
 jn=ev.jn;fing=[i for i,n in enumerate(jn) if 'Hand' in n and n not in('LeftHand','RightHand')]
 dom=np.argmax(dense,axis=1)
 return np.isin(dom,fing)|any(k in pr['name'] for k in FROZEN_MESH)

def smooth_prim(ev,pr,dense,rounds=16,amt=0.4):
 d=dense.copy();tris=pr['tris']
 e=np.unique(np.sort(np.vstack([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]]),axis=1),axis=0)
 deg=np.zeros(len(d));np.add.at(deg,e[:,0],1);np.add.at(deg,e[:,1],1)
 fr=frozen_mask(ev,pr,dense);cand=(~fr)&(deg>0)
 for _ in range(rounds):
  s=np.zeros_like(d);np.add.at(s,e[:,0],d[e[:,1]]);np.add.at(s,e[:,1],d[e[:,0]])
  avg=s/np.maximum(deg,1)[:,None];new=d.copy()
  new[cand]=(1-amt)*d[cand]+amt*avg[cand]
  d=new/np.maximum(new.sum(1,keepdims=True),1e-9)
 d[fr]=dense[fr]
 return top4(d)

def apply_pass(ev,rounds=16,amt=0.4):
 return [smooth_prim(ev,p,p['dense'],rounds,amt) for p in ev.prims]

FROZEN_MESH=FROZEN_MESH+('Tail',)
