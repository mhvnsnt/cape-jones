import json, os, hashlib, shutil
import numpy as np
from PIL import Image
ROOT=os.path.expanduser('~/workspace/cape-jones-rig')
BASE=f'{ROOT}/proof/raw-ib/regen-final3-233-240-243-264'
targets={x['ib']:x for x in json.load(open(f'{ROOT}/proof/raw-ib/targets.json'))}
GEN={233:'media-generation-single-panel-image-exactly-800-0-36a9dcd0-8ccf-4d14-8422-029c4886c2da.webp',
240:'media-generation-single-panel-image-exactly-800-0-02581870-ea6c-4a6a-adbc-6d07e8bb0444.webp',
243:'media-generation-single-panel-image-exactly-800-0-40b7e461-f2c2-4701-b33d-2a55773e5a51.webp',
264:'media-generation-single-panel-image-exactly-800-0-4f262f33-1734-4888-9278-b9d8a6a274ea.webp'}
def ahash16(path):
    im=Image.open(path).convert('RGBA')
    bg=Image.new('RGBA',im.size,(40,40,50,255)); bg.alpha_composite(im)
    a=np.asarray(bg.convert('L').resize((16,16),Image.BOX),dtype=float)
    return (a>a.mean()).flatten()
out={}
for ib,gen in GEN.items():
    im=Image.open(f'{BASE}/gen/{gen}').convert('RGB'); assert im.size==(800,1200), im.size
    arr=np.asarray(im).astype(np.int16)
    key=(arr[:,:,0]>140)&(arr[:,:,1]<90)&(arr[:,:,2]>100)  # ONE magenta key only
    rgba=np.dstack([np.asarray(im), np.where(key,0,255).astype(np.uint8)])
    stage=f'{BASE}/staging/ib-{ib:03d}.png'
    Image.fromarray(rgba,'RGBA').save(stage)
    shutil.copy(f'{ROOT}/assets/inbetween-raw/ib-{ib:03d}.png.gate.json', stage+'.gate.json')
    a=np.asarray(Image.open(stage).convert('RGBA')); alpha=a[:,:,3]
    ys,xs=np.where(alpha>0); bbox=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]
    margins=[bbox[0],bbox[1],800-bbox[2],1200-bbox[3]]
    hh=ahash16(stage)
    da=int((hh!=ahash16(os.path.join(ROOT,targets[ib]['a_file']))).sum())
    db=int((hh!=ahash16(os.path.join(ROOT,targets[ib]['b_file']))).sum())
    rgb=a[:,:,:3].astype(int); r,g,b=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
    pmask=(alpha>80)&(r>g+8)&(b>g+8)&(r<210)&(b<210)&(rgb.max(axis=2)>35)
    px=rgb[pmask]; vals,counts=np.unique(px,axis=0,return_counts=True); mode=[int(x) for x in vals[counts.argmax()]]
    from scipy import ndimage as ndi
    purple=(alpha>200)&(r>g+15)&(b>g+15)&(r<180)&(b<180)&(r>40)
    lab,n=ndi.label(purple); sp=0.0
    if n:
        sizes=ndi.sum(purple,lab,range(1,n+1)); order=np.argsort(-sizes)+1
        comp=ndi.binary_erosion(np.isin(lab,order[:2]),iterations=3)
        if comp.sum()>=500:
            rr=r.astype(float); d=np.abs(rr-np.roll(rr,2,axis=1))+np.abs(rr-np.roll(rr,2,axis=0))
            sp=float((d[comp]>35).mean())
    m=dict(ib=ib,gen=gen,bbox=bbox,margins_ltrb=margins,ahash16_dist_a=da,ahash16_dist_b=db,
           cowl_mode=mode,cowl_delta=[abs(mode[i]-[90,30,90][i]) for i in range(3)],
           speckle=round(sp,4),sha256=hashlib.sha256(open(stage,'rb').read()).hexdigest(),
           yaw_mid=targets[ib]['yaw_mid'],pitch_mid=targets[ib]['pitch_mid'],
           a_label=targets[ib]['a_label'],b_label=targets[ib]['b_label'])
    out[ib]=m; print(json.dumps(m))
json.dump(out,open(f'{BASE}/qc.json','w'),indent=1)
contact=Image.new('RGB',(1200,1600),(40,40,50))
for row,ib in enumerate((233,240,243,264)):
    paths=[os.path.join(ROOT,targets[ib]['a_file']), f'{BASE}/staging/ib-{ib:03d}.png', os.path.join(ROOT,targets[ib]['b_file'])]
    for col,p in enumerate(paths):
        im=Image.open(p).convert('RGBA'); im.thumbnail((390,390))
        contact.paste(im,(col*400+5,row*400+5),im)
contact.save(f'{BASE}/contact.jpg',quality=92)
