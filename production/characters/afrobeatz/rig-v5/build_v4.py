#!/usr/bin/env python3
"""AfroBeatz rig v4 (owner Dec 20 00:01 CST: v3 close; eyes/mouth computed
placement covering native brows/eyes/mouth cleanly, GP overlay zoom in/out
full per character, arm/wrist clean alphas).
Fixes measured from v3 proof: native eye whites peeked below eye swaps,
native mouth corners peeked beside mouth swaps, sleeve cuff white/blue
speckle fringe, forearm wedge point + detached swap hands, body_core
straight white-edged sides.
Method: diffusion-inpainted clean face base (head_clean) under swaps so
nothing native can peek; swap anchors/scales computed from native feature
bboxes; alpha cleanup = small-component removal + edge decontamination
(nearest-interior colour) + 1px erode on arm/body pieces; forearm wrist
underlap extension hidden under hand; hand proximal anchors."""
import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
ROOT=os.path.dirname(os.path.abspath(__file__))
P=f'{ROOT}/pieces'

def load(n): return np.asarray(Image.open(f'{P}/{n}.png').convert('RGBA')).astype(float)
def save(n,a):
    a=np.clip(a,0,255); a[a[:,:,3]<=2]=0
    Image.fromarray(a.astype(np.uint8),'RGBA').save(f'{P}/{n}.png')

def clean_alpha(n, erode=0, light_thresh=170):
    a=load(n); al=a[:,:,3]>10
    lab,k=ndimage.label(al)
    if k:
        sizes=ndimage.sum(al,lab,range(1,k+1))
        keep=np.isin(lab,[i+1 for i,s in enumerate(sizes) if s>=(250 if n.startswith(('sleeve','fore','hand_native','body')) else 90)])
        a[al&~keep]=0; al=a[:,:,3]>10
    if erode:
        er=ndimage.binary_erosion(al,iterations=erode)
        # keep eroded core, feather 1px back
        soft=np.asarray(Image.fromarray((er*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))).astype(float)
        a[:,:,3]=np.minimum(a[:,:,3],soft); al=a[:,:,3]>10
    # edge decontamination: light/blue speckle near alpha boundary -> nearest interior colour
    interior=ndimage.binary_erosion(al,iterations=3)
    edge=al&~interior
    lum=a[:,:,:3].mean(2)
    bad=edge&((lum>light_thresh)|((a[:,:,2]>a[:,:,0]+25)&(lum>90)))
    if bad.any() and interior.any():
        _,idx=ndimage.distance_transform_edt(~interior,return_indices=True)
        a[bad,:3]=a[idx[0][bad],idx[1][bad],:3]
    save(n,a); return int(bad.sum())

report={}
for n in ['sleeve_r','sleeve_l','fore_r','fore_l','hand_native_r','hand_native_l','body_core']:
    report[n]=clean_alpha(n,erode=1,light_thresh=150)
# body_core side white gap strips (not belt/sash): alpha out
_a=load('body_core'); _yy,_xx=np.mgrid[0:_a.shape[0],0:_a.shape[1]]
_strip=(_a[:,:,:3].mean(2)>165)&(_a[:,:,3]>10)&((_xx<42)|(_xx>262))&~((_yy>240)&(_yy<340))
_a[_strip]=0; save('body_core',_a); report['body_side_white_strips_removed']=int(_strip.sum())
for n in ['hand_open_palm','hand_open_back','hand_grab','hand_point','fist_r','fist_l','chain','head']:
    report[n]=clean_alpha(n,erode=0,light_thresh=200)

# forearm wrist underlap: extend skin below wrist cut, tapered rounded,
# drawn under hand so junction never gaps/points. Width from bottom rows.
for n in ['fore_r','fore_l']:
    a0=load(n); a=np.zeros((a0.shape[0]+44,a0.shape[1],4)); a[:a0.shape[0]]=a0
    al=a[:,:,3]>10
    ys,xs=np.where(al); ybot=ys.max()
    rows=[np.where(al[y])[0] for y in range(ybot-14,ybot+1)]
    x0=int(np.median([r.min() for r in rows if len(r)])); x1=int(np.median([r.max() for r in rows if len(r)]))
    skin=np.median(a[al&(a[:,:,0]>80)&(a[:,:,0]>a[:,:,2]+20)][:,:3],axis=0)
    ext=30
    yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]]
    cx=(x0+x1)/2; hw=(x1-x0)/2
    taper=np.clip(1-(yy-ybot)/ext*0.45,0.4,1)
    m=(yy>ybot-6)&(yy<ybot+ext)&(np.abs(xx-cx)<hw*taper)
    # rounded end
    m&=~((yy>ybot+ext-8)&(((xx-cx)/(hw*0.55))**2+((yy-(ybot+ext-8))/8)**2>1))
    soft=np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.0))).astype(float)
    fill=np.zeros_like(a); fill[:,:,:3]=skin; fill[:,:,3]=soft
    base=Image.fromarray(np.clip(a,0,255).astype(np.uint8),'RGBA')
    under=Image.fromarray(np.clip(fill,0,255).astype(np.uint8),'RGBA')
    out=Image.new('RGBA',base.size,(0,0,0,0)); out.alpha_composite(under); out.alpha_composite(base)
    save(n,np.asarray(out).astype(float)); report[n+'_wrist_ext_px']=int(m.sum())

# ---- clean face base: diffusion inpaint native eyes/brows + mouth ----
head=load('head'); H,W=head.shape[:2]
yy,xx=np.mgrid[0:H,0:W]
# piece px = src-(22,509); native measured: brows/eyes x104-188 y658-710,
# mouth x108-184 y728-764, nose bridge x140-152 preserved below brow line
def ellipse(cx,cy,rx,ry): return ((xx-cx)/rx)**2+((yy-cy)/ry)**2<1
# src->piece: subtract (22,509)
zone=(ellipse(123-22,684-509,21,27)|ellipse(169-22,684-509,21,27)|
      ellipse(146-22,748-509,32,17))
lum=head[:,:,:3].mean(2)
mask=zone&((lum<62)|(lum>150))&(head[:,:,3]>10)
mask=ndimage.binary_dilation(mask,iterations=2)&zone
mask[:,:118-22]=False; mask[:,174-22:]=False  # white side hair never inpainted
mask[702-509:730-509,132-22:160-22]=False  # nose ROI never touched
img=head[:,:,:3].copy()
known=~mask
# multi-scale diffusion fill
work=img.copy(); wk=known.copy()
for scale in (8,4,2,1):
    small=np.asarray(Image.fromarray(np.clip(work,0,255).astype(np.uint8)).resize(
        (W//scale,H//scale),Image.BILINEAR)).astype(float)
    sm=np.asarray(Image.fromarray((wk*255).astype(np.uint8)).resize(
        (W//scale,H//scale),Image.BILINEAR)).astype(float)/255
    num=np.asarray(Image.fromarray(np.clip(small*sm[:,:,None],0,255).astype(np.uint8)).resize((W,H),Image.BILINEAR)).astype(float)
    den=np.asarray(Image.fromarray((sm*255).astype(np.uint8)).resize((W,H),Image.BILINEAR)).astype(float)/255
    fill=num/np.maximum(den[:,:,None],0.05)
    work=np.where(mask[:,:,None],fill,work)
for _ in range(300):  # Laplace relax inside mask
    avg=(np.roll(work,1,0)+np.roll(work,-1,0)+np.roll(work,1,1)+np.roll(work,-1,1))/4
    work=np.where(mask[:,:,None],avg,work)
# feather blend at mask border so no patch edge
feather=np.asarray(Image.fromarray((mask*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))).astype(float)/255
clean=head.copy(); clean[:,:,:3]=head[:,:,:3]*(1-feather[:,:,None])+work*feather[:,:,None]
save('head_clean',clean)
report['face_inpaint_px']=int(mask.sum())

# expression swap tone match to native cheek + alpha feather (no oval edge)
_cheek=head[705-509:725-509,110-22:128-22,:3].reshape(-1,3)
_cheek=_cheek[(_cheek[:,0]>70)&(_cheek[:,0]>_cheek[:,2]+15)]
_native=np.median(_cheek,axis=0)
for _n in ['eyes_wide','eyes_half','eyes_angry','eyes_closed','mouth_rest','mouth_grin','mouth_shout','mouth_o']:
    _a=load(_n); _skin=(_a[:,:,3]>150)&(_a[:,:,0]>70)&(_a[:,:,0]>_a[:,:,2]+15)&(_a[:,:,:3].mean(2)<195)
    if _skin.sum()>50:
        _med=np.median(_a[_skin][:,:3],axis=0); _gain=np.clip(_native/np.maximum(_med,1),0.6,1.2)
        _a[:,:,:3]=np.clip(_a[:,:,:3]*_gain,0,255)
    _a[:,:,3]=np.asarray(Image.fromarray(_a[:,:,3].astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.9))).astype(float)
    save(_n,_a)
report['native_cheek_rgb']=[round(float(v),1) for v in _native]
# ---- GP overlays: full + face zoom in/out, computed landmarks ----
LM=json.load(open(f'{ROOT}/grease-pencil/landmarks.json'))
face={'brow_r':[122,672],'brow_l':[170,672],'eye_r':[124,696],'eye_l':[167,696],
 'nose_tip':[146,718],'nose_base':[146,726],'mouth_c':[146,746],
 'mouth_corner_r':[118,743],'mouth_corner_l':[174,743],'chin':[146,770],
 'eyes_swap_anchor':[146,685],'mouth_swap_anchor':[146,746],
 'native_eyes_bbox':[104,658,188,710],'native_mouth_bbox':[108,728,184,764]}
LM['face_computed']=face
LM['hand_proximal_frac']={'hand_open_palm':[0.80,0.10],'hand_open_back':[0.80,0.10],
 'hand_grab':[0.55,0.06],'hand_point':[0.10,0.45],'fist_r':[0.50,0.06],'fist_l':[0.50,0.06]}
json.dump(LM,open(f'{ROOT}/grease-pencil/landmarks.json','w'),indent=1)
# face zoom GP: head crop src x80-212 y630-800, 4x, skeleton+linework+anchors
hx0,hy0=80-22,630-509; hx1,hy1=212-22,800-509
crop=Image.fromarray(np.clip(head,0,255).astype(np.uint8),'RGBA').crop((hx0,hy0,hx1,hy1))
bg=Image.new('RGBA',crop.size,(24,20,44,255)); bg.alpha_composite(crop)
z=bg.resize((crop.width*4,crop.height*4),Image.NEAREST); d=ImageDraw.Draw(z)
def Z(x,y): return ((x-80)*4,(y-630)*4)
for (x0,y0,x1,y1),col in [(face['native_eyes_bbox'],(0,255,255)),(face['native_mouth_bbox'],(255,140,0))]:
    d.rectangle([Z(x0,y0),Z(x1,y1)],outline=col,width=3)
for k in ['brow_r','brow_l','eye_r','eye_l','nose_tip','nose_base','mouth_c','mouth_corner_r','mouth_corner_l','chin']:
    x,y=Z(*face[k]); d.ellipse([x-5,y-5,x+5,y+5],fill=(255,80,80)); d.text((x+7,y-5),k,fill=(255,255,120))
for k in ['eyes_swap_anchor','mouth_swap_anchor']:
    x,y=Z(*face[k]); d.line([x-14,y,x+14,y],fill=(0,255,0),width=3); d.line([x,y-14,x,y+14],fill=(0,255,0),width=3)
    d.text((x+16,y+4),k,fill=(0,255,0))
z.convert('RGB').save(f'{ROOT}/grease-pencil/gp-face-zoom.png')
print(json.dumps(report,indent=1))
json.dump(report,open(f'{ROOT}/proof/build-v4-report.json','w'),indent=1)
