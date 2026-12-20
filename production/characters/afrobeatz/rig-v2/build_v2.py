#!/usr/bin/env python3
"""AfroBeatz rig v2 — BROTHERMAN GP method (owner Dec19 22:19 CST: v1 thrown
together trash, facial expressions good keep exact, rebuild body/placement).
Pieces cut along ink contours of approved turnaround FRONT (not FLA-sheet
assembly), dual GP overlays skeleton+full-linework separate+combined,
landmarks measured on front grid, canonical swaps (v1 expression pieces
exact files), broadcast gates, katana-chain scene continuity.
Mesh skinning NOT opted in (owner specifies per character/area): overlap
auto-patch underlap behind torso.
"""
import json, math, os, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
ROOT=os.path.dirname(os.path.abspath(__file__))
TURN='/home/hatch/workspace/cape-afrobeatz-dec19/concept/afrobeatz-turnaround.webp'
V1='/home/hatch/workspace/cape-afrobeatz-rig-dec19/pieces'
# rig coords = turnaround source coords, front figure crop box
CX0,CY0=0,515; W,H=305,1030  # x 0..305 y 515..1545
LM={'crown':(145,535),'chin':(145,762),'neck':(145,782),
 'shoulder_r':(62,805),'shoulder_l':(228,805),'elbow_r':(38,1015),'elbow_l':(252,1015),
 'wrist_r':(40,1105),'wrist_l':(250,1105),'hip_r':(95,1010),'hip_l':(195,1010),
 'knee_r':(92,1300),'knee_l':(198,1300),'ankle_r':(88,1462),'ankle_l':(202,1462),
 'eye_line':(145,688),'mouth':(145,738),'belt':(145,1002)}
def front():
    im=Image.open(TURN).convert('RGB').crop((CX0,CY0,CX0+W,CY0+H))
    a=np.asarray(im).astype(int)
    mask=(255-a).max(2)>26
    mask=ndimage.binary_closing(mask,np.ones((3,3))); mask=ndimage.binary_fill_holes(mask)
    lab,n=ndimage.label(mask); sizes=[(lab==i).sum() for i in range(1,n+1)]
    keep=np.zeros_like(mask)
    for i,s in enumerate(sizes,1):
        if s>0.01*max(sizes): keep|=lab==i
    alpha=np.asarray(Image.fromarray((keep*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)))
    return np.dstack([a,alpha]).astype(np.uint8), keep
SRC,MASK=front()
def save_piece(name,arr):
    img=Image.fromarray(arr,'RGBA'); bb=img.getchannel('A').getbbox()
    img=img.crop(bb); pad=16
    c=Image.new('RGBA',(img.width+2*pad,img.height+2*pad),(0,0,0,0)); c.alpha_composite(img,(pad,pad))
    os.makedirs(f'{ROOT}/pieces',exist_ok=True); c.save(f'{ROOT}/pieces/{name}.png')
    return {'bbox_src':[bb[0]+CX0-pad,bb[1]+CY0-pad,bb[2]+CX0+pad,bb[3]+CY0+pad],'size':c.size}
def region(fn):
    yy,xx=np.mgrid[0:H,0:W]; X=xx+CX0; Y=yy+CY0
    m=fn(X,Y)&MASK; out=SRC.copy(); out[~m,3]=0; return out
meta={}
# head incl afro+neck (above shoulders), tapered underlap into collar
meta['head']=save_piece('head',region(lambda X,Y:(Y<792)))
# body core: torso/skirt/legs/shoes; arms+sleeves removed, cut hidden under sleeves
def core_fn(X,Y):
    if True:
        arm=((X<64)|(X>226))&(Y>788)&(Y<1180)
        return (Y>=748)&~arm
meta['body_core']=save_piece('body_core',region(core_fn))
# remove baked gold chain from core (chain is scene-toggle piece): gold->gi
core=np.asarray(Image.open(f'{ROOT}/pieces/body_core.png')).astype(int)
r,g,b=core[:,:,0],core[:,:,1],core[:,:,2]
gold=(core[:,:,3]>10)&(r>95)&(g>62)&(r>b+32)&(g>b+16)
gold=ndimage.binary_dilation(gold,np.ones((9,9)))&(core[:,:,3]>10)
core[gold,:3]=[38,38,40]
# soften: blur only healed zone edges via slight dark fold streaks kept simple
_ci=Image.fromarray(core.astype(np.uint8),'RGBA'); _d=ImageDraw.Draw(_ci); _bb=meta['body_core']['bbox_src']
def _L(x,y): return (x-_bb[0],y-_bb[1])
_d.line([_L(74,798),_L(192,968)],fill=(36,36,38,255),width=36)
_d.line([_L(218,818),_L(118,962)],fill=(36,36,38,255),width=27)
_d.ellipse([_L(206,800),_L(238,862)],fill=(36,36,38,255))
_d.ellipse([_L(62,788),_L(94,838)],fill=(36,36,38,255))
_d.line([_L(96,800),_L(150,900)],fill=(24,24,26,255),width=3)
_d.line([_L(196,806),_L(150,900)],fill=(24,24,26,255),width=3)
_ca=np.asarray(_ci).copy(); _ca[core[:,:,3]<=10,3]=0
# restore V-neck skin triangle from original core
_yy,_xx=np.mgrid[0:_ca.shape[0],0:_ca.shape[1]]; _X=_xx+_bb[0]; _Y=_yy+_bb[1]
_v=(_Y>775)&(_Y<868)&(np.abs(_X-145)<40-(_Y-775)*0.28)
_belt=(_Y>968)&(_Y<1045)&((_X<80)|(_X>210))
_ca[_belt,:3]=[36,36,38]
_orig=np.zeros_like(_ca); _sy,_sx=_bb[1]-CY0,_bb[0]-CX0; _dy,_dx=max(0,-_sy),max(0,-_sx); _h=min(_ca.shape[0]-_dy,SRC.shape[0]-max(0,_sy)); _w=min(_ca.shape[1]-_dx,SRC.shape[1]-max(0,_sx)); _orig[_dy:_dy+_h,_dx:_dx+_w]=SRC[max(0,_sy):max(0,_sy)+_h,max(0,_sx):max(0,_sx)+_w]
_ca[_v]=_orig[_v]
Image.fromarray(_ca,'RGBA').save(f'{ROOT}/pieces/body_core.png')
meta['gold_px_healed']=int(gold.sum())
# sleeves contour (shoulder->cuff) with inward underlap under torso edge
meta['sleeve_r']=save_piece('sleeve_r',region(lambda X,Y:(X<86)&(Y>788)&(Y<978)))
meta['sleeve_l']=save_piece('sleeve_l',region(lambda X,Y:(X>204)&(Y>788)&(Y<978)))
# native forearms+hands contour
meta['fore_r']=save_piece('fore_r',region(lambda X,Y:(X<66)&(Y>=1008)&(Y<1180)))
meta['fore_l']=save_piece('fore_l',region(lambda X,Y:(X>224)&(Y>=1008)&(Y<1180)))
# exact v1 expression + hand + chain + tails pieces (owner: expressions good keep exact)
for n in ['eyes_wide','eyes_half','eyes_angry','eyes_closed','mouth_rest','mouth_grin',
          'mouth_shout','mouth_o','hand_open_palm','hand_open_back','hand_grab',
          'hand_point','fist_r','fist_l','chain','headband_tails']:
    shutil.copy(f'{V1}/{n}.png',f'{ROOT}/pieces/{n}.png')
json.dump({'landmarks':LM,'pieces':meta},open(f'{ROOT}/grease-pencil/landmarks.json','w'),indent=1)

# ---- dual GP overlays: skeleton + full linework, separate + combined ----
def base_img():
    bg=Image.new('RGBA',(W,H),(24,20,44,255)); bg.alpha_composite(Image.fromarray(SRC,'RGBA')); return bg
skel=base_img(); d=ImageDraw.Draw(skel)
bones=[('neck','shoulder_r'),('neck','shoulder_l'),('shoulder_r','elbow_r'),('elbow_r','wrist_r'),
 ('shoulder_l','elbow_l'),('elbow_l','wrist_l'),('neck','belt'),('hip_r','knee_r'),('knee_r','ankle_r'),
 ('hip_l','knee_l'),('knee_l','ankle_l'),('hip_r','hip_l'),('crown','chin')]
for a,b in bones:
    d.line([(LM[a][0]-CX0,LM[a][1]-CY0),(LM[b][0]-CX0,LM[b][1]-CY0)],fill=(0,255,255,255),width=3)
for k,(x,y) in LM.items():
    d.ellipse([x-CX0-5,y-CY0-5,x-CX0+5,y-CY0+5],fill=(255,80,80,255)); d.text((x-CX0+7,y-CY0-4),k,fill=(255,255,120,255))
skel.convert('RGB').save(f'{ROOT}/grease-pencil/gp-skeleton.png')
# full linework from turnaround ink/shadow itself
a=SRC[:,:,:3].astype(int); lum=a.mean(2)
edge=np.zeros((H,W),bool); edge[1:,:]|=np.abs(lum[1:]-lum[:-1])>42; edge[:,1:]|=np.abs(lum[:,1:]-lum[:,:-1])>42
edge&=MASK; shadow=MASK&(lum<52); inner=edge&~ndimage.binary_dilation(~MASK,np.ones((5,5)))
full=base_img(); fa=np.asarray(full).copy()
fa[shadow]=[255,140,0,160]; fa[inner]=[255,0,255,255]
outline=edge&ndimage.binary_dilation(~MASK,np.ones((5,5))); fa[outline]=[0,255,255,255]
Image.fromarray(fa).convert('RGB').save(f'{ROOT}/grease-pencil/gp-full-linework.png')
comb=np.asarray(skel).copy(); m=np.asarray(Image.fromarray(fa))[:,:,0]>0
overlay=np.asarray(Image.fromarray(fa)); sel=(overlay[:,:,:3]!=np.asarray(base_img())[:,:,:3]).any(2)
comb[sel]=overlay[sel]; Image.fromarray(comb).convert('RGB').save(f'{ROOT}/grease-pencil/gp-combined.png')
json.dump({'ink_edge_px':int(edge.sum()),'shadow_px':int(shadow.sum()),'outline_px':int(outline.sum()),
 'inner_px':int(inner.sum()),'landmarks':LM},open(f'{ROOT}/grease-pencil/overlay-stats.json','w'),indent=1)
# all-angles full linework
im=Image.open(TURN).convert('RGB'); aa=np.asarray(im).astype(int); mm=(255-aa).max(2)>26
lum2=aa.mean(2); e2=np.zeros(mm.shape,bool); e2[1:,:]|=np.abs(lum2[1:]-lum2[:-1])>42; e2[:,1:]|=np.abs(lum2[:,1:]-lum2[:,:-1])>42
out=np.full((*mm.shape,3),24,np.uint8); out[mm]=aa[mm]; out[mm&(lum2<52)]=[255,140,0]; out[e2&mm]=[0,255,255]
Image.fromarray(out).save(f'{ROOT}/grease-pencil/gp-full-linework-all-angles.png')
print('pieces+GP done',meta['gold_px_healed'],'gold healed')

# heal gold tips baked into sleeve pieces
for _sn in ('sleeve_r','sleeve_l'):
    _sp=np.asarray(Image.open(f'{ROOT}/pieces/{_sn}.png')).astype(int)
    _r,_g,_b=_sp[:,:,0],_sp[:,:,1],_sp[:,:,2]
    _gm=(_sp[:,:,3]>10)&(_r>95)&(_g>62)&(_r>_b+32)
    _gm=ndimage.binary_dilation(_gm,np.ones((7,7)))&(_sp[:,:,3]>10)
    _sp[_gm,:3]=[36,36,38]; Image.fromarray(_sp.astype(np.uint8),'RGBA').save(f'{ROOT}/pieces/{_sn}.png')
