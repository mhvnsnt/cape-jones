import json,os,sys,shutil,hashlib
import numpy as np
from PIL import Image
ROOT=os.path.expanduser('~/workspace/cape-jones-rig')
BASE=f'{ROOT}/proof/raw-ib/regen-final-278-328-329-338'
IBS=(278,328,329,338)
targets={x['ib']:x for x in json.load(open(f'{ROOT}/proof/raw-ib/targets.json'))}
def ahash(p):
    im=Image.open(p).convert('RGBA'); bg=Image.new('RGBA',im.size,(40,40,50,255)); bg.alpha_composite(im)
    a=np.asarray(bg.convert('L').resize((16,16),Image.BOX),dtype=float); return a>a.mean()
def metrics(ib,stage):
    im=Image.open(stage).convert('RGBA'); a=np.asarray(im); alpha=a[:,:,3]
    ys,xs=np.where(alpha>0); bbox=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]
    margins=[bbox[0],bbox[1],800-bbox[2],1200-bbox[3]]
    hh=ahash(stage); da=int((hh!=ahash(os.path.join(ROOT,targets[ib]['a_file']))).sum()); db=int((hh!=ahash(os.path.join(ROOT,targets[ib]['b_file']))).sum())
    rgb=a[:,:,:3].astype(int); r,g,b=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
    pm=(alpha>80)&(r>g+8)&(b>g+8)&(r<210)&(b<210)&(rgb.max(axis=2)>35); px=rgb[pm]
    vals,counts=np.unique(px,axis=0,return_counts=True); mode=[int(x) for x in vals[counts.argmax()]] if len(px) else None
    from scipy import ndimage as ndi
    purple=(alpha>200)&(r>g+15)&(b>g+15)&(r<180)&(b<180)&(r>40); lab,n=ndi.label(purple); sp=0.0
    if n:
        sizes=ndi.sum(purple,lab,range(1,n+1)); order=np.argsort(-sizes)+1
        comp=ndi.binary_erosion(np.isin(lab,order[:2]),iterations=3)
        if comp.sum()>=500:
            rr=r.astype(float); d=np.abs(rr-np.roll(rr,2,axis=1))+np.abs(rr-np.roll(rr,2,axis=0)); sp=float((d[comp]>35).mean())
    return dict(ib=ib,bbox=bbox,margins_ltrb=margins,center=[(bbox[0]+bbox[2])/2,(bbox[1]+bbox[3])/2],ahash16_dist_a=da,ahash16_dist_b=db,cowl_mode=mode,cowl_delta=[abs(mode[i]-[90,30,90][i]) for i in range(3)] if mode else None,speckle=round(sp,4),sha256=hashlib.sha256(open(stage,'rb').read()).hexdigest())
def stage(ib,gen,att):
    im=Image.open(gen).convert('RGB'); print('gen size',im.size); assert im.size==(800,1200),im.size
    arr=np.asarray(im).astype(np.int16); key=(arr[:,:,0]>140)&(arr[:,:,1]<90)&(arr[:,:,2]>100)
    rgba=np.dstack([np.asarray(im),np.where(key,0,255).astype(np.uint8)])
    out=f'{BASE}/staging/ib-{ib:03d}-att{att}.png'; Image.fromarray(rgba,'RGBA').save(out)
    shutil.copy(f'{ROOT}/assets/inbetween-raw/ib-{ib:03d}.png.gate.json',out+'.gate.json')
    named=f'{BASE}/staging/ib-{ib:03d}.png'; shutil.copy(out,named); shutil.copy(out+'.gate.json',named+'.gate.json')
    m=metrics(ib,out); m.update(attempt=att,gen=os.path.relpath(gen,BASE),staging=os.path.relpath(out,BASE))
    # strip A|cand|B on (40,40,50)
    sheet=Image.new('RGB',(600,300),(40,40,50))
    for j,p in enumerate([os.path.join(ROOT,targets[ib]['a_file']),out,os.path.join(ROOT,targets[ib]['b_file'])]):
        s=Image.open(p).convert('RGBA').resize((200,300)); sheet.paste(s,(j*200,0),s)
    sheet.save(f'{BASE}/strip-{ib}-att{att}.png')
    print(json.dumps(m)); return m
if __name__=='__main__':
    if sys.argv[1]=='refs':
        for ib in IBS:
            for side in 'ab':
                im=Image.open(os.path.join(ROOT,targets[ib][side+'_file'])).convert('RGBA')
                a=np.asarray(im).copy(); rgb=a[:,:,:3].astype(int); alpha=a[:,:,3]; r,g,b=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
                purple=(alpha>200)&(r>g+15)&(b>g+15)&(r<210)&(b<210)&(r>35)
                a[purple,0]=90; a[purple,1]=30; a[purple,2]=90  # REFS ONLY
                flat=Image.fromarray(a,'RGBA'); small=flat.resize((752,1128),Image.LANCZOS)  # REFS ONLY 94% inset
                canvas=Image.new('RGB',(800,1200),(255,0,255)); canvas.paste(small,(24,36),small)
                out=f'{BASE}/refs/ib-{ib:03d}-{side}-magenta.png'; canvas.save(out); print(out,int(purple.sum()))
        contact=Image.new('RGB',(800,1600),(255,0,255))
        for row,ib in enumerate(IBS):
            for col,side in enumerate('ab'):
                im=Image.open(f'{BASE}/refs/ib-{ib:03d}-{side}-magenta.png').convert('RGBA'); im.thumbnail((390,390)); contact.paste(im,(col*400+5,row*400+5),im)
        contact.save(f'{BASE}/anchors-contact.jpg',quality=92)
    elif sys.argv[1]=='stage': stage(int(sys.argv[2]),sys.argv[3],int(sys.argv[4]))
# — Muse Cape (raw-alpha regen lane)
