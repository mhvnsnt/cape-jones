import json,os,hashlib,shutil
import numpy as np
from PIL import Image
ROOT=os.path.expanduser('~/workspace/cape-jones-rig')
BASE=f'{ROOT}/proof/raw-ib/regen-259-262-single'
GEN={259:'media-generation-create-one-single-panel-image-0-0974581f-5fa5-4f19-93ec-c42d76a422d5.webp',
260:'media-generation-create-one-single-panel-image-0-8e5ddd90-f41a-48fb-8a01-a0dfd7fc2f4d.webp',
261:'media-generation-create-one-single-panel-image-0-ff121268-7901-4abe-9d00-5d4b009ca157.webp',
262:'media-generation-create-one-single-panel-image-0-35f3bc2c-ad6e-481e-a7cb-b103ea0d91f5.webp'}
targets={x['ib']:x for x in json.load(open(f'{ROOT}/proof/raw-ib/targets.json'))}
def ahash16(alpha):
 a=np.asarray(Image.fromarray((alpha>0).astype(np.uint8)*255).resize((16,16),Image.BOX),dtype=float)
 return (a>a.mean()).flatten()
def anchor_hash(p): return ahash16(np.asarray(Image.open(os.path.join(ROOT,p)).convert('RGBA'))[:,:,3])
results=[]
for ib,name in GEN.items():
 im=Image.open(os.path.join(BASE,'gen',name)).convert('RGB')
 assert im.size==(800,1200),(ib,im.size)
 arr=np.asarray(im).astype(np.int16)
 key=(arr[:,:,0]>140)&(arr[:,:,1]<90)&(arr[:,:,2]>100) # ONE magenta key only
 rgba=np.dstack([np.asarray(im),np.where(key,0,255).astype(np.uint8)])
 stage=f'{BASE}/staging/ib-{ib:03d}.png'; Image.fromarray(rgba,'RGBA').save(stage)
 # gate sidecar copied from existing asset (same target/sources)
 shutil.copy(f'{ROOT}/assets/inbetween-raw/ib-{ib:03d}.png.gate.json',stage+'.gate.json')
 alpha=rgba[:,:,3]; ys,xs=np.where(alpha>0)
 bbox=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]
 margins=[bbox[0],bbox[1],800-bbox[2],1200-bbox[3]]
 hh=ahash16(alpha); da=int((hh!=anchor_hash(targets[ib]['a_file'])).sum()); db=int((hh!=anchor_hash(targets[ib]['b_file'])).sum())
 rec=dict(ib=ib,yaw_mid=targets[ib]['yaw_mid'],pitch_mid=targets[ib]['pitch_mid'],a_label=targets[ib]['a_label'],b_label=targets[ib]['b_label'],
  gen=f'proof/raw-ib/regen-259-262-single/gen/{name}',staging=f'proof/raw-ib/regen-259-262-single/staging/ib-{ib:03d}.png',
  size=[800,1200],bbox=bbox,margins_ltrb=margins,center=[(bbox[0]+bbox[2])/2,(bbox[1]+bbox[3])/2],
  ahash16_dist_a=da,ahash16_dist_b=db,sha256=hashlib.sha256(open(stage,'rb').read()).hexdigest())
 results.append(rec); print(rec)
json.dump(results,open(f'{BASE}/qc-metric.json','w'),indent=1)
# contact A|new|B rows proof only
contact=Image.new('RGB',(1200,1600),(255,0,255))
for row,ib in enumerate([259,260,261,262]):
 for col,path in enumerate([f'{BASE}/refs/ib-{ib}-a-magenta.png',f'{BASE}/staging/ib-{ib:03d}.png',f'{BASE}/refs/ib-{ib}-b-magenta.png']):
  im=Image.open(path).convert('RGBA'); im.thumbnail((390,390)); contact.paste(im,(col*400+5,row*400+5),im)
contact.save(f'{BASE}/contact.jpg',quality=92)
