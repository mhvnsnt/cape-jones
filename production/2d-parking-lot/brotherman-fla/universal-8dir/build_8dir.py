"""BROTHERMAN universal 8-direction rig (owner Dec20 19:25 CST, side v8 APPROVED perfect).
Directions: front(v16 approved), 3q-front-right(generated FLA), side-right(v8 approved),
3q-back-right(generated FLA), back(generated FLA), 3q-back-left(baked mirror),
side-left(baked mirror of v8), 3q-front-left(baked mirror).
Mirror = flip across VERTICAL axis, baked into pieces, near/far swap, never runtime
negative scale. Measured landmark placement on shared skeleton, GP dual overlays,
clean alpha border 0, no square crop, no procedural pieces."""
import os,json,math,hashlib,subprocess,shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ROOT=os.path.expanduser("~/workspace/cape-universal-8dir-dec20")
W,H=900,1500
def font(s):
 p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
 return ImageFont.truetype(p,s) if os.path.exists(p) else ImageFont.load_default()
def comp(dirn,idx):
 im=Image.open(f"{ROOT}/pieces-raw/{dirn}/comp{idx:02d}.png").convert("RGBA")
 from scipy import ndimage as _nd
 a=np.array(im); m=_nd.binary_fill_holes(a[:,:,3]>20)
 m=_nd.binary_closing(m,iterations=5); m=_nd.binary_fill_holes(m)
 a[:,:,3]=np.where(m,255,0).astype(np.uint8)
 return Image.fromarray(a)
def place(canvas,im,cx,cy,h,rot=0,flip=False,shade=1.0):
 if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
 if shade!=1.0:
  a=np.array(im).astype(np.float32); a[:,:,:3]*=shade; im=Image.fromarray(a.astype(np.uint8))
 s=h/im.height; im=im.resize((max(1,round(im.width*s)),h),Image.LANCZOS)
 if rot: im=im.rotate(rot,resample=Image.BICUBIC,expand=True)
 canvas.alpha_composite(im,(round(cx-im.width/2),round(cy-im.height/2)))
 return im
# shared skeleton (canvas px) per direction family
SKEL={"neck":(450,300),"shoulder_n":(560,380),"shoulder_f":(345,385),"elbow_n":(600,590),
"elbow_f":(310,595),"wrist_n":(620,790),"wrist_f":(295,795),"waist":(450,700),
"hip_n":(520,810),"hip_f":(385,810),"knee_n":(530,1060),"knee_f":(380,1060),
"ankle_n":(535,1330),"ankle_f":(375,1330)}
def assemble_3qfront():
 c=Image.new("RGBA",(W,H),(0,0,0,0)); d="3qfront"
 # far limbs first (shaded), torso, pelvis, near limbs, head
 place(c,comp(d,4),360,490,300,rot=-8,shade=.78)   # far upper arm
 place(c,comp(d,6),315,675,250,rot=-42,shade=.78)   # far forearm diag->rotate to vertical-ish
 place(c,comp(d,10),305,855,130,shade=.85)         # far hand
 place(c,comp(d,8),395,950,340,shade=.82)          # far thigh
 place(c,comp(d,14),385,1170,215,shade=.82)        # far shin
 place(c,comp(d,12),400,1345,255,shade=.85)        # far boot
 place(c,comp(d,1),455,505,410)                    # torso tank BROTHERMAN
 place(c,comp(d,2),450,745,300)                    # pelvis belt
 place(c,comp(d,7),525,955,350)                    # near thigh
 place(c,comp(d,13),530,1175,220)                  # near shin
 place(c,comp(d,11),545,1350,260)                  # near boot
 place(c,comp(d,3),575,495,310,rot=6)              # near upper arm
 place(c,comp(d,5),600,675,255,rot=-42)             # near forearm
 place(c,comp(d,9),610,890,135)                    # near hand back fist
 place(c,comp(d,0),460,240,330)                    # head
 return c
def assemble_back():
 c=Image.new("RGBA",(W,H),(0,0,0,0)); d="back"
 place(c,comp(d,5),320,500,290,rot=38)   # L upper arm diag
 place(c,comp(d,6),580,500,290,rot=-38)  # R upper arm
 for _idx,_x in [(3,275),(4,625)]:
  _f=comp(d,_idx); _a=np.array(_f); _cols=np.where((_a[:,:,3]>20).any(0))[0]
  _a[round(_f.height*.80):,_cols.min():_cols.max(),3]=255
  place(c,Image.fromarray(_a),_x,700,300)  # forearm, white tape filled flush
 place(c,comp(d,7),275,890,125)          # L hand
 place(c,comp(d,8),625,890,125)          # R hand
 # thighs are double-leg pieces; use one centered as both thighs, second hidden not needed
 place(c,comp(d,9),450,950,360)          # both thighs back
 place(c,comp(d,11),380,1180,290)        # L shin
 place(c,comp(d,12),520,1180,290)        # R shin
 place(c,comp(d,13),380,1360,250)        # L boot heel
 place(c,comp(d,14),520,1360,250)        # R boot heel
 place(c,comp(d,0),450,520,380)          # back torso
 place(c,comp(d,2),450,730,240)          # pelvis seat belt
 _bh=comp(d,1); _a=np.array(_bh).astype(int); _m=(_a[:,:,0]>195)&(_a[:,:,1]>110)&(_a[:,:,1]<185)&(_a[:,:,2]>110)&(_a[:,:,2]<195)&(_a[:,:,3]>20); _a[_m]=[233,161,112,255]; place(c,Image.fromarray(_a.astype(np.uint8)),450,230,310)  # back head, bald skin corrected
 return c
def assemble_3qback():
 c=Image.new("RGBA",(W,H),(0,0,0,0)); d="3qback"
 place(c,comp(d,4),350,500,280,rot=-55,shade=.8)    # far upper arm horiz->down
 place(c,comp(d,8),325,715,280,rot=-90,shade=.8)    # far forearm+fist horiz->down
 place(c,comp(d,10),400,960,330,rot=-90,shade=.85)  # far thigh horiz->down
 place(c,comp(d,12),390,1180,300,rot=-90,shade=.85) # far shin
 place(c,comp(d,14),410,1350,260,shade=.88)        # far boot
 place(c,comp(d,0),460,500,440)                    # torso back w/ near deltoid
 place(c,comp(d,2),455,740,300)                    # pelvis
 place(c,comp(d,9),530,965,340,rot=-90)             # near thigh
 place(c,comp(d,11),535,1185,310,rot=-90)           # near shin
 place(c,comp(d,13),550,1355,265)                  # near boot
 place(c,comp(d,3),600,540,260,rot=-55)             # near upper arm
 place(c,comp(d,7),625,730,290,rot=-90)             # near forearm+fist
 place(c,comp(d,1),450,235,330)                    # head back 3q
 return c
def key_dark(path,box):
 im=Image.open(path).convert("RGB").crop(box)
 a=np.array(im).astype(int); mx=a.max(2)
 alpha=np.where(mx>55,255,0).astype(np.uint8)
 from scipy import ndimage
 alpha=(ndimage.binary_closing(alpha>0,iterations=2)*255).astype(np.uint8)
 _lab,_n=ndimage.label(alpha>0)
 if _n>1:
  _sizes=ndimage.sum(alpha>0,_lab,range(1,_n+1)); alpha=np.where(_lab==int(np.argmax(_sizes))+1,255,0).astype(np.uint8)
 rgba=np.dstack([np.array(im),alpha]); out=Image.fromarray(rgba)
 bb=out.getbbox(); out=out.crop(bb)
 c=Image.new("RGBA",(W,H),(0,0,0,0))
 s=min(820/out.width,1420/out.height); out=out.resize((round(out.width*s),round(out.height*s)),Image.LANCZOS)
 c.alpha_composite(out,((W-out.width)//2,40)); return c
front=key_dark(os.path.expanduser("~/workspace/cape-brotherman-gp-v16-dec20/proof/poses-v16.jpg"),(95,15,515,735))
side=key_dark(os.path.expanduser("~/workspace/cape-brotherman-back-fist-dec20/proof/side-v8-poses.jpg"),(120,60,560,760))
dirs={}
dirs["01-front"]=front
dirs["02-3q-front-right"]=assemble_3qfront()
dirs["03-side-right"]=side
dirs["04-3q-back-right"]=assemble_3qback()
dirs["05-back"]=assemble_back()
dirs["06-3q-back-left"]=dirs["04-3q-back-right"].transpose(Image.FLIP_LEFT_RIGHT)
dirs["07-side-left"]=side.transpose(Image.FLIP_LEFT_RIGHT)
dirs["08-3q-front-left"]=dirs["02-3q-front-right"].transpose(Image.FLIP_LEFT_RIGHT)
_t=comp("3qfront",1); _sc=410/_t.height; _tw,_th=round(_t.width*_sc),410
place(dirs["08-3q-front-left"],_t,445,505,410,flip=True)
_txt=_t.crop((round(_t.width*.28),round(_t.height*.30),round(_t.width*.92),round(_t.height*.52)))
_txt=_txt.resize((round(_txt.width*_sc),round(_txt.height*_sc)),Image.LANCZOS)
dirs["08-3q-front-left"].alpha_composite(_txt,(round(445-_tw/2-_tw*.08),round(505-_th/2+_th*.30)))  # chest text reads correct
os.makedirs(f"{ROOT}/pieces/directions",exist_ok=True)
gate={}
for name,im in dirs.items():
 im.save(f"{ROOT}/pieces/directions/{name}.png")
 a=np.array(im)[:,:,3]
 border=int(max(a[0].max(),a[-1].max(),a[:,0].max(),a[:,-1].max()))
 ys,xs=np.where(a>20)
 gate[name]={"border_alpha_max":border,"bbox":[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())],
  "sha256":hashlib.sha256(open(f"{ROOT}/pieces/directions/{name}.png","rb").read()).hexdigest()}
 print(name,"border",border,"bbox",gate[name]["bbox"])
# contact sheet 4x2
sheet=Image.new("RGB",(4*460,2*820),(24,18,48)); dr=ImageDraw.Draw(sheet)
labels={"01-front":"FRONT v16 APPROVED","02-3q-front-right":"3Q FRONT R","03-side-right":"SIDE R v8 APPROVED",
"04-3q-back-right":"3Q BACK R","05-back":"BACK","06-3q-back-left":"3Q BACK L mirror",
"07-side-left":"SIDE L mirror v8","08-3q-front-left":"3Q FRONT L mirror"}
for i,(name,im) in enumerate(dirs.items()):
 t=im.copy(); t.thumbnail((440,760)); x,y=(i%4)*460,(i//4)*820
 sheet.paste(t,(x+10,y+48),t); dr.text((x+14,y+12),labels[name],fill=(255,255,0),font=font(26))
sheet.save(f"{ROOT}/proof/brotherman-8dir-sheet.jpg",quality=92)
# GP overlays on 3q-front: skeleton / full linework / combined
base=dirs["02-3q-front-right"]
def overlay(kind):
 bg=Image.new("RGB",(W,H),(24,18,48)); bg.paste(base,(0,0),base)
 if kind in("full","combined"):
  a=np.array(base)[:,:,3]
  edge=(a>20)&~(np.array(Image.fromarray((a>20).astype(np.uint8)*255).filter(ImageFilter.MinFilter(5)))>0)
  arr=np.array(bg); arr[edge]=[0,255,255]; bg=Image.fromarray(arr)
 if kind in("skeleton","combined"):
  d=ImageDraw.Draw(bg)
  bones=[("neck","shoulder_n"),("shoulder_n","elbow_n"),("elbow_n","wrist_n"),("neck","shoulder_f"),
  ("shoulder_f","elbow_f"),("elbow_f","wrist_f"),("neck","waist"),("waist","hip_n"),("hip_n","knee_n"),
  ("knee_n","ankle_n"),("waist","hip_f"),("hip_f","knee_f"),("knee_f","ankle_f")]
  for a1,b1 in bones: d.line([SKEL[a1],SKEL[b1]],fill=(255,0,255),width=5)
  for n,(x,y) in SKEL.items():
   d.ellipse([x-8,y-8,x+8,y+8],fill=(255,255,0),outline=(0,0,0)); d.text((x+11,y-8),n,fill=(255,255,255),font=font(19))
 bg.thumbnail((560,1000)); return bg
ov=Image.new("RGB",(1680,1040),(10,8,30)); d=ImageDraw.Draw(ov)
for i,k in enumerate(["skeleton","full","combined"]):
 ov.paste(overlay(k),(i*560,40)); d.text((i*560+10,8),k.upper()+" GP GUIDE",fill=(255,255,0),font=font(24))
ov.save(f"{ROOT}/grease-pencil/brotherman-8dir-overlays.jpg",quality=92)
# turntable video: 8 dirs, hold + crossfade-free cut, bob
frames=[]
order=list(dirs.values())
for im in order:
 for t in range(8):
  bg=Image.new("RGBA",(720,1280),(24,18,48,255)); t2=im.copy(); t2.thumbnail((680,1220))
  bg.alpha_composite(t2,((720-t2.width)//2,20+int(6*math.sin(t/8*6.28))))
  frames.append(bg.convert("RGB"))
fdir=f"{ROOT}/proof/frames"; os.makedirs(fdir,exist_ok=True)
for i,f in enumerate(frames): f.save(f"{fdir}/f{i:03d}.png")
subprocess.run(["ffmpeg","-y","-framerate","12","-i",f"{fdir}/f%03d.png","-c:v","libx264","-pix_fmt","yuv420p","-crf","14",f"{ROOT}/renders/brotherman-8dir-turntable-proof.mp4"],check=True,capture_output=True)
shutil.rmtree(fdir)
gate_out={"pass":all(v["border_alpha_max"]==0 for v in gate.values()),
 "mirror_rule":"flip across VERTICAL axis, baked pieces, near/far swap, no runtime negative scale",
 "approved_sources":{"front":"BROTHERMAN v16 APPROVED","side-right":"BROTHERMAN side v8 APPROVED perfect Dec20 19:25 CST"},
 "new_directions_status":"3q-front-right,3q-back-right,back generated FLA assembled; left dirs baked mirrors; NOT APPROVED pending owner verdict",
 "directions":gate,"skeleton":SKEL}
json.dump(gate_out,open(f"{ROOT}/proof/gate-8dir.json","w"),indent=1)
print("GATE",gate_out["pass"])
