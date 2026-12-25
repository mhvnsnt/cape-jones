import json,os,sys,glob,gc,shutil
import numpy as np
from PIL import Image,ImageDraw
ROOT=os.path.expanduser("~/workspace/cape-spherical-all-dec20/cast2"); SRC=os.path.expanduser("~/workspace/cape-cast-8dir-dec20")
YAW=["01-front","02-3q-front-right","03-side-right","04-3q-back-right","05-back","06-3q-back-left","07-side-left","08-3q-front-left"]; PITCH=[60,30,0,-30,-60]
CHARS={"afrobeatz":(f"{SRC}/afrobeatz-pantera/afrobeatz/directions",f"{SRC}/afrobeatz-pantera/afrobeatz/manifest.json","dirs"),
"pantera-2d":(f"{SRC}/afrobeatz-pantera/pantera-2d/directions",f"{SRC}/afrobeatz-pantera/pantera-2d/manifest.json","dirs"),
"jerome":(f"{SRC}/sable-jerome/jerome/directions",f"{SRC}/sable-jerome/jerome/rig-manifest.json","dial")}
def key_green(im):
 a=np.array(im.convert("RGB")).astype(np.int16); r,g,b=a[:,:,0],a[:,:,1],a[:,:,2]
 green=(g>90)&(g>r+25)&(g>b+25); alpha=np.where(green,0,255).astype(np.uint8)
 out=np.array(im.convert("RGB")); m=(g>r+15)&(g>b+15)&~green
 out[:,:,1]=np.where(m,np.minimum(g,np.maximum(r,b)+10),g).astype(np.uint8)
 return Image.fromarray(np.dstack([out,alpha]).astype(np.uint8),"RGBA")

def band_clean(im):
 a=np.array(im); alpha=a[:,:,3]>10
 for axis in(0,1):
  sums=alpha.sum(axis=1-axis); on=sums>0; bands=[]; start=None; gap=0
  for i,v in enumerate(on):
   if v:
    if start is None: start=i
    gap=0; last=i
   elif start is not None:
    gap+=1
    if gap>3: bands.append((start,last)); start=None; gap=0
  if start is not None: bands.append((start,last))
  if len(bands)>1:
   best=max(bands,key=lambda b:sums[b[0]:b[1]+1].sum())
   mask=np.zeros(len(on),bool); mask[best[0]:best[1]+1]=True
   if axis==0: a[~mask,:,3]=0
   else: a[:,~mask,3]=0
   alpha=a[:,:,3]>10
 return Image.fromarray(a,"RGBA")

def normalize(im):
 bb=im.getchannel("A").getbbox(); crop=im.crop(bb); s=min(1400/crop.height,960/crop.width)
 nw,nh=max(1,round(crop.width*s)),max(1,round(crop.height*s)); crop=crop.resize((nw,nh),Image.BICUBIC)
 c=Image.new("RGBA",(1000,1500),(0,0,0,0)); c.alpha_composite(crop,((1000-nw)//2,1460-nh)); return c,s
def pivots(cfg):
 d=json.load(open(cfg[1])); out={}
 if cfg[2]=="dirs":
  for e in d["directions"]: out[e["name"]]={k:v for k,v in e["pivots"].items() if v}
 else:
  for k,e in d["dial"].items(): out[e["direction"]]={kk:v for kk,v in e["pivots"].items() if v}
 return out
def ppiv(piv,pitch):
 if pitch==0: return {k:[round(v[0],1),round(v[1],1)] for k,v in piv.items()}
 k={60:0.78,30:0.92,-30:1.02,-60:0.88}[pitch]; head={60:63,30:25,-30:-14,-60:-42}[pitch]; out={}
 for n,(x,y) in piv.items():
  yy=1460-(1460-y)*k+(head if n in("nose","eye_L","eye_R","ear_L","ear_R") else 0)
  out[n]=[round(x,1),round(max(20,min(1480,yy)),1)]
 return out
BONES=[("shoulder_L","elbow_L"),("elbow_L","wrist_L"),("shoulder_R","elbow_R"),("elbow_R","wrist_R"),("shoulder_L","shoulder_R"),("shoulder_L","hip_L"),("shoulder_R","hip_R"),("hip_L","hip_R"),("hip_L","knee_L"),("knee_L","ankle_L"),("hip_R","knee_R"),("knee_R","ankle_R"),("nose","shoulder_L"),("nose","shoulder_R")]
def gp_overlay(cell,piv):
 base=Image.new("RGBA",cell.size,(24,20,44,255)); base.alpha_composite(cell)
 a=np.array(cell.getchannel("A"))>10; er=a.copy()
 er[1:,:]&=a[:-1]; er[:-1,:]&=a[1:]; er[:,1:]&=a[:,:-1]; er[:,:-1]&=a[:,1:]
 arr=np.array(base); arr[a&~er]=[255,0,255,255]
 # cyan outer: dilate edge
 dil=a.copy(); dil[1:,:]|=a[:-1]; dil[:-1,:]|=a[1:]; dil[:,1:]|=a[:,:-1]; dil[:,:-1]|=a[:,1:]
 arr[dil&~a]=[0,255,255,255]; base=Image.fromarray(arr); dr=ImageDraw.Draw(base)
 for u,v in BONES:
  if u in piv and v in piv: dr.line([tuple(piv[u]),tuple(piv[v])],fill=(255,0,0),width=7)
 for n,(x,y) in piv.items():
  dr.ellipse([x-11,y-11,x+11,y+11],fill=(0,255,0) if n in("nose","eye_L","eye_R") else (255,255,0),outline=(0,0,0),width=2)
 return base.convert("RGB")
def build(char):
 cfg=CHARS[char]; cdir=f"{ROOT}/{char}"; piv=pivots(cfg); cells=[]
 sim=None
 for pitch in PITCH:
  for yi,yaw in enumerate(YAW):
   name=f"yaw{yi}-{yaw}_pitch{pitch:+d}"; cpath=f"{cdir}/cells/{name}.png"
   if os.path.exists(cpath) and not (os.environ.get("FORCE_PITCH") and pitch!=0) and len(glob.glob(f"{cdir}/pieces/{name}-*.png"))==3 and os.path.exists(f"{cdir}/gp/{name}-gp.jpg"):
    cell=Image.open(cpath).convert("RGBA"); scale=None; origin="existing/generated cell verified on disk"
   else:
    if pitch==0:
     cell=Image.open(f"{cfg[0]}/{yaw}.png").convert("RGBA")
     if cell.size!=(1000,1500): cell,scale=normalize(cell)
     else: scale=1.0
     origin="existing 8dir level row copied read-only (parallel lane, unmodified)"
    else:
     if sim is None: sim=Image.open(glob.glob(f"{cdir}/source/*.webp")[0])
     row=[60,30,-30,-60].index(pitch); crop=sim.crop((yi*400,row*360,(yi+1)*400,(row+1)*360))
     cell,scale=normalize(band_clean(key_green(crop))); origin="generated pitch sheet identity-locked, chroma-keyed, similarity normalized"
    cell.save(cpath,compress_level=1)
    bb=cell.getchannel("A").getbbox() or (0,0,1000,1500); h=bb[3]-bb[1]
    for pname,y0,y1 in [("head",0,int(bb[1]+h*0.34)),("torso",int(bb[1]+h*0.30),int(bb[1]+h*0.62)),("legs",int(bb[1]+h*0.58),1500)]:
     piece=Image.new("RGBA",(1000,1500),(0,0,0,0)); piece.alpha_composite(cell.crop((0,y0,1000,y1)),(0,y0))
     piece.save(f"{cdir}/pieces/{name}-{pname}.png",compress_level=1); del piece
    gp_overlay(cell,ppiv(piv.get(yaw,{}),pitch)).save(f"{cdir}/gp/{name}-gp.jpg",quality=88)
   bb=cell.getchannel("A").getbbox() or (0,0,0,0); arr=np.array(cell); alpha=arr[:,:,3]>10
   green=int(((arr[:,:,1].astype(int)>90)&(arr[:,:,1].astype(int)>arr[:,:,0].astype(int)+25)&alpha).sum())
   gold=int(((arr[:,:,0]>150)&(arr[:,:,1]>100)&(arr[:,:,1]<210)&(arr[:,:,2]<90)&alpha).sum())
   cells.append({"cell":name,"yaw_index":yi,"yaw":yaw,"pitch_deg":pitch,"file":f"cells/{name}.png","origin":origin,"scale":scale,"alpha_bbox":list(bb),"green_residue_px":green,"gold_px":gold,"pivots":ppiv(piv.get(yaw,{}),pitch),"pivot_source":"level manifest measured" if pitch==0 else "level pivots pitch-transformed estimate (DWPose not run: no cv2)","z_order":["far_arm","legs","torso","head","near_arm_front_law","swap_library_top"],"pieces":[f"pieces/{name}-{p}.png" for p in("head","torso","legs")],"gp":f"gp/{name}-gp.jpg"})
   del cell,arr; gc.collect()
 # charts from disk
 for kind in("chart","gp-chart"):
  ch=Image.new("RGB",(8*260,5*420),(24,20,44)); dr=ImageDraw.Draw(ch)
  for pi,pitch in enumerate(PITCH):
   for yi,yaw in enumerate(YAW):
    name=f"yaw{yi}-{yaw}_pitch{pitch:+d}"
    im=Image.open(f"{cdir}/cells/{name}.png" if kind=="chart" else f"{cdir}/gp/{name}-gp.jpg").convert("RGBA"); im.thumbnail((250,390))
    bg=Image.new("RGB",(250,390),(24,20,44)); bg.paste(im,((250-im.width)//2,390-im.height),im)
    ch.paste(bg,(yi*260+5,pi*420+25)); dr.text((yi*260+8,pi*420+6),f"{yaw} {pitch:+d}",fill=(255,220,120)); del im,bg
  ch.save(f"{cdir}/proof/{char}-40cell-{kind}.jpg",quality=90); del ch; gc.collect()
 fdir=f"{cdir}/proof/frames"; os.makedirs(fdir,exist_ok=True); n=0
 for yi,yaw in enumerate(YAW):
  for pitch in PITCH:
   fr=Image.new("RGB",(720,1080),(24,20,44)); im=Image.open(f"{cdir}/cells/yaw{yi}-{yaw}_pitch{pitch:+d}.png").convert("RGBA"); im.thumbnail((680,1000))
   fr.paste(im,((720-im.width)//2,60),im); ImageDraw.Draw(fr).text((20,18),f"{char} {yaw} pitch {pitch:+d} NOT APPROVED",fill=(255,220,120))
   fr.save(f"{fdir}/{n:03d}.jpg",quality=82); n+=1; del fr,im
 os.system(f"ffmpeg -y -loglevel error -framerate 3 -i {fdir}/%03d.jpg -c:v libx264 -pix_fmt yuv420p -r 12 {cdir}/proof/{char}-spherical-sweep.mp4")
 gate={"character":char,"status":"NOT APPROVED pending owner verdict","cells_expected":40,"cells_present":len(cells),"yaw_count":8,"pitch_count":5,
 "pitch_at_every_yaw":all(sum(1 for c in cells if c['yaw_index']==y)==5 for y in range(8)),
 "per_pitch":{str(p):sum(1 for c in cells if c['pitch_deg']==p) for p in PITCH},
 "per_yaw":{YAW[y]:sum(1 for c in cells if c['yaw_index']==y) for y in range(8)},
 "pieces_present":len(glob.glob(f"{cdir}/pieces/*.png")),"gp_present":len(glob.glob(f"{cdir}/gp/*.jpg")),
 "max_green_residue_px":max(c["green_residue_px"] for c in cells),"video_frames":n,
 "video":f"proof/{char}-spherical-sweep.mp4","chart":f"proof/{char}-40cell-chart.jpg","gp_chart":f"proof/{char}-40cell-gp-chart.jpg"}
 if char=="afrobeatz": gate["chain_on_gold_px_min_cell"]=min(c["gold_px"] for c in cells); gate["chain_on_all_cells"]=bool(min(c["gold_px"] for c in cells)>50)
 json.dump(gate,open(f"{cdir}/proof/gate.json","w"),indent=1)
 json.dump({"cells":cells,"gate":gate},open(f"{cdir}/registry-fragment.json","w"),indent=1)
 print(char,json.dumps(gate))
def libraries():
 lib=Image.open(glob.glob(f"{ROOT}/libraries-source/*.webp")[0])
 EXPR=["rest","grin","shout","surprised","angry-smirk","closed-pushedup"]; rows={"afrobeatz":0,"jerome":1,"pantera-2d":2}; libreg={}
 for char,row in rows.items():
  libreg[char]={"expressions":[],"hands":[],"attire_swaps":[],"rejected":[]}
  for ci in range(8):
   crop=key_green(lib.crop((ci*320,row*448,(ci+1)*320,(row+1)*448))); crop=crop.crop(crop.getchannel("A").getbbox())
   if ci<6:
    if char=="pantera-2d" and ci in(3,5):
     os.makedirs(f"{ROOT}/{char}/libraries/rejected",exist_ok=True); crop.save(f"{ROOT}/{char}/libraries/rejected/expr-{EXPR[ci]}-REJECTED-wrong-identity.png")
     libreg[char]["rejected"].append(EXPR[ci]); continue
    crop.save(f"{ROOT}/{char}/libraries/expr-{EXPR[ci]}.png",compress_level=1)
    libreg[char]["expressions"].append({"name":EXPR[ci],"file":f"libraries/expr-{EXPR[ci]}.png","swap":"scroll [ ] same head pivot/scale/z"})
   else:
    nm=["open-palm","fist-point-claw"][ci-6]; crop.save(f"{ROOT}/{char}/libraries/hand-{nm}.png",compress_level=1)
    libreg[char]["hands"].append({"name":nm,"file":f"libraries/hand-{nm}.png","wrist_pivot":"bottom-center flush wrist, thumb top/inside dorsal"})
   del crop; gc.collect()
 for ci,(char,name) in enumerate([("afrobeatz","chain-off-front"),("jerome","attire-black-jacket-front"),("pantera-2d","attire-black-gold-front"),("pantera-2d","attire-red-black-front")]):
  norm,s=normalize(key_green(lib.crop((ci*320,3*448,(ci+1)*320,4*448)))); norm.save(f"{ROOT}/{char}/libraries/{name}.png",compress_level=1)
  libreg[char]["attire_swaps"].append({"name":name,"file":f"libraries/{name}.png","canvas":[1000,1500],"same_pivot_scale_z":True}); del norm
 for i,name in enumerate(["thumbs-up","grab","side-thumb-top","relaxed-hang"]):
  crop=key_green(lib.crop(((4+i)*320,3*448,(5+i)*320,4*448))); crop=crop.crop(crop.getchannel("A").getbbox())
  for char in rows:
   crop.save(f"{ROOT}/{char}/libraries/hand-shared-{name}.png",compress_level=1)
   libreg[char]["hands"].append({"name":f"shared-{name}","file":f"libraries/hand-shared-{name}.png","note":"shared generated hand; per-character skin/glove identity check owed"})
  del crop
 shutil.copy(f"{SRC}/afrobeatz-pantera/afrobeatz/directions/01-front-chain-off.png",f"{ROOT}/afrobeatz/libraries/chain-off-level-front-existing.png")
 json.dump(libreg,open(f"{ROOT}/libraries-registry.json","w"),indent=1); print("libraries",{k:(len(v['expressions']),len(v['hands']),len(v['attire_swaps']),v['rejected']) for k,v in libreg.items()})
if sys.argv[1]=="libraries": libraries()
elif sys.argv[1]=="merge":
 reg={"status":"NOT APPROVED pending owner verdict","standard":"8 yaw x 5 pitch = 40 cells/character; pitch at EVERY yaw incl 3Q/side (owner Dec20 20:40 addendum)","canvas":[1000,1500],"height_px":1400,"baseline_px":1460,"transform":"similarity only","characters":{},"libraries":json.load(open(f"{ROOT}/libraries-registry.json")),"pose_library":"40 cells = angle/pose library; expression+hand scroll swaps ride head/wrist pivots; walk/action pose sets owed next wave"}
 for char in CHARS: reg["characters"][char]=json.load(open(f"{ROOT}/{char}/registry-fragment.json"))
 json.dump(reg,open(f"{ROOT}/master-dial-registry.json","w"),indent=1)
 print("merged",{c:reg["characters"][c]["gate"]["cells_present"] for c in CHARS})
else: build(sys.argv[1])
