#!/usr/bin/env python3
"""Jerome v2 finish: dual GP overlays separate+combined, gate
(border/clip/IoU/fringe), zoom-arms proof, performing video."""
import json, math, os, subprocess
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
import rig2
ROOT=os.path.dirname(os.path.abspath(__file__))
front=rig2.front_img(); mask=rig2.figure_mask(front)
os.makedirs(f'{ROOT}/grease-pencil',exist_ok=True)
front.save(f'{ROOT}/grease-pencil/front-figure.png')
# GP full linework: silhouette edge cyan, inner ink magenta, shadow orange
edge=ndimage.binary_dilation(mask,np.ones((3,3)))&~mask
a=np.asarray(front).astype(int); ink=(a.mean(2)<70)&mask
inner=ndimage.binary_dilation(ink,np.ones((3,3)))&~ink&mask
full=front.copy(); d=ImageDraw.Draw(full)
ys,xs=np.where(inner); 
for y,x in zip(ys[::2],xs[::2]): d.point((x,y),fill=(255,0,200))
ys,xs=np.where(edge)
for y,x in zip(ys,xs): d.point((x,y),fill=(0,220,255))
full.save(f'{ROOT}/grease-pencil/gp-full-linework.png')
def skel(img):
    d=ImageDraw.Draw(img); P=rig2.PIVOT
    for a1,b in [('head','shoulder_r'),('head','shoulder_l'),('shoulder_r','elbow_r'),('elbow_r','wrist_r'),
                 ('shoulder_l','elbow_l'),('elbow_l','wrist_l'),('hip_r','knee_r'),('knee_r','ankle_r'),
                 ('hip_l','knee_l'),('knee_l','ankle_l'),('hip_r','hip_l'),('shoulder_r','shoulder_l')]:
        d.line([P[a1],P[b]],fill=(255,0,255),width=4)
    for k,(x,y) in P.items(): d.ellipse([x-8,y-8,x+8,y+8],outline=(255,255,0),width=3)
    return img
skel(front.copy()).save(f'{ROOT}/grease-pencil/gp-skeleton.png')
skel(full.copy()).save(f'{ROOT}/grease-pencil/gp-combined.png')
json.dump(rig2.PIVOT,open(f'{ROOT}/grease-pencil/landmarks.json','w'),indent=1)
# ---- gate ----
meta=json.load(open(f'{ROOT}/pieces/meta.json'))
border_max=max(v['border_alpha'] for v in meta['pieces'].values())
# arm outer clip: piece extents vs figure-mask extents in arm bands
def mask_extent(y0,y1,x0,x1):
    sub=mask[y0:y1,x0:x1]; ys,xs=np.where(sub)
    return [int(xs.min()+x0),int(ys.min()+y0),int(xs.max()+x0),int(ys.max()+y0)]
arm_check={}
# sleeve_l outer (right) edge must reach figure right edge in sleeve band
for name,(y0,y1,x0,x1,side) in {
 'sleeve_l':(320,520,380,520,'r'),'fore_l':(530,600,400,520,'r'),'hand_l':(610,690,400,520,'r'),
 'sleeve_r':(320,520,80,200,'l'),'fore_r':(530,600,80,190,'l'),'hand_r':(610,690,80,190,'l')}.items():
    ext=mask_extent(y0,y1,x0,x1); bb=meta['pieces'][name]['bbox_front']
    gap=(ext[2]-bb[2]+1) if side=='r' else (bb[0]-ext[0])
    arm_check[name]={'figure_extent':ext,'piece_bbox':bb,'outer_clip_px':int(max(gap,0))}
arm_clip_max=max(v['outer_clip_px'] for v in arm_check.values())
# rest recomposite IoU vs figure mask (render at S=1, off 0 via pieces)
canvas=Image.new('RGBA',front.size,(0,0,0,0))
order=['shoe_r','shin_r','thigh_r','shoe_l','shin_l','thigh_l','pelvis',
       'hand_r','fore_r','sleeve_r','hand_l','fore_l','sleeve_l','torso','head']
piv={'shoe_r':'ankle_r','shin_r':'knee_r','thigh_r':'hip_r','shoe_l':'ankle_l','shin_l':'knee_l',
     'thigh_l':'hip_l','pelvis':'hip_r','hand_r':'wrist_r','fore_r':'elbow_r','sleeve_r':'shoulder_r',
     'hand_l':'wrist_l','fore_l':'elbow_l','sleeve_l':'shoulder_l','torso':'head','head':'head'}
for n in order:
    pv=rig2.PIVOT[piv[n]] if n!='torso' else (288,450)
    rig2.place(canvas,n,pv,pv,0,1.0,(0,0))
rec=np.asarray(canvas)[:,:,3]>128
iou=float((rec&mask).sum()/max((rec|mask).sum(),1))
# navy fringe in pieces
fringe=0
bg_edge=ndimage.binary_dilation(~mask,np.ones((3,3)))&mask  # outer silhouette only
for n in meta['pieces']:
    if n=='mouth_grill': continue
    arr=np.asarray(Image.open(f'{ROOT}/pieces/{n}.png')).astype(int)
    navy=(arr[:,:,2]>arr[:,:,0]+25)&(arr[:,:,0]<60)&(arr[:,:,3]>200)
    ox,oy=meta['pieces'][n]['origin']; h,w=navy.shape
    sub=np.zeros_like(navy); y0,y1=max(0,oy),min(mask.shape[0],oy+h); x0,x1=max(0,ox),min(mask.shape[1],ox+w)
    sub[y0-oy:y1-oy,x0-ox:x1-ox]=bg_edge[y0:y1,x0:x1]
    fringe+=int((navy&sub).sum())
gate={'status':'NOT APPROVED - concept v3 NOT APPROVED, rig v1 SUPERSEDED (owner Dec 20 00:02 CST clipped arms), rig v2 NOT APPROVED pending verdict',
 'method':'whole-figure flood-fill clean-alpha mask partitioned at joints; outer contour = art ink contour, no polygon crop',
 'border_alpha_max':int(border_max),'arm_outer_clip_max_px':int(arm_clip_max),'arm_check':arm_check,
 'rest_recomposite_iou':round(iou,4),'navy_fringe_px':fringe,'pieces':len(meta['pieces']),
 'canonical':meta['canonical'],'baked_LR':True,'single_axis_euler_fk':True,'hand_under_forearm':True,
 'pivot_dots_on_art':False,'dual_gp_overlays':'separate + combined',
 'idle_feet':'opposite','walk':'knees+feet same direction','poses':list(rig2.POSES)}
gate['pass']=bool(border_max==0 and arm_clip_max<=2 and iou>=0.95 and fringe==0)
json.dump(gate,open(f'{ROOT}/proof/gate-v2.json','w'),indent=1); print(json.dumps(gate,indent=1)[:1200])
# zoom arms proof: idle/talk/laugh/raise, both arms cropped big
cells=[]
for name in ['idle','talk','laugh','raise']:
    img=rig2.render(rig2.POSES[name])  # 900x1400, S=1.24 off x~93
    cells.append((name,img.crop((40,330,860,940)).resize((820,610))))
sheet=Image.new('RGB',(1640,1280),(24,18,52)); d=ImageDraw.Draw(sheet)
for i,(name,img) in enumerate(cells):
    x,y=(i%2)*820,(i//2)*640; sheet.paste(img,(x,y+30)); d.text((x+16,y+8),name.upper()+' - arms zoom',fill=(255,215,120))
sheet.save(f'{ROOT}/proof/zoom-arms-v2.jpg',quality=92)
# video performing
seq=[('idle',6),('talk',8),('laugh',8),('raise',8),('talk',6),('walk_r',4),('walk_l',4),('walk_r',4),('walk_l',4),('idle',6)]
os.makedirs(f'{ROOT}/frames',exist_ok=True); idx=0
BASE=dict(head_tilt=0,arm_r=0,arm_l=0,fore_r=0,fore_l=0,hand_r=0,hand_l=0,mouth='rest',bob=0,leg_r=0,leg_l=0,shin_r=0,shin_l=0,lean=0)
prev={**BASE,**rig2.POSES['idle']}
for name,hold in seq:
    target={**BASE,**rig2.POSES[name]}
    for f in range(hold):
        t=(f+1)/hold; t=t*t*(3-2*t); p={}
        for k in set(prev)|set(target):
            va,vb=prev.get(k,0),target.get(k,0)
            p[k]=va+(vb-va)*t if isinstance(va,(int,float)) and isinstance(vb,(int,float)) else (vb if t>0.4 else va)
        p['bob']=p.get('bob',0)-abs(math.sin(f/hold*math.pi))*5
        img=rig2.render(p).resize((540,840))
        canvas=Image.new('RGB',(1280,720),(24,18,52)); canvas.paste(img,((1280-540)//2,-70),img)
        d=ImageDraw.Draw(canvas); d.text((40,40),'JEROME rig v2 - NOT APPROVED',fill=(255,215,120))
        d.text((40,665),name.upper(),fill=(255,255,255))
        canvas.save(f'{ROOT}/frames/{idx:03d}.png'); idx+=1
    prev=target
subprocess.run(['ffmpeg','-y','-framerate','8','-i',f'{ROOT}/frames/%03d.png','-f','lavfi','-i','anullsrc=r=44100:cl=stereo',
 '-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac','-shortest',f'{ROOT}/renders/jerome-rig-v2-proof.mp4'],check=True,capture_output=True)
print('frames',idx,'gate pass',gate['pass'])
