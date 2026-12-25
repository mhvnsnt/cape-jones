import json, os, hashlib, sys, shutil
import numpy as np
from PIL import Image
ROOT=os.path.expanduser('~/workspace/cape-jones-rig')
BASE=f'{ROOT}/proof/raw-ib/regen-final7-240-243-264'
IBS=(240,243,264)
targets={x['ib']:x for x in json.load(open(f'{ROOT}/proof/raw-ib/targets.json'))}
def ahash16(path):
    im=Image.open(path).convert('RGBA')
    bg=Image.new('RGBA',im.size,(40,40,50,255)); bg.alpha_composite(im)
    a=np.asarray(bg.convert('L').resize((16,16),Image.BOX),dtype=float)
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
    # laplacian like gate
    L=np.asarray(im.convert('L'),dtype=np.float64)
    lap=float((-4*L[1:-1,1:-1]+L[:-2,1:-1]+L[2:,1:-1]+L[1:-1,:-2]+L[1:-1,2:]).var())
    from scipy import ndimage as ndi
    purple=(alpha>200)&(r>g+15)&(b>g+15)&(r<180)&(b<180)&(r>40)
    lab,n=ndi.label(purple); sp=0.0
    if n:
        sizes=ndi.sum(purple,lab,range(1,n+1)); order=np.argsort(-sizes)+1
        comp=ndi.binary_erosion(np.isin(lab,order[:2]),iterations=3)
        if comp.sum()>=500:
            rr=r.astype(float); d=np.abs(rr-np.roll(rr,2,axis=1))+np.abs(rr-np.roll(rr,2,axis=0))
            sp=float((d[comp]>35).mean())
    return dict(ib=ib,bbox=bbox,margins_ltrb=margins,ahash16_dist_a=da,ahash16_dist_b=db,lap=round(lap,1),
                cowl_mode=mode,cowl_delta=[abs(mode[i]-[90,30,90][i]) for i in range(3)] if mode else None,
                speckle=round(sp,4),sha256=hashlib.sha256(open(stage,'rb').read()).hexdigest(),
                yaw_mid=targets[ib]['yaw_mid'],pitch_mid=targets[ib]['pitch_mid'],
                a_label=targets[ib]['a_label'],b_label=targets[ib]['b_label'])
def stage_gen(ib, genpath, attempt):
    im=Image.open(genpath).convert('RGB'); assert im.size==(800,1200), im.size
    arr=np.asarray(im).astype(np.int16)
    key=(arr[:,:,0]>140)&(arr[:,:,1]<90)&(arr[:,:,2]>100)  # ONE magenta key only
    rgba=np.dstack([np.asarray(im), np.where(key,0,255).astype(np.uint8)])
    stage=f'{BASE}/staging/ib-{ib:03d}-att{attempt}.png'
    Image.fromarray(rgba,'RGBA').save(stage)
    shutil.copy(f'{ROOT}/assets/inbetween-raw/ib-{ib:03d}.png.gate.json', stage+'.gate.json')
    named=f'{BASE}/staging/ib-{ib:03d}.png'
    shutil.copy(stage,named); shutil.copy(stage+'.gate.json',named+'.gate.json')
    m=metrics(ib,stage); m.update(gen=os.path.relpath(genpath,BASE),attempt=attempt)
    print(json.dumps(m)); return m
def contact(pairs, out, rows):
    # pairs: list of (ib, staged_path_or_None)
    c=Image.new('RGB',(1200,400*rows),(40,40,50))
    for row,(ib,stage) in enumerate(pairs):
        paths=[os.path.join(ROOT,targets[ib]['a_file']), stage, os.path.join(ROOT,targets[ib]['b_file'])]
        for col,p in enumerate(paths):
            if not p: continue
            im=Image.open(p).convert('RGBA'); im.thumbnail((390,390))
            c.paste(im,(col*400+5,row*400+5),im)
    c.save(out,quality=92); print(out)
def head(ib, stage):
    hc=Image.new('RGB',(1200,400),(40,40,50))
    for col,p in enumerate([os.path.join(ROOT,targets[ib]['a_file']),stage,os.path.join(ROOT,targets[ib]['b_file'])]):
        im=Image.open(p).convert('RGBA').crop((150,0,650,500)); im.thumbnail((390,390))
        hc.paste(im,(col*400+5,5),im)
    hc.save(f'{BASE}/head-{ib}.jpg',quality=92)
if __name__=='__main__':
    if sys.argv[1]=='refs':
        for ib in IBS:
            t=targets[ib]
            for side in ('a','b'):
                im=Image.open(os.path.join(ROOT,t[f'{side}_file'])).convert('RGBA')
                assert im.size==(800,1200)
                a=np.asarray(im).copy(); rgb=a[:,:,:3].astype(int); alpha=a[:,:,3]
                r,g,b=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
                purple=(alpha>200)&(r>g+15)&(b>g+15)&(r<210)&(b<210)&(r>35)
                a[purple,0]=90; a[purple,1]=30; a[purple,2]=90  # REFS ONLY cowl flatten muted flat plum
                cape=(alpha>200)&(rgb.max(axis=2)<60)&(r>=g)&(b>=g)&~purple
                a[cape,0]=0; a[cape,1]=0; a[cape,2]=0  # REFS ONLY cape pure black
                flat=Image.fromarray(a,'RGBA')  # FULL-SCALE, no resize/inset
                canvas=Image.new('RGB',(800,1200),(255,0,255))
                canvas.paste(flat,(0,0),flat)
                out=f'{BASE}/refs/ib-{ib:03d}-{side}.png'; canvas.save(out)
                print(out,'purple flattened',int(purple.sum()),'cape blacked',int(cape.sum()))
        contact([(ib,None) for ib in IBS], f'{BASE}/anchors-contact.jpg', 3)
    elif sys.argv[1]=='stage':
        stage_gen(int(sys.argv[2]), sys.argv[3], int(sys.argv[4]))
    elif sys.argv[1]=='contact':
        # args: ib:path ...
        pairs=[]
        for s in sys.argv[2:]:
            ib,p=s.split(':',1); pairs.append((int(ib),p)); head(int(ib),p)
        contact(pairs, f'{BASE}/contact.jpg', len(pairs))
# — Muse Cape (raw-alpha regen lane)
