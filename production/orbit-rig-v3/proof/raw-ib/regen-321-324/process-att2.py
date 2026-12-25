import json,os,hashlib,shutil
import numpy as np
from PIL import Image
ROOT=os.path.expanduser('~/workspace/cape-jones-rig')
BASE=f'{ROOT}/proof/raw-ib/regen-321-324'
GEN={321:'media-generation-create-one-single-panel-image-0-79052813-d2ca-4f53-9577-3bb0b930fc9e.webp',
322:'media-generation-create-one-single-panel-image-0-5e8bd4cb-32f7-4113-8344-2921673770ec.webp',
323:'media-generation-create-one-single-panel-image-0-0fba30b9-7859-4959-8656-36233c792f14.webp',
324:'media-generation-create-one-single-panel-image-0-0729a81f-957b-4f63-bed2-ab217ebcce18.webp'}
targets={x['ib']:x for x in json.load(open(f'{ROOT}/proof/raw-ib/targets.json'))}
def ahash16(alpha):
    a=np.asarray(Image.fromarray((alpha>0).astype(np.uint8)*255).resize((16,16),Image.BOX),dtype=float)
    return (a>a.mean()).flatten()
def anchor_hash(p): return ahash16(np.asarray(Image.open(os.path.join(ROOT,p)).convert('RGBA'))[:,:,3])
results=[]
for ib,name in GEN.items():
    im=Image.open(os.path.join(BASE,'gen',name)).convert('RGB'); assert im.size==(800,1200),im.size
    arr=np.asarray(im).astype(np.int16)
    key=(arr[:,:,0]>140)&(arr[:,:,1]<90)&(arr[:,:,2]>100)  # ONE magenta key only
    rgba=np.dstack([np.asarray(im),np.where(key,0,255).astype(np.uint8)])
    out=Image.fromarray(rgba,'RGBA'); stage=f'{BASE}/staging/att2-ib-{ib:03d}.png'; out.save(stage)
    # sidecar copied from existing asset gate.json (sources/labels unchanged)
    shutil.copy(f'{ROOT}/assets/inbetween-raw/ib-{ib:03d}.png.gate.json',stage+'.gate.json')
    alpha=rgba[:,:,3]; ys,xs=np.where(alpha>0)
    bbox=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]
    margins=[bbox[0],bbox[1],800-bbox[2],1200-bbox[3]]
    hh=ahash16(alpha); da=int((hh!=anchor_hash(targets[ib]['a_file'])).sum()); db=int((hh!=anchor_hash(targets[ib]['b_file'])).sum())
    rec=dict(ib=ib,yaw_mid=targets[ib]['yaw_mid'],pitch_mid=targets[ib]['pitch_mid'],a_label=targets[ib]['a_label'],b_label=targets[ib]['b_label'],gen=f'proof/raw-ib/regen-321-324/gen/{name}',staging=f'proof/raw-ib/regen-321-324/staging/att2-ib-{ib:03d}.png',size=[800,1200],bbox=bbox,margins_ltrb=margins,center=[(bbox[0]+bbox[2])/2,(bbox[1]+bbox[3])/2],ahash16_dist_a=da,ahash16_dist_b=db,corners_rgb=[list(im.getpixel(p)) for p in [(0,0),(799,0),(0,1199),(799,1199)]],sha256=hashlib.sha256(open(stage,'rb').read()).hexdigest(),metric_pass=bool(min(margins)>=40 and da>0 and db>0))
    results.append(rec); print(ib,'bbox',bbox,'margins',margins,'center',rec['center'],'ahash',da,db,'corners',rec['corners_rgb'],'metric',rec['metric_pass'])
json.dump(results,open(f'{BASE}/qc-metric-att2.json','w'),indent=1)
contact=Image.new('RGB',(1600,1200),(255,0,255))
for row,ib in enumerate([321,322,323,324]):
    paths=[f'{BASE}/refs/ib-{ib}-a-magenta.png',f'{BASE}/staging/att2-ib-{ib:03d}.png',f'{BASE}/refs/ib-{ib}-b-magenta.png']
    # 4 rows x 3 cols in 1600x1200: thumb 390x290
    for col,path in enumerate(paths):
        im=Image.open(path).convert('RGBA'); im.thumbnail((390,290))
        contact.paste(im,(col*400+5+(200 if col==2 else 0),row*300+5),im)
contact.save(f'{BASE}/contact-att2.jpg',quality=92); print('contact')
