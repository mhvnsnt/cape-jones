import json,os,shutil,glob
import numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=os.path.expanduser("~/workspace/cape-spherical-all-dec20/cast2")
SRC=os.path.expanduser("~/workspace/cape-cast-8dir-dec20")
YAW=["01-front","02-3q-front-right","03-side-right","04-3q-back-right","05-back","06-3q-back-left","07-side-left","08-3q-front-left"]
PITCH=[60,30,0,-30,-60]
CHARS={
 "afrobeatz":dict(level=f"{SRC}/afrobeatz-pantera/afrobeatz/directions",manifest=f"{SRC}/afrobeatz-pantera/afrobeatz/manifest.json",kind="dirs"),
 "pantera-2d":dict(level=f"{SRC}/afrobeatz-pantera/pantera-2d/directions",manifest=f"{SRC}/afrobeatz-pantera/pantera-2d/manifest.json",kind="dirs"),
 "jerome":dict(level=f"{SRC}/sable-jerome/jerome/directions",manifest=f"{SRC}/sable-jerome/jerome/rig-manifest.json",kind="dial"),
}
def key_green(im):
 a=np.array(im.convert("RGB")).astype(int); r,g,b=a[:,:,0],a[:,:,1],a[:,:,2]
 green=(g>90)&(g>r+25)&(g>b+25)
 alpha=np.where(green,0,255).astype(np.uint8)
 # despill fringe: pixels near green tint -> reduce g
 out=np.array(im.convert("RGB")); m=(g>r+15)&(g>b+15)&~green
 out[:,:,1]=np.where(m,np.minimum(g,np.maximum(r,b)+10),g)
 return Image.fromarray(np.dstack([out,alpha]).astype(np.uint8),"RGBA")
def normalize(im):
 bbox=im.getchannel("A").getbbox()
 if not bbox: return Image.new("RGBA",(1000,1500)),0,bbox
 crop=im.crop(bbox); s=min(1400/crop.height,960/crop.width)
 nw,nh=max(1,round(crop.width*s)),max(1,round(crop.height*s))
 crop=crop.resize((nw,nh),Image.BICUBIC)
 canvas=Image.new("RGBA",(1000,1500),(0,0,0,0))
 canvas.alpha_composite(crop,((1000-nw)//2,1460-nh))
 return canvas,s,bbox
def pivots_for(cfg):
 d=json.load(open(cfg["manifest"])); out={}
 if cfg["kind"]=="dirs":
  for e in d["directions"]: out[e["name"]]=e["pivots"]
 else:
  for k,e in d["dial"].items(): out[e["direction"]]=e["pivots"]
 return out
def pitch_pivots(piv,pitch):
 if pitch==0: return {k:[round(v[0],1),round(v[1],1)] for k,v in piv.items() if v}
 k={60:0.78,30:0.92,-30:1.02,-60:0.88}[pitch]; head={60:180,30:70,-30:-40,-60:-120}[pitch]
 out={}
 for name,v in piv.items():
  if not v: continue
  x,y=v
  yy=1460-(1460-y)*k
  if name in("nose","eye_L","eye_R","ear_L","ear_R"): yy+=head*0.35
  out[name]=[round(x,1),round(max(20,min(1480,yy)),1)]
 return out
BONES=[("shoulder_L","elbow_L"),("elbow_L","wrist_L"),("shoulder_R","elbow_R"),("elbow_R","wrist_R"),("shoulder_L","shoulder_R"),("shoulder_L","hip_L"),("shoulder_R","hip_R"),("hip_L","hip_R"),("hip_L","knee_L"),("knee_L","ankle_L"),("hip_R","knee_R"),("knee_R","ankle_R"),("nose","shoulder_L"),("nose","shoulder_R")]
def gp_overlay(cell,piv):
 base=Image.new("RGBA",cell.size,(24,20,44,255)); base.alpha_composite(cell)
 a=np.array(cell.getchannel("A"))>10
 edge=np.zeros_like(a); edge[1:,:]|=a[1:]&~a[:-1]; edge[:-1,:]|=a[:-1]&~a[1:]; edge[:,1:]|=a[:,1:]&~a[:,:-1]; edge[:,:-1]|=a[:,:-1]&~a[:,1:]
 arr=np.array(base); arr[edge]=[0,255,255,255]
 # magenta inner: edge shifted inward approx via eroded boundary
 er=a.copy(); er[1:,:]&=a[:-1]; er[:-1,:]&=a[1:]; er[:,1:]&=a[:,:-1]; er[:,:-1]&=a[:,1:]
 inner=a&~er; arr[inner]=[255,0,255,255]
 base=Image.fromarray(arr); dr=ImageDraw.Draw(base)
 for u,v in BONES:
  if u in piv and v in piv: dr.line([tuple(piv[u]),tuple(piv[v])],fill=(255,0,0),width=7)
 for name,v in piv.items():
  if not v: continue
  x,y=v
  c=(0,255,0) if name in("nose","eye_L","eye_R") else (255,255,0)
  dr.ellipse([x-11,y-11,x+11,y+11],fill=c,outline=(0,0,0),width=2)
 return base.convert("RGB")
registry={"status":"NOT APPROVED pending owner verdict","standard":"8 yaw x 5 pitch = 40 cells/character; pitch at EVERY yaw incl 3Q/side (owner Dec20 20:40 addendum)","canvas":[1000,1500],"height_px":1400,"baseline_px":1460,"transform":"similarity only","characters":{}}
for char,cfg in CHARS.items():
 cdir=f"{ROOT}/{char}"; piv=pivots_for(cfg)
 sheet=glob.glob(f"{cdir}/source/*.webp")[0]; sim=Image.open(sheet)
 assert sim.size==(3200,1440),sim.size
 cells=[]; chart_cells={}; gp_cells={}
 for pi,pitch in enumerate(PITCH):
  for yi,yaw in enumerate(YAW):
   name=f"yaw{yi}-{yaw}_pitch{pitch:+d}"
   if pitch==0:
    cell=Image.open(f"{cfg['level']}/{yaw}.png").convert("RGBA")
    if cell.size!=(1000,1500): cell,_s,_b=normalize(cell)
    scale=1.0; origin="existing 8dir level row copied read-only (parallel lane, unmodified)"
   else:
    row=[60,30,-30,-60].index(pitch)
    crop=sim.crop((yi*400,row*360,(yi+1)*400,(row+1)*360))
    cell,scale,bbox=normalize(key_green(crop))
    origin="generated pitch sheet identity-locked, chroma-keyed, similarity normalized"
   cell.save(f"{cdir}/cells/{name}.png",compress_level=1)
   pp=pitch_pivots(piv.get(yaw,{}),pitch)
   # FLA band pieces on same canvas (exact reassembly), overlap 50px
   bb=cell.getchannel("A").getbbox() or (0,0,1000,1500)
   cuts=[("head",0,int(bb[1]+(bb[3]-bb[1])*0.34)),("torso",int(bb[1]+(bb[3]-bb[1])*0.30),int(bb[1]+(bb[3]-bb[1])*0.62)),("legs",int(bb[1]+(bb[3]-bb[1])*0.58),1500)]
   piece_files=[]
   for pname,y0,y1 in cuts:
    piece=Image.new("RGBA",(1000,1500),(0,0,0,0)); piece.alpha_composite(cell.crop((0,y0,1000,y1)),(0,y0))
    pf=f"pieces/{name}-{pname}.png"; piece.save(f"{cdir}/{pf}",compress_level=1); piece_files.append(pf)
   gp=gp_overlay(cell,pp); gp.save(f"{cdir}/gp/{name}-gp.jpg",quality=88)
   chart_cells[(pitch,yi)]=cell; gp_cells[(pitch,yi)]=gp
   arr=np.array(cell); alpha=arr[:,:,3]>10
   green_res=int(((arr[:,:,1].astype(int)>120)&(arr[:,:,1].astype(int)>arr[:,:,0].astype(int)+40)&alpha).sum())
   gold=int(((arr[:,:,0]>150)&(arr[:,:,1]>100)&(arr[:,:,1]<210)&(arr[:,:,2]<90)&alpha).sum())
   cells.append({"cell":name,"yaw_index":yi,"yaw":yaw,"pitch_deg":pitch,"file":f"cells/{name}.png","origin":origin,"scale":round(float(scale),4),"alpha_bbox":list(bb),"border0":bool(bb[0]>=0 and bb[1]>=0 and bb[2]<=1000 and bb[3]<=1500),"green_residue_px":green_res,"gold_px":gold,"pivots":pp,"pivot_source":"level manifest measured" if pitch==0 else "level pivots pitch-transformed estimate (DWPose not run: no cv2 on VM)","z_order":["far_arm","legs","torso","head","near_arm_front_law","swap_library_top"],"pieces":piece_files,"gp":f"gp/{name}-gp.jpg"})
 # charts 8 cols x5 rows
 for kind,src in [("chart",chart_cells),("gp-chart",gp_cells)]:
  W,H=8*260,5*420; ch=Image.new("RGB",(W,H),(24,20,44)); dr=ImageDraw.Draw(ch)
  for pi,pitch in enumerate(PITCH):
   for yi in range(8):
    im=src[(pitch,yi)].copy(); im.thumbnail((250,390))
    bg=Image.new("RGB",(250,390),(24,20,44))
    if im.mode=="RGBA": bg.paste(im,((250-im.width)//2,390-im.height),im)
    else: bg.paste(im,((250-im.width)//2,390-im.height))
    ch.paste(bg,(yi*260+5,pi*420+25)); dr.text((yi*260+8,pi*420+6),f"{YAW[yi]} {pitch:+d}",fill=(255,220,120))
  ch.save(f"{cdir}/proof/{char}-40cell-{kind}.jpg",quality=90)
 # proof video frames: pitch sweep per yaw
 fdir=f"{cdir}/proof/frames"; os.makedirs(fdir,exist_ok=True)
 n=0
 for yi in range(8):
  for pitch in PITCH:
   fr=Image.new("RGB",(720,1080),(24,20,44)); im=chart_cells[(pitch,yi)].copy(); im.thumbnail((680,1000))
   fr.paste(im,((720-im.width)//2,60),im); dr=ImageDraw.Draw(fr)
   dr.text((20,18),f"{char} {YAW[yi]} pitch {pitch:+d}  NOT APPROVED",fill=(255,220,120))
   fr.save(f"{fdir}/{n:03d}.png"); n+=1
 os.system(f"ffmpeg -y -loglevel error -framerate 3 -i {fdir}/%03d.png -c:v libx264 -pix_fmt yuv420p -r 12 {cdir}/proof/{char}-spherical-sweep.mp4")
 gate={"character":char,"status":"NOT APPROVED pending owner verdict","cells_expected":40,"cells_present":len(cells),
  "yaw_count":8,"pitch_count":5,"pitch_at_every_yaw":all(sum(1 for c in cells if c['yaw_index']==y)==5 for y in range(8)),
  "per_pitch":{str(p):sum(1 for c in cells if c['pitch_deg']==p) for p in PITCH},
  "per_yaw":{YAW[y]:sum(1 for c in cells if c['yaw_index']==y) for y in range(8)},
  "pieces_present":len(glob.glob(f"{cdir}/pieces/*.png")),"gp_present":len(glob.glob(f"{cdir}/gp/*.jpg")),
  "max_green_residue_px":max(c["green_residue_px"] for c in cells),
  "video_frames":n}
 if char=="afrobeatz": gate["chain_on_gold_px_min_cell"]=min(c["gold_px"] for c in cells); gate["chain_on_all_cells"]=bool(min(c["gold_px"] for c in cells)>50)
 json.dump(gate,open(f"{cdir}/proof/gate.json","w"),indent=1)
 registry["characters"][char]={"cells":cells,"gate":gate}
 print(char,gate)
# libraries
lib=Image.open(glob.glob(f"{ROOT}/libraries-source/*.webp")[0]); assert lib.size==(2560,1792)
EXPR=["rest","grin","shout","surprised","angry-smirk","closed-pushedup"]
HANDS=["open-palm","fist-point-claw"]
rows={"afrobeatz":0,"jerome":1,"pantera-2d":2}
libreg={}
for char,row in rows.items():
 libreg[char]={"expressions":[],"hands":[]}
 for ci in range(8):
  crop=key_green(lib.crop((ci*320,row*448,(ci+1)*320,(row+1)*448)))
  bb=crop.getchannel("A").getbbox(); crop=crop.crop(bb)
  if ci<6:
   name=EXPR[ci]
   if char=="pantera-2d" and ci in(3,5):
    os.makedirs(f"{ROOT}/{char}/libraries/rejected",exist_ok=True)
    crop.save(f"{ROOT}/{char}/libraries/rejected/expr-{name}-REJECTED-wrong-identity.png"); continue
   p=f"{ROOT}/{char}/libraries/expr-{name}.png"; crop.save(p); libreg[char]["expressions"].append({"name":name,"file":f"libraries/expr-{name}.png","scale_to_head":"scroll swap [ ] same pivot/scale/z as head piece"})
  else:
   name=HANDS[ci-6]+f"-{ci-5}"; p=f"{ROOT}/{char}/libraries/hand-{name}.png"; crop.save(p)
   libreg[char]["hands"].append({"name":name,"file":f"libraries/hand-{name}.png","wrist_pivot":"bottom-center, flush wrist standard, thumb top/inside dorsal"})
# row4 attire / chain-off / shared hands
row4=[("afrobeatz","chain-off-front"),("jerome","attire-black-jacket-front"),("pantera-2d","attire-black-gold-front"),("pantera-2d","attire-red-black-front")]
for ci,(char,name) in enumerate(row4):
 crop=key_green(lib.crop((ci*320,3*448,(ci+1)*320,4*448))); bb=crop.getchannel("A").getbbox()
 norm,s,_=normalize(crop); norm.save(f"{ROOT}/{char}/libraries/{name}.png")
 libreg[char].setdefault("attire_swaps",[]).append({"name":name,"file":f"libraries/{name}.png","canvas":[1000,1500],"same_pivot_scale_z":True})
shared=["thumbs-up","grab","side-thumb-top","relaxed-hang"]
for i,name in enumerate(shared):
 ci=4+i; crop=key_green(lib.crop((ci*320,3*448,(ci+1)*320,4*448))); bb=crop.getchannel("A").getbbox(); crop=crop.crop(bb)
 for char in rows:
  crop.save(f"{ROOT}/{char}/libraries/hand-shared-{name}.png")
  libreg[char]["hands"].append({"name":f"shared-{name}","file":f"libraries/hand-shared-{name}.png","note":"shared generated hand, recolor/identity check owed per character"})
# Afro chain-off level copy too
shutil.copy(f"{SRC}/afrobeatz-pantera/afrobeatz/directions/01-front-chain-off.png",f"{ROOT}/afrobeatz/libraries/chain-off-level-front-existing.png")
registry["libraries"]=libreg
registry["pose_library"]="40 cells double as pose/angle library; expression+hand scroll swaps ride head/wrist pivots in registry; walk/action pose sets owed next wave"
json.dump(registry,open(f"{ROOT}/master-dial-registry.json","w"),indent=1)
print("libraries",{k:(len(v['expressions']),len(v['hands']),len(v.get('attire_swaps',[]))) for k,v in libreg.items()})
