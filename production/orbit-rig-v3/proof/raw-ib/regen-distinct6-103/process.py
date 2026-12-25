import json,os,hashlib,shutil,sys
import numpy as np
from PIL import Image
ROOT=os.path.expanduser('~/workspace/cape-jones-rig')
BASE=f'{ROOT}/proof/raw-ib/regen-distinct6-103'
A_PATH='assets/cells354-drawn/p30-front-right/cell-y33_75_p+30.png'
B_PATH='assets/cells354-spherical/cells/cell-y45_0_p+30.png'
def audit_hash(im):
    # AUDIT AHASH DEFINITION exactly: composite over RGB(40,40,50), convert L, resize 16x16, bit=pixel>mean
    im=im.convert('RGBA'); bg=Image.new('RGBA',im.size,(40,40,50,255)); bg.alpha_composite(im)
    g=np.asarray(bg.convert('L').resize((16,16)),dtype=float)
    return (g>g.mean()).flatten()
def anchor(p): return Image.open(os.path.join(ROOT,p)).convert('RGBA')
A,B=anchor(A_PATH),anchor(B_PATH)
hA,hB=audit_hash(A),audit_hash(B)
results=json.load(open(f'{BASE}/qc.json')) if os.path.exists(f'{BASE}/qc.json') else []
for name in sys.argv[1:]:
    im=Image.open(os.path.join(BASE,'gen',name)).convert('RGB')
    assert im.size==(800,1200),(name,im.size)
    arr=np.asarray(im).astype(np.int16)
    key=(arr[:,:,0]>140)&(arr[:,:,1]<90)&(arr[:,:,2]>100)  # ONE magenta key only
    rgba=np.dstack([np.asarray(im),np.where(key,0,255).astype(np.uint8)])
    out=Image.fromarray(rgba,'RGBA')
    att=1+len(results)
    stage=f'{BASE}/staging/ib-103-att{att}.png'; out.save(stage)
    shutil.copyfile(f'{ROOT}/assets/inbetween-raw/ib-103.png.gate.json',stage+'.gate.json')
    alpha=rgba[:,:,3]; ys,xs=np.where(alpha>0)
    bbox=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]
    margins=[bbox[0],bbox[1],800-bbox[2],1200-bbox[3]]
    h=audit_hash(out); da=int((h!=hA).sum()); db=int((h!=hB).sum()); ab=int((hA!=hB).sum())
    r,g,b=arr[:,:,0],arr[:,:,1],arr[:,:,2]
    fringe=int(((alpha>0)&(r>100)&(g<120)&(b>80)&(r>g+40)&(b>g+20)).sum())
    corners=[list(map(int,im.getpixel(p))) for p in [(0,0),(799,0),(0,1199),(799,1199)]]
    rgb=np.asarray(im).astype(int)
    pmask=(alpha>80)&(rgb[:,:,0]>rgb[:,:,1]+8)&(rgb[:,:,2]>rgb[:,:,1]+8)&(rgb[:,:,0]<210)&(rgb[:,:,2]<210)&(rgb.max(axis=2)>35)
    px=rgb[pmask]; vals,counts=np.unique(px,axis=0,return_counts=True)
    mode=[int(x) for x in vals[counts.argmax()]] if len(px) else None
    def abb(im2):
        yy,xx=np.where(np.asarray(im2)[:,:,3]>0); return [int(xx.min()),int(yy.min()),int(xx.max())+1,int(yy.max())+1]
    ba,bb=abb(A),abb(B); interp=[(ba[i]+bb[i])/2 for i in range(4)]
    rec=dict(ib=103,attempt=att,yaw_mid=39.375,pitch_mid=30.0,a_label='y33.75 p+30',b_label='y45 p+30',
      gen=name,staging=os.path.relpath(stage,ROOT),size=[800,1200],bbox=bbox,
      width=bbox[2]-bbox[0],height=bbox[3]-bbox[1],margins_ltrb=margins,
      center=[(bbox[0]+bbox[2])/2,(bbox[1]+bbox[3])/2],interp_bbox=interp,
      audit_ahash_da=da,audit_ahash_db=db,audit_ahash_ab=ab,
      magenta_fringe_opaque_px=fringe,corners_rgb=corners,cowl_mode=mode,
      cowl_delta=[abs(mode[i]-[90,30,90][i]) for i in range(3)] if mode else None,
      sha256=hashlib.sha256(open(stage,'rb').read()).hexdigest(),
      metric_pass=bool(min(margins)>0 and da>2 and db>2))
    results.append(rec)
    print('att',att,'bbox',bbox,'margins',margins,'w/h',rec['width'],rec['height'],'interp',interp,
          'audit da/db/ab',da,db,ab,'fringe',fringe,'cowl',mode,'corners',corners,'metric',rec['metric_pass'])
    strip=Image.new('RGB',(1200,600),(255,255,255))
    for j,im2 in enumerate([A,out,B]):
        s=im2.resize((400,600)); strip.paste(s,(j*400,0),s)
    strip.save(f'{BASE}/strip-ib103-att{att}.png')
json.dump(results,open(f'{BASE}/qc.json','w'),indent=1)
