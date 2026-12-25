import json,os,hashlib
import numpy as np
from PIL import Image
ROOT=os.path.expanduser('~/workspace/cape-jones-rig')
BASE=f'{ROOT}/proof/raw-ib/regen-164-177-178-179'
GEN={164:'media-generation-create-one-single-panel-image-0-60d76433-9f12-4bf4-88c5-18548e78b6b2.webp',
177:'media-generation-create-one-single-panel-image-0-70fa7ca2-e813-403f-8a60-1f12f819ac64.webp',
178:'media-generation-create-one-single-panel-image-0-43682229-7271-48fd-9cd7-76122cb90f09.webp',
179:'media-generation-create-one-single-panel-image-0-9013e82a-8814-4318-952f-41528f714d1b.webp'}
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
 alpha=rgba[:,:,3]; ys,xs=np.where(alpha>0); bbox=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]
 margins=[bbox[0],bbox[1],800-bbox[2],1200-bbox[3]]; cx=(bbox[0]+bbox[2])/2; cy=(bbox[1]+bbox[3])/2
 hh=ahash16(alpha); da=int((hh!=anchor_hash(targets[ib]['a_file'])).sum()); db=int((hh!=anchor_hash(targets[ib]['b_file'])).sum())
 r,g,b=arr[:,:,0],arr[:,:,1],arr[:,:,2]
 # cowl mode same mask as gate
 pmask=(alpha>80)&(r>g+8)&(b>g+8)&(r<210)&(b<210)&(np.asarray(im).max(axis=2)>35)
 px=np.asarray(im)[pmask]; vals,counts=np.unique(px,axis=0,return_counts=True); mode=[int(x) for x in vals[counts.argmax()]]
 rec=dict(ib=ib,yaw_mid=targets[ib]['yaw_mid'],pitch_mid=targets[ib]['pitch_mid'],a_label=targets[ib]['a_label'],b_label=targets[ib]['b_label'],gen=f'proof/raw-ib/regen-164-177-178-179/gen/{name}',staging=f'proof/raw-ib/regen-164-177-178-179/staging/ib-{ib:03d}.png',size=[800,1200],bbox=bbox,margins_ltrb=margins,center=[cx,cy],ahash16_dist_a=da,ahash16_dist_b=db,cowl_mode=mode,cowl_delta=[abs(mode[i]-[90,30,90][i]) for i in range(3)],sha256=hashlib.sha256(open(stage,'rb').read()).hexdigest(),metric_pass=bool(min(margins)>=40 and da>0 and db>0))
 results.append(rec); print(ib,bbox,margins,cx,cy,da,db,'cowl',mode,rec['metric_pass'])
json.dump(results,open(f'{BASE}/qc-metric.json','w'),indent=1)
contact=Image.new('RGB',(1200,1600),(255,0,255))
for row,ib in enumerate([164,177,178,179]):
 for col,path in enumerate([f'{BASE}/refs/ib-{ib:03d}-a-magenta.png',f'{BASE}/staging/ib-{ib:03d}.png',f'{BASE}/refs/ib-{ib:03d}-b-magenta.png']):
  im=Image.open(path).convert('RGBA'); im.thumbnail((390,390)); contact.paste(im,(col*400+5,row*400+5),im)
contact.save(f'{BASE}/contact.jpg',quality=92)
print('contact')
