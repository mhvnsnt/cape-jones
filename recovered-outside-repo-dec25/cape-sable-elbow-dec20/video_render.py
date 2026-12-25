import os,sys,math
os.environ['CHAR']='sable'; sys.path.insert(0,'/home/hatch/workspace/cape-sable-elbow-dec20/sable')
import rig, numpy as np
from PIL import Image
os.makedirs('/home/hatch/workspace/cape-sable-elbow-dec20/frames',exist_ok=True)
for i in range(16):
 t=i/15; s=math.sin(t*math.pi)
 pose=rig.Pose(angles=dict(upper_arm_L=-10+110*s,upper_arm_R=8-110*s,forearm_L=-5-95*s,forearm_R=7+95*s),eye_L='closed' if i in (7,8) else None,eye_R='closed' if i in (7,8) else None)
 im=rig.render_character(pose)
 if isinstance(im,tuple): im=im[0]
 a=im[...,3:4]/255; rgb=(im[...,:3]+np.array([30,20,60])*(1-a)).astype('uint8')
 Image.fromarray(rgb).resize((540,675)).save(f'/home/hatch/workspace/cape-sable-elbow-dec20/frames/f{i:02d}.png')
 print(i,flush=True)
