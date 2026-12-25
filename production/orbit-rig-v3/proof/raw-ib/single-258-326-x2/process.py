import json, os, hashlib
import numpy as np
from PIL import Image
ROOT=os.path.expanduser('~/workspace/cape-jones-rig')
BASE=f'{ROOT}/proof/raw-ib/single-258-326-x2'
GEN=[(258,1,'media-generation-create-one-single-panel-image-0-1942b484-7898-4043-8621-d75fcb16b1ce.webp'),
     (326,1,'media-generation-create-one-single-panel-image-0-f53e3592-c20b-4bb8-a16b-dba67125ef5b.webp'),
     (258,2,'media-generation-create-one-single-panel-image-0-e49dfd9b-86fe-4ddd-b234-e8f3d48f0068.webp'),
     (326,2,'media-generation-create-one-single-panel-image-0-1c3b23cc-dd14-4007-aaa6-3dfbe995e696.webp')]
targets={x['ib']:x for x in json.load(open(f'{ROOT}/proof/raw-ib/targets.json'))}
def ahash16(alpha):
    a=np.asarray(Image.fromarray((alpha>0).astype(np.uint8)*255).resize((16,16),Image.BOX),dtype=float)
    return (a>a.mean()).flatten()
def anchor_hash(path):
    return ahash16(np.asarray(Image.open(os.path.join(ROOT,path)).convert('RGBA'))[:,:,3])
results=[]
for ib,att,name in GEN:
    im=Image.open(os.path.join(BASE,'gen',name)).convert('RGB')
    assert im.size==(800,1200),(ib,att,im.size)
    arr=np.asarray(im).astype(np.int16)
    key=(arr[:,:,0]>140)&(arr[:,:,1]<90)&(arr[:,:,2]>100)  # ONE magenta key only
    rgba=np.dstack([np.asarray(im), np.where(key,0,255).astype(np.uint8)])
    out=Image.fromarray(rgba,'RGBA')
    stage=f'{BASE}/staging/attempt{att}-ib-{ib:03d}.png'; out.save(stage)
    alpha=rgba[:,:,3]; ys,xs=np.where(alpha>0)
    bbox=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]
    margins=[bbox[0],bbox[1],800-bbox[2],1200-bbox[3]]
    hh=ahash16(alpha)
    da=int((hh!=anchor_hash(targets[ib]['a_file'])).sum()); db=int((hh!=anchor_hash(targets[ib]['b_file'])).sum())
    r,g,b=arr[:,:,0],arr[:,:,1],arr[:,:,2]
    fringe=int(((alpha>0)&(r>100)&(g<120)&(b>80)&(r>g+40)&(b>g+20)).sum())
    corners=[im.getpixel(p) for p in [(0,0),(799,0),(0,1199),(799,1199)]]
    rec=dict(ib=ib,attempt=att,yaw_mid=targets[ib]['yaw_mid'],pitch_mid=targets[ib]['pitch_mid'],
      a_label=targets[ib]['a_label'],b_label=targets[ib]['b_label'],
      gen=f'proof/raw-ib/single-258-326-x2/gen/{name}',
      staging=f'proof/raw-ib/single-258-326-x2/staging/attempt{att}-ib-{ib:03d}.png',
      size=[800,1200],bbox=bbox,width=bbox[2]-bbox[0],height=bbox[3]-bbox[1],
      margins_ltrb=margins,center=[(bbox[0]+bbox[2])/2,(bbox[1]+bbox[3])/2],
      ahash16_dist_a=da,ahash16_dist_b=db,magenta_fringe_opaque_px=fringe,
      corners_rgb=[list(c) for c in corners],
      sha256=hashlib.sha256(open(stage,'rb').read()).hexdigest(),
      metric_pass=bool(min(margins)>=40 and da>0 and db>0))
    results.append(rec); print(ib,'att',att,'bbox',bbox,'margins',margins,'center',rec['center'],'ahash',da,db,'fringe',fringe,'corners',corners,'metric>=40',rec['metric_pass'])
json.dump(results,open(f'{BASE}/qc-metric.json','w'),indent=1)
# proof-only contact: A | att1 | att2 | B per ib row, on magenta
contact=Image.new('RGB',(1600,800),(255,0,255))
for row,ib in enumerate([258,326]):
    paths=[f'{BASE}/refs/ib-{ib:03d}-a-magenta.png',f'{BASE}/staging/attempt1-ib-{ib:03d}.png',
           f'{BASE}/staging/attempt2-ib-{ib:03d}.png',f'{BASE}/refs/ib-{ib:03d}-b-magenta.png']
    for col,path in enumerate(paths):
        im=Image.open(path).convert('RGBA'); im.thumbnail((390,390))
        contact.paste(im,(col*400+5,row*400+5),im)
contact.save(f'{BASE}/contact.jpg',quality=92)
print('contact saved')
