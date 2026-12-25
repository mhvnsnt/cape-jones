#!/usr/bin/env python3
import os,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,os.path.expanduser('~/workspace/cape-pantera-round8/scene'))
from jones_common import *
PLATE=Image.open(os.path.expanduser('~/workspace/cape-pantera-round6/composite/work/plate_nojones.png')).convert('RGB')
_a=np.asarray(PLATE,np.float32);_a*=np.array([0.80,0.60,1.30]);PLATE=Image.fromarray(np.clip(_a,0,255).astype(np.uint8))
POSES=[('GUARD',GUARD),('GUARD_B',GUARD_B),('RECOIL',RECOIL),('RECOIL_B',RECOIL_B),
 ('STARTLE',STARTLE),('POINT',POINT),('TALK',TALK),('PUNCH',PUNCH),
 ('COCKED',COCKED),('TIRED',TIRED),('HANDS_UP',HANDS_UP),('THINK',THINK)]
sheet=Image.new('RGB',(1280,3*260),(12,8,24));d=ImageDraw.Draw(sheet)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',17)
for j,(name,p) in enumerate(POSES):
 x,y=(j%4)*320,(j//4)*260
 cell=PLATE.crop((180,120,820,660)).resize((320,270))
 fig=jones_fig(p,h=215)
 cell.paste(fig,(160-fig.width//2,238-fig.height),fig)
 sheet.paste(cell.crop((0,0,320,225)),(x,y))
 d.text((x+8,y+230),name,font=font,fill=(235,225,255))
 print(name,'fig w',fig.width,flush=True)
sheet.save(os.path.expanduser('~/workspace/cape-pantera-round8/scene/jones-pose-sheet.png'))
print('done')
