import sys, numpy as np
sys.path.insert(0,"/home/hatch/workspace/cape-walk-cape-fix-dec19/laneA")
from glb_lib import load,Rig,acc
from scipy.spatial.transform import Rotation as R
g,B=load("/home/hatch/workspace/cape-walk-frontfix-dec19/cape-jones-spawn-walkmasc-capecloth-frontfix.glb"); r=Rig(g,B)
pr=g['meshes'][0]['primitives'][0]; pos=acc(g,B,pr['attributes']['POSITION']); J=acc(g,B,pr['attributes']['JOINTS_0']).astype(int); W=acc(g,B,pr['attributes']['WEIGHTS_0'])
joints=g['skins'][0]['joints']; ibm=acc(g,B,g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
jn=[r.names[joints[j]] for j in range(len(joints))]
dom=np.array([jn[j] for j in J[np.arange(len(pos)),np.argmax(W,axis=1)]])
def skin(clip,t):
 _,ch=r.clip_chan(clip); Wq,Wp=r.fk(ch,t)
 M=np.zeros((len(joints),4,4))
 for j,node in enumerate(joints):
  M[j,:3,:3]=Wq[node].as_matrix(); M[j,:3,3]=Wp[node]; M[j,3,3]=1
 S=M@ibm
 return np.einsum('vk,vkij,vj->vi',W,S[J][:,:,:3,:3],pos)+np.einsum('vk,vki->vi',W,S[J][:,:,:3,3])
for clip in ["walk_default_r7","walk_default_masc","idle_default_r7","idle_default_masc"]:
 _,ch=r.clip_chan(clip); dur=max(v[0][-1] for v in ch.values())
 bands={}
 for k in range(13):
  sp=skin(clip,dur*k/12)
  for label,mask in [("torso",np.isin(dom,["Hips","Spine","Spine1","Spine2"])),("arms",np.isin(dom,["LeftArm","RightArm","LeftForeArm","RightForeArm","LeftHand","RightHand"])),("body",np.ones(len(pos),bool))]:
   for lo,hi in [(1.30,1.42),(1.15,1.30),(1.00,1.15),(0.85,1.00)]:
    m=mask&(sp[:,1]>=lo)&(sp[:,1]<hi)
    if m.sum()>20:
     w=np.percentile(sp[m,0],99.5)-np.percentile(sp[m,0],0.5)
     bands.setdefault((label,lo),[]).append(w)
 print(clip, {f"{k[0]}{k[1]}":round(float(np.mean(v)),3) for k,v in bands.items()})
