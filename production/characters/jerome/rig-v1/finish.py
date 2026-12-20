import json, math, os, subprocess
import numpy as np
from PIL import Image, ImageDraw
import rig
ROOT=os.path.dirname(os.path.abspath(__file__))
os.makedirs(f'{ROOT}/grease-pencil',exist_ok=True); os.makedirs(f'{ROOT}/renders',exist_ok=True)
front=rig.front_img().resize((560,1002))
front.save(f'{ROOT}/grease-pencil/front-figure.png')
a=np.asarray(front).astype(int); ink=(a.mean(2)<90)
from scipy import ndimage
edge=ndimage.binary_dilation(ink,np.ones((3,3)))&~ink
full=front.copy(); d=ImageDraw.Draw(full)
ys,xs=np.where(edge)
for y,x in zip(ys[::2],xs[::2]): d.point((x,y),fill=(0,220,255))
sh=(a.mean(2)>30)&(a.mean(2)<110); ys,xs=np.where(sh)
for y,x in zip(ys[::6],xs[::6]): d.point((x,y),fill=(255,140,0))
full.save(f'{ROOT}/grease-pencil/gp-full-linework.png')
sc=560/595
pts={k:(round(v[0]*sc),round(v[1]*1002/1065)) for k,v in rig.PIVOT.items()}
def skel(img):
    d=ImageDraw.Draw(img)
    for a1,b in [('head','shoulder_r'),('head','shoulder_l'),('shoulder_r','elbow_r'),('elbow_r','wrist_r'),
                 ('shoulder_l','elbow_l'),('elbow_l','wrist_l'),('hip_r','knee_r'),('knee_r','ankle_r'),
                 ('hip_l','knee_l'),('knee_l','ankle_l'),('hip_r','hip_l')]:
        d.line([pts[a1],pts[b]],fill=(255,0,255),width=4)
    for k,(x,y) in pts.items(): d.ellipse([x-8,y-8,x+8,y+8],outline=(255,255,0),width=3)
    return img
skel(front.copy()).save(f'{ROOT}/grease-pencil/gp-skeleton.png')
skel(full.copy()).save(f'{ROOT}/grease-pencil/gp-combined.png')
json.dump(pts,open(f'{ROOT}/grease-pencil/landmarks.json','w'),indent=1)
meta=json.load(open(f'{ROOT}/pieces/meta.json'))
gate={'status':'NOT APPROVED - concept sheet v3 NOT APPROVED, rig v1 NOT APPROVED, owner verdict pending',
 'border_alpha_max':max(v['border_alpha'] for v in meta['pieces'].values()),
 'pieces':len(meta['pieces']),'canonical':meta['canonical'],
 'baked_LR':True,'single_axis_euler':True,'hand_under_forearm':True,'pivot_dots_on_art':False,
 'idle_feet':'opposite (R shoe out-left, L shoe front)','walk':'knees+feet same direction, hip rotation',
 'facing':'front gate PASS','poses':list(rig.POSES),
 'canon':['Florida wicks','sunglasses','tattoos','open leopard jacket','diamond grill swaps','black/gold cross pendant']}
gate['pass']=gate['border_alpha_max']==0
json.dump(gate,open(f'{ROOT}/proof/gate-v1.json','w'),indent=1); print(gate)
# proof video: idle/talk/laugh/point/walk interpolated
seq=[('idle',5),('talk',6),('laugh',6),('point',6),('walk_r',4),('walk_l',4),('walk_r',4),('walk_l',4),('idle',5)]
os.makedirs(f'{ROOT}/frames',exist_ok=True); idx=0; BASE=dict(head_tilt=0,arm_r=0,arm_l=0,fore_r=0,fore_l=0,hand_r='open',hand_l='open',mouth='rest',bob=0,leg_r=0,leg_l=0,shin_r=0,shin_l=0,lean=0); prev={**BASE,**rig.POSES['idle']}
for name,hold in seq:
    target={**BASE,**rig.POSES[name]}
    for f in range(hold):
        t=(f+1)/hold; p={}
        for k in set(prev)|set(target):
            va,vb=prev.get(k,0),target.get(k,0)
            p[k]=va+(vb-va)*t if isinstance(va,(int,float)) and isinstance(vb,(int,float)) else (vb if t>0.4 else va)
        p['bob']=p.get('bob',0)-abs(math.sin(f/hold*math.pi))*6
        img=rig.render(p).resize((540,840))
        canvas=Image.new('RGB',(1280,720),(24,18,52))
        canvas.paste(img,((1280-540)//2,-70),img)
        d=ImageDraw.Draw(canvas)
        d.text((40,40),'JEROME rig v1 - NOT APPROVED',fill=(255,215,120))
        d.text((40,665),name.upper(),fill=(255,255,255))
        canvas.save(f'{ROOT}/frames/{idx:03d}.png'); idx+=1
    prev=target
subprocess.run(['ffmpeg','-y','-framerate','8','-i',f'{ROOT}/frames/%03d.png','-f','lavfi','-i','anullsrc=r=44100:cl=stereo',
 '-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac','-shortest',f'{ROOT}/renders/jerome-rig-v1-proof.mp4'],check=True,capture_output=True)
print('frames',idx)
