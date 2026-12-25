import json,os,sys,hashlib,shutil
import numpy as np
from PIL import Image
ROOT=os.path.expanduser('~/workspace/cape-jones-rig')
BASE=f'{ROOT}/proof/raw-ib/regen-final-000-002-009-011'
targets={x['ib']:x for x in json.load(open(f'{ROOT}/proof/raw-ib/targets.json'))}
def ahash16(im_rgba):
 bg=Image.new('RGBA',im_rgba.size,(40,40,50,255)); bg.alpha_composite(im_rgba)
 g=bg.convert('L').resize((16,16))
 a=np.asarray(g,dtype=float)
 return (a>a.mean()).flatten()
def anchor_hash(p): return ahash16(Image.open(os.path.join(ROOT,p)).convert('RGBA'))
# usage: process.py ib genfile attempt
ib=int(sys.argv[1]); gen=sys.argv[2]; attempt=sys.argv[3]
im=Image.open(gen).convert('RGB')
print('gen size',im.size)
assert im.size==(800,1200), im.size
arr=np.asarray(im).astype(np.int16)
key=(arr[:,:,0]>140)&(arr[:,:,1]<90)&(arr[:,:,2]>100)  # ONE magenta key only
rgba=np.dstack([np.asarray(im),np.where(key,0,255).astype(np.uint8)])
out=Image.fromarray(rgba,'RGBA')
stage=f'{BASE}/staging/ib-{ib:03d}-att{attempt}.png'
# gate needs file named ib-XXX.png with sidecar; stage in per-attempt dir
d=f'{BASE}/staging/att{attempt}-ib{ib:03d}'; os.makedirs(d,exist_ok=True)
stage=f'{d}/ib-{ib:03d}.png'; out.save(stage)
shutil.copy(f'{ROOT}/assets/inbetween-raw/ib-{ib:03d}.png.gate.json', stage+'.gate.json')
alpha=rgba[:,:,3]; ys,xs=np.where(alpha>0)
bbox=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]
margins=[bbox[0],bbox[1],800-bbox[2],1200-bbox[3]]
hh=ahash16(out)
da=int((hh!=anchor_hash(targets[ib]['a_file'])).sum()); db=int((hh!=anchor_hash(targets[ib]['b_file'])).sum())
rec=dict(ib=ib,attempt=int(attempt),gen=os.path.basename(gen),stage=stage,bbox=bbox,margins_ltrb=margins,fig_h=bbox[3]-bbox[1],ahash16_dist_a=da,ahash16_dist_b=db,sha256=hashlib.sha256(open(stage,'rb').read()).hexdigest())
print(json.dumps(rec,indent=1))
json.dump(rec,open(f'{d}/qc.json','w'),indent=1)
