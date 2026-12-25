#!/usr/bin/env python3
import os,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,os.path.expanduser('~/workspace/cape-pantera-round8/scene'))
from jones_common import *
PLATE=Image.open(os.path.expanduser('~/workspace/cape-pantera-round6/composite/work/plate_nojones.png')).convert('RGB')
_a=np.asarray(PLATE,np.float32);_a*=np.array([0.80,0.60,1.30]);PLATE=Image.fromarray(np.clip(_a,0,255).astype(np.uint8))
POSES=[('GUARD_C',GUARD_C),('GUARD_D',GUARD_D),('THINK_C',THINK_C),('STARTLE_C',STARTLE_C)]
sheet=Image.new('RGB',(1280,2*290),(12,8,24));d=ImageDraw.Draw(sheet)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',17)
for j,(name,p) in enumerate(POSES):
 x,y=(j%4)*320,(j//4)*290
 cell=PLATE.crop((180,90,820,650)).resize((320,280))
 fig,ax,fy=jones_fig_a(p)
 sc=0.62;fig2=fig.resize((round(fig.width*sc),round(fig.height*sc)),Image.LANCZOS)
 cell.paste(fig2,(round(150-ax*sc),round(252-fy*sc)),fig2)
 sheet.paste(cell.crop((0,0,320,255)),(x,y))
 d.text((x+8,y+260),name,font=font,fill=(235,225,255))
 a=np.asarray(fig)[...,3]>40;ys,xs=np.nonzero(a)
 print(name,'fig',fig.size,'anchor',round(ax),'right_rel',int(xs.max()-ax),'left_rel',int(xs.min()-ax),flush=True)
sheet.save(os.path.expanduser('~/workspace/cape-pantera-round8/scene/jones-pose-sheet3.png'))
print('done')
