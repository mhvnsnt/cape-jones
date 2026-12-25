import json, hashlib, os
import numpy as np
from PIL import Image
BASE='proof/raw-ib/attempts-315-316-317-4sheets'
SHEETS=[
 'media-generation-create-one-image-exactly-2400x-0-102e128d-0d74-4736-b5dd-8b3efd680a29.webp',
 'media-generation-create-one-image-exactly-2400x-0-9e293f89-afb8-4f6e-9421-62b375be94ad.webp',
 'media-generation-create-one-image-exactly-2400x-0-cc5f7bc8-f30e-45a7-b9c8-c4debed0a855.webp',
 'media-generation-create-one-image-exactly-2400x-0-489b76f8-11aa-42ec-ab53-701bd0ae0a1f.webp',
]
IBS=[315,316,317]
targets={x['ib']:x for x in json.load(open('proof/raw-ib/targets.json'))}
def ahash16(alpha):
    a=np.asarray(Image.fromarray((alpha>0).astype(np.uint8)*255).resize((16,16),Image.BOX),dtype=float)
    return (a>a.mean()).flatten()
def anchor_hash(path):
    return ahash16(np.asarray(Image.open(path).convert('RGBA'))[:,:,3])
results=[]
for si,sheet in enumerate(SHEETS,1):
    im=Image.open(os.path.join(BASE,sheet)).convert('RGB')
    assert im.size==(2400,1200), (sheet,im.size)
    for pi,ib in enumerate(IBS):
        crop=im.crop((pi*800,0,pi*800+800,1200))  # exact crop only
        arr=np.asarray(crop).astype(np.int16)
        key=(arr[:,:,0]>140)&(arr[:,:,1]<90)&(arr[:,:,2]>100)  # ONE magenta key only
        rgba=np.dstack([np.asarray(crop), np.where(key,0,255).astype(np.uint8)])
        out=Image.fromarray(rgba,'RGBA')
        stage=f'{BASE}/staging/attempt{si}-ib-{ib:03d}.png'
        out.save(stage)
        alpha=rgba[:,:,3]; ys,xs=np.where(alpha>0)
        bbox=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]
        w=bbox[2]-bbox[0]; h=bbox[3]-bbox[1]
        margins=[bbox[0],bbox[1],800-bbox[2],1200-bbox[3]]
        cx=(bbox[0]+bbox[2])/2; cy=(bbox[1]+bbox[3])/2
        hh=ahash16(alpha)
        da=int((hh!=anchor_hash(targets[ib]['a_file'])).sum())
        db=int((hh!=anchor_hash(targets[ib]['b_file'])).sum())
        # residual magenta-ish opaque pixels (fringe count, diagnostic only)
        r,g,b=arr[:,:,0],arr[:,:,1],arr[:,:,2]
        fringe=int(((alpha>0)&(r>100)&(g<120)&(b>80)&(r>g+40)&(b>g+20)).sum())
        results.append(dict(ib=ib,attempt=si,panel=pi,sheet=sheet,yaw_mid=targets[ib]['yaw_mid'],pitch_mid=targets[ib]['pitch_mid'],
            a_label=targets[ib]['a_label'],b_label=targets[ib]['b_label'],staging=stage,bbox=bbox,width=w,height=h,
            margins_ltrb=margins,center=[cx,cy],fill=round(float((alpha>0).mean()),4),
            ahash16_dist_a=da,ahash16_dist_b=db,magenta_fringe_opaque_px=fringe,
            metric_pass=bool(w<=520 and min(margins)>=70 and abs(cx-400)<=70 and da>0 and db>0)))
        print(si,ib,'w',w,'h',h,'margins',margins,'cx',cx,'cy',cy,'ahash',da,db,'fringe',fringe,'metric',results[-1]['metric_pass'])
json.dump(results,open(f'{BASE}/qc-metric.json','w'),indent=1)
# proof-only contact: rows=attempts, cols=315/316/317, on magenta, downscaled for viewing only
contact=Image.new('RGB',(1200,1800),(255,0,255))
for r in results:
    im=Image.open(r['staging']); im.thumbnail((390,440))
    x=(r['panel']*400)+5; y=((r['attempt']-1)*450)+5
    contact.paste(im,(x,y),im)
contact.save(f'{BASE}/contact-all12.jpg',quality=92)
print('contact saved')
