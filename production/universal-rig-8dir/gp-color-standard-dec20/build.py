import json,os
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage
from skimage.morphology import skeletonize
W=os.path.expanduser("~/workspace"); OUT=f"{W}/cape-gp-color-standard-dec20"
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
# COLOR GP STANDARD palette (old Cape GP red/yellow/cyan kept + split line/shadow colors)
PAL={"outline":(0,200,255),"inner_line":(255,46,166),"shadow":(51,85,255),
"highlight":(255,140,0),"medial":(0,200,90),"bone":(255,60,60),"joint":(255,220,0),"face":(120,255,60)}
BONES=[("shoulder_R","shoulder_L"),("shoulder_R","elbow_R"),("elbow_R","wrist_R"),
("shoulder_L","elbow_L"),("elbow_L","wrist_L"),("shoulder_R","hip_R"),("shoulder_L","hip_L"),
("hip_R","hip_L"),("hip_R","knee_R"),("knee_R","ankle_R"),("hip_L","knee_L"),("knee_L","ankle_L"),
("ankle_R","heel_R"),("heel_R","foot_bigtoe_R"),("ankle_L","heel_L"),("heel_L","foot_bigtoe_L"),
("nose","shoulder_R"),("nose","shoulder_L")]
def layers(im):
 a=np.array(im); alpha=a[...,3]>10
 lum=a[...,:3].astype(float).mean(2)
 er=ndimage.binary_erosion(alpha,iterations=3); outline=alpha&~er
 ink=alpha&(lum<70); inner=ink&~ndimage.binary_dilation(outline,iterations=2)
 shadow=alpha&(lum>=70)&(lum<140)&~ink
 high=alpha&(lum>235)
 med=skeletonize(alpha)
 return alpha,{"outline":outline,"inner_line":inner,"shadow":shadow,"highlight":high,"medial":med}
def render(path,landmarks=None):
 im=Image.open(path).convert("RGBA"); alpha,L=layers(im)
 base=Image.new("RGBA",im.size,(255,255,255,255)); base.alpha_composite(im)
 # faded art under color GP
 faded=Image.blend(base.convert("RGB"),Image.new("RGB",im.size,(255,255,255)),0.55).convert("RGBA")
 ov=np.zeros((im.height,im.width,4),np.uint8)
 for k in ["shadow","highlight","inner_line","outline","medial"]:
  m=L[k]; ov[m,:3]=PAL[k]; ov[m,3]=110 if k in("shadow","highlight") else 255
 out=Image.alpha_composite(faded,Image.fromarray(ov)); d=ImageDraw.Draw(out)
 if landmarks:
  for x,y in BONES:
   if x in landmarks and y in landmarks:
    d.line([tuple(landmarks[x]["xy"]),tuple(landmarks[y]["xy"])],fill=PAL["bone"]+(255,),width=6)
  for n,p in landmarks.items():
   if n.startswith("_"): continue
   x,y=p["xy"][:2]; c=PAL["face"] if n in("nose","eye_L","eye_R","ear_L","ear_R") else PAL["joint"]
   d.ellipse([x-10,y-10,x+10,y+10],fill=c+(255,),outline=(0,0,0,255),width=3)
 return out,{k:int(v.sum()) for k,v in L.items()}
meas=json.load(open(f"{W}/cape-measure-rig-dec20/measurements/measurements.json"))
gate={}
for char in ["brotherman","cape-jones"]:
 os.makedirs(f"{OUT}/overlays/{char}",exist_ok=True); cells=[]
 for name in sorted(meas[char]):
  src=f"{W}/cape-measure-rig-dec20/corrected/{char}/"+(name+".png" if char=="brotherman" else name+".png")
  out,counts=render(src,meas[char][name]["landmarks"])
  out.convert("RGB").save(f"{OUT}/overlays/{char}/{name}-gp-color.jpg",quality=88)
  gate[f"{char}/{name}"]=counts
  t=out.copy(); t.thumbnail((440,640)); cells.append((name,t))
 sheet=Image.new("RGB",(440*4,680*2+70),(255,255,255)); d=ImageDraw.Draw(sheet)
 f=ImageFont.truetype(FONT,22)
 for i,(n,t) in enumerate(cells):
  x,y=(i%4)*440,(i//4)*680; sheet.paste(t,(x+(440-t.width)//2,y+30)); d.text((x+10,y+4),n,fill=(0,0,0),font=f)
 x=10
 for k,c in PAL.items():
  d.rectangle([x,680*2+18,x+34,680*2+48],fill=c,outline=(0,0,0)); d.text((x+40,680*2+20),k,fill=(0,0,0),font=f); x+=40+d.textlength(k,font=f)+24
 sheet.save(f"{OUT}/proof/{char}-gp-color-sheet.jpg",quality=90)
# cast fronts (whole-figure where held; skeleton only where landmarks computed)
cast={"roxie":f"{W}/cape-dancers-golden-dec19/roxie/neutral-assembly.png",
"sable":f"{W}/cape-dancers-golden-dec19/sable/neutral-assembly.png",
"jerome":f"{W}/cape-jerome-rig-v3-dec20/frames/000.png"}
cells=[]
for n,p in cast.items():
 if not os.path.exists(p): gate[n]={"missing":p}; continue
 out,counts=render(p); gate[n]=counts
 out.convert("RGB").save(f"{OUT}/overlays/{n}-front-gp-color.jpg",quality=88)
 t=out.copy(); t.thumbnail((520,700)); cells.append((n+" front (7 dirs missing)",t))
sheet=Image.new("RGB",(520*len(cells),750),(255,255,255)); d=ImageDraw.Draw(sheet); f=ImageFont.truetype(FONT,22)
for i,(n,t) in enumerate(cells):
 sheet.paste(t,(i*520+(520-t.width)//2,34)); d.text((i*520+10,6),n,fill=(0,0,0),font=f)
sheet.save(f"{OUT}/proof/cast-front-gp-color-sheet.jpg",quality=90)
json.dump({"palette":{k:list(v) for k,v in PAL.items()},"layer_px":gate},open(f"{OUT}/proof/gate-gp-color.json","w"),indent=1)
print("done",len(gate))
