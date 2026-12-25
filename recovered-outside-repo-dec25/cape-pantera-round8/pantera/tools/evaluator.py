import sys
sys.path.insert(0,'/home/hatch/workspace/cape-pantera-round7/pantera/tools')
import numpy as np
from glbkit import *

class Eval:
 def __init__(self,path):
  self.js,self.b=load(path);self.b=bytes(self.b)
  skin=self.js['skins'][0];self.joints=skin['joints']
  self.jn=[self.js['nodes'][j].get('name') for j in self.joints]
  ibm=acc(self.js,self.b,skin['inverseBindMatrices']).astype(float)
  self.ibm=np.stack([ibm[i].reshape(4,4).T for i in range(len(self.joints))])
  self.prims=[]
  for node in self.js['nodes']:
   if 'skin' not in node or 'mesh' not in node:continue
   for pi,prim in enumerate(self.js['meshes'][node['mesh']]['primitives']):
    P=acc(self.js,self.b,prim['attributes']['POSITION']).astype(float)
    J=acc(self.js,self.b,prim['attributes']['JOINTS_0']).astype(int)
    Wt=acc(self.js,self.b,prim['attributes']['WEIGHTS_0']).astype(float)
    dense=np.zeros((len(P),len(self.jn)))
    for k in range(4):np.add.at(dense,(np.arange(len(P)),J[:,k]),Wt[:,k])
    tris=acc(self.js,self.b,prim['indices']).reshape(-1,3).astype(int)
    e=np.unique(np.sort(np.vstack([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]]),axis=1),axis=0)
    rl=np.linalg.norm(P[e[:,0]]-P[e[:,1]],axis=1);m=(rl>0.005)&(rl<0.08)
    self.prims.append(dict(name=node['name'],pi=pi,prim=prim,P=P,dense=dense,tris=tris,e=e[m],rl=rl[m]))
  self._jm={}
 def jm(self,clip,t):
  key=(clip,round(t,4))
  if key not in self._jm:
   ov=sample_clip(self.js,self.b,clip,t) if clip else None
   W,par=worlds(self.js,ov)
   self._jm[key]=np.stack([W[self.joints[i]]@self.ibm[i] for i in range(len(self.joints))])
  return self._jm[key]
 def ratios(self,denses,clip,t):
  JM=self.jm(clip,t);out={}
  for pr,dense in zip(self.prims,denses):
   P=pr['P'];Ph=np.hstack([P,np.ones((len(P),1))])
   # posed = sum_j w_j * JM_j Ph  (only joints used)
   used=np.where(dense.max(0)>1e-6)[0]
   posed=np.zeros_like(P)
   for j in used:
    posed+=dense[:,j:j+1]*(Ph@JM[j].T)[:,:3]
   e,rl=pr['e'],pr['rl']
   out[pr['name']]=np.linalg.norm(posed[e[:,0]]-posed[e[:,1]],axis=1)/rl
  return out
 def metrics(self,denses,poses):
  res={}
  for clip,t in poses:
   per=self.ratios(denses,clip,t);r=np.concatenate(list(per.values()))
   res[clip]=dict(p95=round(float(np.percentile(r,95)),3),p99=round(float(np.percentile(r,99)),3),
     max=round(float(r.max()),2),frac=round(float((r>1.5).mean()),4),
     torso_p95=round(float(np.percentile(per[[k for k in per if 'torso' in k][0]],95)),3),
     glove_p95=round(float(np.percentile(per[[k for k in per if 'glove' in k][0]],95)),3),
     arms_p95=round(float(np.percentile(per[[k for k in per if 'arms' in k][0]],95)),3))
  return res

def top4(dense):
 idx=np.argsort(-dense,axis=1)[:,:4]
 out=np.zeros_like(dense)
 np.put_along_axis(out,idx,np.take_along_axis(dense,idx,axis=1),axis=1)
 out/=np.maximum(out.sum(1,keepdims=True),1e-9)
 return out
