import json,os,sys,subprocess
import numpy as np
from PIL import Image,ImageDraw
BASE=os.path.expanduser('~/workspace/cape-ep1-v25-dec27'); V23=os.path.expanduser('~/workspace/cape-ep1-v23-dec27'); V24=os.path.expanduser('~/workspace/cape-ep1-v24-dec27')
sys.path.insert(0,BASE)
from wh_anim_applier import Rig,load_skeleton,pose_pair,fix_orientation,t7_pair_world
sys.path.insert(0,V24)
# render fn from v24 stills but avoid its applier import conflict: exec only render part
import importlib.util
spec=importlib.util.spec_from_file_location('rs24',V24+'/render_stills.py')
# instead copy render by importing after applier already loaded (same module name cached v25)
rs=importlib.util.module_from_spec(spec); spec.loader.exec_module(rs)
render,PAN,CAPE=rs.render,rs.PAN,rs.CAPE
skel=load_skeleton(BASE+'/king_skeleton.json'); pan,cape=Rig(PAN),Rig(CAPE)
plate=Image.open(BASE+'/temple-plate-v24.jpg').convert('RGB')
def pose(a,b,f):
 ca=json.load(open(f'{V23}/rotsm_{a}.json')); cb=json.load(open(f'{V23}/rotsm_{b}.json'))
 m=pose_pair(skel,pan,cape,ca,cb,f)
 _,GA,_=t7_pair_world(skel,ca,f,cb['root_t'][0],m['scale']); _,GB,_=t7_pair_world(skel,cb,f,cb['root_t'][0],m['scale'])
 fix_orientation(pan,GA,m['atk']['targets'],m['wA']); fix_orientation(cape,GB,m['rec']['targets'],m['wB'])
 return m
# proof stills
tiles=[]
for a,b,f in [(741,742,32),(743,744,82),(745,746,65),(747,748,95),(749,750,48),(751,752,2)]:
 m=pose(a,b,f); center=(m['wA']['Hips']+m['wB']['Hips'])/2; center[1]=0.85
 img=render([pan.skinned_tris(),cape.skinned_tris(skip_meshes=(1,))],center,[1,0.18,0.12],W=640,H=640,dist=3.2)
 tiles.append(img)
sheet=Image.new('RGB',(640*3,640*2)); 
for i,t in enumerate(tiles): sheet.paste(t,((i%3)*640,(i//3)*640))
sheet.save(BASE+'/proof-v25.jpg',quality=90); print('proof')
# sequence
os.makedirs(BASE+'/frames',exist_ok=True); out=0; smooth=None
segs=[(741,742,64),(743,744,165),(745,746,130),(747,748,190),(749,750,96),(751,752,96)]
for a,b,n in segs:
 for f in range(0,n,2):
  m=pose(a,b,f)
  center=(m['wA']['Hips']+m['wB']['Hips'])/2; center[1]=0.85
  smooth=center if smooth is None else smooth*0.7+center*0.3
  ang=0.12+0.18*np.sin(out/90); cam=[np.cos(ang),0.22,np.sin(ang)]
  img=render([pan.skinned_tris(),cape.skinned_tris(skip_meshes=(1,))],smooth,cam,W=1280,H=720,dist=2.15)
  arr=np.array(img).astype(int); bg=np.all(np.abs(arr-np.array([38,34,52]))<18,axis=2)
  parr=np.array(plate.resize((1280,720))); arr[bg]=parr[bg]
  Image.fromarray(arr.astype('uint8')).save(f'{BASE}/frames/{out:04d}.jpg',quality=88); out+=1
print('frames',out)
subprocess.run(['ffmpeg','-y','-framerate','30','-i',BASE+'/frames/%04d.jpg','-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',BASE+'/ep01-v25-king-chain-grapple-temple.mp4'],check=True,capture_output=True)
print('video done')
