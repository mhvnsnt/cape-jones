"""v7 178-angle standard: 144 + p+75(16)+p-75(16)+pole+90(1)+pole-90(1)=178.
Generated-drawn keys: pole top/bottom + front +-75 (image model, identity-locked,
magenta-keyed, decontaminated, no black halo, all-white eyes NO pupils).
Other +-75 yaw cells transform-derived from +-60 row, labelled honestly."""
from PIL import Image, ImageDraw
import os, json, math, shutil
B=os.path.expanduser("~/workspace/cape-jones-rig")
SRC=f"{B}/assets/cells144/cells"; OUT=f"{B}/assets/cells178/cells"
os.makedirs(OUT,exist_ok=True)
GEN=f"{B}/assets/cells178/generated/media-generation-production-animation-character-0-205bb893-455e-440c-a1a1-c2cb74d44912.webp"
# slice 2x2, magenta key + decontaminate
sheet=Image.open(GEN).convert("RGB"); W,H=sheet.size
panels={"pole-top":(0,0),"pole-bottom":(1,0),"front-p+75":(0,1),"front-p-75":(1,1)}
def key(im):
    im=im.convert("RGBA"); px=im.load()
    for y in range(im.height):
        for x in range(im.width):
            r,g,b,a=px[x,y]
            if r>180 and g<110 and b>180: px[x,y]=(0,0,0,0)
            elif r>140 and b>140 and g<140: # fringe decontaminate
                px[x,y]=(min(r,120),g,min(b,120),a)
    return im
keys={}
for name,(cx,cy) in panels.items():
    p=sheet.crop((cx*W//2+16,cy*H//2+16,(cx+1)*W//2-16,(cy+1)*H//2-16))
    p=key(p); bb=p.getchannel("A").getbbox(); p=p.crop(bb)
    canvas=Image.new("RGBA",(800,1200),(0,0,0,0))
    p.thumbnail((736,1120))
    canvas.alpha_composite(p,((800-p.width)//2,(1200-p.height)//2))
    canvas.save(f"{B}/assets/cells178/generated/{name}-generated-drawn.png")
    keys[name]=canvas; print(name,p.size,canvas.getchannel("A").getbbox())
def warp(im,sx=1.,sy=1.,dx=0,dy=0,skew=0.):
    w,h=im.size; t=im.resize((max(1,int(w*sx)),max(1,int(h*sy))),Image.LANCZOS)
    c=Image.new("RGBA",(w,h),(0,0,0,0)); c.alpha_composite(t,((w-t.width)//2+dx,(h-t.height)//2+dy))
    if skew: c=c.transform((w,h),Image.AFFINE,(1,skew,-skew*h/2,0,1,0),resample=Image.BICUBIC)
    return c
def load144(yi,p):
    fn="cell-y"+f"{yi*22.5:05.1f}".replace(".","_")+f"-p{p:+03d}.png"
    return Image.open(f"{SRC}/{fn}").convert("RGBA")
DIRS=["front","3q-front-right","side-right","3q-back-right","back","3q-back-left","side-left","3q-front-left"]
YAW=[DIRS[i//2] if i%2==0 else f"diag-{DIRS[i//2]}-to-{DIRS[((i//2)+1)%8]}" for i in range(16)]
cells=[]; counts={}
def add(cid,yaw,pitch,name,diag,kind,img,source):
    fn=cid.replace(".","_").replace("y","cell-y",1)+".png" if cid.startswith("y") else f"cell-{cid}.png"
    img.save(f"{OUT}/{fn}",optimize=False); counts[kind]=counts.get(kind,0)+1
    cells.append({"id":cid,"yaw_deg":yaw,"pitch_deg":pitch,"yaw_name":name,"diagonal":diag,
      "type":kind,"file":f"assets/cells178/cells/{fn}","default_eyes":"all-white NO PUPILS","source":source})
# existing 144 (copy, keep provenance)
man=json.load(open(f"{B}/assets/cells144/manifest.json"))
for c in man["cells"]:
    shutil.copy(f"{B}/{c['file']}",f"{OUT}/{os.path.basename(c['file'])}")
    counts[c["type"]]=counts.get(c["type"],0)+1
    cells.append({**c,"file":f"assets/cells178/cells/{os.path.basename(c['file'])}"})
# +-75 rows
for pitch,base,keyname in [(75,60,"front-p+75"),(-75,-60,"front-p-75")]:
    for yi in range(16):
        yaw=yi*22.5
        if yi==0:
            add(f"y{yaw:.1f}_p{pitch:+d}",yaw,pitch,YAW[yi],False,"generated-drawn-key",keys[keyname],
                "image-model generated drawn, identity-locked to spherical-40 front/+60/-60, magenta-keyed clean alpha")
        else:
            img=warp(load144(yi,base),sy=0.90,sx=1.03,dy=(-26 if pitch>0 else 26),skew=0.015 if yi%2 else 0)
            kind="transform-derived:pitch-extrapolation"+("+diagonal-yaw" if yi%2 else "")
            add(f"y{yaw:.1f}_p{pitch:+d}",yaw,pitch,YAW[yi],yi%2==1,kind,img,
                f"warp extrapolation from p{base:+d} cell (no source art at p{pitch:+d} this yaw)")
# poles: single unique view each, yaw undefined/roll only
add("pole-top_p+90",None,90,"pole-top-down (yaw undefined, roll only)",False,"generated-drawn-key",keys["pole-top"],
    "image-model generated drawn top-down, identity-locked, magenta-keyed clean alpha")
add("pole-bottom_p-90",None,-90,"pole-bottom-up (yaw undefined, roll only)",False,"generated-drawn-key",keys["pole-bottom"],
    "image-model generated drawn bottom-up, identity-locked, magenta-keyed clean alpha")
cells.sort(key=lambda c:(-c["pitch_deg"], c["yaw_deg"] if c["yaw_deg"] is not None else -1))
manifest={"rig":"Cape Jones 178-angle standard v7","standard":"178 unique key cells: 16 yaw x 11 pitch rows (-75..+75/15) + 2 poles (+-90)",
 "luxury_tier":"266 cells = 24 yaw x 11 rows + 2 poles (documented, not built)",
 "yaw_deg":[i*22.5 for i in range(16)],"pitch_deg":[90,75,60,45,30,15,0,-15,-30,-45,-60,-75,-90],
 "law":"DEFAULT all-white eyes NO PUPILS; pupils expression-only; no hand-painted pupils; clean alpha no black halo",
 "counts":counts,"total":len(cells),"cells":cells}
json.dump(manifest,open(f"{B}/assets/cells178/manifest.json","w"),indent=1)
print(counts,"total",len(cells)); assert len(cells)==178
# contact sheet 178: pole row, 11 rows x16, pole
def thumb(c,tw=150):
    im=Image.open(f"{B}/{c['file']}").convert("RGBA"); im=im.crop(im.getchannel("A").getbbox())
    im.thumbnail((tw,int(tw*1.6))); return im
rows=[[c for c in cells if c["pitch_deg"]==90]]+[[c for c in cells if c["pitch_deg"]==p] for p in [75,60,45,30,15,0,-15,-30,-45,-60,-75]]+[[c for c in cells if c["pitch_deg"]==-90]]
cw,ch=160,272; s=Image.new("RGBA",(cw*16+10,ch*13+10),(18,18,24,255)); d=ImageDraw.Draw(s)
for ri,row in enumerate(rows):
    for ci,c in enumerate(row):
        x,y=10+ci*cw,10+ri*ch; t=thumb(c); s.alpha_composite(t,(x+(cw-t.width)//2,y+18))
        tag="SRC" if c["type"]=="source-art" else "GEN" if "generated" in c["type"] else "TRF"
        d.text((x+2,y+3),f"{c['id']} {tag}",fill=(255,255,0))
s.save(f"{B}/proof/contact-sheet-178.png"); print("sheet",s.size)
# pole proof
items=[("POLE +90 top-down GEN",keys["pole-top"]),("front p+75 GEN",keys["front-p+75"]),
       ("front p+60 SRC",load144(0,60)),("front p0 SRC",load144(0,0)),
       ("front p-60 SRC",load144(0,-60)),("front p-75 GEN",keys["front-p-75"]),
       ("POLE -90 bottom-up GEN",keys["pole-bottom"])]
cw,ch=270,470; s=Image.new("RGBA",(cw*7+10,ch+10),(18,18,24,255)); d=ImageDraw.Draw(s)
for i,(lab,im) in enumerate(items):
    t=im.crop(im.getchannel("A").getbbox()); t.thumbnail((250,420))
    s.alpha_composite(t,(10+i*cw+(cw-t.width)//2,34)); d.text((12+i*cw,10),lab,fill=(255,255,0))
s.save(f"{B}/proof/pitch-column-poles.png"); print("poles proof",s.size)
# orbit GIF through poles: pitch sweep front +90..-90, level 360, over-top diagonal
def cell_img(yi,p):
    if p==90: return keys["pole-top"]
    if p==-90: return keys["pole-bottom"]
    if p in (75,-75) and yi==0: return keys["front-p+75" if p>0 else "front-p-75"]
    if p in (75,-75):
        fn="cell-y"+f"{yi*22.5:.1f}".replace(".","_")+f"_p{p:+d}.png"
        return Image.open(f"{OUT}/{fn}").convert("RGBA")
    return load144(yi,p)
PITCHES=[90,75,60,45,30,15,0,-15,-30,-45,-60,-75,-90]
def sample(yaw,pitch):
    pitch=max(-90,min(90,pitch)); yi=int(round((yaw%360)/22.5))%16
    hi=min([x for x in PITCHES if x>=pitch]); lo=max([x for x in PITCHES if x<=pitch])
    a,b=cell_img(yi,lo),cell_img(yi,hi)
    return a if lo==hi else Image.blend(a,b,(pitch-lo)/(hi-lo))
def frame(yaw,pitch,label):
    im=sample(yaw,pitch).copy(); im.thumbnail((440,660))
    f=Image.new("RGBA",(480,720),(18,18,24,255)); f.alpha_composite(im,((480-im.width)//2,40))
    ImageDraw.Draw(f).text((16,12),label,fill=(255,255,0)); return f.convert("RGB")
frames=[]
for i in range(49): # drone over top, down front, under bottom, up back: pitch +90..-90..+90 yaw flips at poles
    t=i/48; pitch=90-360*t if t<0.5 else -90+360*(t-0.5)
    yaw=0 if t<0.5 else 180
    frames.append(frame(yaw,pitch,f"OVER-TOP/UNDER orbit pitch {pitch:+.0f} yaw {yaw}"))
for i in range(48): frames.append(frame(i*7.5,0,f"ORBIT level yaw {i*7.5:.1f}"))
for i in range(48):
    yaw=i*7.5; p=75*math.sin(math.radians(yaw))
    frames.append(frame(yaw,p,f"DIAGONAL orbit yaw {yaw:.1f} pitch {p:+.0f}"))
frames[0].save(f"{B}/proof/orbit-178-poles.gif",save_all=True,append_images=frames[1:],duration=90,loop=0)
print("orbit gif",len(frames),"frames")
