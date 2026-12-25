import sys, os, json, shutil, subprocess
import numpy as np
from PIL import Image
# usage: process.py ib attempt genfile
n=int(sys.argv[1]); att=sys.argv[2]; gen=sys.argv[3]
base='proof/raw-ib/regen-final-113-156-179-220'
stage=f'{base}/staging/ib-{n:03d}-{att}.png'
os.makedirs(f'{base}/staging',exist_ok=True)
im=Image.open(gen).convert('RGB')
print('gen size',im.size)
if im.size!=(800,1200):
    print('SIZE MISMATCH - not resampling (raw law); staging as-is will fail expectations')
a=np.asarray(im).astype(int)
r,g,b=a[:,:,0],a[:,:,1],a[:,:,2]
key=(r>140)&(g<90)&(b>100)
alpha=np.where(key,0,255).astype(np.uint8)
out=np.dstack([a.astype(np.uint8),alpha])
Image.fromarray(out,'RGBA').save(stage)
# sidecar name must be ib-XXX.png for gate ib checks? gate checks name.startswith ib- ok, but task: copy asset .gate.json sidecar next to staged ib-XXX.png
# So also write canonical staging file
canon=f'{base}/staging/ib-{n:03d}.png'
shutil.copy(stage,canon)
shutil.copy(f'assets/inbetween-raw/ib-{n:03d}.png.gate.json',canon+'.gate.json')
# metrics
ys,xs=np.where(alpha>10)
print(f'staged {stage} bbox x{xs.min()}-{xs.max()} y{ys.min()}-{ys.max()} margins L{xs.min()} T{ys.min()} R{799-xs.max()} B{1199-ys.max()}')
def ahash(path):
    im=Image.open(path).convert('RGBA'); bg=Image.new('RGBA',im.size,(40,40,50,255)); bg.alpha_composite(im)
    small=bg.convert('L').resize((16,16))
    arr=np.asarray(small,dtype=float); return arr>arr.mean()
targets={e['ib']:e for e in json.load(open('proof/raw-ib/targets.json'))}
e=targets[n]; h=ahash(canon)
for side,k in [('A','a_file'),('B','b_file')]:
    ha=ahash(e[k]); print(f'ahash16 dist {side} ({e[side.lower()+"_label"]}) = {int((h!=ha).sum())}')
# contact A|staged|B
imgs=[]
for p in [e['a_file'],canon,e['b_file']]:
    im2=Image.open(p).convert('RGBA'); bg=Image.new('RGBA',im2.size,(40,40,50,255)); bg.alpha_composite(im2); imgs.append(bg.convert('RGB').resize((266,400)))
sheet=Image.new('RGB',(798,400))
for i,im2 in enumerate(imgs): sheet.paste(im2,(i*266,0))
sheet.save(f'{base}/staging/ib-{n:03d}-{att}-contact.jpg',quality=92)
print('contact',f'{base}/staging/ib-{n:03d}-{att}-contact.jpg')
