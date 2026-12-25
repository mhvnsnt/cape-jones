#!/usr/bin/env python3
"""Clean-alpha piece-out proof: NO square crops/windows/panels.
Pieces presented as tight alpha shapes on transparent (sheet) /
gradient (video) background. Raw piece pixels untouched.
— Muse Cape (clean-alpha proof lane)"""
import json, os, math, subprocess, shutil
from PIL import Image, ImageDraw
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rig=json.load(open(os.path.join(B,"puppet-rig/rig.json")))
def find(label): return next(k for k in rig["keys"] if k["label"]==label)
def load(p): return Image.open(os.path.join(B,p["file"])).convert("RGBA")
front=find("y0 p+0")
names=[n for n,p in front["pieces"].items() if p]

def assembled(key, arm_deg=0, head_deg=0):
    canvas=Image.new("RGBA",tuple(key["canvas"]),(0,0,0,0))
    for name,p in sorted([(n,p) for n,p in key["pieces"].items() if p],key=lambda t:t[1]["layer"]):
        im=load(p); layer=Image.new("RGBA",canvas.size,(0,0,0,0))
        layer.alpha_composite(im,tuple(p["offset"]))
        rot,piv=0,None
        if name in("arm_R","hand_R"): rot,piv=arm_deg,key["pivots"]["shoulder_R"]
        if name in("head_cowl","face","eyes","mouth"): rot,piv=head_deg,key["pivots"]["neck"]
        if rot: layer=layer.rotate(rot,resample=Image.BICUBIC,center=tuple(piv))
        canvas.alpha_composite(layer)
    return canvas.crop(canvas.getchannel("A").getbbox())  # tight alpha, no window

# --- sheet: transparent background, pieces as alpha shapes, no panels/boxes ---
# layout rows by piece height, native aspect, scaled by height only
rows=[[names[i] for i in range(0,4)],[names[i] for i in range(4,8)],
      [names[i] for i in range(8,12)],[names[i] for i in range(12,14)]]
H=340
placed=[]; y=10; W=0
for row in rows:
    x=10; rh=0
    for n in row:
        im=load(front["pieces"][n]); bb=im.getchannel("A").getbbox(); im=im.crop(bb)
        s=min(H/im.height, 380/im.width)
        im2=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.LANCZOS)
        placed.append((n,im2,x,y)); x+=im2.width+70; rh=max(rh,im2.height)
    W=max(W,x); y+=rh+56
asm=assembled(front); s=1100/asm.height
asm=asm.resize((int(asm.width*s),1100),Image.LANCZOS)
sheet=Image.new("RGBA",(asm.width+40+W, max(1140,y+10)),(0,0,0,0))
sheet.alpha_composite(asm,(10,10))
d=ImageDraw.Draw(sheet)
for n,im,x,yy in placed:
    sheet.alpha_composite(im,(asm.width+40+x,yy))
    d.text((asm.width+40+x,yy+im.height+8),n,fill=(255,220,80,255))
os.makedirs(os.path.join(B,"proof/piece-out"),exist_ok=True)
sheet.save(os.path.join(B,"proof/piece-out/piece-out-clean-alpha-sheet-transparent.png"))
# gradient-bg copy so white pieces read; gradient, never a panel/window
bg=Image.new("RGBA",sheet.size); px=bg.load()
for yy in range(sheet.height):
    c=(16+int(12*yy/sheet.height),16+int(9*yy/sheet.height),28+int(20*yy/sheet.height),255)
    for xx in range(sheet.width): px[xx,yy]=c
bg.alpha_composite(sheet)
bg.save(os.path.join(B,"proof/piece-out/piece-out-clean-alpha-sheet.png"))
print("sheet",sheet.size,"pieces",len(placed),"transparent corners",
      [sheet.getpixel(p)[3] for p in [(0,0),(sheet.width-1,0),(0,sheet.height-1)]])

# --- video: gradient bg (no panels/windows), assembled orbit + exploded alpha shapes ---
def gradient(w,h):
    im=Image.new("RGB",(w,h))
    px=im.load()
    for yy in range(h):
        c=(18+int(14*yy/h),18+int(10*yy/h),30+int(22*yy/h))
        for xx in range(w): px[xx,yy]=c
    return im.convert("RGBA")
frames=[]
for i in range(32):  # orbit p0 exact keys
    k=find(f"y{i*11.25:g} p+0") if i else front
    a=assembled(k,arm_deg=30*math.sin(i/5)); a.thumbnail((520,860),Image.LANCZOS)
    f=gradient(720,960); f.alpha_composite(a,((720-a.width)//2,(960-a.height)//2))
    frames.append(f)
for i in range(24):  # exploded: pieces drift apart as alpha shapes, no windows
    f=gradient(720,960); t=i/23
    for name,p in sorted([(n,p) for n,p in front["pieces"].items() if p],key=lambda t2:t2[1]["layer"]):
        im=load(p); ox,oy=p["offset"]
        cx,cy=ox+im.width/2,oy+im.height/2
        dx,dy=(cx-400)*0.55*t,(cy-600)*0.35*t
        layer=Image.new("RGBA",(800,1200),(0,0,0,0))
        layer.alpha_composite(im,(int(ox+dx),int(oy+dy)))
        layer.thumbnail((520,860),Image.LANCZOS)
        f.alpha_composite(layer,((720-layer.width)//2,(960-layer.height)//2))
    frames.append(f)
fdir="/tmp/clean-alpha-frames"; shutil.rmtree(fdir,ignore_errors=True); os.makedirs(fdir)
for i,f in enumerate(frames): f.convert("RGB").save(os.path.join(fdir,f"{i:04d}.png"))
subprocess.run(["ffmpeg","-y","-v","error","-framerate","12","-i",os.path.join(fdir,"%04d.png"),
  "-c:v","libx264","-pix_fmt","yuv420p","-crf","16",
  os.path.join(B,"proof/piece-out/piece-out-clean-alpha-proof.mp4")],check=True)
shutil.rmtree(fdir)
print("video frames",len(frames))
