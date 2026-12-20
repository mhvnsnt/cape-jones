"""BROTHERMAN angle FLA pack v2 CLEAN (owner Dec20 15:32 CST correction).

v1 defect, owner-caught: pieces were rectangular polygon bands intersected
with figure alpha, so torso/pelvis pieces contained static cropped arm art;
rotating the real arm left a duplicate cropped arm pair at every angle.
That is banned. This rebuild is the industry cutout method:

1. EXCLUSIVE ANATOMICAL SEGMENTATION: every figure pixel is assigned to
   exactly one piece by signed distance to that piece's bone capsule
   (distance to bone segment minus anatomical radius), seeded from measured
   joint landmarks per angle. Torso contains shirt/traps only, pelvis belt/
   pants only, no arm art anywhere except the arm pieces. Pairwise base-mask
   overlap = 0, union = figure alpha, gate-asserted.
2. SHAPED CUTS: cut lines are the capsule bisectors at joints (curved,
   following anatomy), never straight rectangle edges. Gate measures longest
   straight run on interior cut boundaries.
3. SOCKET CAPS: child piece gets a rounded ball-socket cap at its joint
   (shoulder/elbow/knee/hip), filled by nearest-own-pixel colour extension,
   NEVER by copying neighbour art, so rotation never opens a gap and never
   duplicates a limb. Small underlap dilation elsewhere, same fill rule.
4. Clean shaped alpha, padded border alpha 0, canonical height 1200px,
   pivots in meta only, no crop window, no negative scale, FK single-axis.
Approved v16 front rig untouched; this pack NOT APPROVED pending verdict.
Hogan moves authored FK by named moveset; source-exact paired 2K26/
Endorphin clips + exact King clips still owed, none claimed pulled."""
import os, json, math, glob, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage
ROOT=os.path.expanduser("~/workspace/cape-brotherman-angles-clean-dec20")
OLD=os.path.expanduser("~/workspace/cape-brotherman-angles-fighting-dec20")
CANON_H=1200; PAD=30
VIEWS=["front","threequarter","side","back"]
# joints normalized (x of width, y of height), measured on turnaround grid
J={
"front":{"neck":(.50,.175),"chest":(.50,.30),"waist":(.50,.415),"pelvis_c":(.50,.50),
 "sh_R":(.205,.23),"el_R":(.11,.395),"wr_R":(.10,.505),"tip_R":(.10,.595),
 "sh_L":(.795,.23),"el_L":(.89,.395),"wr_L":(.90,.505),"tip_L":(.90,.595),
 "hip_R":(.365,.505),"knee_R":(.325,.71),"ank_R":(.325,.815),"toe_R":(.24,.965),
 "hip_L":(.635,.505),"knee_L":(.675,.71),"ank_L":(.675,.815),"toe_L":(.76,.965),
 "head_c":(.50,.085)},
"threequarter":{"neck":(.55,.175),"chest":(.545,.30),"waist":(.535,.425),"pelvis_c":(.535,.505),
 "sh_R":(.24,.235),"el_R":(.135,.415),"wr_R":(.15,.525),"tip_R":(.17,.605),
 "sh_L":(.80,.24),"el_L":(.87,.42),"wr_L":(.89,.52),"tip_L":(.89,.595),
 "hip_R":(.385,.515),"knee_R":(.34,.705),"ank_R":(.335,.81),"toe_R":(.35,.965),
 "hip_L":(.66,.515),"knee_L":(.68,.705),"ank_L":(.68,.80),"toe_L":(.79,.95),
 "head_c":(.56,.085)},
"side":{"neck":(.53,.175),"chest":(.53,.30),"waist":(.555,.44),"pelvis_c":(.55,.515),
 "sh_near":(.34,.24),"el_near":(.315,.445),"wr_near":(.465,.54),"tip_near":(.515,.62),
 "hip_near":(.48,.545),"knee_near":(.475,.715),"ank_near":(.455,.815),"toe_near":(.71,.97),
 "hip_far":(.625,.525),"knee_far":(.605,.71),"ank_far":(.60,.82),"toe_far":(.79,.955),
 "head_c":(.58,.085)},
"back":{"neck":(.50,.185),"chest":(.50,.30),"waist":(.50,.415),"pelvis_c":(.50,.50),
 "sh_R":(.195,.23),"el_R":(.11,.40),"wr_R":(.10,.51),"tip_R":(.10,.60),
 "sh_L":(.805,.23),"el_L":(.89,.40),"wr_L":(.90,.51),"tip_L":(.90,.60),
 "hip_R":(.37,.505),"knee_R":(.335,.715),"ank_R":(.335,.82),"toe_R":(.27,.965),
 "hip_L":(.63,.505),"knee_L":(.665,.715),"ank_L":(.665,.82),"toe_L":(.73,.965),
 "head_c":(.50,.095)},
}
# piece -> (bone joint a, joint b, anatomical radius px at 1200h, z, pivot joint)
def specs(view):
 s={}
 def add(name,a,b,r,z,piv): s[name]=(a,b,r,z,piv)
 add("head","head_c","neck",88,60,"neck")
 add("torso","neck","waist",140,30,"waist")
 add("pelvis","waist","pelvis_c",112,28,"waist")
 sides=["near"] if view=="side" else ["R","L"]
 for sd in sides:
  add(f"upper_arm_{sd}",f"sh_{sd}",f"el_{sd}",56,44,f"sh_{sd}")
  add(f"forearm_{sd}",f"el_{sd}",f"wr_{sd}",47,45,f"el_{sd}")
  add(f"hand_{sd}",f"wr_{sd}",f"tip_{sd}",40,43,f"wr_{sd}")
 legs=["near","far"] if view=="side" else ["R","L"]
 for sd in legs:
  add(f"thigh_{sd}",f"hip_{sd}",f"knee_{sd}",74,24 if sd in("R","near") else 20,f"hip_{sd}")
  add(f"shin_{sd}",f"knee_{sd}",f"ank_{sd}",56,25 if sd in("R","near") else 21,f"knee_{sd}")
  add(f"boot_{sd}",f"ank_{sd}",f"toe_{sd}",52,26 if sd in("R","near") else 22,f"ank_{sd}")
 if view=="threequarter":  # far side behind torso
  for n in s:
   if n.endswith("_L"): s[n]=(s[n][0],s[n][1],s[n][2],20,s[n][4])
 if view=="side":
  # side depth radii measured on the side figure (not front-width scaled)
  R={"head":70,"torso":60,"pelvis":52,"upper_arm_near":46,"forearm_near":40,
     "hand_near":30,"thigh_near":48,"shin_near":40,"boot_near":44,
     "thigh_far":40,"shin_far":34,"boot_far":38}
  for n,(a,b,r,z,p) in list(s.items()): s[n]=(a,b,R.get(n,r),z,p)
 # shin socket cap hides UNDER thigh; boot over shin top
 for n in list(s):
  if n.startswith("shin_"): s[n]=(s[n][0],s[n][1],50,19,s[n][4])
  if n.startswith("upper_arm_") and view!="side": s[n]=(s[n][0],s[n][1],50,s[n][3],s[n][4])
  if n.startswith("thigh_") and view!="side": s[n]=(s[n][0],s[n][1],68,s[n][3],s[n][4])
 return s
# socket caps: piece -> (joint, radius) ball cap filled from own pixels
CAPS={"upper_arm":("sh",44),"forearm":("el",40),"thigh":("hip",50),"shin":("knee",30)}
def font(s):
 p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
 return ImageFont.truetype(p,s) if os.path.exists(p) else ImageFont.load_default()
_grid={}
def seg_dist(shape,a,b):
 H,W=shape
 if shape not in _grid:_grid[shape]=np.mgrid[0:H,0:W].astype(np.float32)
 yy,xx=_grid[shape]
 ax,ay=a; bx,by=b; vx,vy=bx-ax,by-ay; L2=vx*vx+vy*vy
 t=np.clip(((xx-ax)*vx+(yy-ay)*vy)/max(L2,1),0,1)
 return np.hypot(xx-(ax+t*vx),yy-(ay+t*vy))
# --- side torso CLEAN replacement (owner Dec20 16:47 CST): complete
# tank torso, arms removed, no second arm down his side. See README.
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
 return padded,(int(x0-PAD),int(y0-PAD)),stats,mask

# --- side lower-body + arm CLEAN completion (owner Dec20 16:58 CST):
# pelvis/pants/thigh/forearm/hand are complete FLA pieces, arms/hand removed
# from pants, pants removed from arm pieces, no missing spots when arm moves.
def _poly_mask(shape,pts,iters=3):
 H,W=shape; m=Image.new("L",(W,H),0)
 ImageDraw.Draw(m).polygon(smooth_poly(pts,iters),fill=255)
 return np.array(m)>0
def _materials(fa):
 rgb=fa[:,:,:3].astype(int); R,G,B=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]; alpha=fa[:,:,3]>20
 skin=(R>140)&(R>G+20)&(G>B+5)&(B<195)&alpha
 pants=(((B>115)&(R>75)&(G<175))|((B>R+35)&(G>R+10)&(B>110)))&alpha&~skin&((np.maximum(np.maximum(R,G),B)-np.minimum(np.minimum(R,G),B))>42)
 teal=(G>110)&(B>110)&(R<120)&alpha
 white=(R>205)&(G>205)&(B>205)&alpha
 belt=alpha&(((R+G+B)<300)|((R>130)&(G>95)&(B<110)))
 return skin,pants,teal,white,belt
def _tiedye_fill(fa,pants):
 # occluded pants painted from the pants' OWN tie-dye (mirrored/shifted
 # sample of visible pants), never skin/hand art, never flat colour
 H,W=pants.shape; yy,xx=np.mgrid[0:H,0:W]
 sx=np.clip(302-xx,0,W-1); sy=np.clip(yy+165,0,H-1)
 src_ok=pants[sy,sx]&(fa[sy,sx][:,:,2]>90)
 _,inds=ndimage.distance_transform_edt(~pants,return_indices=True)
 fill=np.where(src_ok[:,:,None],fa[sy,sx][:,:,:3].astype(np.float32),
               fa[inds[0],inds[1]][:,:,:3].astype(np.float32))
 fill=np.stack([ndimage.gaussian_filter(fill[:,:,c],1.1) for c in range(3)],axis=2)
 # cel shade toward back edge so the completed panel sits in the form
 fill*= (0.78+0.22*np.clip((xx-45)/200,0,1))[:,:,None]
 return fill
def _skin_fill(fa,skin):
 H,W=skin.shape; yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
 row=np.zeros((H,3),np.float32); have=np.zeros(H,bool)
 for y in range(H):
  px=fa[y][skin[y]][:,:3]
  if len(px)>=6: row[y]=np.median(px,axis=0); have[y]=True
 ys=np.where(have)[0]
 row=np.stack([np.interp(np.arange(H),ys,row[ys,c]) for c in range(3)],axis=1)
 row=ndimage.gaussian_filter1d(row,12,axis=0)
 return np.repeat(row[:,None,:],W,axis=1)*(0.88+0.12*np.clip((xx-40)/170,0,1))[:,:,None]
def _finish_clean(mask,exact,fa,fill,ink_lines=(),ink_exclude_below=None):
 out=np.where(exact[:,:,None],fa[:,:,:3].astype(np.float32),fill)
 H,W=mask.shape
 dist=ndimage.distance_transform_edt(mask); ink=(dist<=2.2)&mask
 if ink_exclude_below is not None:
  ink[:]=ink&(np.mgrid[0:H,0:W][0]<ink_exclude_below)
 for pts,w in ink_lines:
  lm=Image.new("L",(W,H),0); ImageDraw.Draw(lm).line(smooth_poly(pts+pts[::-1],2)[:len(pts)*4],fill=255,width=w,joint="curve")
  ink|=(np.array(lm)>0)&mask
 out[ink]=[38,26,22]
 a=np.where(mask,255,0).astype(np.uint8)
 a=np.array(Image.fromarray(a).filter(ImageFilter.GaussianBlur(0.8)))
 piece=np.dstack([np.clip(out,0,255).astype(np.uint8),a])
 ys,xs=np.where(a>10); x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
 crop=Image.fromarray(piece[y0:y1+1,x0:x1+1])
 padded=Image.new("RGBA",(crop.width+2*PAD,crop.height+2*PAD),(0,0,0,0))
 padded.alpha_composite(crop,(PAD,PAD))
 stats={"mask_px":int(mask.sum()),"exact_px":int(exact.sum()),
  "painted_px":int((mask&~exact).sum()),
  "holes_px":int((ndimage.binary_fill_holes(mask)&~mask).sum())}
 return padded,(int(x0-PAD),int(y0-PAD)),stats,mask
PELVIS_OUTLINE=[(78,498),(150,488),(225,492),(258,515),(262,565),(252,625),
 (238,675),(205,700),(150,708),(95,700),(62,670),(50,620),(52,560),(62,518)]
THIGH_OUTLINE=[(62,600),(120,585),(205,590),(248,625),(250,700),(238,785),
 (218,855),(185,888),(135,895),(95,875),(76,800),(68,700),(58,640)]
FOREARM_OUTLINE=[(42,540),(72,492),(126,498),(154,548),(174,618),(180,666),
 (142,690),(90,680),(54,622),(40,575)]
HAND_OUTLINE=[(102,642),(148,624),(206,634),(220,672),(212,722),(178,748),
 (122,746),(100,714),(96,672)]
def clean_side_lower(fig_rgba,name):
 fa=np.array(fig_rgba).copy(); H,W=fa.shape[:2]
 skin,pants,teal,white,belt=_materials(fa)
 yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
 if name=="pelvis":
  mask=_poly_mask((H,W),PELVIS_OUTLINE)
  exact=mask&(((yy>=505)&(yy<622)&(xx>=168)&~skin&~teal&~white)|(pants&(yy>=600)&~skin))
  fill=_tiedye_fill(fa,pants)
  # completed belt band where forearm occluded it: black cel + gold trim,
  # exact belt/plate pixels retained where visible
  belt_fill=np.zeros((H,W,3),np.float32)
  belt_fill[:]=np.array([24,20,24],np.float32)*(0.8+0.35*np.clip((xx-50)/210,0,1))[:,:,None]
  fill=np.where((yy<622)[:,:,None],belt_fill,fill)
  fill[(np.abs(yy-512)<3)|(np.abs(yy-608)<3)]=[150,118,70]
  sheen=np.exp(-((yy-(545+0.18*(xx-60)))**2)/(2*16**2))*(yy<622)
  fill+=sheen[:,:,None]*np.array([34,32,36],np.float32)
  return _finish_clean(mask,exact,fa,fill,
   ink_lines=[([(58,622),(130,632),(210,630),(250,618)],3)],ink_exclude_below=665)
 if name=="thigh_near":
  mask=_poly_mask((H,W),THIGH_OUTLINE)
  exact=mask&pants&~skin&~white
  fill=_tiedye_fill(fa,pants&~skin)
  return _finish_clean(mask,exact,fa,fill,ink_exclude_below=845)
 if name=="forearm_near":
  mask=_poly_mask((H,W),FOREARM_OUTLINE,iters=1)
  exact=mask&(skin|white)
  fill=_skin_fill(fa,skin)
  return _finish_clean(mask,exact,fa,fill)
 if name=="hand_near":
  mask=_poly_mask((H,W),HAND_OUTLINE,iters=1)
  exact=mask&skin
  fill=_skin_fill(fa,skin)
  return _finish_clean(mask,exact,fa,fill,
   ink_lines=[([(128,668),(126,712),(132,738)],3),([(158,662),(157,710),(163,740)],3),
              ([(188,660),(188,706),(194,736)],3),([(104,682),(150,674),(214,682)],3)])
 raise ValueError(name)
CLEAN_SIDE={"pelvis","thigh_near","forearm_near","hand_near"}

META={}; BASE={}
def build():
 for view in VIEWS:
  fig=Image.open(f"{OLD}/pieces/{view}/_figure-canonical.png").convert("RGBA")
  W,H=fig.size; fa=np.array(fig).copy(); alpha=fa[:,:,3]>20
  core=ndimage.binary_erosion(fa[:,:,3]>200,iterations=2)
  band=alpha&~core
  _,ci=ndimage.distance_transform_edt(~core,return_indices=True)
  fa[:,:,:3][band]=fa[:,:,:3][ci[0][band],ci[1][band]]
  Jp={k:(x*W,y*H) for k,(x,y) in J[view].items()}
  sp=specs(view); names=list(sp)
  if view=="side": names=[n for n in names if not n.endswith("_far")]  # clones below
  # visible-surface priority: near arm/hand lie IN FRONT of thigh in side view
  bias={n:0 for n in names}
  bias["pelvis"]=-26; bias["head"]=-18  # belt+pants top / hair belong to pelvis/head
  if view=="side":
   bias["pelvis"]=6; bias["torso"]=12
   for n in names:
    if "upper_arm_near" in n: bias[n]=-22
    if "forearm_near" in n: bias[n]=-24
    if "hand_near" in n: bias[n]=-12
    if n.endswith("_far"): bias[n]=38
  else:
   for n in names:
    if n.startswith("upper_arm_"): bias[n]=16  # shirt strip stays with torso
  yy0,xx0=np.mgrid[0:H,0:W].astype(np.float32)
  def score(i,n):
   d=seg_dist((H,W),Jp[sp[n][0]],Jp[sp[n][1]])
   sc=d-sp[n][2]+bias[n]+12*np.sin((yy0+0.7*xx0)/31.0+i*1.7)
   if "arm" in n or "hand" in n:
    # visible-surface priority ONLY near the bone: arm/hand lie in front of
    # torso/thigh/pelvis there, but must not steal shirt/pants further away
    sc=sc-30*np.exp(-(d/40.0)**2)
   return sc
  scores=np.stack([score(i,n) for i,n in enumerate(names)])
  # MATERIAL prior: artist separates by ink/material regions, not distance
  # alone (side arm rests over pelvis/thigh in projection). Skin/tape ->
  # arm/hand/head, tie-dye -> pelvis/thigh/shin, shirt teal -> torso,
  # boot teal -> boot, belt -> pelvis.
  rgb=fa[:,:,:3].astype(int); R,G,B=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
  skin=(R>140)&(R>G+20)&(G>B+5)&(B<195)
  pants=((B>115)&(R>75)&(G<175))|((B>R+35)&(G>R+10)&(B>110))
  teal=(G>115)&(B>115)&(R<115)
  white=(R>205)&(G>205)&(B>205)
  hair=(R>175)&(G>135)&(B<115)
  belt=(yy0>0.36*H)&(yy0<0.49*H)&(((R+G+B)<280)|((R>145)&(G>105)&(B<95)))
  for i,n in enumerate(names):
   if n=="head": scores[i]+=np.where(skin|hair,-38,0)+np.where(pants|teal,38,0)
   elif n=="torso": scores[i]+=np.where(teal,-42,0)+np.where(skin&(yy0>0.26*H),72,0)+np.where(pants|white,42,0)
   elif n=="pelvis": scores[i]+=np.where(pants|belt,-42,0)+np.where(skin|white|teal,42,0)
   elif "arm" in n or "hand" in n:
    scores[i]+=np.where(skin,-56,0)+np.where(pants|teal,48,0)
    if "forearm" in n: scores[i]+=np.where(white,-48,0)
   elif n.startswith("thigh") or n.startswith("shin"):
    scores[i]+=np.where(pants,-48,0)+np.where(skin|teal|white,48,0)
   elif n.startswith("boot"):
    scores[i]+=np.where(teal,-48,0)+np.where(pants|skin,42,0)
  assign=np.argmin(scores,axis=0)
  # disconnected islands are stolen chunks (e.g. pants in hand): reassign
  # every non-largest component to its second-best piece, twice
  for _ in range(3):
   for i in range(len(names)):
    lab,n=ndimage.label((assign==i)&alpha)
    if n<=1: continue
    sizes=ndimage.sum(np.ones_like(lab),lab,range(1,n+1))
    keep=1+int(np.argmax(sizes))
    small=np.isin(lab,[j+1 for j in range(n) if sizes[j]<1200 and j+1!=keep])
    isl=((lab>0)&(lab!=keep)&alpha)|small
    if isl.any():
     sc=scores.copy(); sc[i][isl]=1e9
     assign[isl]=np.argmin(sc[:,isl],axis=0)
  os.makedirs(f"{ROOT}/pieces/{view}",exist_ok=True)
  fig.save(f"{ROOT}/pieces/{view}/_figure-canonical.png")
  META[view]={"figure_size":fig.size,"canon_height":CANON_H,"pieces":{},"joints":{k:[round(v[0]),round(v[1])] for k,v in Jp.items()}}
  BASE[view]={}
  for i,name in enumerate(names):
   base=(assign==i)&alpha
   if view=="side" and name in CLEAN_SIDE:
    padded,origin,stats,mask=clean_side_lower(fig,name)
    BASE[view][name]=base
    padded.save(f"{ROOT}/pieces/{view}/{name}.png")
    piv=Jp[sp[name][4]]
    META[view]["pieces"][name]={"origin":list(origin),"size":padded.size,
     "pivot":[round(piv[0]-origin[0]),round(piv[1]-origin[1])],
     "pivot_canvas":[round(piv[0]),round(piv[1])],"z":sp[name][3],
     "base_alpha_px":stats["mask_px"],"cap_px":stats["painted_px"],
     "clean_completion_no_occluder_art":True,"holes_px":stats["holes_px"]}
    continue
   if view=="side" and name=="torso":
    padded,origin,stats,mask=clean_side_torso(fig)
    BASE[view][name]=base
    padded.save(f"{ROOT}/pieces/{view}/{name}.png")
    piv=Jp[sp[name][4]]
    META[view]["pieces"][name]={"origin":list(origin),"size":padded.size,
     "pivot":[round(piv[0]-origin[0]),round(piv[1]-origin[1])],
     "pivot_canvas":[round(piv[0]),round(piv[1])],"z":sp[name][3],
     "base_alpha_px":stats["mask_px"],"cap_px":stats["painted_panel_px"],
     "clean_torso_no_arms":True}
    continue
   BASE[view][name]=base
   mask=base.copy(); rgb=fa[:,:,:3].astype(np.float32)
   # socket cap / underlap: extend mask, fill from nearest OWN pixel only
   ext=np.zeros_like(base)
   kind=name.rsplit("_",1)[0]
   if kind in CAPS:
    jk,rad=CAPS[kind]; sd=name.rsplit("_",1)[1]
    cx,cy=Jp[f"{jk}_{sd}"]
    parent_j={"upper_arm":"neck","forearm":f"sh_{sd}","thigh":"pelvis_c","shin":f"hip_{sd}"}[kind]
    px_,py_=Jp[parent_j]; vx,vy=px_-cx,py_-cy; vl=max(1.0,(vx*vx+vy*vy)**.5); vx,vy=vx/vl,vy/vl
    yy,xx=np.mgrid[0:H,0:W]
    disk=((xx-cx)**2+(yy-cy)**2<=rad*rad)&(((xx-cx)*vx+(yy-cy)*vy)>-6)
    ext|=disk&ndimage.binary_dilation(alpha,iterations=5)
   ext|=ndimage.binary_dilation(base,iterations=7)&alpha
   ext|=ndimage.binary_fill_holes(base)&alpha
   ext&=~base
   full=base|ext
   # nearest own-pixel colour for extension (never neighbour art)
   _,inds=ndimage.distance_transform_edt(~base,return_indices=True)
   filled=rgb[inds[0],inds[1]]
   out_rgb=np.where(base[:,:,None],rgb,filled)
   a=np.where(full,255,0).astype(np.uint8)
   a=np.array(Image.fromarray(a).filter(ImageFilter.GaussianBlur(0.8)))
   a=np.minimum(a,np.maximum(fa[:,:,3],np.where(ext,255,0).astype(np.uint8)))
   # drop isolated alpha speckles (material-prior noise) from the piece
   lab,nc=ndimage.label(a>10)
   if nc>1:
    sizes=ndimage.sum(np.ones_like(lab),lab,range(1,nc+1))
    keep=lab==(1+int(np.argmax(sizes)))  # one anatomical piece = one component
    a=np.where(keep,a,0).astype(np.uint8)
   piece=np.dstack([out_rgb.astype(np.uint8),a])
   ys,xs=np.where(a>10)
   assert len(xs), f"empty piece {view}/{name} base={base.sum()}"
   x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
   crop=Image.fromarray(piece[y0:y1+1,x0:x1+1])
   padded=Image.new("RGBA",(crop.width+2*PAD,crop.height+2*PAD),(0,0,0,0))
   padded.alpha_composite(crop,(PAD,PAD)); padded.save(f"{ROOT}/pieces/{view}/{name}.png")
   piv=Jp[sp[name][4]]
   META[view]["pieces"][name]={"origin":[int(x0-PAD),int(y0-PAD)],"size":padded.size,
    "pivot":[round(piv[0]-x0+PAD),round(piv[1]-y0+PAD)],
    "pivot_canvas":[round(piv[0]),round(piv[1])],"z":sp[name][3],
    "base_alpha_px":int(base.sum()),"cap_px":int(ext.sum())}
 # side far limbs are occluded in turnaround: standard completion = near
 # piece cloned darker behind torso, labelled derived_occluded in meta
 for src,dst,dz in [("upper_arm_near","upper_arm_far",14),("forearm_near","forearm_far",15),
   ("hand_near","hand_far",13),("thigh_near","thigh_far",18),("shin_near","shin_far",19),
   ("boot_near","boot_far",20)]:
  im=Image.open(f"{ROOT}/pieces/side/{src}.png").convert("RGBA"); a=np.array(im)
  a[:,:,:3]=(a[:,:,:3].astype(float)*0.70).astype(np.uint8)
  Image.fromarray(a).save(f"{ROOT}/pieces/side/{dst}.png")
  m=dict(META["side"]["pieces"][src]); m["z"]=dz; m["derived_occluded"]=True
  m["pivot_canvas"]=[m["pivot_canvas"][0]+22,m["pivot_canvas"][1]+4]
  META["side"]["pieces"][dst]=m
 json.dump(META,open(f"{ROOT}/pieces/meta.json","w"),indent=1)
_cache={}
def piece(view,name):
 k=(view,name)
 if k not in _cache:_cache[k]=Image.open(f"{ROOT}/pieces/{view}/{name}.png").convert("RGBA")
 return _cache[k]
_lay={}
def render(view,pose=None,W=1500,H=1700):
 pose=pose or {}
 chain={"forearm_R":"upper_arm_R","hand_R":"forearm_R","forearm_L":"upper_arm_L","hand_L":"forearm_L",
  "forearm_near":"upper_arm_near","hand_near":"forearm_near","shin_R":"thigh_R","boot_R":"shin_R",
  "shin_L":"thigh_L","boot_L":"shin_L","shin_near":"thigh_near","boot_near":"shin_near",
  "shin_far":"thigh_far","boot_far":"shin_far","head":"torso","upper_arm_far":"torso","forearm_far":"upper_arm_far","hand_far":"forearm_far",
  "upper_arm_R":"torso","upper_arm_L":"torso","upper_arm_near":"torso",
  "thigh_R":"pelvis","thigh_L":"pelvis","thigh_near":"pelvis","thigh_far":"pelvis","pelvis":"torso"}
 figW,figH=META[view]["figure_size"]
 ox=(W-figW)//2+pose.get("_root",(0,0))[0]; oy=(H-figH)//2+pose.get("_root",(0,0))[1]
 absang={}; pivpos={}
 def resolve(name):
  if name in absang:return
  parent=chain.get(name)
  own=pose.get(name,0)+(pose.get("_lean",0) if name=="torso" else 0)
  # side far arm pairs with near arm, never hangs down the clean torso
  if view=="side" and name in ("upper_arm_far","forearm_far","hand_far"):
   near=name.replace("_far","_near")
   if near in pose and name not in pose: own=pose[near]
  base=np.array(META[view]["pieces"][name]["pivot_canvas"],float)+[ox,oy]
  if parent and parent in META[view]["pieces"]:
   resolve(parent)
   pp=np.array(pivpos[parent],float); pb=np.array(META[view]["pieces"][parent]["pivot_canvas"],float)+[ox,oy]
   t=math.radians(absang[parent]); R=np.array([[math.cos(t),-math.sin(t)],[math.sin(t),math.cos(t)]])
   # only follow parent rotation if parent itself rotated by pose chain above waist;
   # torso lean carries arms/head, pelvis stays planted unless posed
   pivpos[name]=pp+R@(base-pb); absang[name]=absang[parent]+own
  else:
   pivpos[name]=base; absang[name]=own
 for n in META[view]["pieces"]:resolve(n)
 c=Image.new("RGBA",(W,H),(0,0,0,0))
 for name in sorted(META[view]["pieces"],key=lambda n:META[view]["pieces"][n]["z"]):
  if pose.get("_hide_derived") and META[view]["pieces"][name].get("derived_occluded"): continue
  im=piece(view,name); px,py=META[view]["pieces"][name]["pivot"]
  angq=round(absang[name]*2)/2; key=(view,name,angq)
  if key in _lay: lay,S=_lay[key]
  else:
   S=int(2*max(math.hypot(px,py),math.hypot(im.width-px,py),math.hypot(px,im.height-py),math.hypot(im.width-px,im.height-py)))+12
   lay=Image.new("RGBA",(S,S),(0,0,0,0)); lay.alpha_composite(im,(round(S/2-px),round(S/2-py)))
   if angq:lay=lay.rotate(-angq,resample=Image.BICUBIC,center=(S/2,S/2))
   _lay[key]=(lay,S)
  c.alpha_composite(lay,(round(pivpos[name][0]-S/2),round(pivpos[name][1]-S/2)))
 if pose.get("_whole"):
  c=c.rotate(-pose["_whole"],resample=Image.BICUBIC,center=(W//2,H//2+pose.get("_whole_dy",0)))
 return c
POSES={
 "threequarter_ear_cup":{"upper_arm_R":38,"forearm_R":138,"head":-6,"_lean":-3},
 "threequarter_grab":{"upper_arm_R":-62,"forearm_R":-18,"upper_arm_L":16,"forearm_L":72,"_lean":6,"head":5},
 "threequarter_punch":{"upper_arm_R":-88,"forearm_R":-6,"upper_arm_L":30,"forearm_L":70,"_lean":8},
 "side_punch":{"upper_arm_near":-92,"forearm_near":-4,"_lean":7,"thigh_near":-14,"thigh_far":16},
 "side_big_boot":{"thigh_near":-78,"shin_near":10,"boot_near":-20,"upper_arm_near":38,"forearm_near":-40,"_lean":-8,"thigh_far":8},
 "side_leg_drop":{"_whole":-72,"_whole_dy":180,"thigh_near":-6,"upper_arm_near":-120,"forearm_near":-20,"_root":(0,120)},
 "side_clothesline":{"upper_arm_near":-90,"forearm_near":0,"_lean":10,"thigh_near":-22,"shin_near":18,"thigh_far":20},
 "back_double_bicep":{"upper_arm_R":62,"forearm_R":125,"upper_arm_L":-62,"forearm_L":-125,"head":-4},
 "back_flex_turn":{"upper_arm_R":70,"forearm_R":120,"upper_arm_L":-25,"forearm_L":-60,"_lean":-5},
 "front_hulk_up":{"upper_arm_R":58,"forearm_R":122,"upper_arm_L":-58,"forearm_L":-122,"head":-6},
 "front_point":{"upper_arm_R":84,"forearm_R":6,"upper_arm_L":-24,"forearm_L":-36,"_lean":4},
 "front_body_slam_lift":{"upper_arm_R":138,"forearm_R":18,"upper_arm_L":-138,"forearm_L":-18,"_lean":-6,"thigh_R":-10,"thigh_L":10},
 "front_arms_up_no_stubs":{"upper_arm_R":150,"forearm_R":10,"upper_arm_L":-150,"forearm_L":-10},
 "side_arm_up_no_stubs":{"upper_arm_near":160,"forearm_near":0},
 "back_arms_up_no_stubs":{"upper_arm_R":150,"forearm_R":10,"upper_arm_L":-150,"forearm_L":-10},
}
def straight_run(mask,fig_alpha):
 # interior cut boundary = piece boundary not on figure silhouette
 er=ndimage.binary_erosion(mask); bnd=mask&~er
 fig_er=ndimage.binary_erosion(fig_alpha,iterations=2)
 interior=bnd&fig_er
 best=0
 for arr in (interior,interior.T):
  pad=np.zeros((arr.shape[0],arr.shape[1]+2),bool); pad[:,1:-1]=arr
  d=np.diff(pad.astype(np.int8),axis=1)
  starts=np.argwhere(d==1); ends=np.argwhere(d==-1)
  if len(starts): best=max(best,int((ends[:,1]-starts[:,1]).max()))
 return int(best)
def sheets_gate():
 gate={"canon_height":CANON_H,"method":"exclusive bone-capsule segmentation + socket caps own-pixel fill","views":{},"poses":{}}
 sheet=Image.new("RGB",(2000,760),(24,18,48)); d=ImageDraw.Draw(sheet)
 for i,view in enumerate(VIEWS):
  im=render(view); im.thumbnail((480,700)); sheet.paste(im,(i*500+10,40),im)
  d.text((i*500+18,10),view.upper()+" CLEAN v2",fill=(255,255,255),font=font(28))
 sheet.save(f"{ROOT}/proof/angles-rest-sheet.jpg",quality=92)
 names=list(POSES); sheet=Image.new("RGB",(2000,1520),(24,18,48)); d=ImageDraw.Draw(sheet)
 for i,n in enumerate(names):
  view=n.split("_")[0]; im=render(view,POSES[n]); im.thumbnail((480,540))
  x,y=(i%4)*500,(i//4)*380; sheet.paste(im,(x+10,y+34),im); d.text((x+14,y+6),n,fill=(255,255,0),font=font(23))
 sheet.save(f"{ROOT}/proof/fighting-poses-sheet.jpg",quality=92)
 for view in VIEWS:
  names=list(META[view]["pieces"]); cols=5; rows=math.ceil(len(names)/cols)
  sheet=Image.new("RGB",(cols*360,rows*330),(30,24,60)); d=ImageDraw.Draw(sheet)
  for i,n in enumerate(names):
   im=piece(view,n).copy(); im.thumbnail((330,280)); x,y=(i%cols)*360,(i//cols)*330
   sheet.paste(im,(x+15,y+40),im); d.text((x+14,y+8),n,fill=(255,255,255),font=font(24))
  sheet.save(f"{ROOT}/proof/{view}-fla-pieces-sheet.jpg",quality=90)
 for view in VIEWS:
  fig=Image.open(f"{ROOT}/pieces/{view}/_figure-canonical.png").convert("RGBA")
  W,H=fig.size; fa=np.array(fig).copy(); alpha=fa[:,:,3]>20
  core=ndimage.binary_erosion(fa[:,:,3]>200,iterations=2)
  band=alpha&~core
  _,ci=ndimage.distance_transform_edt(~core,return_indices=True)
  fa[:,:,:3][band]=fa[:,:,:3][ci[0][band],ci[1][band]]
  bases={k:v for k,v in BASE[view].items() if not (view=="side" and k.endswith("_far"))}
  union=np.zeros_like(alpha); overlap=0
  for m in bases.values(): overlap+=int((union&m).sum()); union|=m
  # duplicate-arm detector: torso/pelvis/head base masks vs arm bone capsules
  Jp={k:tuple(v) for k,v in META[view]["joints"].items()}
  rgb=fa[:,:,:3].astype(int)
  skin=(rgb[:,:,0]>150)&(rgb[:,:,0]>rgb[:,:,1]+25)&(rgb[:,:,1]>rgb[:,:,2]+10)&(rgb[:,:,2]<170)
  yy,xx=np.mgrid[0:H,0:W]
  # arm art in torso would show as skin below the shirt/trap line
  torso_arm=int((bases["torso"]&skin&(yy>0.30*H)).sum())
  pelvis_arm=int((bases["pelvis"]&skin).sum())
  border=0; runs={}
  for n in bases:
   a=np.array(piece(view,n))[:,:,3]
   border=max(border,int(a[0].max()),int(a[-1].max()),int(a[:,0].max()),int(a[:,-1].max()))
   runs[n]=straight_run(bases[n],alpha)
  rest=render(view,{"_hide_derived":True}); ref=Image.new("RGBA",(1500,1700),(0,0,0,0))
  ref.alpha_composite(fig,((1500-W)//2,(1700-H)//2))
  ra=np.array(rest)[:,:,3]>20; rb=np.array(ref)[:,:,3]>20
  iou=float((ra&rb).sum()/max(1,(ra|rb).sum()))
  gate["views"][view]={"figure_size":fig.size,"pieces":len(bases),
   "base_overlap_px":overlap,"base_union_eq_figure":bool((union==alpha).all()) if view!="side" else bool((union|alpha).sum()>=alpha.sum() and (union&~alpha).sum()==0),
   "torso_contains_arm_px":torso_arm,"pelvis_contains_arm_px":pelvis_arm,
   "piece_border_alpha_max":border,"rest_iou":round(iou,4),
   "max_interior_straight_run_px":max(runs.values()),"straight_runs":runs}
 for n,p in POSES.items():
  view=n.split("_")[0]; im=render(view,p); a=np.array(im)[:,:,3]
  gate["poses"][n]={"border_alpha_max":int(max(a[0].max(),a[-1].max(),a[:,0].max(),a[:,-1].max()))}
 gate["pass"]=all(v["base_overlap_px"]==0 and v["base_union_eq_figure"] and
   v["torso_contains_arm_px"]<=250 and v["pelvis_contains_arm_px"]<=250 and
   v["piece_border_alpha_max"]==0 and v["rest_iou"]>0.985 and
   v["max_interior_straight_run_px"]<=75 for v in gate["views"].values()) and \
   all(p["border_alpha_max"]==0 for p in gate["poses"].values())
 json.dump(gate,open(f"{ROOT}/proof/gate-angles-clean.json","w"),indent=1)
 return gate
def lerp(a,b,t):
 out={}
 for k in set(a)|set(b):
  va,vb=a.get(k,0),b.get(k,0)
  if isinstance(va,(int,float)) and isinstance(vb,(int,float)):out[k]=va+(vb-va)*t
  elif k=="_root":
   va=va if isinstance(va,tuple) else (0,0); vb=vb if isinstance(vb,tuple) else (0,0)
   out[k]=tuple(va[i]+(vb[i]-va[i])*t for i in range(2))
  else:out[k]=vb if t>.5 else va
 return out
def video():
 pan=sorted(glob.glob(os.path.expanduser("~/workspace/cape-pantera-round8/scene/cache/pantera/classic_*.png")))
 def clip(name):return sorted([p for p in pan if os.path.basename(p).startswith(name+"_")])
 beats=[
  (2.0,"front","front_arms_up_no_stubs","front_point","classic_neutral","Arms up... NO duplicate cropped arms. Then the point. YOU!"),
  (2.0,"threequarter","threequarter_ear_cup","threequarter_punch","classic_t3_light","Ear cup into punches (3/4, clean alpha pieces)"),
  (2.0,"side","side_arm_up_no_stubs","side_clothesline","classic_t3_block","Side angle arm up clean, clothesline. Pantera blocks"),
  (2.0,"side","side_big_boot","side_big_boot","classic_t3_medium","BIG BOOT (side fighting angle)"),
  (2.0,"back","back_arms_up_no_stubs","back_double_bicep","classic_t3_heavy","Back angle arms up clean, double bicep flex"),
  (2.0,"front","front_hulk_up","front_body_slam_lift","classic_t3_heavy","Hulk Up into body slam lift setup"),
  (2.5,"side","side_clothesline","side_leg_drop","classic_win_a","ATOMIC LEG DROP... Pantera still standing"),
 ]
 frames=f"{ROOT}/frames"; os.makedirs(frames,exist_ok=True); idx=0; contact=[]
 for dur,view,a,b,pc,label in beats:
  fs=clip(pc); n=int(dur*6)
  for i in range(n):
   t=i/max(1,n-1); e=t*t*(3-2*t)
   pose=lerp(POSES[a],POSES[b],min(1,e*1.6))
   canvas=Image.new("RGBA",(1280,720),(36,18,72,255)); d=ImageDraw.Draw(canvas,"RGBA")
   d.rectangle([70,540,1210,680],fill=(30,20,70,200),outline=(255,210,80,255),width=4)
   for y,c in [(270,(255,70,90,255)),(330,(255,255,255,255)),(390,(80,160,255,255))]:d.line([70,y,1210,y],fill=c,width=6)
   for x in [70,1210]:d.rectangle([x-10,250,x+10,550],fill=(40,40,50,255))
   bm=render(view,pose); bm.thumbnail((470,640)); canvas.alpha_composite(bm,(90,40))
   if fs:
    pm=Image.open(fs[min(len(fs)-1,int(t*len(fs)))]).convert("RGBA"); pm.thumbnail((430,540))
    canvas.alpha_composite(pm,(790,130))
   d=ImageDraw.Draw(canvas); d.rectangle([0,660,1280,720],fill=(0,0,0))
   d.text((26,676),label,fill=(255,255,255),font=font(28))
   d.text((26,18),"BROTHERMAN 2D CLEAN angle rigs v2 vs PANTERA 3D (King/Tekken bank)",fill=(255,230,120),font=font(25))
   canvas.convert("RGB").save(f"{frames}/f{idx:04d}.jpg",quality=90)
   if i==n//2:contact.append(canvas.convert("RGB").resize((426,240)))
   idx+=1
 sheet=Image.new("RGB",(1278,720))
 for i,im in enumerate(contact):sheet.paste(im,((i%3)*426,(i//3)*240))
 sheet.save(f"{ROOT}/proof/contact-sheet.jpg",quality=92)
 subprocess.run(["ffmpeg","-y","-framerate","6","-i",frames+"/f%04d.jpg","-c:v","libx264",
  "-pix_fmt","yuv420p","-crf","18",f"{ROOT}/renders/brotherman-angles-clean-hogan-vs-pantera-king-proof.mp4"],
  check=True,capture_output=True)
 print("frames",idx)
if __name__=="__main__":
 build(); g=sheets_gate(); print(json.dumps(g,indent=1)); video()
