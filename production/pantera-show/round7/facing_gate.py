import sys,json
sys.path.insert(0,'/home/hatch/workspace/cape-pantera-round7/pantera/tools')
import numpy as np
from glbkit import *
_cache={}
def facing(path,clip,t,yaw_deg,fwd=(0,0,-1),joint='Spine2'):
 if path not in _cache:
  js,b=load(path);_cache[path]=(js,bytes(b))
 js,b=_cache[path];nb={n.get('name'):i for i,n in enumerate(js['nodes'])}
 ov=sample_clip(js,b,clip,t) if clip else {}
 W,par=worlds(js,ov)
 joint=joint if joint in nb else ('Chest' if 'Chest' in nb else 'Spine1')
 R=W[nb[joint]][:3,:3]
 # orthonormalize-ish: normalize columns
 R=R/np.maximum(np.linalg.norm(R,axis=0,keepdims=True),1e-9)
 v=R@np.array(fwd,float)
 a=np.radians(yaw_deg);Ry=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])
 v=Ry@v;v=v/max(np.linalg.norm(v),1e-9)
 return {'vec':np.round(v,3).tolist(),'screen_x':round(float(v[0]),3),
  'angle_from_right_deg':round(float(np.degrees(np.arctan2(-v[2],v[0]))),1)}
if __name__=='__main__':
 tests=[
  ('classic V4 AZ+35 equiv yaw+35? intro_b','/home/hatch/workspace/cape-pantera-round6/pantera/out/classic_V4_thumb_wrist_fist.glb','intro_b',1.0,35,(0,0,1)),
  ('classic yaw-70 intro_b','/home/hatch/workspace/cape-pantera-round6/pantera/out/classic_V4_thumb_wrist_fist.glb','intro_b',1.0,-70,(0,0,1)),
  ('cape yaw+65 idle','/home/hatch/workspace/cape-pantera-round6/cape-tripo/cape-jones-tripo-rigged-round6-final.glb','idle_r6_clothsim',0.5,65,(0,0,-1)),
  ('leo yaw-70 heavy','/home/hatch/workspace/cape-pantera-round6/pantera/out/leo_man_V2_fingers_fist.glb','t3_heavy',0.4,-70,(0,0,1)),
 ]
 for label,p,c,t,y,f in tests:print(label,facing(p,c,t,y,f))
