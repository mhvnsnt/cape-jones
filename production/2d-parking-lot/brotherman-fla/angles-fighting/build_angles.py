"""BROTHERMAN angle + fighting FLA pack (owner Dec20 14:48 CST).
Source: existing turnaround-all-angles sheet (front/3-4/side/back), approved
v16 front rig untouched. Pieces cut along anatomical regions with tapered
underlap hidden under overlap, padded border alpha 0, canonical total height
1200px every angle, dual Grease-Pencil-style overlays (skeleton + full
linework separate and combined), landmarks/pivots in rig data only.
Fighting poses are FK on these pieces; Hogan moveset authored on the 2D rig
(named registry), Pantera answers with held Tekken King-bank clips.
Honest source status in moveset-registry.json: no held Hogan 2K26 paired clip
was in this lane, source-exact pairing from Bannon/M-Endorphin bank is owed;
nothing here is claimed as a pulled 2K26 clip."""
import os, json, math, glob, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage
ROOT=os.path.expanduser("~/workspace/cape-brotherman-angles-fighting-dec20")
SHEET=os.path.expanduser("~/workspace/cape-brotherman-fla-dec19/sheets/turnaround-all-angles.webp")
CANON_H=1200; PAD=28
VIEWS=["front","threequarter","side","back"]
# piece spec per view: name -> (polygon norm x,y, pivot norm, z)
# polygons overlap neighbours = underlap; visible outline stays art ink.
def P(poly,pivot,z): return {"poly":poly,"pivot":pivot,"z":z}
SPECS={
"front":{
 "head":P([(.30,0),(.70,0),(.72,.20),(.28,.20)],(.50,.175),60),
 "torso":P([(.17,.16),(.83,.16),(.84,.50),(.16,.50)],(.50,.47),30),
 "pelvis":P([(.15,.42),(.85,.42),(.84,.60),(.16,.60)],(.50,.47),28),
 "upper_arm_R":P([(0,.17),(.26,.17),(.24,.42),(0,.42)],(.16,.22),40),
 "forearm_R":P([(0,.38),(.26,.38),(.24,.58),(0,.58)],(.11,.415),41),
 "hand_R":P([(0,.53),(.20,.53),(.19,.65),(0,.65)],(.10,.555),39),
 "upper_arm_L":P([(.74,.17),(1,.17),(1,.42),(.76,.42)],(.84,.22),40),
 "forearm_L":P([(.74,.38),(1,.38),(1,.58),(.76,.58)],(.89,.415),41),
 "hand_L":P([(.80,.53),(1,.53),(1,.65),(.81,.65)],(.90,.555),39),
 "thigh_R":P([(.14,.52),(.52,.52),(.50,.80),(.16,.80)],(.32,.565),20),
 "shin_R":P([(.14,.74),(.50,.74),(.48,.93),(.16,.93)],(.32,.765),21),
 "boot_R":P([(.08,.86),(.50,.86),(.50,1),(.08,1)],(.30,.895),22),
 "thigh_L":P([(.48,.52),(.86,.52),(.84,.80),(.50,.80)],(.68,.565),20),
 "shin_L":P([(.50,.74),(.86,.74),(.84,.93),(.52,.93)],(.68,.765),21),
 "boot_L":P([(.50,.86),(.92,.86),(.92,1),(.50,1)],(.70,.895),22)},
"threequarter":{
 "head":P([(.30,0),(.76,0),(.78,.20),(.28,.20)],(.53,.175),60),
 "torso":P([(.22,.16),(.86,.16),(.84,.50),(.24,.50)],(.52,.47),30),
 "pelvis":P([(.16,.42),(.88,.42),(.86,.60),(.18,.60)],(.52,.47),28),
 "upper_arm_R":P([(0,.17),(.34,.17),(.30,.42),(0,.42)],(.18,.22),44),
 "forearm_R":P([(0,.38),(.30,.38),(.27,.58),(0,.58)],(.13,.415),45),
 "hand_R":P([(0,.53),(.22,.53),(.21,.65),(0,.65)],(.12,.555),43),
 "upper_arm_L":P([(.72,.17),(1,.17),(1,.42),(.74,.42)],(.86,.22),26),
 "forearm_L":P([(.76,.38),(1,.38),(1,.58),(.78,.58)],(.90,.415),27),
 "hand_L":P([(.82,.53),(1,.53),(1,.65),(.83,.65)],(.91,.555),25),
 "thigh_R":P([(.12,.52),(.56,.52),(.52,.80),(.14,.80)],(.34,.565),24),
 "shin_R":P([(.12,.74),(.54,.74),(.50,.93),(.14,.93)],(.33,.765),25),
 "boot_R":P([(.04,.86),(.54,.86),(.54,1),(.04,1)],(.30,.895),26),
 "thigh_L":P([(.50,.52),(.90,.52),(.88,.80),(.54,.80)],(.70,.565),20),
 "shin_L":P([(.52,.74),(.90,.74),(.88,.93),(.56,.93)],(.70,.765),21),
 "boot_L":P([(.52,.86),(.98,.86),(.98,1),(.52,1)],(.72,.895),22)},
"side":{
 "head":P([(.18,0),(1,0),(1,.20),(.16,.20)],(.55,.175),60),
 "torso":P([(.10,.16),(.94,.16),(.92,.50),(.12,.50)],(.50,.47),30),
 "pelvis":P([(.08,.42),(.98,.42),(.96,.60),(.10,.60)],(.52,.47),28),
 "upper_arm_near":P([(0,.17),(.58,.17),(.54,.42),(0,.42)],(.30,.22),44),
 "forearm_near":P([(.06,.38),(.44,.38),(.43,.56),(.08,.56)],(.30,.415),45),
 "hand_near":P([(.14,.53),(.40,.53),(.39,.65),(.15,.65)],(.33,.555),43),
 "thigh_near":P([(.08,.52),(.72,.52),(.68,.80),(.12,.80)],(.40,.565),24),
 "shin_near":P([(.10,.74),(.70,.74),(.66,.93),(.14,.93)],(.40,.765),25),
 "boot_near":P([(.08,.86),(.92,.86),(.92,1),(.08,1)],(.42,.895),26),
 "thigh_far":P([(.42,.52),(.98,.52),(.96,.80),(.48,.80)],(.68,.565),20),
 "shin_far":P([(.44,.74),(.98,.74),(.96,.93),(.48,.93)],(.68,.765),21),
 "boot_far":P([(.42,.86),(1,.86),(1,1),(.42,1)],(.66,.895),22)},
"back":{
 "head":P([(.28,0),(.72,0),(.74,.22),(.26,.22)],(.50,.19),60),
 "torso":P([(.17,.16),(.83,.16),(.84,.50),(.16,.50)],(.50,.47),30),
 "pelvis":P([(.15,.42),(.85,.42),(.84,.60),(.16,.60)],(.50,.47),28),
 "upper_arm_R":P([(0,.17),(.26,.17),(.24,.42),(0,.42)],(.16,.22),40),
 "forearm_R":P([(0,.38),(.26,.38),(.24,.58),(0,.58)],(.11,.415),41),
 "hand_R":P([(0,.53),(.20,.53),(.19,.65),(0,.65)],(.10,.555),39),
 "upper_arm_L":P([(.74,.17),(1,.17),(1,.42),(.76,.42)],(.84,.22),40),
 "forearm_L":P([(.74,.38),(1,.38),(1,.58),(.76,.58)],(.89,.415),41),
 "hand_L":P([(.80,.53),(1,.53),(1,.65),(.81,.65)],(.90,.555),39),
 "thigh_R":P([(.14,.52),(.52,.52),(.50,.80),(.16,.80)],(.32,.565),20),
 "shin_R":P([(.14,.74),(.50,.74),(.48,.93),(.16,.93)],(.32,.765),21),
 "boot_R":P([(.10,.86),(.50,.86),(.50,1),(.10,1)],(.31,.895),22),
 "thigh_L":P([(.48,.52),(.86,.52),(.84,.80),(.50,.80)],(.68,.565),20),
 "shin_L":P([(.50,.74),(.86,.74),(.84,.93),(.52,.93)],(.68,.765),21),
 "boot_L":P([(.50,.86),(.90,.86),(.90,1),(.50,1)],(.69,.895),22)},
}
def font(s):
 p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
 return ImageFont.truetype(p,s) if os.path.exists(p) else ImageFont.load_default()
def extract_figures():
 im=Image.open(SHEET).convert("RGB"); a=np.array(im)
 nearwhite=(a>232).all(axis=2)
 lab,n=ndimage.label(nearwhite)
 border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
 bg=np.isin(lab,list(border))
 alpha=np.where(bg,0,255).astype(np.uint8)
 lab2,n2=ndimage.label(nearwhite&~bg)
 for i in range(1,n2+1):
  m=lab2==i; ys,xs=np.where(m)
  if m.sum()>1400 and (ys.max()-ys.min())>70: alpha[m]=0
 # feather 1px
 alpha=np.array(Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(0.7)))
 rgba=np.dstack([a,alpha])
 mask=alpha>20; cols=mask.sum(axis=0); runs=[];s=None
 for i,v in enumerate(cols>5):
  if v and s is None:s=i
  if not v and s is not None:runs.append((s,i));s=None
 figs={}
 for view,(x0,x1) in zip(VIEWS,runs):
  sub=mask[:,x0:x1]; ys=np.where(sub.any(axis=1))[0]
  crop=Image.fromarray(rgba[ys.min():ys.max()+1,x0:x1])
  scale=CANON_H/crop.height
  crop=crop.resize((round(crop.width*scale),CANON_H),Image.LANCZOS)
  figs[view]=crop
 return figs
FIGS=extract_figures()
META={}
def build_pieces():
 for view,fig in FIGS.items():
  os.makedirs(f"{ROOT}/pieces/{view}",exist_ok=True)
  fig.save(f"{ROOT}/pieces/{view}/_figure-canonical.png")
  META[view]={"figure_size":fig.size,"canon_height":CANON_H,"pieces":{}}
  W,H=fig.size; fa=np.array(fig)
  for name,spec in SPECS[view].items():
   pm=Image.new("L",(W,H),0); d=ImageDraw.Draw(pm)
   d.polygon([(x*W,y*H) for x,y in spec["poly"]],fill=255)
   # tapered underlap: feather polygon edge 6px, intersect figure alpha
   pm=pm.filter(ImageFilter.GaussianBlur(3))
   pa=np.minimum(np.array(pm),fa[:,:,3])
   piece=np.dstack([fa[:,:,:3],pa])
   ys,xs=np.where(pa>10)
   x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
   crop=Image.fromarray(piece[y0:y1+1,x0:x1+1])
   padded=Image.new("RGBA",(crop.width+2*PAD,crop.height+2*PAD),(0,0,0,0))
   padded.alpha_composite(crop,(PAD,PAD))
   padded.save(f"{ROOT}/pieces/{view}/{name}.png")
   META[view]["pieces"][name]={"origin":[int(x0-PAD),int(y0-PAD)],"size":padded.size,
     "pivot":[round(spec["pivot"][0]*W-x0+PAD),round(spec["pivot"][1]*H-y0+PAD)],
     "pivot_canvas":[round(spec["pivot"][0]*W),round(spec["pivot"][1]*H)],"z":spec["z"],
     "alpha_px":int((pa>10).sum())}
 json.dump(META,open(f"{ROOT}/pieces/meta.json","w"),indent=1)
_cache={}
def piece(view,name):
 k=(view,name)
 if k not in _cache:_cache[k]=Image.open(f"{ROOT}/pieces/{view}/{name}.png").convert("RGBA")
 return _cache[k]
_laycache={}
def render(view,pose=None,W=1500,H=1700):
 """pose: {piece:deg, _root:(x,y), _lean:deg, _flip:bool} FK about pivots.
 Child pieces inherit parent rotation via chain map."""
 pose=pose or {}
 chain={"forearm_R":"upper_arm_R","hand_R":"forearm_R","forearm_L":"upper_arm_L","hand_L":"forearm_L",
  "forearm_near":"upper_arm_near","hand_near":"forearm_near","shin_R":"thigh_R","boot_R":"shin_R",
  "shin_L":"thigh_L","boot_L":"shin_L","shin_near":"thigh_near","boot_near":"shin_near",
  "shin_far":"thigh_far","boot_far":"shin_far","head":"torso"}
 figW,figH=META[view]["figure_size"]
 ox=(W-figW)//2+pose.get("_root",(0,0))[0]; oy=(H-figH)//2+pose.get("_root",(0,0))[1]
 # resolve absolute angle + pivot position per piece (parent pivot moves child pivot)
 absang={}; pivpos={}
 def resolve(name):
  if name in absang:return
  parent=chain.get(name)
  own=pose.get(name,0)+ (pose.get("_lean",0) if name in ("torso","pelvis") else 0)
  base=np.array(META[view]["pieces"][name]["pivot_canvas"],float)+[ox,oy]
  if parent and parent in META[view]["pieces"]:
   resolve(parent)
   pp=np.array(pivpos[parent],float); pb=np.array(META[view]["pieces"][parent]["pivot_canvas"],float)+[ox,oy]
   t=math.radians(absang[parent]); R=np.array([[math.cos(t),-math.sin(t)],[math.sin(t),math.cos(t)]])
   pivpos[name]=pp+R@(base-pb); absang[name]=absang[parent]+own
  else:
   pivpos[name]=base; absang[name]=own
 for n in META[view]["pieces"]:resolve(n)
 c=Image.new("RGBA",(W,H),(0,0,0,0))
 for name in sorted(META[view]["pieces"],key=lambda n:META[view]["pieces"][n]["z"]):
  im=piece(view,name); px,py=META[view]["pieces"][name]["pivot"]
  angq=round(absang[name]*2)/2; key=(view,name,angq)
  if key in _laycache: lay,S=_laycache[key]
  else:
   S=int(2*max(math.hypot(im.width,im.height),px,py,im.width-px,im.height-py))+20
   lay=Image.new("RGBA",(S,S),(0,0,0,0)); lay.alpha_composite(im,(round(S/2-px),round(S/2-py)))
   if angq:lay=lay.rotate(-angq,resample=Image.BICUBIC,center=(S/2,S/2))
   _laycache[key]=(lay,S)
  c.alpha_composite(lay,(round(pivpos[name][0]-S/2),round(pivpos[name][1]-S/2)))
 if pose.get("_flip"):c=c.transpose(Image.FLIP_LEFT_RIGHT)
 if pose.get("_whole"):
  c=c.rotate(-pose["_whole"],resample=Image.BICUBIC,center=(W//2,H//2+pose.get("_whole_dy",0)))
 return c
# fighting poses (FK degrees, clockwise screen; near arm side view reaches right)
POSES={
 "threequarter_ear_cup":{"upper_arm_R":38,"forearm_R":138,"head":-6,"_lean":-3},
 "threequarter_grab":{"upper_arm_R":-62,"forearm_R":-18,"upper_arm_L":58,"forearm_L":22,"_lean":6,"head":5},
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
}
def overlays():
 for view,fig in FIGS.items():
  W,H=fig.size; a=np.array(fig)
  ink=(a[:,:,:3].astype(int).sum(axis=2)<240)&(a[:,:,3]>40)
  ink=np.array(Image.fromarray((ink*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)))>0
  for kind in ["skeleton","full-linework","combined"]:
   c=Image.new("RGBA",(W+80,H+80),(24,18,48,255)); c.alpha_composite(fig,(40,40)); d=ImageDraw.Draw(c,"RGBA")
   if kind in ("full-linework","combined"):
    lay=np.zeros((H,W,4),np.uint8); lay[ink]=[0,255,255,190]
    c.alpha_composite(Image.fromarray(lay),(40,40)); d=ImageDraw.Draw(c,"RGBA")
   if kind in ("skeleton","combined"):
    pts={n:(m["pivot_canvas"][0]+40,m["pivot_canvas"][1]+40) for n,m in META[view]["pieces"].items()}
    bones=[("head","torso"),("torso","pelvis")]
    for s in ["R","L","near","far"]:
     for a1,b1 in [("upper_arm","forearm"),("forearm","hand"),("thigh","shin"),("shin","boot")]:
      if f"{a1}_{s}" in pts and f"{b1}_{s}" in pts:bones.append((f"{a1}_{s}",f"{b1}_{s}"))
     if f"upper_arm_{s}" in pts:bones.append(("torso",f"upper_arm_{s}"))
     if f"thigh_{s}" in pts:bones.append(("pelvis",f"thigh_{s}"))
    for a1,b1 in bones:d.line([pts[a1],pts[b1]],fill=(255,0,255,255),width=5)
    for p in pts.values():d.ellipse([p[0]-9,p[1]-9,p[0]+9,p[1]+9],fill=(255,255,0,255),outline=(0,0,0,255),width=3)
   d.text((18,12),f"{view} {kind} overlay (GUIDE only, pivots not on rig pieces)",fill=(255,255,255,255),font=font(26))
   c.convert("RGB").save(f"{ROOT}/grease-pencil/{view}-{kind}-overlay.jpg",quality=90)
def sheets_and_gate():
 gate={"canon_height":CANON_H,"views":{},"poses":{}}
 # angle sheet rest
 sheet=Image.new("RGB",(2000,760),(24,18,48)); d=ImageDraw.Draw(sheet)
 for i,view in enumerate(VIEWS):
  im=render(view); im.thumbnail((480,700)); sheet.paste(im,(i*500+10,40),im)
  d.text((i*500+18,10),view.upper(),fill=(255,255,255),font=font(30))
 sheet.save(f"{ROOT}/proof/angles-rest-sheet.jpg",quality=92)
 # fighting poses sheet
 names=list(POSES); sheet=Image.new("RGB",(2000,1140),(24,18,48)); d=ImageDraw.Draw(sheet)
 for i,n in enumerate(names):
  view=n.split("_")[0]; im=render(view,POSES[n]); im.thumbnail((480,540))
  x,y=(i%4)*500,(i//4)*380; sheet.paste(im,(x+10,y+34),im); d.text((x+14,y+6),n,fill=(255,255,0),font=font(24))
 sheet.save(f"{ROOT}/proof/fighting-poses-sheet.jpg",quality=92)
 # exploded pieces sheet (guide)
 for view in VIEWS:
  names=list(META[view]["pieces"]); cols=5; rows=math.ceil(len(names)/cols)
  sheet=Image.new("RGB",(cols*360,rows*330),(30,24,60)); d=ImageDraw.Draw(sheet)
  for i,n in enumerate(names):
   im=piece(view,n).copy(); im.thumbnail((330,280)); x,y=(i%cols)*360,(i//cols)*330
   sheet.paste(im,(x+15,y+40),im); d.text((x+14,y+8),n,fill=(255,255,255),font=font(24))
  sheet.save(f"{ROOT}/proof/{view}-fla-pieces-sheet.jpg",quality=90)
 for view,fig in FIGS.items():
  rest=render(view)
  # IoU assembled rest vs canonical figure (centered same)
  W,H=1500,1700; ref=Image.new("RGBA",(W,H),(0,0,0,0))
  ref.alpha_composite(fig,((W-fig.width)//2,(H-fig.height)//2))
  ra=np.array(rest)[:,:,3]>20; rb=np.array(ref)[:,:,3]>20
  iou=float((ra&rb).sum()/max(1,(ra|rb).sum()))
  border=0; straight=0
  for n in META[view]["pieces"]:
   a=np.array(piece(view,n))[:,:,3]
   border=max(border,int(a[0].max()),int(a[-1].max()),int(a[:,0].max()),int(a[:,-1].max()))
  gate["views"][view]={"figure_size":fig.size,"height":fig.height,"pieces":len(META[view]["pieces"]),
   "rest_iou_vs_turnaround":round(iou,4),"piece_border_alpha_max":border,
   "head_alpha_px":META[view]["pieces"]["head"]["alpha_px"]}
 for n,p in POSES.items():
  view=n.split("_")[0]; im=render(view,p); a=np.array(im)[:,:,3]
  gate["poses"][n]={"border_alpha_max":int(max(a[0].max(),a[-1].max(),a[:,0].max(),a[:,-1].max())),
   "alpha_px":int((a>20).sum())}
 gate["pass"]=all(v["height"]==CANON_H and v["piece_border_alpha_max"]==0 and v["rest_iou_vs_turnaround"]>0.97
   for v in gate["views"].values()) and all(p["border_alpha_max"]==0 for p in gate["poses"].values())
 json.dump(gate,open(f"{ROOT}/proof/gate-angles.json","w"),indent=1)
 return gate
def lerp(a,b,t):
 out={}
 for k in set(a)|set(b):
  va,vb=a.get(k,0),b.get(k,0)
  if isinstance(va,(int,float)) and isinstance(vb,(int,float)):out[k]=va+(vb-va)*t
  elif k=="_root":out[k]=tuple((va if isinstance(va,tuple) else (0,0))[i]+((vb if isinstance(vb,tuple) else (0,0))[i]-(va if isinstance(va,tuple) else (0,0))[i])*t for i in range(2))
  else:out[k]=vb if t>.5 else va
 return out
def video():
 pan=sorted(glob.glob(os.path.expanduser("~/workspace/cape-pantera-round8/scene/cache/pantera/classic_*.png")))
 def clip(name):return sorted([p for p in pan if os.path.basename(p).startswith(name+"_")])
 beats=[
  (2.0,"front","front_hulk_up","front_point","classic_neutral","HULK UP... then the finger point. YOU!"),
  (2.0,"threequarter","threequarter_ear_cup","threequarter_punch","classic_t3_light","Ear cup taunt into three punches (3/4 angle)"),
  (2.0,"side","side_punch","side_clothesline","classic_t3_block","Side angle punch, clothesline. Pantera blocks (King bank)"),
  (2.0,"side","side_big_boot","side_big_boot","classic_t3_medium","BIG BOOT (side fighting angle)"),
  (2.0,"back","back_double_bicep","back_flex_turn","classic_t3_heavy","Back angle double bicep flex"),
  (2.0,"threequarter","threequarter_grab","front_body_slam_lift","classic_t3_heavy","Body slam lift setup (3/4 to front)"),
  (2.5,"side","side_clothesline","side_leg_drop","classic_win_a","ATOMIC LEG DROP... Pantera still standing. Rivalry continues"),
 ]
 frames=f"{ROOT}/frames"; os.makedirs(frames,exist_ok=True); idx=0; contact=[]
 for dur,view,a,b,pc,label in beats:
  fs=clip(pc); n=int(dur*6)
  for i in range(n):
   t=i/max(1,n-1); e=t*t*(3-2*t)  # on fours, held drawings
   # hold impact pose second half for leg drop/boot readability
   pose=lerp(POSES[a],POSES[b],min(1,e*1.6))
   canvas=Image.new("RGBA",(1280,720),(36,18,72,255)); d=ImageDraw.Draw(canvas,"RGBA")
   d.rectangle([70,540,1210,680],fill=(30,20,70,200),outline=(255,210,80,255),width=4)
   for y,c in [(270,(255,70,90,255)),(330,(255,255,255,255)),(390,(80,160,255,255))]:d.line([70,y,1210,y],fill=c,width=6)
   for x in [70,1210]:d.rectangle([x-10,250,x+10,550],fill=(40,40,50,255))
   bm=render(view,pose); bm.thumbnail((470,640))
   canvas.alpha_composite(bm,(90,40))
   if fs:
    pm=Image.open(fs[min(len(fs)-1,int(t*len(fs)))]).convert("RGBA"); pm.thumbnail((430,540))
    canvas.alpha_composite(pm,(790,130))
   d=ImageDraw.Draw(canvas); d.rectangle([0,660,1280,720],fill=(0,0,0))
   d.text((26,676),label,fill=(255,255,255),font=font(29))
   d.text((26,18),"BROTHERMAN 2D angle rigs vs PANTERA 3D (King/Tekken bank)",fill=(255,230,120),font=font(26))
   canvas.convert("RGB").save(f"{frames}/f{idx:04d}.jpg",quality=90)
   if i==n//2:contact.append(canvas.convert("RGB").resize((426,240)))
   idx+=1
 sheet=Image.new("RGB",(1278,720))
 for i,im in enumerate(contact):sheet.paste(im,((i%3)*426,(i//3)*240))
 sheet.save(f"{ROOT}/proof/contact-sheet.jpg",quality=92)
 subprocess.run(["ffmpeg","-y","-framerate","6","-i",frames+"/f%04d.jpg","-c:v","libx264",
  "-pix_fmt","yuv420p","-crf","18",f"{ROOT}/renders/brotherman-angles-hogan-moves-vs-pantera-king-proof.mp4"],
  check=True,capture_output=True)
 print("frames",idx)
if __name__=="__main__":
 build_pieces(); overlays(); g=sheets_and_gate(); print(json.dumps(g,indent=1)); video()
