import json, os, hashlib, shutil
import numpy as np
from PIL import Image
ROOT=os.path.expanduser('~/workspace/cape-jones-rig')
BASE=f'{ROOT}/proof/raw-ib/regen-340-342-343-353-single'
GEN=[(340,'media-generation-single-panel-only-exactly-one-0-165ccfcc-c517-4293-9143-9ef906de4b1a.webp'),
     (342,'media-generation-single-panel-only-exactly-one-0-f7a887d0-513a-4aa3-bc72-ef6b68278f81.webp'),
     (343,'media-generation-single-panel-only-exactly-one-0-7c68b7e3-07e3-4c4f-b857-b9a2c6777576.webp'),
     (353,'media-generation-single-panel-only-exactly-one-0-a50073bd-800c-45ad-aa45-ec7ee08a38f5.webp')]
targets={x['ib']:x for x in json.load(open(f'{ROOT}/proof/raw-ib/targets.json'))}
def ahash16(alpha):
    a=np.asarray(Image.fromarray((alpha>0).astype(np.uint8)*255).resize((16,16),Image.BOX),dtype=float)
    return (a>a.mean()).flatten()
def anchor_hash(path):
    return ahash16(np.asarray(Image.open(os.path.join(ROOT,path)).convert('RGBA'))[:,:,3])
results=[]
for ib,name in GEN:
    im=Image.open(os.path.join(BASE,'gen',name)).convert('RGB')
    assert im.size==(800,1200),(ib,im.size)
    arr=np.asarray(im).astype(np.int16)
    key=(arr[:,:,0]>140)&(arr[:,:,1]<90)&(arr[:,:,2]>100)  # ONE magenta key only, established signature
    rgba=np.dstack([np.asarray(im), np.where(key,0,255).astype(np.uint8)])
    out=Image.fromarray(rgba,'RGBA')
    stage=f'{BASE}/staging/ib-{ib:03d}.png'; out.save(stage)
    # sidecar from existing asset declaration (sources/cowl_target unchanged)
    decl=json.load(open(f'{ROOT}/assets/inbetween-raw/ib-{ib:03d}.png.gate.json'))
    decl['method']="generated-drawn SINGLE-PANEL in-between, solid-magenta anchor refs, midway identity/palette-by-prompt/scale locked, ONE binary magenta key R>140&G<90&B>100 -> alpha0 only, raw alpha untouched, NO crop/resize/palette/smooth/resample/warp/flood/crossfade/handfill"
    json.dump(decl,open(stage+'.gate.json','w'),indent=1)
    alpha=rgba[:,:,3]; ys,xs=np.where(alpha>0)
    bbox=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]
    margins=[bbox[0],bbox[1],800-bbox[2],1200-bbox[3]]
    hh=ahash16(alpha)
    da=int((hh!=anchor_hash(targets[ib]['a_file'])).sum()); db=int((hh!=anchor_hash(targets[ib]['b_file'])).sum())
    rec=dict(ib=ib,yaw_mid=targets[ib]['yaw_mid'],pitch_mid=targets[ib]['pitch_mid'],
      a_label=targets[ib]['a_label'],b_label=targets[ib]['b_label'],
      gen=f'proof/raw-ib/regen-340-342-343-353-single/gen/{name}',
      staging=f'proof/raw-ib/regen-340-342-343-353-single/staging/ib-{ib:03d}.png',
      size=[800,1200],bbox=bbox,margins_ltrb=margins,center=[(bbox[0]+bbox[2])/2,(bbox[1]+bbox[3])/2],
      ahash16_dist_a=da,ahash16_dist_b=db,
      corners_rgb=[list(im.getpixel(p)) for p in [(0,0),(799,0),(0,1199),(799,1199)]],
      sha256=hashlib.sha256(open(stage,'rb').read()).hexdigest(),
      metric_pass=bool(min(margins)>=40 and da>0 and db>0))
    results.append(rec); print(ib,'bbox',bbox,'margins',margins,'center',rec['center'],'ahash',da,db,'metric',rec['metric_pass'])
json.dump(results,open(f'{BASE}/qc-metric.json','w'),indent=1)
# proof-only contact A | new | B rows on magenta (resize proof only)
contact=Image.new('RGB',(1200,1600),(255,0,255))
for row,(ib,name) in enumerate(GEN):
    paths=[f'{BASE}/refs/ref-{ib}-a.png',f'{BASE}/staging/ib-{ib:03d}.png',f'{BASE}/refs/ref-{ib}-b.png']
    for col,path in enumerate(paths):
        im=Image.open(path).convert('RGBA'); im.thumbnail((390,390))
        contact.paste(im,(col*400+5,row*400+5),im)
contact.save(f'{BASE}/contact.jpg',quality=92)
print('contact saved')
