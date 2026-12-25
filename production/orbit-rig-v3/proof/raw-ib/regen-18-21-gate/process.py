import json, os, hashlib, shutil
import numpy as np
from PIL import Image
ROOT=os.path.expanduser('~/workspace/cape-jones-rig')
BASE=f'{ROOT}/proof/raw-ib/regen-18-21-gate'
GEN=[(18,'media-generation-create-one-single-panel-image-0-ffbc7db2-a542-4e35-87d1-e568fa946b86.webp'),
(19,'media-generation-create-one-single-panel-image-0-e6fb58a4-6f29-47c2-97ef-9dd3b7183727.webp'),
(20,'media-generation-create-one-single-panel-image-0-7646c850-96af-4050-b065-f77c5c998254.webp'),
(21,'media-generation-create-one-single-panel-image-0-fd9b7c20-e383-4618-a032-c47262636cd6.webp')]
targets={x['ib']:x for x in json.load(open(f'{ROOT}/proof/raw-ib/targets.json'))}
def ahash16(alpha):
    a=np.asarray(Image.fromarray((alpha>0).astype(np.uint8)*255).resize((16,16),Image.BOX),dtype=float)
    return (a>a.mean()).flatten()
def anchor_hash(path):
    return ahash16(np.asarray(Image.open(os.path.join(ROOT,path)).convert('RGBA'))[:,:,3])
results=[]
for ib,name in GEN:
    im=Image.open(os.path.join(BASE,'gen',name)).convert('RGB')
    assert im.size==(800,1200),(ib,im.size)
    arr=np.asarray(im).astype(np.int16)
    key=(arr[:,:,0]>140)&(arr[:,:,1]<90)&(arr[:,:,2]>100)  # ONE magenta key only
    rgba=np.dstack([np.asarray(im), np.where(key,0,255).astype(np.uint8)])
    out=Image.fromarray(rgba,'RGBA')
    stage=f'{BASE}/staging/ib-{ib:03d}.png'; out.save(stage)
    shutil.copyfile(f'{ROOT}/assets/inbetween-raw/ib-{ib:03d}.png.gate.json', stage+'.gate.json')
    alpha=rgba[:,:,3]; ys,xs=np.where(alpha>0)
    bbox=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]
    margins=[bbox[0],bbox[1],800-bbox[2],1200-bbox[3]]
    hh=ahash16(alpha)
    da=int((hh!=anchor_hash(targets[ib]['a_file'])).sum()); db=int((hh!=anchor_hash(targets[ib]['b_file'])).sum())
    corners=[im.getpixel(p) for p in [(0,0),(799,0),(0,1199),(799,1199)]]
    rec=dict(ib=ib,yaw_mid=targets[ib]['yaw_mid'],pitch_mid=targets[ib]['pitch_mid'],a_label=targets[ib]['a_label'],b_label=targets[ib]['b_label'],
      gen=f'proof/raw-ib/regen-18-21-gate/gen/{name}',staging=f'proof/raw-ib/regen-18-21-gate/staging/ib-{ib:03d}.png',
      size=[800,1200],bbox=bbox,margins_ltrb=margins,center=[(bbox[0]+bbox[2])/2,(bbox[1]+bbox[3])/2],
      ahash16_dist_a=da,ahash16_dist_b=db,corners_rgb=[list(c) for c in corners],
      sha256=hashlib.sha256(open(stage,'rb').read()).hexdigest(),
      metric_pass=bool(min(margins)>=40 and da>0 and db>0))
    results.append(rec); print(ib,'bbox',bbox,'margins',margins,'center',rec['center'],'ahash',da,db,'corners',corners,'metric',rec['metric_pass'])
json.dump(results,open(f'{BASE}/qc-metric.json','w'),indent=1)
contact=Image.new('RGB',(1200,1600),(255,0,255))
for row,ib in enumerate([18,19,20,21]):
    paths=[f'{BASE}/refs/ib-{ib:03d}-a-magenta.png',f'{BASE}/staging/ib-{ib:03d}.png',f'{BASE}/refs/ib-{ib:03d}-b-magenta.png']
    for col,path in enumerate(paths):
        im=Image.open(path).convert('RGBA'); th=im.copy(); th.thumbnail((390,390))
        contact.paste(th,(col*400+5,row*400+5),th)
contact.save(f'{BASE}/contact.jpg',quality=92)
print('contact saved')
