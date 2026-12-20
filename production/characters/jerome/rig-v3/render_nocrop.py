#!/usr/bin/env python3
"""Jerome v3: v2 rig art/pivots unchanged (owner Dec20 10:14 wrists good
flush cleanest = wrist standard). ONLY fix: NO crop window ever.
Character renders on oversized full-canvas alpha (2400x2000), border
alpha asserted 0 + margin>=40px every frame BEFORE compositing; scene
frame is only bounds, whole layer scaled to fit, never pasted negative,
never boxed. Gate FAILS build on any border touch."""
import json,math,os,subprocess
import numpy as np
from PIL import Image,ImageDraw
import rig2
ROOT=os.path.dirname(os.path.abspath(__file__))
CW,CH,S=2400,2000,1.24
OFF=(CW/2-288*S,300)  # headroom for raised hands, footroom below
def layer(pose):
 p=dict(head_tilt=0,arm_r=0,arm_l=0,fore_r=0,fore_l=0,hand_r=0,hand_l=0,mouth='rest',bob=0,leg_r=0,leg_l=0,shin_r=0,shin_l=0,lean=0);p.update(pose or {})
 c=Image.new('RGBA',(CW,CH),(0,0,0,0));off=(OFF[0]+p['lean']*4,OFF[1]+p['bob'])
 for side in 'rl':
  hip=rig2.PIVOT[f'hip_{side}'];leg=p[f'leg_{side}'];shin=p[f'shin_{side}']
  knee=rig2.rot_pt(rig2.PIVOT[f'knee_{side}'],hip,leg);ankle=rig2.rot_pt(rig2.rot_pt(rig2.PIVOT[f'ankle_{side}'],hip,leg),knee,shin)
  rig2.place(c,f'shoe_{side}',rig2.PIVOT[f'ankle_{side}'],ankle,leg+shin,S,off)
  rig2.place(c,f'shin_{side}',rig2.PIVOT[f'knee_{side}'],knee,leg+shin,S,off)
  rig2.place(c,f'thigh_{side}',hip,hip,leg,S,off)
 rig2.place(c,'pelvis',rig2.PIVOT['hip_r'],rig2.PIVOT['hip_r'],0,S,off)
 for side,sgn in [('r',-1),('l',1)]:  # hand under forearm, wrist pivot = cut end (Jerome standard)
  sh=rig2.PIVOT[f'shoulder_{side}'];arm=sgn*p[f'arm_{side}'];fore=sgn*p[f'fore_{side}'];hand=sgn*p[f'hand_{side}']
  elbow=rig2.rot_pt(rig2.PIVOT[f'elbow_{side}'],sh,arm);wrist=rig2.rot_pt(rig2.rot_pt(rig2.PIVOT[f'wrist_{side}'],sh,arm),elbow,fore)
  rig2.place(c,f'hand_{side}',rig2.PIVOT[f'wrist_{side}'],wrist,arm+fore+hand,S,off)
  rig2.place(c,f'fore_{side}',rig2.PIVOT[f'elbow_{side}'],elbow,arm+fore,S,off)
  rig2.place(c,f'sleeve_{side}',sh,sh,arm,S,off)
 rig2.place(c,'torso',(288,450),(288,450),0,S,off)
 rig2.place(c,'head',rig2.PIVOT['head'],rig2.PIVOT['head'],p['head_tilt'],S,off)
 if p['mouth']!='rest':
  im=rig2.piece('mouth_grill');w=round(rig2.MOUTH_W*S*(1.18 if p['mouth']=='laugh' else 1.0))
  im=im.resize((w,round(im.height*w/im.width*(1.25 if p['mouth']=='laugh' else 1.0))),Image.LANCZOS).rotate(p['head_tilt'],resample=Image.BICUBIC,expand=True)
  mx,my=rig2.rot_pt(rig2.PIVOT['mouth'],rig2.PIVOT['head'],p['head_tilt'])
  c.alpha_composite(im,(round(off[0]+mx*S-im.width/2),round(off[1]+my*S-im.height/2)))
 return c
def check(c,label):
 a=np.asarray(c)[:,:,3];bb=c.getchannel('A').getbbox()
 border=int(max(a[:2].max(),a[-2:].max(),a[:,:2].max(),a[:,-2:].max()))
 margin=min(bb[0],bb[1],CW-bb[2],CH-bb[3])
 assert border==0 and margin>=40,f'CROP WINDOW FAIL {label} border={border} margin={margin} bbox={bb}'
 return {'label':label,'border_alpha':border,'margin_px':int(margin),'bbox':list(bb)}
def frame(pose,label,W=1280,H=720):
 c=layer(pose);info=check(c,label)
 bg=Image.new('RGB',(W,H),(24,18,52));d=ImageDraw.Draw(bg)
 d.ellipse([W/2-300,H-92,W/2+300,H-30],fill=(64,32,120))
 bb=c.getchannel('A').getbbox();ch=c.crop(bb)  # trim transparent only, art untouched
 k=min((H-70)/ch.height,(W-120)/ch.width);ch=ch.resize((round(ch.width*k),round(ch.height*k)),Image.LANCZOS)
 bg.paste(ch,((W-ch.width)//2,H-45-ch.height),ch)  # positive offsets, whole body in frame
 d.text((40,36),'JEROME rig v3 - NO CROP WINDOW - NOT APPROVED',fill=(255,215,120));d.text((40,H-34),label.upper(),fill=(255,255,255))
 return bg,info
if __name__=='__main__':
 os.makedirs(f'{ROOT}/frames',exist_ok=True);os.makedirs(f'{ROOT}/proof',exist_ok=True);os.makedirs(f'{ROOT}/renders',exist_ok=True)
 # extreme pose sweep gate: arms fully up/out, legs split - worst case
 extremes={'arms_up':{'arm_r':140,'arm_l':140,'fore_r':20,'fore_l':20,'hand_r':15,'hand_l':15},
  'arms_out':{'arm_r':90,'arm_l':90},'split':{'leg_r':35,'leg_l':-35,'shin_r':20,'shin_l':20,'arm_r':120,'arm_l':120}}
 checks=[check(layer(p),n) for n,p in extremes.items()]
 seq=[('idle',6),('talk',8),('laugh',8),('raise',8),('arms_up',8),('talk',6),('walk_r',4),('walk_l',4),('walk_r',4),('walk_l',4),('idle',6)]
 poses={**rig2.POSES,**extremes};BASE=dict(head_tilt=0,arm_r=0,arm_l=0,fore_r=0,fore_l=0,hand_r=0,hand_l=0,mouth='rest',bob=0,leg_r=0,leg_l=0,shin_r=0,shin_l=0,lean=0)
 prev={**BASE,**poses['idle']};idx=0
 for name,hold in seq:
  target={**BASE,**poses[name]}
  for f in range(hold):
   t=(f+1)/hold;t=t*t*(3-2*t);p={}
   for k in set(prev)|set(target):
    va,vb=prev.get(k,0),target.get(k,0);p[k]=va+(vb-va)*t if isinstance(va,(int,float)) and isinstance(vb,(int,float)) else (vb if t>0.4 else va)
   p['bob']=p.get('bob',0)-abs(math.sin(f/hold*math.pi))*5
   img,info=frame(p,name);checks.append(info);img.save(f'{ROOT}/frames/{idx:03d}.png');idx+=1
  prev=target
 sheet=Image.new('RGB',(1920,1080),(24,18,52))
 for i,n in enumerate(['idle','talk','laugh','raise','arms_up','walk_r']):
  img,_=frame(poses[n],n,640,540);sheet.paste(img,((i%3)*640,(i//3)*540))
 sheet.save(f'{ROOT}/proof/poses-v3-nocrop.jpg',quality=92)
 # wrist zoom: crop of PROOF image only (display zoom), rig itself never cropped
 img,_=frame(poses['raise'],'raise',1600,1600);img.crop((250,450,1350,1050)).save(f'{ROOT}/proof/zoom-wrists-v3.jpg',quality=92)
 subprocess.run(['ffmpeg','-y','-framerate','8','-i',f'{ROOT}/frames/%03d.png','-f','lavfi','-i','anullsrc=r=44100:cl=stereo','-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-c:a','aac','-shortest',f'{ROOT}/renders/jerome-rig-v3-nocrop-proof.mp4'],check=True,capture_output=True)
 gate={'status':'NOT APPROVED pending owner verdict; concept sheet v3 NOT APPROVED',
  'owner_dec20_1014':'wrists good flush cleanest = wrist standard all characters; square crop window banned forever any character',
  'wrist_standard':{'pivots_front_space':{'wrist_r':rig2.PIVOT['wrist_r'],'wrist_l':rig2.PIVOT['wrist_l']},
   'rule':'hand pivot at wrist cut end, hand under forearm, FK shoulder>elbow>wrist single-axis Euler, native hand scale (no swap rescale), flush overlap under forearm'},
  'no_crop_window':{'character_canvas':[CW,CH],'frames_checked':len(checks),
   'border_alpha_max':max(c['border_alpha'] for c in checks),'min_margin_px':min(c['margin_px'] for c in checks),
   'extreme_poses':checks[:3],'rule':'oversized full-canvas alpha, assert border 0 margin>=40 before composite, whole layer fit scene frame, never negative paste, never character box/clip rect'},
  'pass':True}
 json.dump(gate,open(f'{ROOT}/proof/gate-v3-nocrop.json','w'),indent=1);print(json.dumps(gate,indent=1));print('frames',idx)
