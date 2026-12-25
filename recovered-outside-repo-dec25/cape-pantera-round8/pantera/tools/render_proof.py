import sys,os
sys.path.insert(0,'/home/hatch/workspace/cape-pantera-round7/scene')
sys.path.insert(0,'/home/hatch/workspace/cape-pantera-round7/pantera/tools')
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from render3d import Model,decimate,render_figure
OUT='/home/hatch/workspace/cape-pantera-round8/pantera/proof';os.makedirs(OUT,exist_ok=True)
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def font(s):return ImageFont.truetype(FONT,s)
classic=decimate(Model('/home/hatch/workspace/cape-pantera-round8/pantera/out/classic_V6_warpfix.glb'))
crimson=decimate(Model('/home/hatch/workspace/cape-pantera-round8/pantera/out/crimson_rage_V6_warpfix.glb'))
classic5=decimate(Model('/home/hatch/workspace/cape-pantera-round7/pantera/out/classic_V5_king_skeleton.glb'))
cells=[('classic V6 t3_heavy t0.49 front',classic,'t3_heavy',0.49,0),
('classic V6 t3_heavy yaw-70',classic,'t3_heavy',0.49,-70),
('classic V6 t3_medium t0.39 yaw-70',classic,'t3_medium',0.39,-70),
('classic V6 t3_block t0.12 yaw-70',classic,'t3_block',0.12,-70),
('classic V6 intro_b yaw-70',classic,'intro_b',1.0,-70),
('classic V6 hand_fist_pose front',classic,'hand_fist_pose',0.0,0),
('crimson V6 t3_heavy yaw140 (tail)',crimson,'t3_heavy',0.2,140),
('crimson V6 t3_block yaw-70',crimson,'t3_block',0.75,-70)]
W,H=440,500
sheet=Image.new('RGB',(W*4,H*2+40),(18,14,30));dr=ImageDraw.Draw(sheet)
dr.text((16,10),'Pantera round8 V6 warpfix proof (assembled, performing)',fill=(255,255,255),font=font(22))
for i,(label,model,clip,t,yaw) in enumerate(cells):
 fig=render_figure(model,clip,t,yaw).resize((W,H),Image.LANCZOS)
 bg=Image.new('RGB',(W,H),(42,32,74));bg.paste(fig,(0,0),fig)
 x,y=(i%4)*W,40+(i//4)*H;sheet.paste(bg,(x,y))
 dr.rectangle([x,y,x+W,y+26],fill=(0,0,0));dr.text((x+8,y+5),label,fill=(255,220,120),font=font(15))
 fig.save(f'{OUT}/frame_{i}_{clip}_{yaw}.png')
sheet.save(f'{OUT}/proof_sheet.png')
# V5 vs V6 heavy back view (torso warp zone) + fist hand crop
cells2=[('classic V5 heavy yaw160 back',classic5,'t3_heavy',0.49,160),
('classic V6 heavy yaw160 back',classic,'t3_heavy',0.49,160),
('crimson V5 heavy yaw140 tail',decimate(Model('/home/hatch/workspace/cape-pantera-round7/pantera/out/crimson_rage_V5_king_skeleton.glb')),'t3_heavy',0.2,140),
('crimson V6 heavy yaw140 tail',crimson,'t3_heavy',0.2,140)]
sheet2=Image.new('RGB',(W*4,H+40),(18,14,30));dr=ImageDraw.Draw(sheet2)
dr.text((16,10),'V5 vs V6 same pose (back/torso + tail)',fill=(255,255,255),font=font(22))
for i,(label,model,clip,t,yaw) in enumerate(cells2):
 fig=render_figure(model,clip,t,yaw).resize((W,H),Image.LANCZOS)
 bg=Image.new('RGB',(W,H),(42,32,74));bg.paste(fig,(0,0),fig)
 x,y=i*W,40;sheet2.paste(bg,(x,y))
 dr.rectangle([x,y,x+W,y+26],fill=(0,0,0));dr.text((x+8,y+5),label,fill=(255,220,120),font=font(15))
sheet2.save(f'{OUT}/proof_v5_vs_v6.png')
print('done',os.listdir(OUT))
