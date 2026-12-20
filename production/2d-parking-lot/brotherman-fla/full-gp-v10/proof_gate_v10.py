import rig10, json, glob
import numpy as np
from PIL import Image, ImageDraw
names=list(rig10.POSES); cols=4; rows=(len(names)+cols-1)//cols
sheet=Image.new('RGBA',(cols*400,rows*520),(24,18,48,255))
for i,n in enumerate(names):
    img,_=rig10.render(rig10.POSES[n]); img=img.resize((400,500),Image.LANCZOS)
    x,y=(i%cols)*400,(i//cols)*520; sheet.alpha_composite(img,(x,y))
    ImageDraw.Draw(sheet).text((x+12,y+8),n,fill=(255,255,255,255))
sheet.convert('RGB').save('proof/poses-v10.jpg',quality=92)
panels=[('flex pec-deltoid/elbow','flex',(80,20,880,620)),('idle belt/chin','idle',(80,20,880,720)),
('shrug trap/tank-shoulder','shrug_tilt',(80,20,880,620)),('trap_stress','trap_stress',(80,20,880,620))]
zs=Image.new('RGBA',(1600,1200),(24,18,48,255))
for i,(label,n,box) in enumerate(panels):
    img,_=rig10.render(rig10.POSES[n]); crop=img.crop(box); crop.thumbnail((790,570))
    x,y=(i%2)*800,(i//2)*600; zs.alpha_composite(crop,(x,y+20))
    ImageDraw.Draw(zs).text((x+12,y+4),label,fill=(255,255,255,255))
zs.convert('RGB').save('proof/zoom-girdle-belt-chin-v10.jpg',quality=94)
res={}; bad={}
for p in sorted(glob.glob('pieces/*.png')+glob.glob('pieces/fla/*.png')):
    a=np.array(Image.open(p).convert('RGBA'))[:,:,3]
    b=int(max(a[0].max(),a[-1].max(),a[:,0].max(),a[:,-1].max()))
    if b>10: bad[p]=b
res['border_alpha_bad']=bad
fix=json.load(open('proof/fix-v10-report.json')); res['fix']=fix
bg=np.array([24,18,48]); worst=0; chin_teal=0
for upper in range(-120,121,40):
 for shrug in (0,40):
  pose={"upper_R":upper,"upper_L":-upper,"shrug_R":shrug,"shrug_L":shrug,"head_tilt":20}
  img,J=rig10.render(pose); a=np.array(img.convert('RGB')).astype(int)
  neck=np.array(J['neck'])
  for side in 'RL':
    sh=np.array(J[f'sh_{side}']); el=np.array(J[f'el_{side}']); chest=np.array([480+( -110 if side=='R' else 110),360])
    for t in np.linspace(0.1,0.9,9):
        for u in np.linspace(0.3,0.6,4):
            p=(chest*(1-t)+ (sh*0.6+el*0.4)*t)*(1-u*0.3)+neck*(u*0.3)
            x,y=int(p[0]),int(p[1])
            if 0<=x<960 and 0<=y<1200 and np.abs(a[y,x]-bg).max()<12: worst+=1
  reg=a[232:252,462:502]
  chin_teal+=int(((reg[:,:,1]>110)&(reg[:,:,2]>110)&(reg[:,:,0]<120)).sum())
res['pec_deltoid_wedge_bg_samples']=worst
res['chin_neck_teal_pixels_sweep']=chin_teal
res['pose_errors']={n:rig10.validate_pose(p) for n,p in rig10.POSES.items()}
res['PASS']=(not bad and worst==0 and chin_teal==0 and fix['belt_band_blue_remaining']==0 and fix['neck_teal_remaining']==0 and not any(res['pose_errors'].values()))
json.dump(res,open('proof/gate-v10.json','w'),indent=1,default=str)
print(json.dumps(res,indent=1,default=str))
