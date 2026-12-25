import os,sys,math,json,subprocess,hashlib
from PIL import Image, ImageDraw, ImageFilter
BASE=os.path.expanduser("~/workspace/cape-jones-repo/cape-jones-rig/pieces")
CUT="/tmp/dance/cut"
CLEAN=os.path.expanduser("~/workspace/cape-jones-repo/apply-donor-to-rigs-v2-20261220/mouths-clean")
OUT=os.path.expanduser("~/workspace/cape-jones-rig/proof/production-shot")
SCALE=0.95
SHOULDER={"L":(430,445),"R":(670,445)}; HIP={"L":(470,740),"R":(615,740)}
ARM={"L":((60,222),(76,30)),"R":((99,222),(76,30))}
LEG={"L":((95,314),(77,40)),"R":((100,314),(84,40))}
LEG_PIECES={"L":("Leg_Front_Upper.png","Leg_Front_Lower.png","Leg_Front_Cap.png"),"R":("Leg_Back_Upper.png","Leg_Back_Lower.png","Leg_Back_Cap.png")}
ARM_PIECES={"L":("Arm_Front_Upper.png","Arm_Front_Lower.png","Arm_Front_Cap.png"),"R":("Arm_Back_Upper.png","Arm_Back_Lower.png","Arm_Back_Cap.png")}
MOUTHS=["Mouth_Closed.png","Mouth_Smile.png","Mouth_Open.png","Mouth_Teeth.png","Mouth_Shout.png","Mouth_Smile.png"]
MWIDTH={"Mouth_Closed.png":42,"Mouth_Smile.png":48,"Mouth_Open.png":26,"Mouth_Teeth.png":46,"Mouth_Shout.png":34}
used={}
def load(p,scale=SCALE):
 used[p]=hashlib.sha256(open(p,'rb').read()).hexdigest()
 im=Image.open(p).convert("RGBA"); return im.resize((max(1,int(im.size[0]*scale)),max(1,int(im.size[1]*scale))),Image.LANCZOS)
def paste_at(c,im,cx,top): c.paste(im,(int(cx-im.size[0]/2),int(top)),im)
def limb(c,path,joint,angle,anchor):
 im=load(path); ax,ay=anchor[0]*SCALE,anchor[1]*SCALE
 layer=Image.new("RGBA",(1100,1500),(0,0,0,0)); layer.paste(im,(int(joint[0]-ax),int(joint[1]-ay)),im)
 c.alpha_composite(layer.rotate(angle,center=joint,expand=False))
def cap_at(c,path,joint):
 im=load(path); c.paste(im,(int(joint[0]-im.size[0]/2),int(joint[1]-im.size[1]/2)),im)
def rot(v,a):
 r=math.radians(a); x,y=v; return (x*math.cos(r)+y*math.sin(r),-x*math.sin(r)+y*math.cos(r))
def ease(t): return t*t*(3-2*t)
def pose(f):
 beat=(f%24)/24.0; sway=math.sin(beat*2*math.pi); hold=1.0 if (f%12)>=10 else ease((f%12)/10.0); twist=sway*18*hold
 return {"arm_upper":{"L":-60+twist,"R":60-twist},"arm_lower":{"L":-60-twist*1.4,"R":60+twist*1.4},"leg_upper":{"L":-10+sway*6,"R":10+sway*6},"leg_lower":{"L":-10-sway*6,"R":10-sway*6},"bob":int(abs(math.sin(beat*math.pi))*-14),"mouth":MOUTHS[(f//12)%len(MOUTHS)]}
def skin_cover(c,bob):
 patch=Image.new("RGBA",(76,44),(0,0,0,0)); mask=Image.new("L",(76,44),0)
 ImageDraw.Draw(mask).ellipse((2,2,74,42),fill=255); mask=mask.filter(ImageFilter.GaussianBlur(6))
 for y in range(44):
  t=y/43; col=(int(242-4*t),int(170+4*t),int(122+8*t),255)
  for x in range(76): patch.putpixel((x,y),col[:3]+(mask.getpixel((x,y)),))
 c.alpha_composite(patch,(550-38,352+bob))
def clean_mouth(c,name,bob):
 p=os.path.join(CLEAN,name.replace(".png","_Clean.png")); used[p]=hashlib.sha256(open(p,'rb').read()).hexdigest()
 m=Image.open(p).convert("RGBA"); mw=MWIDTH[name]; m=m.resize((mw,max(1,int(m.size[1]*mw/m.size[0]))),Image.LANCZOS)
 c.alpha_composite(m,(550-mw//2,370+bob-m.size[1]//2))
def frame(f):
 cfg=pose(f); bob=cfg["bob"]; c=Image.new("RGBA",(1100,1500),(52,58,72,255))
 d=ImageDraw.Draw(c); d.rectangle((0,1280,1100,1500),fill=(34,38,48,255))
 paste_at(c,load(os.path.join(BASE,"Cape_Back_Main.png")),550,410+bob)
 for side in ("L","R"):
  hip=(HIP[side][0],HIP[side][1]+bob); ball,anch=LEG[side]; vec=(ball[0]-anch[0],ball[1]-anch[1]); up,low,cap=LEG_PIECES[side]
  limb(c,os.path.join(CUT,up),hip,cfg["leg_upper"][side],anch)
  rv=rot(vec,cfg["leg_upper"][side]); knee=(hip[0]+rv[0]*SCALE,hip[1]+rv[1]*SCALE)
  limb(c,os.path.join(CUT,low),knee,cfg["leg_lower"][side],(ball[0],0)); cap_at(c,os.path.join(CUT,cap),knee)
 elbows={}
 for side in ("L","R"):
  ball,anch=ARM[side]; vec=(ball[0]-anch[0],ball[1]-anch[1]); up,_,_=ARM_PIECES[side]; sh=(SHOULDER[side][0],SHOULDER[side][1]+bob)
  limb(c,os.path.join(CUT,up),sh,cfg["arm_upper"][side],anch)
  rv=rot(vec,cfg["arm_upper"][side]); elbows[side]=(sh[0]+rv[0]*SCALE,sh[1]+rv[1]*SCALE)
 paste_at(c,load(os.path.join(BASE,"Pelvis.png")),550,680+bob)
 paste_at(c,load(os.path.join(BASE,"Cape_Collar.png")),550,370+bob)
 paste_at(c,load(os.path.join(BASE,"Torso_Chest.png")),550,400+bob)
 paste_at(c,load(os.path.join(BASE,"Belt_Overlay.png")),550,670+bob)
 for side in ("L","R"):
  _,low,cap=ARM_PIECES[side]; ball,_=ARM[side]
  limb(c,os.path.join(CUT,low),elbows[side],cfg["arm_lower"][side],(ball[0],0)); cap_at(c,os.path.join(CUT,cap),elbows[side])
 paste_at(c,load(os.path.join(BASE,"Neck.png"),scale=1.05),550,360+bob)
 paste_at(c,load(os.path.join(BASE,"Head_Front.png")),550,250+bob)
 skin_cover(c,bob); clean_mouth(c,cfg["mouth"],bob)
 return c.convert("RGB")
frames=[frame(f) for f in range(288)]
os.makedirs(f"{OUT}/frames-approved",exist_ok=True)
for i,im in enumerate(frames): im.resize((1280,720),Image.LANCZOS).save(f"{OUT}/frames-approved/f{i:03d}.png") if False else None
# 1100x1500 -> pad to 1280x720? keep native aspect: scale height 720
for i,im in enumerate(frames):
 s=im.resize((528,720),Image.LANCZOS); canvas=Image.new("RGB",(1280,720),(52,58,72)); canvas.paste(s,(376,0)); canvas.save(f"{OUT}/frames-approved/f{i:03d}.png")
subprocess.run(["ffmpeg","-y","-framerate","24","-i",f"{OUT}/frames-approved/f%03d.png","-c:v","libx264","-pix_fmt","yuv420p","-crf","16",f"{OUT}/cape-jones-production-shot-approved-pieces.mp4"],check=True,capture_output=True)
sheet=Image.new("RGB",(4*320,6*180),(16,14,28))
for i,f in enumerate(range(0,288,12)):
 s=frames[f].resize((132,180)); sheet.paste(s,((i%4)*320+94,(i//4)*180))
sheet.save(f"{OUT}/contact-sheet-approved-pieces.jpg",quality=90)
json.dump(used,open(f"{OUT}/approved-pieces-used.json","w"),indent=1)
print(len(frames),len(used))
for k,v in sorted(used.items()): print(k,v[:12])
