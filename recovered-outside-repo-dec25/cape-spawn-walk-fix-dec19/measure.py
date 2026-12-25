import json,struct,math
import numpy as np
p="/home/hatch/workspace/cape-pantera-round8/cape/cape-jones-tripo-rigged-round8.glb"
d=open(p,"rb").read(); ln=struct.unpack("<I",d[12:16])[0]; g=json.loads(d[20:20+ln]); off=20+ln; bln=struct.unpack("<I",d[off:off+4])[0]; BIN=d[off+8:off+8+bln]
def acc(i):
 a=g["accessors"][i]; dt={5126:"f4",5123:"u2",5125:"u4",5121:"u1"}[a["componentType"]]; n={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}[a["type"]]
 bv=g["bufferViews"][a["bufferView"]]; return np.frombuffer(BIN,dtype=dt,count=a["count"]*n,offset=bv.get("byteOffset",0)+a.get("byteOffset",0)).reshape(a["count"],n).astype(float)
names=[n.get("name","") for n in g["nodes"]]
print([ (i,n) for i,n in enumerate(names) if any(k in n for k in ["Hips","Spine","Neck","Head","Arm","Hand"])][:40])
def qm(q):
 x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
parent={}
for i,n in enumerate(g["nodes"]):
 for c in n.get("children",[]): parent[c]=i
for clipname in ["idle","walk","walk_clean_r6_clothsim","idle_default_r7","walk_default_r7","campy walk_r7","campy walk","campy walk_hunched_option","walk_default_r6_hunched_option","run_r7"]:
 clip=[a for a in g["animations"] if a["name"]==clipname][0]
 chan={}
 for c in clip["channels"]:
  s=clip["samplers"][c["sampler"]]; chan[(c["target"]["node"],c["target"]["path"])]=(acc(s["input"]).ravel(),acc(s["output"]))
 T=max(v[0][-1] for v in chan.values())
 def sample(node,path,t,default):
  if (node,path) not in chan: return default
  times,vals=chan[(node,path)]
  if path=="weights": vals=vals.reshape(len(times),-1)
  i=min(max(np.searchsorted(times,t),1),len(times)-1); u=0 if times[i]==times[i-1] else (t-times[i-1])/(times[i]-times[i-1])
  if path=="rotation":
   a,b=vals[i-1],vals[i]
   if np.dot(a,b)<0:b=-b
   q=a*(1-u)+b*u; return q/np.linalg.norm(q)
  return vals[i-1]*(1-u)+vals[i]*u
 def world(t):
  local=[]
  for i,n in enumerate(g["nodes"]):
   tr=sample(i,"translation",t,np.array(n.get("translation",[0,0,0]),float)); ro=sample(i,"rotation",t,np.array(n.get("rotation",[0,0,0,1]),float)); sc=sample(i,"scale",t,np.array(n.get("scale",[1,1,1]),float))
   M=np.eye(4); M[:3,:3]=qm(ro)*sc; M[:3,3]=tr; local.append(M)
  W=[None]*len(local)
  def f(i):
   if W[i] is None: W[i]=f(parent[i])@local[i] if i in parent else local[i]
   return W[i]
  return [f(i) for i in range(len(local))]
 idx={n:i for i,n in enumerate(names)}
 rows=[]
 for t in np.linspace(0,T,25):
  W=world(t); pos=lambda n:W[idx[n]][:3,3]
  hips,neck,head=pos("Hips"),pos("Neck"),pos("Head")
  torso=neck-hips; lean=math.degrees(math.atan2(abs(torso[2]),torso[1]))  # pitch from vertical (z fwd?)
  # elbow angle L
  def ang(a,b,c):
   u=a-b; v=c-b; return math.degrees(math.acos(np.clip(u@v/np.linalg.norm(u)/np.linalg.norm(v),-1,1)))
  el=ang(pos("LeftArm"),pos("LeftForeArm"),pos("LeftHand")); er=ang(pos("RightArm"),pos("RightForeArm"),pos("RightHand"))
  rows.append((lean,torso[2],neck[1]-hips[1],el,er,head[2]-hips[2]))
 r=np.array(rows)
 print(f"{clipname:38s} T={T:.2f} torsoLean mean {r[:,0].mean():5.1f} max {r[:,0].max():5.1f}  neckZ-hipsZ {r[:,1].mean():+.3f} neckH {r[:,2].mean():.3f} elbowL {r[:,3].mean():.0f} elbowR {r[:,4].mean():.0f} headZ {r[:,5].mean():+.3f}")
