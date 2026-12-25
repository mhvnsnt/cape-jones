import json,struct,math
import numpy as np
from scipy.spatial.transform import Rotation as R
SRC="/home/hatch/workspace/cape-spawn-walk-fix-dec19/out/cape-jones-spawn-walkfix.glb"
def load(path=SRC):
 d=open(path,"rb").read(); ln=struct.unpack("<I",d[12:16])[0]
 g=json.loads(d[20:20+ln]); off=20+ln; bln=struct.unpack("<I",d[off:off+4])[0]
 return g,bytearray(d[off+8:off+8+bln])
def acc(g,BIN,i):
 a=g["accessors"][i]; dt={5126:"f4",5123:"u2",5125:"u4",5121:"u1"}[a["componentType"]]
 n={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}[a["type"]]
 bv=g["bufferViews"][a["bufferView"]]
 return np.frombuffer(BIN,dtype=dt,count=a["count"]*n,offset=bv.get("byteOffset",0)+a.get("byteOffset",0)).reshape(a["count"],n).astype(float)
class Rig:
 def __init__(self,g,BIN):
  self.g=g; self.BIN=BIN
  self.names=[n.get("name","") for n in g["nodes"]]; self.idx={n:i for i,n in enumerate(self.names)}
  self.par={}
  for i,n in enumerate(g["nodes"]):
   for c in n.get("children",[]): self.par[c]=i
  self.order=[]
  def visit(i):
   self.order.append(i)
   for c in g["nodes"][i].get("children",[]): visit(c)
  for r in g["scenes"][0]["nodes"]: visit(r)
  self.rest_q={i:R.from_quat(g["nodes"][i].get("rotation",[0,0,0,1])) for i in self.order}
  self.rest_t={i:np.array(g["nodes"][i].get("translation",[0,0,0]),float) for i in self.order}
  self.rest_s={i:np.array(g["nodes"][i].get("scale",[1,1,1]),float) for i in self.order}
  self.restW_q={}; self.restW_p={}
  for i in self.order:
   p=self.par.get(i)
   if p is None: self.restW_q[i]=self.rest_q[i]; self.restW_p[i]=self.rest_t[i].copy()
   else:
    self.restW_q[i]=self.restW_q[p]*self.rest_q[i]
    self.restW_p[i]=self.restW_p[p]+self.restW_q[p].apply(self.rest_t[i]*self.rest_s[p])
 def clip_chan(self,name):
  clip=[a for a in self.g["animations"] if a["name"]==name][0]
  chan={}
  for c in clip["channels"]:
   s=clip["samplers"][c["sampler"]]
   chan[(c["target"]["node"],c["target"]["path"])]=(acc(self.g,self.BIN,s["input"]).ravel(),acc(self.g,self.BIN,s["output"]))
  return clip,chan
 def sample(self,chan,node,path,t,default):
  if (node,path) not in chan: return default
  times,vals=chan[(node,path)]
  if path=="weights": vals=vals.reshape(len(times),-1)
  if t<=times[0]: return vals[0].copy()
  if t>=times[-1]: return vals[-1].copy()
  i=int(np.searchsorted(times,t)); u=(t-times[i-1])/(times[i]-times[i-1])
  if path=="rotation":
   a,b=vals[i-1],vals[i]
   if np.dot(a,b)<0: b=-b
   q=a*(1-u)+b*u; return q/np.linalg.norm(q)
  return vals[i-1]*(1-u)+vals[i]*u
 def fk(self,chan,t):
  Wq={}; Wp={}
  for i in self.order:
   tr=self.sample(chan,i,"translation",t,self.rest_t[i])
   ro=R.from_quat(self.sample(chan,i,"rotation",t,self.rest_q[i].as_quat()))
   p=self.par.get(i)
   if p is None: Wq[i]=ro; Wp[i]=tr.copy()
   else: Wq[i]=Wq[p]*ro; Wp[i]=Wp[p]+Wq[p].apply(tr*self.rest_s[p])
  return Wq,Wp
 def fk_locals(self,local_q,hips_t):
  """local_q dict node->R (missing=rest), hips_t local translation for Hips node"""
  Wq={}; Wp={}
  for i in self.order:
   ro=local_q.get(i,self.rest_q[i]); tr=hips_t if self.names[i]=="Hips" else self.rest_t[i]
   p=self.par.get(i)
   if p is None: Wq[i]=ro; Wp[i]=np.array(tr,float)
   else: Wq[i]=Wq[p]*ro; Wp[i]=Wp[p]+Wq[p].apply(np.array(tr,float)*self.rest_s[p])
  return Wq,Wp
