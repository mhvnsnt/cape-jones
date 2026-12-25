import json,os,hashlib,shutil
import numpy as np
from PIL import Image
ROOT=os.path.expanduser('~/workspace/cape-jones-rig')
BASE=f'{ROOT}/proof/raw-ib/regen-22-23-25-36'
GEN={22:'media-generation-single-panel-only-exactly-one-0-49fc11f2-6be3-4f14-b9f4-2bc191d7d05c.webp',
23:'media-generation-single-panel-only-exactly-one-0-df1e9ac7-1923-4b39-ab5e-1a4f34adfc56.webp',
25:'media-generation-single-panel-only-exactly-one-0-4c8d07fd-7e64-4ad7-b155-86d6e3e6fea1.webp',
36:'media-generation-single-panel-only-exactly-one-0-43e12e4d-23f7-4699-8e57-3bcd94c639d8.webp'}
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
 key=(arr[:,:,0]>140)&(arr[:,:,1]<90)&(arr[:,:,2]>100)  # ONE magenta key only; no crop/resize/palette/smooth/warp/flood/handfill
 rgba=np.dstack([np.asarray(im),np.where(key,0,255).astype(np.uint8)])
 out=Image.fromarray(rgba,'RGBA'); stage=f'{BASE}/staging/ib-{ib:03d}.png'; out.save(stage)
 shutil.copy(f'{ROOT}/assets/inbetween-raw/ib-{ib:03d}.png.gate.json', stage+'.gate.json')
 alpha=rgba[:,:,3]; ys,xs=np.where(alpha>0); bbox=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]
 margins=[bbox[0],bbox[1],800-bbox[2],1200-bbox[3]]; cx=(bbox[0]+bbox[2])/2; cy=(bbox[1]+bbox[3])/2
 hh=ahash16(alpha); da=int((hh!=anchor_hash(targets[ib]['a_file'])).sum()); db=int((hh!=anchor_hash(targets[ib]['b_file'])).sum())
 r,g,b=arr[:,:,0],arr[:,:,1],arr[:,:,2]
 fringe=int(((alpha>0)&(r>100)&(g<120)&(b>80)&(r>g+40)&(b>g+20)).sum())
 corners=[list(im.getpixel(p)) for p in [(0,0),(799,0),(0,1199),(799,1199)]]
 rec=dict(ib=ib,yaw_mid=targets[ib]['yaw_mid'],pitch_mid=targets[ib]['pitch_mid'],a_label=targets[ib]['a_label'],b_label=targets[ib]['b_label'],gen=f'proof/raw-ib/regen-22-23-25-36/gen/{name}',staging=f'proof/raw-ib/regen-22-23-25-36/staging/ib-{ib:03d}.png',size=[800,1200],bbox=bbox,width=bbox[2]-bbox[0],height=bbox[3]-bbox[1],margins_ltrb=margins,center=[cx,cy],ahash16_dist_a=da,ahash16_dist_b=db,magenta_fringe_opaque_px=fringe,corners_rgb=corners,sha256=hashlib.sha256(open(stage,'rb').read()).hexdigest(),metric_pass=bool(min(margins)>=40 and da>0 and db>0))
 results.append(rec); print(ib,bbox,margins,cx,cy,da,db,fringe,corners,rec['metric_pass'])
json.dump(results,open(f'{BASE}/qc-metric.json','w'),indent=1)
contact=Image.new('RGB',(1200,1600),(255,0,255))
for row,ib in enumerate([22,23,25,36]):
 for col,path in enumerate([f'{BASE}/refs/ib-{ib:03d}-a-magenta.png',f'{BASE}/staging/ib-{ib:03d}.png',f'{BASE}/refs/ib-{ib:03d}-b-magenta.png']):
  im=Image.open(path).convert('RGBA'); im.thumbnail((390,390)); contact.paste(im,(col*400+5,row*400+5),im)
contact.save(f'{BASE}/contact.jpg',quality=92)
print('contact')
