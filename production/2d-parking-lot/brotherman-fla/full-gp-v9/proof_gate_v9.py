import rig9, json, glob
import numpy as np
from PIL import Image, ImageDraw
# proof sheet + zooms elbows/wrists/trap
names=list(rig9.POSES); cols=4; rows=(len(names)+cols-1)//cols
sheet=Image.new('RGBA',(cols*400,rows*520),(24,18,48,255))
for i,n in enumerate(names):
    img,_=rig9.render(rig9.POSES[n]); img=img.resize((400,500),Image.LANCZOS)
    x,y=(i%cols)*400,(i//cols)*520; sheet.alpha_composite(img,(x,y))
    ImageDraw.Draw(sheet).text((x+12,y+8),n,fill=(255,255,255,255))
sheet.convert('RGB').save('proof/poses-v9.jpg',quality=92)
# zoom: flex elbows+wrists, idle wrists, trap_stress neck/shoulder, shrug armpit
panels=[('flex elbows/wrists','flex',(40,120,920,620)),
        ('idle wrists','idle',(40,480,920,820)),
        ('trap_stress neck-shoulder','trap_stress',(180,0,780,480)),
        ('shrug armpit/trap','shrug_tilt',(40,120,920,620))]
zs=Image.new('RGBA',(1600,900),(24,18,48,255))
for i,(label,n,box) in enumerate(panels):
    img,_=rig9.render(rig9.POSES[n]); crop=img.crop(box); crop.thumbnail((790,430))
    x,y=(i%2)*800,(i//2)*450; zs.alpha_composite(crop,(x,y+20))
    ImageDraw.Draw(zs).text((x+12,y+4),label,fill=(255,255,255,255))
zs.convert('RGB').save('proof/zoom-elbow-wrist-trap-v9.jpg',quality=94)
# gate
res={}
bad={}
for p in sorted(glob.glob('pieces/*.png')+glob.glob('pieces/fla/*.png')):
    a=np.array(Image.open(p).convert('RGBA'))[:,:,3]
    border=int(max(a[0].max(),a[-1].max(),a[:,0].max(),a[:,-1].max()))
    if border>10: bad[p]=border
res['border_alpha_bad']=bad
# peg gate: no narrow (<20px) protrusion rows in forearm pieces
for side in 'RL':
    a=np.array(Image.open(f'pieces/forearm_{side}.png'))[:,:,3]>10; w=a.sum(1)
    res[f'forearm_{side}_peg_rows']=int(((w>0)&(w<20)).sum())
    res[f'forearm_{side}_min_nonzero_row_width']=int(w[w>0].min())
# hands swapped + scale + wrist anchor
src=open('rig9.py').read()
res['hands_swapped_registry']='"fist": (0.78, False, True)' in src
res['target_hand_w']=rig9.TARGET_HAND_W
res['swap_hand_sizes']={f'{k}_{s}':rig9.swap_hand_image(k,s)[0].size for k in ('fist','open','grab') for s in 'RL'}
res['swap_hand_anchors']={f'{k}_{s}':rig9.swap_hand_image(k,s)[1] for k in ('fist','open') for s in 'RL'}
# girdle wedge sweep (trap/armpit/neck-shoulder) bg samples + teal smear count in neck region
bg=np.array([24,18,48]); worst=0; teal=0
for upper in range(-150,151,60):
 for shrug in (0,40):
  for tilt in (-30,30):
    pose={"upper_R":upper,"upper_L":-upper,"shrug_R":shrug,"shrug_L":shrug,"head_tilt":tilt}
    img,J=rig9.render(pose); a=np.array(img.convert('RGB')).astype(int)
    neck=np.array(J['neck'])
    for side in 'RL':
        sh=np.array(J[f'sh_{side}']); chest=np.array([480,354])
        for t in np.linspace(0.15,0.85,8):
            for u in np.linspace(0.35,0.75,5):
                p=(neck*(1-t)+sh*t)*(1-u)+chest*u; x,y=int(p[0]),int(p[1])
                if 0<=x<960 and 0<=y<1200 and np.abs(a[y,x]-bg).max()<12: worst+=1
res['girdle_wedge_bg_samples']=worst
img,_=rig9.render(rig9.POSES['trap_stress']); a=np.array(img.convert('RGB')).astype(int)
neckreg=a[180:330,330:630]
res['trap_neck_teal_pixels']=int(((neckreg[:,:,1]>120)&(neckreg[:,:,2]>120)&(neckreg[:,:,0]<110)).sum())
res['pose_errors']={n:rig9.validate_pose(p) for n,p in rig9.POSES.items()}
res['PASS']=(not bad and worst==0 and res['hands_swapped_registry']
  and res['forearm_R_peg_rows']==0 and res['forearm_L_peg_rows']==0
  and not any(res['pose_errors'].values()))
json.dump(res,open('proof/gate-v9.json','w'),indent=1,default=str)
print(json.dumps(res,indent=1,default=str))
