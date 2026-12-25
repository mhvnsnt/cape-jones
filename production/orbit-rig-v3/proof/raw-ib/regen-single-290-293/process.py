import json, os, hashlib, shutil
import numpy as np
from PIL import Image
ROOT=os.path.expanduser('~/workspace/cape-jones-rig')
BASE=f'{ROOT}/proof/raw-ib/regen-single-290-293'
GEN=[(290,'media-generation-create-one-single-panel-image-0-10c50a09-8f25-4769-b6a5-289e736a3a8e.webp'),
     (291,'media-generation-create-one-single-panel-image-0-a9133a7c-318d-4207-ab74-42b641727df0.webp'),
     (292,'media-generation-create-one-single-panel-image-0-6feda7af-d078-4016-948e-a6d28718ba4d.webp'),
     (293,'media-generation-create-one-single-panel-image-0-43d9119b-a44e-4f58-82c8-22ab268d885e.webp')]
targets={x['ib']:x for x in json.load(open(f'{ROOT}/proof/raw-ib/targets.json'))}
def ahash16(alpha):
    a=np.asarray(Image.fromarray((alpha>0).astype(np.uint8)*255).resize((16,16),Image.BOX),dtype=float)
    return (a>a.mean()).flatten()
def anchor_hash(p): return ahash16(np.asarray(Image.open(os.path.join(ROOT,p)).convert('RGBA'))[:,:,3])
results=[]
for ib,name in GEN:
    im=Image.open(os.path.join(BASE,'gen',name)).convert('RGB')
    assert im.size==(800,1200),(ib,im.size)
    arr=np.asarray(im).astype(np.int16)
    key=(arr[:,:,0]>140)&(arr[:,:,1]<90)&(arr[:,:,2]>100)  # ONE magenta key only
    rgba=np.dstack([np.asarray(im), np.where(key,0,255).astype(np.uint8)])
    out=Image.fromarray(rgba,'RGBA')
    stage=f'{BASE}/staging/ib-{ib:03d}.png'; out.save(stage)
    # gate sidecar (same declaration as final)
    decl={"cowl_target":[90,30,90],"source":"raw-alpha-drawn-inbetween",
      "yaw":targets[ib]['yaw_mid'],"pitch":targets[ib]['pitch_mid'],
      "between":[targets[ib]['a_label'],targets[ib]['b_label']],
      "sources":[targets[ib]['a_file'],targets[ib]['b_file']],
      "resamples":0,
      "method":"generated-drawn in-between, identity/palette-by-prompt/scale locked, exact crop + ONE magenta key, raw alpha untouched, NO palette/smooth/resample/warp/flood/crossfade",
      "palette":"cape-current","signed":"— Muse Cape (raw-alpha in-betweens lane)"}
    json.dump(decl,open(stage+'.gate.json','w'),indent=1)
    alpha=rgba[:,:,3]; ys,xs=np.where(alpha>0)
    bbox=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]
    margins=[bbox[0],bbox[1],800-bbox[2],1200-bbox[3]]
    hh=ahash16(alpha)
    da=int((hh!=anchor_hash(targets[ib]['a_file'])).sum()); db=int((hh!=anchor_hash(targets[ib]['b_file'])).sum())
    corners=[im.getpixel(p) for p in [(0,0),(799,0),(0,1199),(799,1199)]]
    rec=dict(ib=ib,yaw_mid=targets[ib]['yaw_mid'],pitch_mid=targets[ib]['pitch_mid'],
      a_label=targets[ib]['a_label'],b_label=targets[ib]['b_label'],
      gen=f'proof/raw-ib/regen-single-290-293/gen/{name}',
      staging=f'proof/raw-ib/regen-single-290-293/staging/ib-{ib:03d}.png',
      size=[800,1200],bbox=bbox,margins_ltrb=margins,
      center=[(bbox[0]+bbox[2])/2,(bbox[1]+bbox[3])/2],
      ahash16_dist_a=da,ahash16_dist_b=db,corners_rgb=[list(c) for c in corners],
      sha256=hashlib.sha256(open(stage,'rb').read()).hexdigest(),
      metric_pass=bool(min(margins)>=40 and da>0 and db>0))
    results.append(rec); print(ib,'bbox',bbox,'margins',margins,'center',rec['center'],'ahash',da,db,'corners',corners,'metric',rec['metric_pass'])
json.dump(results,open(f'{BASE}/qc-metric.json','w'),indent=1)
# proof contact A|new|B rows on magenta
contact=Image.new('RGB',(1200,1600),(255,0,255))
for row,ib in enumerate([290,291,292,293]):
    for col,path in enumerate([f'{BASE}/refs/ib-{ib:03d}-a-magenta.png',f'{BASE}/staging/ib-{ib:03d}.png',f'{BASE}/refs/ib-{ib:03d}-b-magenta.png']):
        im=Image.open(path).convert('RGBA'); im.thumbnail((390,390))
        contact.paste(im,(col*400+5,row*400+5),im)
contact.save(f'{BASE}/contact.jpg',quality=92)
print('contact saved')
