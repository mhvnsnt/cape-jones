import os,sys,subprocess
import numpy as np
from PIL import Image
V=os.path.expanduser('~/workspace/cape-ep1-v34-jan1');sys.path.insert(0,V)
from wh_anim_applier import Rig
from glb_anim import GlbAnims,place
from render_smooth import skinned_parts,cape_cloth_parts
from render_v34 import render_v34,shadow_disc
from temple_v34 import parts as arena_parts,export_glb
print('glb',export_glb(V+'/temple-arena-3d-v34.glb'))
PAN=os.path.expanduser('~/workspace/chimera-eyecheck-dec26/cape-jones-repo/characters/pantera/show-rig/glb-round8/classic_V6_warpfix.glb')
CAPE=os.path.expanduser('~/workspace/cape-walk-frontfix-dec19/cape-jones-spawn-walkmasc-capecloth-frontfix.glb')
pan,cape=Rig(PAN),Rig(CAPE);pa,ca=GlbAnims(PAN),GlbAnims(CAPE)
ARENA=arena_parts();print('arena tris',sum(len(p[0]) for p in ARENA))
os.makedirs(V+'/arena_frames',exist_ok=True)
N=60
for f in range(N):
 t=f/30;k=f/(N-1);ang=-0.85+1.7*(k*k*(3-2*k))
 cam=[-np.cos(ang),0.28-0.12*np.sin(k*np.pi),np.sin(ang)]
 ca.apply(cape,'idle_default_masc',t);place(cape,(0,-0.78),180)
 pa.apply(pan,'neutral',t);place(pan,(0,0.78),180)
 img=render_v34(ARENA+[shadow_disc(0,-0.78),shadow_disc(0,0.78),
   skinned_parts(cape,skip_meshes=(1,)),cape_cloth_parts(cape,1),skinned_parts(pan)],
   [0.7,0.95,0],cam,W=1280,H=720,dist=4.6)
 img.save(f'{V}/arena_frames/{f:04d}.jpg',quality=90)
 if f%30==0:print(f,flush=True)
subprocess.run(['ffmpeg','-y','-framerate','30','-i',V+'/arena_frames/%04d.jpg','-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',V+'/temple-arena-3d-v34-orbit-proof.mp4'],check=True,capture_output=True)
sheet=Image.new('RGB',(1280,720))
for i,fi in enumerate((0,30,60,89)):
 sheet.paste(Image.open(f'{V}/arena_frames/{fi:04d}.jpg').resize((640,360)),((i%2)*640,(i//2)*360))
sheet.save(V+'/proof-temple3d-v34-orbit.jpg',quality=92)
# hero still center angle like card
ca.apply(cape,'idle_default_masc',0.5);place(cape,(0,-0.78),180)
pa.apply(pan,'neutral',0.5);place(pan,(0,0.78),180)
render_v34(ARENA+[shadow_disc(0,-0.78),shadow_disc(0,0.78),skinned_parts(cape,skip_meshes=(1,)),cape_cloth_parts(cape,1),skinned_parts(pan)],[0.7,0.95,0],[-1,0.16,0.10],W=1280,H=720,dist=4.4).save(V+'/proof-temple3d-v34-hero.jpg',quality=93)
print('done')
