import json,os,hashlib,shutil
import numpy as np
from PIL import Image
ROOT=os.path.expanduser('~/workspace/cape-jones-rig')
BASE=f'{ROOT}/proof/raw-ib/regen-single-0-2-4-7'
GEN={0:'media-generation-create-one-single-panel-image-0-b2c25585-a401-46bc-8d8b-50091873ce58.webp',
2:'media-generation-create-one-single-panel-image-0-fdf01c8a-c1d9-450b-b906-9ef486024fa2.webp',
4:'media-generation-create-one-single-panel-image-0-34462027-c854-4219-88df-17617d224975.webp',
7:'media-generation-create-one-single-panel-image-0-8b657d84-178f-4672-97b2-0deda0bc87b9.webp'}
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
 key=(arr[:,:,0]>140)&(arr[:,:,1]<90)&(arr[:,:,2]>100)  # ONE magenta key only
 rgba=np.dstack([np.asarray(im),np.where(key,0,255).astype(np.uint8)])
 out=Image.fromarray(rgba,'RGBA'); stage=f'{BASE}/staging/ib-{ib:03d}.png'; out.save(stage)
 shutil.copy(f'{ROOT}/assets/inbetween-raw/ib-{ib:03d}.png.gate.json', stage+'.gate.json')
 alpha=rgba[:,:,3]; ys,xs=np.where(alpha>0); bbox=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]
 margins=[bbox[0],bbox[1],800-bbox[2],1200-bbox[3]]
 hh=ahash16(alpha); da=int((hh!=anchor_hash(targets[ib]['a_file'])).sum()); db=int((hh!=anchor_hash(targets[ib]['b_file'])).sum())
 rec=dict(ib=ib,gen=name,bbox=bbox,margins_ltrb=margins,ahash16_dist_a=da,ahash16_dist_b=db,sha256=hashlib.sha256(open(stage,'rb').read()).hexdigest())
 results.append(rec); print(rec)
json.dump(results,open(f'{BASE}/qc-metric.json','w'),indent=1)
# contact A|new|B on magenta
contact=Image.new('RGB',(1200,1600),(255,0,255))
for row,ib in enumerate([0,2,4,7]):
 for col,path in enumerate([f'{BASE}/refs/ib-{ib:03d}-a-magenta.png',f'{BASE}/staging/ib-{ib:03d}.png',f'{BASE}/refs/ib-{ib:03d}-b-magenta.png']):
  im=Image.open(path).convert('RGBA'); im.thumbnail((390,390)); contact.paste(im,(col*400+5,row*400+5),im)
contact.save(f'{BASE}/contact.jpg',quality=92)
