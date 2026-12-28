import json,os,sys,subprocess
import numpy as np
from PIL import Image
sys.path.insert(0,os.path.expanduser('~/workspace/cape-ep1-v24-dec27'))
from render_stills import render,PAN,CAPE,BASE,V23
from wh_anim_applier import Rig,load_skeleton,pose_pair
# monkey: render uses solid bg; composite plate behind by chroma? instead re-render with plate via img param hack: edit render_stills render bg tile
plate=Image.open(BASE+'/temple-plate-v24.jpg').convert('RGB')
skel=load_skeleton(BASE+'/king_skeleton.json'); pan,cape=Rig(PAN),Rig(CAPE)
segs=[(741,742,64),(743,744,165),(745,746,130),(747,748,190),(749,750,96),(751,752,96)]
os.makedirs(BASE+'/frames',exist_ok=True); out=0; smooth=None
for a,b,n in segs:
 ca=json.load(open(f'{V23}/rotsm_{a}.json')); cb=json.load(open(f'{V23}/rotsm_{b}.json'))
 for f in range(0,min(n,len(ca['root_t'])),2):
  m=pose_pair(skel,pan,cape,ca,cb,f)
  ta=pan.skinned_tris(); tb=cape.skinned_tris(skip_meshes=(1,))
  center=(m['wA']['Hips']+m['wB']['Hips'])/2; center[1]=0.85
  smooth=center if smooth is None else smooth*0.7+center*0.3
  # Tekken grapple cam: side, slight orbit fun feel
  ang=0.12+0.18*np.sin(out/90)
  cam=[np.cos(ang),0.22,np.sin(ang)]
  img=render([ta,tb],smooth,cam,W=1280,H=720,dist=2.15)
  # composite: solid bg color approx (38,34,52) -> plate
  arr=np.array(img).astype(int); bg=np.all(np.abs(arr-np.array([38,34,52]))<18,axis=2)
  parr=np.array(plate.resize((1280,720)))
  arr[bg]=parr[bg]
  Image.fromarray(arr.astype('uint8')).save(f'{BASE}/frames/{out:04d}.jpg',quality=88); out+=1
  if out%50==0: print(out,flush=True)
print('frames',out)
