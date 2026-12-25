import json, os, hashlib
import numpy as np
from PIL import Image
ROOT=os.path.expanduser('~/workspace/cape-jones-rig')
BASE=f'{ROOT}/proof/raw-ib/single-82-315-316-317'
GEN={
 82:'media-generation-create-one-single-panel-image-0-72022b84-d5a9-4c9e-b1ca-55c6e421e322.webp',
 315:'media-generation-create-one-single-panel-image-0-cca07eea-5853-4aee-a01f-f2c2dceff5b9.webp',
 316:'media-generation-create-one-single-panel-image-0-d8948c7f-96df-460b-962f-8afb6d73b85e.webp',
 317:'media-generation-create-one-single-panel-image-0-1b6ef7e8-ae14-432c-8010-87d57ace26d6.webp',
}
targets={x['ib']:x for x in json.load(open(f'{ROOT}/proof/raw-ib/targets.json'))}
def ahash16(alpha):
    a=np.asarray(Image.fromarray((alpha>0).astype(np.uint8)*255).resize((16,16),Image.BOX),dtype=float)
    return (a>a.mean()).flatten()
def anchor_hash(path):
    return ahash16(np.asarray(Image.open(os.path.join(ROOT,path)).convert('RGBA'))[:,:,3])
results=[]
for ib,name in GEN.items():
    im=Image.open(os.path.join(BASE,'gen',name)).convert('RGB')
    assert im.size==(800,1200),(ib,im.size)
    arr=np.asarray(im).astype(np.int16)
    key=(arr[:,:,0]>140)&(arr[:,:,1]<90)&(arr[:,:,2]>100)  # ONE magenta key only
    rgba=np.dstack([np.asarray(im), np.where(key,0,255).astype(np.uint8)])
    out=Image.fromarray(rgba,'RGBA')
    stage=f'{BASE}/staging/ib-{ib:03d}.png'; out.save(stage)
    alpha=rgba[:,:,3]; ys,xs=np.where(alpha>0)
    bbox=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]
    margins=[bbox[0],bbox[1],800-bbox[2],1200-bbox[3]]
    cx=(bbox[0]+bbox[2])/2; cy=(bbox[1]+bbox[3])/2
    hh=ahash16(alpha)
    da=int((hh!=anchor_hash(targets[ib]['a_file'])).sum()); db=int((hh!=anchor_hash(targets[ib]['b_file'])).sum())
    r,g,b=arr[:,:,0],arr[:,:,1],arr[:,:,2]
    fringe=int(((alpha>0)&(r>100)&(g<120)&(b>80)&(r>g+40)&(b>g+20)).sum())
    # corner magenta check (diagnostic)
    corners=[im.getpixel(p) for p in [(0,0),(799,0),(0,1199),(799,1199)]]
    rec=dict(ib=ib,yaw_mid=targets[ib]['yaw_mid'],pitch_mid=targets[ib]['pitch_mid'],
      a_label=targets[ib]['a_label'],b_label=targets[ib]['b_label'],gen=f'proof/raw-ib/single-82-315-316-317/gen/{name}',
      staging=f'proof/raw-ib/single-82-315-316-317/staging/ib-{ib:03d}.png',size=[800,1200],bbox=bbox,
      width=bbox[2]-bbox[0],height=bbox[3]-bbox[1],margins_ltrb=margins,center=[cx,cy],
      ahash16_dist_a=da,ahash16_dist_b=db,magenta_fringe_opaque_px=fringe,corners_rgb=[list(c) for c in corners],
      sha256=hashlib.sha256(open(stage,'rb').read()).hexdigest(),
      metric_pass=bool(min(margins)>0 and da>0 and db>0))
    results.append(rec); print(ib,'bbox',bbox,'margins',margins,'cxcy',cx,cy,'ahash',da,db,'fringe',fringe,'corners',corners,'metric',rec['metric_pass'])
json.dump(results,open(f'{BASE}/qc-metric.json','w'),indent=1)
# proof-only contact: anchors + candidate per row, on magenta, downscaled viewing only
contact=Image.new('RGB',(1200,1600),(255,0,255))
for row,ib in enumerate([82,315,316,317]):
    for col,path in enumerate([f'{BASE}/refs/ib-{ib:03d}-a-magenta.png',f'{BASE}/staging/ib-{ib:03d}.png',f'{BASE}/refs/ib-{ib:03d}-b-magenta.png']):
        im=Image.open(path).convert('RGBA'); im.thumbnail((390,390))
        contact.paste(im,(col*400+5,row*400+5),im)
contact.save(f'{BASE}/contact.jpg',quality=92)
print('contact saved')
