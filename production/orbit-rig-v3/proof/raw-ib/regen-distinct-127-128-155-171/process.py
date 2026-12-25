import json, os, hashlib, sys, shutil
import numpy as np
from PIL import Image
ROOT=os.path.expanduser('~/workspace/cape-jones-rig')
BASE=f'{ROOT}/proof/raw-ib/regen-distinct-127-128-155-171'
IBS=(127,128,155,171)
targets={x['ib']:x for x in json.load(open(f'{ROOT}/proof/raw-ib/targets.json'))}
def ahash16(path):
    im=Image.open(path).convert('RGBA')
    bg=Image.new('RGBA',im.size,(40,40,50,255)); bg.alpha_composite(im)
    a=np.asarray(bg.convert('L').resize((16,16)),dtype=float)  # default resize, matches task dists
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
    # laplacian sharpness like gate
    L=np.asarray(im.convert('L'),dtype=float)
    lap=-4*L[1:-1,1:-1]+L[:-2,1:-1]+L[2:,1:-1]+L[1:-1,:-2]+L[1:-1,2:]
    return dict(ib=ib,bbox=bbox,margins_ltrb=margins,center=[(bbox[0]+bbox[2])/2,(bbox[1]+bbox[3])/2],
                ahash16=[da,db],cowl_mode=mode,cowl_delta=[abs(mode[i]-[90,30,90][i]) for i in range(3)] if mode else None,
                speckle=round(sp,4),lap=round(float(lap.var()),1),
                sha256=hashlib.sha256(open(stage,'rb').read()).hexdigest())
def stage_gen(ib, genpath, attempt):
    im=Image.open(genpath).convert('RGB'); print('gen size',im.size)
    assert im.size==(800,1200), im.size
    arr=np.asarray(im).astype(np.int16)
    key=(arr[:,:,0]>140)&(arr[:,:,1]<90)&(arr[:,:,2]>100)  # ONE magenta key only
    rgba=np.dstack([np.asarray(im), np.where(key,0,255).astype(np.uint8)])
    stage=f'{BASE}/staging/ib-{ib:03d}-att{attempt}.png'
    Image.fromarray(rgba,'RGBA').save(stage)
    t=targets[ib]
    side={"cowl_target":[90,30,90],"source":"raw-alpha-drawn-inbetween","yaw":t['yaw_mid'],"pitch":t['pitch_mid'],
     "between":[t['a_label'],t['b_label']],"sources":[t['a_file'],t['b_file']],"resamples":0,
     "method":"generated-drawn in-between, identity/palette-by-prompt/scale locked, ONE magenta key, raw alpha untouched, NO palette/smooth/resample/warp/flood/crossfade",
     "palette":"cape-current","signed":"— Muse Cape (raw-alpha regen lane)"}
    json.dump(side,open(stage+'.gate.json','w'),indent=1)
    m=metrics(ib,stage); m.update(gen=os.path.relpath(genpath,BASE),staging=os.path.relpath(stage,BASE),attempt=attempt)
    print(json.dumps(m)); return m
def strip(ibs, suffix=''):
    rows=[]
    for ib in ibs:
        t=targets[ib]; cells=[]
        cand=f'{BASE}/staging/ib-{ib:03d}{suffix}.png'
        for p in [os.path.join(ROOT,t['a_file']), cand, os.path.join(ROOT,t['b_file'])]:
            im=Image.open(p).convert('RGBA'); bg=Image.new('RGBA',im.size,(40,40,50,255)); bg.alpha_composite(im)
            cells.append(bg.convert('RGB').resize((266,400)))
        row=Image.new('RGB',(798,400))
        for i,c in enumerate(cells): row.paste(c,(i*266,0))
        rows.append(row)
    sheet=Image.new('RGB',(798,400*len(rows)))
    for i,r in enumerate(rows): sheet.paste(r,(0,i*400))
    out=f'{BASE}/strip{suffix}.jpg'; sheet.save(out,quality=92); print(out)
if __name__=='__main__':
    if sys.argv[1]=='refs':
        for ib in IBS:
            t=targets[ib]
            for side in ('a','b'):
                im=Image.open(os.path.join(ROOT,t[f'{side}_file'])).convert('RGBA')
                a=np.asarray(im).copy(); rgb=a[:,:,:3].astype(int); alpha=a[:,:,3]
                r,g,b=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
                purple=(alpha>200)&(r>g+15)&(b>g+15)&(r<210)&(b<210)&(r>35)
                a[purple,0]=90; a[purple,1]=30; a[purple,2]=90  # REFS ONLY cowl flatten
                cape=(alpha>200)&(rgb.max(axis=2)<60)&(r>=g)&(b>=g)&~purple
                a[cape,0]=0; a[cape,1]=0; a[cape,2]=0  # REFS ONLY cape pure black
                flat=Image.fromarray(a,'RGBA')
                small=flat.resize((752,1128),Image.LANCZOS)  # REFS ONLY 94% inset-pad for margin
                canvas=Image.new('RGB',(800,1200),(255,0,255))
                canvas.paste(small,(24,36),small)
                out=f'{BASE}/refs/ib-{ib:03d}-{side}-magenta.png'; canvas.save(out)
                print(out,'purple',int(purple.sum()),'cape',int(cape.sum()))
    elif sys.argv[1]=='stage':
        stage_gen(int(sys.argv[2]), sys.argv[3], int(sys.argv[4]))
    elif sys.argv[1]=='metrics':
        print(json.dumps(metrics(int(sys.argv[2]), sys.argv[3])))
    elif sys.argv[1]=='strip':
        strip([int(x) for x in sys.argv[2].split(',')], sys.argv[3] if len(sys.argv)>3 else '')
# — Muse Cape (raw-alpha regen lane)
