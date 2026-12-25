import json,os,hashlib,shutil,sys
import numpy as np
from PIL import Image
att=sys.argv[1]; pairs=[x.split(':') for x in sys.argv[2:]]
ROOT=os.path.expanduser('~/workspace/cape-jones-rig'); BASE=f'{ROOT}/proof/raw-ib/regen-22-23-25-36'
targets={x['ib']:x for x in json.load(open(f'{ROOT}/proof/raw-ib/targets.json'))}
def ahash16(alpha):
 a=np.asarray(Image.fromarray((alpha>0).astype(np.uint8)*255).resize((16,16),Image.BOX),dtype=float); return (a>a.mean()).flatten()
def ah(p): return ahash16(np.asarray(Image.open(os.path.join(ROOT,p)).convert('RGBA'))[:,:,3])
res=[]
for ib_s,name in pairs:
 ib=int(ib_s)
 im=Image.open(f'{BASE}/gen{att}/{name}').convert('RGB'); assert im.size==(800,1200),(ib,im.size)
 arr=np.asarray(im).astype(np.int16)
 key=(arr[:,:,0]>140)&(arr[:,:,1]<90)&(arr[:,:,2]>100)  # ONE magenta key only
 rgba=np.dstack([np.asarray(im),np.where(key,0,255).astype(np.uint8)])
 stage=f'{BASE}/staging{att}/ib-{ib:03d}.png'; Image.fromarray(rgba,'RGBA').save(stage)
 shutil.copy(f'{ROOT}/assets/inbetween-raw/ib-{ib:03d}.png.gate.json',stage+'.gate.json')
 alpha=rgba[:,:,3]; ys,xs=np.where(alpha>0); bbox=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]
 margins=[bbox[0],bbox[1],800-bbox[2],1200-bbox[3]]
 hh=ahash16(alpha); da=int((hh!=ah(targets[ib]['a_file'])).sum()); db=int((hh!=ah(targets[ib]['b_file'])).sum())
 rec=dict(ib=ib,attempt=int(att),gen=f'proof/raw-ib/regen-22-23-25-36/gen{att}/{name}',bbox=bbox,margins_ltrb=margins,ahash16_dist_a=da,ahash16_dist_b=db,sha256=hashlib.sha256(open(stage,'rb').read()).hexdigest(),metric_pass=bool(min(margins)>=40 and da>0 and db>0))
 res.append(rec); print(ib,bbox,margins,da,db,rec['metric_pass'])
json.dump(res,open(f'{BASE}/qc-attempt{att}.json','w'),indent=1)
contact=Image.new('RGB',(1200,400*len(pairs)),(255,0,255))
for row,(ib_s,name) in enumerate(pairs):
 ib=int(ib_s)
 for col,path in enumerate([f'{BASE}/refs/ib-{ib:03d}-a-magenta.png',f'{BASE}/staging{att}/ib-{ib:03d}.png',f'{BASE}/refs/ib-{ib:03d}-b-magenta.png']):
  im=Image.open(path).convert('RGBA'); im.thumbnail((390,390)); contact.paste(im,(col*400+5,row*400+5),im)
contact.save(f'{BASE}/contact{att}.jpg',quality=92)
