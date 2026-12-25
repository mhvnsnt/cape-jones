import json,os,hashlib,shutil,sys
import numpy as np
from PIL import Image
ROOT=os.path.expanduser('~/workspace/cape-jones-rig')
BASE=f'{ROOT}/proof/raw-ib/regen-single-354-355-gatefail'
# args: ib attempt genfile
ib=int(sys.argv[1]); att=int(sys.argv[2]); name=sys.argv[3]
targets={x['ib']:x for x in json.load(open(f'{ROOT}/proof/raw-ib/targets.json'))}
def ahash16(alpha):
 a=np.asarray(Image.fromarray((alpha>0).astype(np.uint8)*255).resize((16,16),Image.BOX),dtype=float)
 return (a>a.mean()).flatten()
def anchor_hash(p): return ahash16(np.asarray(Image.open(os.path.join(ROOT,p)).convert('RGBA'))[:,:,3])
im=Image.open(os.path.join(BASE,'gen',name)).convert('RGB')
print('gen size',im.size)
assert im.size==(800,1200)
arr=np.asarray(im).astype(np.int16)
key=(arr[:,:,0]>140)&(arr[:,:,1]<90)&(arr[:,:,2]>100)  # ONE magenta key only
rgba=np.dstack([np.asarray(im),np.where(key,0,255).astype(np.uint8)])
stage=f'{BASE}/staging/attempt{att}-ib-{ib:03d}.png'
Image.fromarray(rgba,'RGBA').save(stage)
# sidecar copied from existing ib (same target/sources/cowl_target)
shutil.copy(f'{ROOT}/assets/inbetween-raw/ib-{ib:03d}.png.gate.json', stage+'.gate.json')
alpha=rgba[:,:,3]; ys,xs=np.where(alpha>0); bbox=[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)]
margins=[bbox[0],bbox[1],800-bbox[2],1200-bbox[3]]
hh=ahash16(alpha); da=int((hh!=anchor_hash(targets[ib]['a_file'])).sum()); db=int((hh!=anchor_hash(targets[ib]['b_file'])).sum())
print(dict(ib=ib,attempt=att,gen=name,staging=stage,bbox=bbox,margins_ltrb=margins,center=[(bbox[0]+bbox[2])/2,(bbox[1]+bbox[3])/2],ahash16_dist_a=da,ahash16_dist_b=db,sha256=hashlib.sha256(open(stage,'rb').read()).hexdigest()))
