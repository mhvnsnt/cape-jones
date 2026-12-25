import json, os, hashlib, sys, shutil
import numpy as np
from PIL import Image
ROOT=os.path.expanduser('~/workspace/cape-jones-rig')
BASE=f'{ROOT}/proof/raw-ib/regen-distinct-043-066-091-117'
IBS=(43,66,91,117)
targets={x['ib']:x for x in json.load(open(f'{ROOT}/proof/raw-ib/targets.json'))}
def ahash16(path):
    # Task spec exactly: composite (40,40,50), L, 16x16 (default resize), bit>mean
    im=Image.open(path).convert('RGBA')
    bg=Image.new('RGBA',im.size,(40,40,50,255)); bg.alpha_composite(im)
    a=np.asarray(bg.convert('L').resize((16,16)),dtype=float)
    return (a>a.mean()).flatten()
def metrics(ib, stage):
    im=Image.open(stage).convert('RGBA'); a=np.asarray(im); alpha=a[:,:,3]
    ys,xs=np.where(alpha>0); bbox=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]
    margins=[bbox[0],bbox[1],800-bbox[2],1200-bbox[3]]
    hh=ahash16(stage)
    da=int((hh!=ahash16(os.path.join(ROOT,targets[ib]['a_file']))).sum())
    db=int((hh!=ahash16(os.path.join(ROOT,targets[ib]['b_file']))).sum())
    rgb=a[:,:,:3].astype(int); r,g,b=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
    pmask=(alpha>80)&(r>g+8)&(b>g+8)&(r<210)&(b<210)&(rgb.max(axis=2)>35)
    px=rgb[pmask]; vals,counts=np.unique(px,axis=0,return_counts=True); mode=[int(x) for x in vals[counts.argmax()]] if len(px) else None
    from scipy import ndimage as ndi
    purple=(alpha>200)&(r>g+15)&(b>g+15)&(r<180)&(b<180)&(r>40)
    lab,n=ndi.label(purple); sp=0.0
    if n:
        sizes=ndi.sum(purple,lab,range(1,n+1)); order=np.argsort(-sizes)+1
        comp=ndi.binary_erosion(np.isin(lab,order[:2]),iterations=3)
        if comp.sum()>=500:
            rr=r.astype(float); d=np.abs(rr-np.roll(rr,2,axis=1))+np.abs(rr-np.roll(rr,2,axis=0))
            sp=float((d[comp]>35).mean())
    return dict(ib=ib,bbox=bbox,margins_ltrb=margins,height=bbox[3]-bbox[1],width=bbox[2]-bbox[0],
                ahash16_dist_a=da,ahash16_dist_b=db,
                cowl_mode=mode,cowl_delta=[abs(mode[i]-[90,30,90][i]) for i in range(3)] if mode else None,
                speckle=round(sp,4),sha256=hashlib.sha256(open(stage,'rb').read()).hexdigest())
def stage_gen(ib, genpath, attempt):
    im=Image.open(genpath).convert('RGB'); print('gen size',im.size)
    assert im.size==(800,1200), im.size
    arr=np.asarray(im).astype(np.int16)
    key=(arr[:,:,0]>140)&(arr[:,:,1]<90)&(arr[:,:,2]>100)  # ONE magenta key only
    rgba=np.dstack([np.asarray(im), np.where(key,0,255).astype(np.uint8)])
    os.makedirs(f'{BASE}/staging',exist_ok=True)
    stage=f'{BASE}/staging/ib-{ib:03d}-att{attempt}.png'
    Image.fromarray(rgba,'RGBA').save(stage)
    shutil.copy(f'{ROOT}/assets/inbetween-raw/ib-{ib:03d}.png.gate.json', stage+'.gate.json')
    m=metrics(ib,stage); m.update(gen=os.path.relpath(genpath,BASE),staging=os.path.relpath(stage,BASE),attempt=attempt)
    print(json.dumps(m)); return m
if __name__=='__main__':
    if sys.argv[1]=='refs':
        for ib in IBS:
            t=targets[ib]
            for side in ('a','b'):
                im=Image.open(os.path.join(ROOT,t[f'{side}_file'])).convert('RGBA')
                a=np.asarray(im).copy(); rgb=a[:,:,:3].astype(int); alpha=a[:,:,3]
                r,g,b=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
                purple=(alpha>200)&(r>g+15)&(b>g+15)&(r<210)&(b<210)&(r>35)
                a[purple,0]=90; a[purple,1]=30; a[purple,2]=90  # REFS ONLY cowl flatten RGB(90,30,90)
                cape=(alpha>200)&(rgb.max(axis=2)<60)&(r>=g)&(b>=g)&~purple
                a[cape,0]=0; a[cape,1]=0; a[cape,2]=0  # REFS ONLY cape pure black
                flat=Image.fromarray(a,'RGBA')
                small=flat.resize((752,1128),Image.LANCZOS)  # REFS ONLY 94% inset-pad, margin guard
                canvas=Image.new('RGB',(800,1200),(255,0,255))
                canvas.paste(small,(24,36),small)
                os.makedirs(f'{BASE}/refs',exist_ok=True)
                out=f'{BASE}/refs/ib-{ib:03d}-{side}-magenta.png'; canvas.save(out)
                print(out,'purple flattened',int(purple.sum()),'cape blacked',int(cape.sum()))
    elif sys.argv[1]=='stage':
        stage_gen(int(sys.argv[2]), sys.argv[3], int(sys.argv[4]))
    elif sys.argv[1]=='metrics':
        print(json.dumps(metrics(int(sys.argv[2]), sys.argv[3])))
    elif sys.argv[1]=='contact':
        # contact A | staged att | B for given ib:att pairs e.g. 43:1 66:1
        pairs=[tuple(map(int,s.split(':'))) for s in sys.argv[2:]]
        contact=Image.new('RGB',(1200,400*len(pairs)),(255,0,255))
        for row,(ib,att) in enumerate(pairs):
            paths=[f'{BASE}/refs/ib-{ib:03d}-a-magenta.png',f'{BASE}/staging/ib-{ib:03d}-att{att}.png',f'{BASE}/refs/ib-{ib:03d}-b-magenta.png']
            for col,path in enumerate(paths):
                im=Image.open(path).convert('RGBA'); im.thumbnail((390,390))
                contact.paste(im,(col*400+5,row*400+5),im)
        out=f'{BASE}/contact-staged.jpg'; contact.save(out,quality=92); print(out)
# — Muse Cape (raw-alpha regen lane)
