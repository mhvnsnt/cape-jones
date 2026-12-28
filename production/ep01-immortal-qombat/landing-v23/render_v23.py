import json,struct,os,math
import numpy as np
from PIL import Image,ImageDraw
BASE=os.path.expanduser('~/workspace/cape-ep1-v23-dec27')
MAP={'Chest':'Spine2'}
PARENT={'Hips':None,'Spine':'Hips','Chest':'Spine','Neck':'Chest','Head':'Neck','LeftShoulder':'Chest','LeftArm':'LeftShoulder','LeftForeArm':'LeftArm','LeftHand':'LeftForeArm','RightShoulder':'Chest','RightArm':'RightShoulder','RightForeArm':'RightArm','RightHand':'RightForeArm','LeftUpLeg':'Hips','LeftLeg':'LeftUpLeg','LeftFoot':'LeftLeg','LeftToeBase':'LeftFoot','RightUpLeg':'Hips','RightLeg':'RightUpLeg','RightFoot':'RightLeg','RightToeBase':'RightFoot'}
ORDER=list(PARENT)
def qmat(q):
 x,y,z,w=q; n=math.sqrt(x*x+y*y+z*z+w*w) or 1; x,y,z,w=x/n,y/n,z/n,w/n
 return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def load_glb(p):
 d=open(p,'rb').read(); ln=struct.unpack('<I',d[12:16])[0]; g=json.loads(d[20:20+ln]); off=20+ln
 bln=struct.unpack('<I',d[off:off+4])[0]; buf=d[off+8:off+8+bln]
 def acc(i):
  a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]; comp={5126:('f',4),5123:('H',2),5125:('I',4),5121:('B',1)}[a['componentType']]
  n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
  o=v.get('byteOffset',0)+a.get('byteOffset',0); stride=v.get('byteStride',comp[1]*n)
  raw=np.frombuffer(buf,dtype=np.dtype('<'+comp[0]),count=a['count']*n if stride==comp[1]*n else a['count']*stride//comp[1],offset=o)
  if stride!=comp[1]*n: raw=raw.reshape(a['count'],stride//comp[1])[:,:n]
  else: raw=raw.reshape(a['count'],n)
  return raw.astype(np.float64) if comp[0]=='f' else raw
 nodes=g['nodes']; name2i={n.get('name'):i for i,n in enumerate(nodes)}
 parent={}
 for i,n in enumerate(nodes):
  for c in n.get('children',[]): parent[c]=i
 def local(i):
  n=nodes[i]; M=np.eye(4)
  if 'matrix' in n: return np.array(n['matrix']).reshape(4,4).T
  M[:3,:3]=qmat(n.get('rotation',[0,0,0,1]))*np.array(n.get('scale',[1,1,1]))
  M[:3,3]=n.get('translation',[0,0,0]); return M
 def world(i):
  M=local(i)
  while i in parent: i=parent[i]; M=local(i)@M
  return M
 skin=g['skins'][0]; joints=skin['joints']; ibm=acc(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
 jnames=[nodes[j].get('name') for j in joints]
 rest={jnames[k]:world(joints[k]) for k in range(len(joints))}
 meshes=[]
 for mi,m in enumerate(g['meshes']):
  for pr in m['primitives']:
   at=pr['attributes']
   if 'JOINTS_0' not in at: continue
   meshes.append((acc(at['POSITION']),acc(pr['indices']).ravel().astype(int),acc(at['JOINTS_0']).astype(int),acc(at['WEIGHTS_0']),
                  acc(at['TEXCOORD_0']) if 'TEXCOORD_0' in at else None, pr.get('material')))
 # textures
 tex={}
 for mi,mat in enumerate(g.get('materials',[])):
  try:
   ti=mat['pbrMetallicRoughness']['baseColorTexture']['index']; img=g['images'][g['textures'][ti]['source']]
   bv=g['bufferViews'][img['bufferView']]; o=bv.get('byteOffset',0)
   from io import BytesIO
   tex[mi]=np.asarray(Image.open(BytesIO(buf[o:o+bv['byteLength']])).convert('RGB')).astype(np.float64)
  except Exception: pass
 return dict(meshes=meshes,jnames=jnames,ibm=ibm,rest=rest,tex=tex,parent=parent,nodes=nodes,world=world,local=local,joints=joints)
# source rest (pantera blender json is xyzw world?) use WH pantera rest as source
pan=load_glb(os.path.expanduser('~/workspace/wh-lane1-dec26/repo/game/assets/models/pantera.glb'))
cape=load_glb(os.path.expanduser('~/workspace/cape-fight-v2-dec19/cape/cape-jones-tripo-rigged-idlefix-collider-dec19.glb'))
print('pan joints',pan['jnames'])
print('cape joints',cape['jnames'][:10], 'meshes',len(pan['meshes']),len(cape['meshes']))
print('pan rest hips',pan['rest']['Hips'][:3,3],'cape',cape['rest']['Hips'][:3,3])
def pose_mats(model,clip,f,offset):
 name_of={i:n.get('name') for i,n in enumerate(model['nodes'])}
 node_parent={}
 for i,n in enumerate(model['nodes']):
  for c in n.get('children',[]): node_parent[name_of[c]]=name_of[i]
 # local translation per joint name
 lt={}
 for k,name in enumerate(model['jnames']):
  node=model['nodes'][model['joints'][k]]; lt[name]=np.array(node.get('translation',[0,0,0]),float)
 worldR={}; pos={}
 # process in hierarchy order: sort by depth
 def depth(n):
  d=0
  while n in node_parent: n=node_parent[n]; d+=1
  return d
 for name in sorted(model['jnames'],key=depth):
  wh=[b for b in ORDER if MAP.get(b,b)==name]
  local=qmat(clip['rot_xyzw'][wh[0]][f]) if wh else model['local'](model['joints'][model['jnames'].index(name)])[:3,:3]
  p=node_parent.get(name)
  if name=='Hips' or p not in worldR:
   worldR[name]=local
   rt=np.array(clip['root_t'][f],float)
   pos[name]=np.array([offset[0]+rt[0],rt[1],offset[1]-rt[2]])
  else:
   worldR[name]=worldR[p]@local
   pos[name]=pos[p]+worldR[p]@lt[name]
 out=[]
 for k,name in enumerate(model['jnames']):
  M=np.eye(4); M[:3,:3]=worldR[name]; M[:3,3]=pos[name]
  out.append(M@model['ibm'][k])
 return np.array(out)
def skinned(model,mats):
 tris=[]; cols=[]
 for mi,(pos,idx,jnt,w,uv,mat) in enumerate(model['meshes']):
  if model is cape and mi==1: continue
  # downsample huge meshes by stride on triangles
  skinM=mats[jnt]  # V,4,4,4
  p=np.einsum('vij,vj->vi',np.einsum('vwij,vw->vij',skinM,w),np.c_[pos,np.ones(len(pos))])[:,:3]
  t=p[idx].reshape(-1,3,3)
  if uv is not None and mat in model['tex']:
   im=model['tex'][mat]; u=uv[idx].reshape(-1,3,2).mean(1)
   px=np.clip((u[:,0]%1)*(im.shape[1]-1),0,im.shape[1]-1).astype(int); py=np.clip((1-u[:,1]%1)*(im.shape[0]-1),0,im.shape[0]-1).astype(int)
   c=im[py,px]
  else: c=np.tile(np.array([180.,140,120]),(len(t),1))
  tris.append(t); cols.append(c)
 return np.concatenate(tris),np.concatenate(cols)
def render(frame_tris,plate,W=1280,H=720):
 img=np.array(plate.resize((W,H))).astype(np.float64)
 zbuf=np.full((H,W),1e9)
 # camera: x right, y up, z toward camera; look from (0,1.1,4.2) slight side
 cam=np.array([3.4,1.35,0.6]); fwd=np.array([0,1.0,0])-cam; fwd/=np.linalg.norm(fwd)
 right=np.cross(fwd,[0,1,0]); right/=np.linalg.norm(right); up=np.cross(right,fwd)
 all_t=np.concatenate([t for t,c in frame_tris]); all_c=np.concatenate([c for t,c in frame_tris])
 rel=all_t-cam; cz=rel@fwd; cx=rel@right; cy=rel@up
 focal=H*1.15
 sx=W/2+cx/cz*focal; sy=H/2-cy/cz*focal
 order=np.argsort(-cz.mean(1))
 # painter with PIL polygons (fast enough downsampled)
 pil=Image.fromarray(img.astype(np.uint8)); dr=ImageDraw.Draw(pil)
 # lighting by normal
 n=np.cross(all_t[:,1]-all_t[:,0],all_t[:,2]-all_t[:,0]); ln=np.linalg.norm(n,axis=1); ln[ln==0]=1; n=n/ln[:,None]
 shade=0.55+0.45*np.abs(n@np.array([0.4,0.8,0.45]))
 cols=np.clip(all_c*shade[:,None],0,255).astype(int)
 for i in order:
  if cz[i].min()<0.3: continue
  dr.polygon([(sx[i,0],sy[i,0]),(sx[i,1],sy[i,1]),(sx[i,2],sy[i,2])],fill=tuple(cols[i]))
 return pil
if __name__=='__main__':
 import sys
 clipA=json.load(open(BASE+'/rotsm_743.json')); clipB=json.load(open(BASE+'/rotsm_744.json'))
 plate=Image.open(BASE+'/temple-plate.jpg') if os.path.exists(BASE+'/temple-plate.jpg') else Image.new('RGB',(1280,720),(40,20,60))
 for f in [0,60,120,200]:
  ta=skinned(pan,pose_mats(pan,clipA,f,(0,0)))
  tb=skinned(cape,pose_mats(cape,clipB,f,(0,0)))
  print(f,ta[0].shape,tb[0].shape,ta[0].reshape(-1,3).mean(0),tb[0].reshape(-1,3).mean(0))
  render([ta,tb],plate).save(BASE+f'/test_{f}.jpg',quality=88)
 print('done')
def sequence():
 plate=Image.open(BASE+'/temple-plate.jpg')
 # (attacker,receiver,cancel_frame_of_parent) chain RDC
 segs=[(741,742,64),(743,744,165),(745,746,130),(747,748,190),(749,750,96),(751,752,96)]
 os.makedirs(BASE+'/frames',exist_ok=True); out=0
 for a,b,n in segs:
  ca=json.load(open(f'{BASE}/rotsm_{a}.json')); cb=json.load(open(f'{BASE}/rotsm_{b}.json'))
  for f in range(0,min(n,len(ca['root_t'])),2):
   ta=skinned(pan,pose_mats(pan,ca,f,(0,0))); tb=skinned(cape,pose_mats(cape,cb,f,(0,0)))
   ta=(ta[0][::2],ta[1][::2]); tb=(tb[0][::6],tb[1][::6])
   render([ta,tb],plate).save(f'{BASE}/frames/{out:04d}.jpg',quality=86); out+=1
   if out%50==0: print(out,flush=True)
 print('frames',out)
