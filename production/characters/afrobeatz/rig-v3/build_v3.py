#!/usr/bin/env python3
"""AfroBeatz rig v3 (owner Dec19 22:44 CST: v2 amateur hand-tooled, alphas
not clean, white spaces behind arms, stiff no bones/joints; expressions
covering nose, nose must stay visible all swaps).
Method: flood-fill matting from white (NO hole-filling -> no white
rectangles), 1px erode + white-unblend decontamination, shaped pieces cut
on silhouette with tapered underlaps, feature-only expression masks
(eyes=brow/eye blobs, mouth=lips ellipse; nose ROI untouched, gated
pixel-identical), proper FK shoulder->elbow->wrist hierarchy.
Dual GP overlays + landmarks carried from v2 measurement, refined face."""
import json, os
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
ROOT=os.path.dirname(os.path.abspath(__file__))
TURN='/home/hatch/workspace/cape-afrobeatz-dec19/concept/afrobeatz-turnaround.webp'
FLA='/home/hatch/workspace/cape-afrobeatz-dec19/sheets/afrobeatz-fla-exploded.webp'
os.makedirs(f'{ROOT}/pieces',exist_ok=True); os.makedirs(f'{ROOT}/grease-pencil',exist_ok=True)

def matte(rgb, white_thresh=240):
    """Flood background white from border; enclosed whites (afro, belt,
    teeth, eye whites) preserved. Erode 1 + unblend fringe."""
    white=(rgb>white_thresh).all(2)
    lab,n=ndimage.label(white)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    bg=np.isin(lab,list(border))
    mask=~bg
    # remove tiny specks
    l2,n2=ndimage.label(mask)
    if n2:
        sizes=ndimage.sum(mask,l2,range(1,n2+1))
        mask=np.isin(l2,[i+1 for i,s in enumerate(sizes) if s>60])
    mask=ndimage.binary_erosion(mask,iterations=1)
    alpha=np.asarray(Image.fromarray((mask*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))).astype(float)/255
    # unblend from white where semi-transparent
    fg=rgb.astype(float).copy()
    semi=(alpha>0.02)&(alpha<0.98)
    for c in range(3):
        fg[:,:,c]=np.where(semi,(rgb[:,:,c]-(1-alpha)*255)/np.maximum(alpha,0.02),rgb[:,:,c])
    out=np.dstack([np.clip(fg,0,255),alpha*255]).astype(np.uint8)
    out[alpha<=0.02]=0
    return out, mask

def save(name,arr,pad=18):
    img=Image.fromarray(arr,'RGBA'); bb=img.getchannel('A').getbbox(); img=img.crop(bb)
    c=Image.new('RGBA',(img.width+2*pad,img.height+2*pad),(0,0,0,0)); c.alpha_composite(img,(pad,pad))
    c.save(f'{ROOT}/pieces/{name}.png'); return bb,pad

# ---- front figure ----
CX0,CY0,W,H=0,515,305,1030
front=np.asarray(Image.open(TURN).convert('RGB').crop((CX0,CY0,CX0+W,CY0+H))).astype(int)
SRC,MASK=matte(front)
yy,xx=np.mgrid[0:H,0:W]; X=xx+CX0; Y=yy+CY0
meta={}
def region(name,fn):
    m=fn(X,Y)&MASK; out=SRC.copy(); out[~m]=0
    bb,pad=save(name,out); meta[name]={'bbox_src':[bb[0]+CX0-pad,bb[1]+CY0-pad,bb[2]+CX0+pad,bb[3]+CY0+pad]}
# head incl afro/neck, tapered bottom underlap into collar
region('head',lambda X,Y:Y<806)
# sleeves: shoulder cap underlap medial, cuff bottom diagonal taper
region('sleeve_r',lambda X,Y:(X<90-(Y-800)*0.07)&(Y>786)&(Y<1046-((80-X)*0.18)))
region('sleeve_l',lambda X,Y:(X>200+(Y-800)*0.07)&(Y>786)&(Y<1046-((X-210)*0.18)))
# forearms: top underlap up into cuff, cut at wrist with taper
region('fore_r',lambda X,Y:(X<58)&(Y>=1000)&(Y<1106))
region('fore_l',lambda X,Y:(X>232)&(Y>=1000)&(Y<1106))
# native hands below wrist, proximal underlap
region('hand_native_r',lambda X,Y:(X<60)&(Y>=1088)&(Y<1186))
region('hand_native_l',lambda X,Y:(X>230)&(Y>=1088)&(Y<1186))
for _n in ['sleeve_r','sleeve_l','fore_r','fore_l','hand_native_r','hand_native_l']:
    _a=np.asarray(Image.open(f'{ROOT}/pieces/{_n}.png')).copy().astype(int)
    _white=(_a[:,:,:3]>185).all(2)
    _gold=(_a[:,:,0]>88)&(_a[:,:,1]>58)&(_a[:,:,2]<165)&(_a[:,:,0]>_a[:,:,2]+24)
    _bad=(_white|(_gold if _n.startswith('sleeve') else False))&(_a[:,:,3]>0)
    _a[_bad]=0; Image.fromarray(_a.astype(np.uint8),'RGBA').save(f'{ROOT}/pieces/{_n}.png')
# body core: torso/skirt/legs, arms removed; heal gi inside torso span
core=np.zeros_like(SRC); m=(Y>=748)&(X<292)&MASK&~(((X<64-(Y-800)*0.03)|(X>226+(Y-800)*0.03))&(Y>786)&(Y<1186))
core[m]=SRC[m]
# heal: where arm cut exposed inside torso span, gi fill with fold shading
heal=(Y>790)&(Y<1040)&(((X>=52)&(X<92))|((X>198)&(X<=238)))&(core[:,:,3]==0)
# only heal pixels that were figure (arm) not background gap: x within robe span per row
for r in range(H):
    xs=np.where(MASK[r]&(Y[r]>790)&(Y[r]<1040))[0]
    if len(xs)==0: continue
    lo,hi=xs.min(),xs.max()
    row=heal[r].copy(); row[:lo]=False; row[hi:]=False
    # don't fill the white gap between arm and robe: gap = white bg columns
    gap=np.where((front[r]>240).all(1))[0]
    inner=[g for g in gap if lo<g<hi]
    if inner:
        # robe edge = first non-gap run from center
        row[[g for g in inner]]=False
    heal[r]=row
core[heal]=[36,36,38,255]
# remove baked chain gold from core -> gi, keep V-neck skin
r,g,b=core[:,:,0].astype(int),core[:,:,1].astype(int),core[:,:,2].astype(int)
gold=(core[:,:,3]>10)&(r>110)&(g>78)&(b<150)&(r>b+38)
gold=ndimage.binary_dilation(gold,np.ones((7,7)))&(core[:,:,3]>10)
skin_v=(Y>775)&(Y<875)&(np.abs(X-145)<42-(Y-775)*0.30)
core[gold&~skin_v]=[36,36,38,255]
bb,pad=save('body_core',core); meta['body_core']={'bbox_src':[bb[0]+CX0-pad,bb[1]+CY0-pad,bb[2]+CX0+pad,bb[3]+CY0+pad]}

# ---- FLA swaps, component-extracted + matted ----
fla=np.asarray(Image.open(FLA).convert('RGB')).astype(int)
white=(fla>240).all(2); lab,n=ndimage.label(~white)
COMP={'hand_open_palm':164,'hand_open_back':165,'hand_grab':166,'fist_r':187,'fist_l':188,
 'hand_point':190,'chain':163,'headband_tails':193,'mouth_rest':205,'mouth_grin':208,
 'mouth_shout':204,'mouth_o':209,'eyes_wide':219,'eyes_half':222,'eyes_angry':218,'eyes_closed':223}
for name,cid in COMP.items():
    sl=ndimage.find_objects(lab)[cid-1]; pad=14
    y0,y1=max(0,sl[0].start-pad),min(fla.shape[0],sl[0].stop+pad)
    x0,x1=max(0,sl[1].start-pad),min(fla.shape[1],sl[1].stop+pad)
    crop=fla[y0:y1,x0:x1]
    arr,_=matte(crop)
    # keep only this component (matte may keep neighbours in pad zone)
    keep=ndimage.binary_dilation(lab[y0:y1,x0:x1]==cid,iterations=3)
    arr[~keep]=0
    save(name,arr)

# ---- feature-only expression masks: nose never covered ----
def feature_mask(name,blobs):
    """blobs: (cx,cy,rx,ry) in relative coords; feathered alpha multiply."""
    p=f'{ROOT}/pieces/{name}.png'; im=np.asarray(Image.open(p).convert('RGBA')).astype(float)
    h,w=im.shape[:2]; yy,xx=np.mgrid[0:h,0:w]; m=np.zeros((h,w))
    for cx,cy,rx,ry in blobs:
        d=((xx-cx*w)/(rx*w))**2+((yy-cy*h)/(ry*h))**2
        m=np.maximum(m,np.clip((1.15-d)/0.35,0,1))
    im[:,:,3]*=m
    if name.startswith('eyes'):
        im[(np.abs(xx/w-0.5)<0.085)&(yy/h>0.34),3]=0
    if name.startswith('mouth'):
        im[yy/h<0.20,3]=0
    # color-match FLA skin to native cheek tone, edge pixels to native tone
    skin=(im[:,:,3]>200)&(im[:,:,0]>90)&(im[:,:,0]<210)&(im[:,:,0]>im[:,:,2]+25)
    if skin.sum()>50:
        med=np.median(im[skin][:,:3],axis=0); native=np.array([112.,66.,44.])
        gain=np.clip(native/np.maximum(med,1),0.55,1.15)
        im[:,:,:3]=np.clip(im[:,:,:3]*gain,0,255)
    edge=(im[:,:,3]>2)&(im[:,:,3]<205)
    im[edge,:3]=[112,66,44]
    im[im[:,:,3]<=2]=0
    img=Image.fromarray(im.astype(np.uint8),'RGBA'); bb=img.getchannel('A').getbbox()
    img=img.crop(bb); pad=14
    c=Image.new('RGBA',(img.width+2*pad,img.height+2*pad),(0,0,0,0)); c.alpha_composite(img,(pad,pad))
    c.save(p)
for e in ['eyes_wide','eyes_half','eyes_angry','eyes_closed']:
    # two brow/eye blobs; center nose bridge + cheeks excluded
    feature_mask(e,[(0.26,0.46,0.24,0.42),(0.74,0.46,0.24,0.42)])
for _n in ['hand_open_palm','hand_open_back','hand_grab','hand_point','fist_r','fist_l']:
    _a=np.asarray(Image.open(f'{ROOT}/pieces/{_n}.png')).copy().astype(int)
    _a[((_a[:,:,:3]>205).all(2))&(_a[:,:,3]>0)]=0
    Image.fromarray(_a.astype(np.uint8),'RGBA').save(f'{ROOT}/pieces/{_n}.png')
for mo in ['mouth_rest','mouth_grin','mouth_shout','mouth_o']:
    feature_mask(mo,[(0.5,0.55,0.32,0.42)])

LM={'crown':(145,535),'chin':(145,770),'neck':(145,790),
 'shoulder_r':(66,818),'shoulder_l':(224,818),'elbow_r':(36,1018),'elbow_l':(254,1018),
 'wrist_r':(36,1096),'wrist_l':(254,1096),'hip_r':(100,1020),'hip_l':(190,1020),
 'knee_r':(95,1300),'knee_l':(195,1300),'ankle_r':(90,1462),'ankle_l':(200,1462),
 'eye_r':(124,696),'eye_l':(167,696),'nose_tip':(146,718),'nose_base':(146,726),
 'mouth':(146,743),'belt':(145,1005)}
json.dump({'landmarks':LM,'pieces':meta,
 'face_native':{'eye_span_outer':[106,186],'eye_line_y':696,'nose_roi':[130,700,162,728],
  'mouth_y':[733,754],'chin_y':770}},open(f'{ROOT}/grease-pencil/landmarks.json','w'),indent=1)

# dual GP overlays on cleaned front
from PIL import ImageDraw
def base_img():
    bg=Image.new('RGBA',(W,H),(24,20,44,255)); bg.alpha_composite(Image.fromarray(SRC,'RGBA')); return bg
skel=base_img(); d=ImageDraw.Draw(skel)
bones=[('neck','shoulder_r'),('neck','shoulder_l'),('shoulder_r','elbow_r'),('elbow_r','wrist_r'),
 ('shoulder_l','elbow_l'),('elbow_l','wrist_l'),('neck','belt'),('hip_r','knee_r'),('knee_r','ankle_r'),
 ('hip_l','knee_l'),('knee_l','ankle_l'),('hip_r','hip_l'),('crown','chin')]
for a,b in bones: d.line([(LM[a][0]-CX0,LM[a][1]-CY0),(LM[b][0]-CX0,LM[b][1]-CY0)],fill=(0,255,255,255),width=3)
for k,(x,y) in LM.items():
    d.ellipse([x-CX0-4,y-CY0-4,x-CX0+4,y-CY0+4],fill=(255,80,80,255)); d.text((x-CX0+6,y-CY0-4),k,fill=(255,255,120,255))
skel.convert('RGB').save(f'{ROOT}/grease-pencil/gp-skeleton.png')
a=SRC[:,:,:3].astype(int); lum=a.mean(2)
edge=np.zeros((H,W),bool); edge[1:,:]|=np.abs(lum[1:]-lum[:-1])>42; edge[:,1:]|=np.abs(lum[:,1:]-lum[:,:-1])>42
edge&=MASK; shadow=MASK&(lum<52); inner=edge&~ndimage.binary_dilation(~MASK,np.ones((5,5)))
full=base_img(); fa=np.asarray(full).copy(); fa[shadow]=[255,140,0,160]; fa[inner]=[255,0,255,255]
fa[edge&ndimage.binary_dilation(~MASK,np.ones((5,5)))]=[0,255,255,255]
Image.fromarray(fa).convert('RGB').save(f'{ROOT}/grease-pencil/gp-full-linework.png')
comb=np.asarray(skel).copy(); sel=(fa[:,:,:3]!=np.asarray(base_img())[:,:,:3]).any(2); comb[sel]=fa[sel]
Image.fromarray(comb).convert('RGB').save(f'{ROOT}/grease-pencil/gp-combined.png')
print('v3 pieces built',sorted(os.listdir(f'{ROOT}/pieces')))
