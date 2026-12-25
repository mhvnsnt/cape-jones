import json,os,hashlib,shutil,sys
import numpy as np
from PIL import Image
ROOT=os.path.expanduser('~/workspace/cape-jones-rig'); BASE=f'{ROOT}/proof/raw-ib/regen-321-324'
att=sys.argv[1]; names=sys.argv[2:6]  # 321..324 filenames in gen/
targets={x['ib']:x for x in json.load(open(f'{ROOT}/proof/raw-ib/targets.json'))}
def ah(alpha):
 a=np.asarray(Image.fromarray((alpha>0).astype(np.uint8)*255).resize((16,16),Image.BOX),dtype=float); return (a>a.mean()).flatten()
def ahp(p): return ah(np.asarray(Image.open(os.path.join(ROOT,p)).convert('RGBA'))[:,:,3])
os.makedirs(f'{BASE}/staging/{att}',exist_ok=True); results=[]
for ib,name in zip((321,322,323,324),names):
 if name=='-': continue
 im=Image.open(os.path.join(BASE,'gen',name)).convert('RGB'); assert im.size==(800,1200)
 arr=np.asarray(im).astype(np.int16); key=(arr[:,:,0]>140)&(arr[:,:,1]<90)&(arr[:,:,2]>100)
 rgba=np.dstack([np.asarray(im),np.where(key,0,255).astype(np.uint8)])
 stage=f'{BASE}/staging/{att}/ib-{ib:03d}.png'; Image.fromarray(rgba,'RGBA').save(stage)
 shutil.copy(f'{ROOT}/assets/inbetween-raw/ib-{ib:03d}.png.gate.json',stage+'.gate.json')
 alpha=rgba[:,:,3]; ys,xs=np.where(alpha>0); bbox=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]
 margins=[bbox[0],bbox[1],800-bbox[2],1200-bbox[3]]; hh=ah(alpha)
 da=int((hh!=ahp(targets[ib]['a_file'])).sum()); db=int((hh!=ahp(targets[ib]['b_file'])).sum())
 rec=dict(ib=ib,attempt=att,yaw_mid=targets[ib]['yaw_mid'],pitch_mid=targets[ib]['pitch_mid'],a_label=targets[ib]['a_label'],b_label=targets[ib]['b_label'],gen=f'proof/raw-ib/regen-321-324/gen/{name}',staging=f'proof/raw-ib/regen-321-324/staging/{att}/ib-{ib:03d}.png',size=[800,1200],bbox=bbox,margins_ltrb=margins,center=[(bbox[0]+bbox[2])/2,(bbox[1]+bbox[3])/2],ahash16_dist_a=da,ahash16_dist_b=db,sha256=hashlib.sha256(open(stage,'rb').read()).hexdigest(),metric_pass=bool(min(margins)>=40 and da>0 and db>0))
 results.append(rec); print(ib,bbox,margins,'ahash',da,db,'metric',rec['metric_pass'])
json.dump(results,open(f'{BASE}/qc-metric-{att}.json','w'),indent=1)
contact=Image.new('RGB',(1200,1200),(255,0,255))
for row,ib in enumerate((321,322,323,324)):
 for col,path in enumerate([f'{BASE}/refs/ib-{ib}-a-magenta.png',f'{BASE}/staging/{att}/ib-{ib:03d}.png',f'{BASE}/refs/ib-{ib}-b-magenta.png']):
  if not os.path.exists(path): continue
  im=Image.open(path).convert('RGBA'); im.thumbnail((390,290)); contact.paste(im,(col*400+5,row*300+5),im)
contact.save(f'{BASE}/contact-{att}.jpg',quality=92)
