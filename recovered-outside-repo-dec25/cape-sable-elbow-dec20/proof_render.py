import os,sys,math
os.environ['CHAR']='sable'; sys.path.insert(0,'sable')
import rig
from PIL import Image,ImageDraw
import numpy as np
poses={
 'neutral': rig.Pose(),
 'arms_up': rig.Pose(angles=dict(upper_arm_L=140,upper_arm_R=-140,forearm_L=-20,forearm_R=20)),
 'flex': rig.Pose(angles=dict(upper_arm_L=70,upper_arm_R=-70,forearm_L=-120,forearm_R=120)),
 'dance': rig.Pose(angles=dict(upper_arm_L=100,upper_arm_R=-30,forearm_L=-60,forearm_R=80),eye_L='closed',eye_R='closed'),
}
os.makedirs('proof',exist_ok=True)
tiles=[]
for name,pose in poses.items():
 im=rig.render_character(pose)
 if isinstance(im,tuple): im=im[0]
 a=im[...,3:4]/255; rgb=(im[...,:3]+np.array([30,20,60])*(1-a)).astype('uint8')
 img=Image.fromarray(rgb); img.save(f'proof/pose-{name}.png')
 t=img.resize((360,450)); d=ImageDraw.Draw(t); d.text((8,8),name,fill=(255,255,0)); tiles.append(t)
sheet=Image.new('RGB',(720,900)); 
for i,t in enumerate(tiles): sheet.paste(t,((i%2)*360,(i//2)*450))
sheet.save('proof/poses-elbow.jpg',quality=88)
# elbow zoom neutral+flex crops around elbows: use full res crop center sides
for name in ['neutral','flex']:
 img=Image.open(f'proof/pose-{name}.png')
 img.crop((80,380,1000,820)).resize((920,440)).save(f'proof/zoom-{name}.png')
print('done')
