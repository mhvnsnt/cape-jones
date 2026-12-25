import sys, json, shutil, os
import numpy as np
from PIL import Image
# usage: process.py ib genfile attemptlabel
ib=int(sys.argv[1]); gen=sys.argv[2]; label=sys.argv[3] if len(sys.argv)>3 else 'a1'
root='proof/raw-ib/regen-final-014-015-020-047'
targets={t['ib']:t for t in json.load(open('proof/raw-ib/targets.json'))}
t=targets[ib]
im=Image.open(gen).convert('RGB')
print('gen size',im.size)
a=np.asarray(im).astype(int)
alpha=np.where((a[:,:,0]>140)&(a[:,:,1]<90)&(a[:,:,2]>100),0,255).astype(np.uint8)
out=np.dstack([a.astype(np.uint8),alpha])
os.makedirs(f'{root}/staging',exist_ok=True)
stage=f'{root}/staging/ib-{ib:03d}.png'
Image.fromarray(out,'RGBA').save(stage)
shutil.copy(f'assets/inbetween-raw/ib-{ib:03d}.png.gate.json',stage+'.gate.json')
# keep attempt copy
shutil.copy(stage,f'{root}/staging/ib-{ib:03d}-{label}.png')
def ahash(path):
    im=Image.open(path).convert('RGBA')
    bg=Image.new('RGBA',im.size,(40,40,50,255)); bg.alpha_composite(im)
    g=np.asarray(bg.convert('L').resize((16,16))).astype(float)
    return g>g.mean()
h=ahash(stage)
for side in ['a','b']:
    ha=ahash(t[f'{side}_file']); print(f'ahash dist {side}',int((h!=ha).sum()))
ys,xs=np.where(alpha>10)
print('bbox x',xs.min(),xs.max(),'y',ys.min(),ys.max(),'margins LRTB',xs.min(),799-xs.max(),ys.min(),1199-ys.max())
