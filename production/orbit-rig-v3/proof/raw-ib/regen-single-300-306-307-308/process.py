import json,os,hashlib,shutil
import numpy as np
from PIL import Image
ROOT=os.path.expanduser('~/workspace/cape-jones-rig')
BASE=f'{ROOT}/proof/raw-ib/regen-single-300-306-307-308'
GEN={300:'media-generation-create-one-single-panel-image-0-ed386150-401c-4173-b36c-06e85a6abfd2.webp',
308:'media-generation-create-one-single-panel-image-0-7bf45bfa-15da-4c3d-983f-6113767be25d.webp'}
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
 # sidecar for gate (same declaration as existing asset)
 decl=json.load(open(f'{ROOT}/assets/inbetween-raw/ib-{ib:03d}.png.gate.json'))
 json.dump(decl,open(stage+'.gate.json','w'),indent=1)
 alpha=rgba[:,:,3]; ys,xs=np.where(alpha>0); bbox=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]
 margins=[bbox[0],bbox[1],800-bbox[2],1200-bbox[3]]
 hh=ahash16(alpha); da=int((hh!=anchor_hash(targets[ib]['a_file'])).sum()); db=int((hh!=anchor_hash(targets[ib]['b_file'])).sum())
 r,g,b=arr[:,:,0],arr[:,:,1],arr[:,:,2]
 fringe=int(((alpha>0)&(r>100)&(g<120)&(b>80)&(r>g+40)&(b>g+20)).sum())
 rec=dict(ib=ib,yaw_mid=targets[ib]['yaw_mid'],pitch_mid=targets[ib]['pitch_mid'],gen=name,bbox=bbox,margins_ltrb=margins,center=[(bbox[0]+bbox[2])/2,(bbox[1]+bbox[3])/2],ahash16_dist_a=da,ahash16_dist_b=db,magenta_fringe_opaque_px=fringe,sha256=hashlib.sha256(open(stage,'rb').read()).hexdigest(),metric_pass=bool(min(margins)>=40 and da>0 and db>0))
 results.append(rec); print(rec)
json.dump(results,open(f'{BASE}/qc-metric.json','w'),indent=1)
