"""BROTHERMAN side torso CLEAN replacement (owner Dec20 16:47 CST).
Defect: side assembly showed a second arm down his side (far-arm clone left
at rest angle in every side pose + torso piece was only the chest crescent
with dark hole-fill smear where the arm occludes it, no back strap/side
panel). Fix, side torso only:
1. New torso FLA piece = complete tank-top torso, arms removed: back strap,
   chest, side panel under the arm, waist. Occluded panel painted shirt
   teal from the torso's own teal pixels, shaded, ink armhole seam.
   Visible strap/chest pixels exact from figure. No skin arm shape.
2. Side poses: far arm inherits near arm angles (paired), never left
   hanging down the torso while near arm fights.
Approved v16 front rig untouched. NOT APPROVED pending owner verdict."""
import os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage
ROOT=os.path.expanduser("~/workspace/cape-brotherman-angles-clean-dec20")
OUT=os.path.expanduser("~/workspace/cape-brotherman-side-torso-clean-dec20")
PAD=30
# measured torso silhouette (canvas px, figure 281x1200): back strap ->
# neckline -> chest -> waist -> back edge. Arm occludes x~35..190,y240..500;
# that interior is torso side panel, painted teal, NOT arm.
OUTLINE=[(45,222),(90,208),(140,204),(180,220),(215,248),(245,290),
 (276,365),(272,430),(264,490),(238,502),(180,512),(115,530),(75,542),
 (52,505),(38,455),(24,395),(14,330),(16,285),(28,245)]
ARMHOLE=[(22,302),(70,284),(140,274),(198,278)]  # strap bottom / armhole seam
def smooth_poly(pts,iters=3):
 p=[np.array(q,float) for q in pts]
 for _ in range(iters):
  q=[]
  for i in range(len(p)):
   a,b=p[i],p[(i+1)%len(p)]; q += [0.75*a+0.25*b,0.25*a+0.75*b]
  p=q
 return [tuple(v) for v in p]
def clean_side_torso(fig_rgba):
 fa=np.array(fig_rgba).copy(); H,W=fa.shape[:2]
 rgb=fa[:,:,:3].astype(int); R,G,B=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
 alpha=fa[:,:,3]>20
 teal=(G>110)&(B>110)&(R<120)&alpha
 m=Image.new("L",(W,H),0); ImageDraw.Draw(m).polygon(smooth_poly(OUTLINE),fill=255)
 mask=np.array(m)>0
 # exact visible shirt pixels inside mask stay exact
 exact=mask&teal
 # fill occluded panel: smooth cel field from torso's OWN teal row medians
 # (never skin/belt, no nearest-pixel Voronoi fan)
 row=np.zeros((H,3),np.float32); have=np.zeros(H,bool)
 for y in range(H):
  px=fa[y][exact[y]][:,:3]
  if len(px)>=8: row[y]=np.median(px,axis=0); have[y]=True
 ys=np.where(have)[0]; row=np.stack([np.interp(np.arange(H),ys,row[ys,c]) for c in range(3)],axis=1)
 row=ndimage.gaussian_filter1d(row,18,axis=0)
 fill=np.repeat(row[:,None,:],W,axis=1)
 yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
 # cel shade: darker toward back edge + under armhole, lighter chest
 shade=0.66+0.34*np.clip((xx-15)/195,0,1)**0.8
 shade*=1-0.10*np.exp(-((yy-430)/90)**2)*np.clip((170-xx)/120,0,1)
 fill*=shade[:,:,None]
 out=np.where(exact[:,:,None],fa[:,:,:3].astype(np.float32),fill)
 # trap/shoulder-girdle skin above armhole seam (arm removed, strap exact
 # teal retained): smooth field from figure's own skin row medians
 skin=(R>140)&(R>G+20)&(G>B+5)&(B<195)&alpha
 srow=np.zeros((H,3),np.float32); shave=np.zeros(H,bool)
 for y in range(H):
  px=fa[y][skin[y]][:,:3]
  if len(px)>=8: srow[y]=np.median(px,axis=0); shave[y]=True
 sy=np.where(shave)[0]; srow=np.stack([np.interp(np.arange(H),sy,srow[sy,c]) for c in range(3)],axis=1)
 srow=ndimage.gaussian_filter1d(srow,14,axis=0)
 sfill=np.repeat(srow[:,None,:],W,axis=1)*(0.86+0.14*np.clip((xx-20)/170,0,1))[:,:,None]
 seam_y=302-28*np.clip((xx-22)/176,0,1)**0.7
 trap=mask&~exact&(yy<seam_y)
 out[trap]=sfill[trap]
 # ink: outline band inside mask edge + armhole seam, dark brown-black
 dist=ndimage.distance_transform_edt(mask)
 ink=(dist<=2.2)&mask
 seam=Image.new("L",(W,H),0); sd=ImageDraw.Draw(seam); sd.line(smooth_poly(ARMHOLE+ARMHOLE[::-1],2)[:len(ARMHOLE)*4],fill=255,width=4,joint="curve")
 seam=np.array(seam)>0
 # shadow band just inside armhole seam (side panel side)
 seam_d=ndimage.distance_transform_edt(~seam)
 shadow=(seam_d<14)&(yy>seam_y)&mask&~exact
 out[shadow]*=0.86
 fold=Image.new("L",(W,H),0); ImageDraw.Draw(fold).line([(158,438),(120,482),(86,520)],fill=90,width=4,joint="curve")
 fm=np.array(fold)>0; out[fm&mask&~exact]*=0.82
 out[ink|seam]=[38,26,22]
 a=np.where(mask,255,0).astype(np.uint8)
 a=np.array(Image.fromarray(a).filter(ImageFilter.GaussianBlur(0.8)))
 piece=np.dstack([np.clip(out,0,255).astype(np.uint8),a])
 ys,xs=np.where(a>10); x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
 crop=Image.fromarray(piece[y0:y1+1,x0:x1+1])
 padded=Image.new("RGBA",(crop.width+2*PAD,crop.height+2*PAD),(0,0,0,0))
 padded.alpha_composite(crop,(PAD,PAD))
 stats={"mask_px":int(mask.sum()),"exact_teal_px":int(exact.sum()),
  "painted_panel_px":int((mask&~exact).sum())}
 return padded,(int(x0-PAD),int(y0-PAD)),stats
if __name__=="__main__":
 fig=Image.open(f"{ROOT}/pieces/side/_figure-canonical.png").convert("RGBA")
 piece,origin,stats=clean_side_torso(fig)
 piece.save(f"{OUT}/torso-clean.png")
 json.dump({"origin":list(origin),"size":list(piece.size),**stats},open(f"{OUT}/torso-meta.json","w"),indent=1)
 print(piece.size,origin,stats)
 # checker zoom
 bg=Image.new("RGBA",(piece.width*2,piece.height*2),(235,235,235,255))
 bg.alpha_composite(piece.resize((piece.width*2,piece.height*2),Image.NEAREST))
 bg.convert("RGB").save(f"{OUT}/proof/torso-clean-zoom.jpg",quality=92)
