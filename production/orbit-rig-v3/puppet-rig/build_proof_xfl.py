#!/usr/bin/env python3
"""Proof sheet/video + XFL/FLA for piece-out rig. — Muse Cape (piece-out lane)"""
import json, os, math, zipfile, shutil, subprocess
import numpy as np
from PIL import Image, ImageDraw
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rig=json.load(open(os.path.join(B,"puppet-rig/rig.json")))
def load_piece(p): return Image.open(os.path.join(B,p["file"])).convert("RGBA")
def compose(key,arm_deg=0,head_deg=0,eyes=None,mouth=None,bg=(29,29,42,255)):
    canvas=Image.new("RGBA",tuple(key["canvas"]),bg)
    parts=sorted([(n,p) for n,p in key["pieces"].items() if p],key=lambda t:t[1]["layer"])
    for name,p in parts:
        if name=="eyes" and eyes: continue
        if name=="mouth" and mouth: continue
        im=load_piece(p); layer=Image.new("RGBA",canvas.size,(0,0,0,0))
        layer.alpha_composite(im,tuple(p["offset"]))
        rot,piv=0,None
        if name in("arm_R","hand_R"): rot,piv=arm_deg,key["pivots"]["shoulder_R"]
        if name in("head_cowl","face","eyes","mouth"): rot,piv=head_deg,key["pivots"]["neck"]
        if rot: layer=layer.rotate(rot,resample=Image.BICUBIC,center=tuple(piv))
        canvas.alpha_composite(layer)
    fx0,fy0,fx1,fy1=key["figure_bbox"]; fw=fx1-fx0
    if eyes:
        im=Image.open(os.path.join(B,"assets/banks",eyes)).convert("RGBA")
        im=im.resize((int(fw*.36),max(4,int(fw*.07))),Image.LANCZOS)
        canvas.alpha_composite(im,(int(fx0+fw*.32),int(fy0+(fy1-fy0)*.10)))
    if mouth:
        im=Image.open(os.path.join(B,"assets/banks",mouth)).convert("RGBA")
        im=im.resize((int(fw*.16),max(4,int(fw*.05))),Image.LANCZOS)
        canvas.alpha_composite(im,(int(fx0+fw*.42),int(fy0+(fy1-fy0)*.165)))
    return canvas
def find(label):
    return next(k for k in rig["keys"] if k["label"]==label)
# sheet: front pieces exploded + assembled + swaps
front=find("y0 p+0")
names=[n for n,p in front["pieces"].items() if p]
sheet=Image.new("RGB",(1600,1200),(20,20,28)); d=ImageDraw.Draw(sheet)
asm=compose(front); asm.thumbnail((500,1000)); sheet.paste(asm,(10,80),asm)
d.text((10,20),"ASSEMBLED y0 p+0 (pieces, no ghost)",fill=(255,220,80))
for i,n in enumerate(names):
    p=front["pieces"][n]; im=load_piece(p); im.thumbnail((240,240))
    x=540+(i%4)*265; y=60+(i//4)*290
    sheet.paste(im,(x,y),im); d.text((x,y+245),f"{n} L{p['layer']}",fill=(255,255,255))
os.makedirs(os.path.join(B,"proof/piece-out"),exist_ok=True)
sheet.save(os.path.join(B,"proof/piece-out/piece-out-sheet.png"))
# video: orbit yaw p0 + arm wave + swaps, exact frames no crossfade
frames=[]
for i in range(32):
    k=find(f"y{i*11.25:g} p+0") if i else front
    frames.append(compose(k,arm_deg=30*math.sin(i/5)))
for i in range(24):
    frames.append(compose(front,arm_deg=-50+100*i/23,head_deg=12*math.sin(i/4),
        eyes="eyes-wide-surprised.png" if i>8 else None,
        mouth="mouths-grin-wide.png" if i>8 else None))
fdir=os.path.join(B,"proof/piece-out/frames"); shutil.rmtree(fdir,ignore_errors=True); os.makedirs(fdir)
for i,f in enumerate(frames):
    f.convert("RGB").resize((480,720)).save(os.path.join(fdir,f"{i:04d}.png"))
subprocess.run(["ffmpeg","-y","-v","error","-framerate","12","-i",os.path.join(fdir,"%04d.png"),
  "-c:v","libx264","-pix_fmt","yuv420p","-crf","16",
  os.path.join(B,"proof/piece-out/piece-out-proof.mp4")],check=True)
shutil.rmtree(fdir)
# XFL: nested symbol structure, front+8dir bitmaps embedded, all-360 in rig.json
xfl=os.path.join(B,"puppet-rig/xfl"); shutil.rmtree(xfl,ignore_errors=True)
os.makedirs(os.path.join(xfl,"LIBRARY"))
symbols=[]
for label in ["y0 p+0","y45 p+0","y90 p+0","y135 p+0","y180 p+0","y225 p+0","y270 p+0","y315 p+0"]:
    k=find(label)
    for name,p in k["pieces"].items():
        if not p: continue
        dst=f"{k['slug']}__{name}.png"
        shutil.copy(os.path.join(B,p["file"]),os.path.join(xfl,"LIBRARY",dst))
        symbols.append((k,name,p,dst))
inc="\n".join(f'    <Include href="{d}"/>' for *_,d in symbols)
layers="\n".join(
 f'      <DOMLayer name="{n}" color="#FF8000"><frames><DOMFrame index="0" duration="1">'
 f'<elements><DOMBitmapInstance libraryItemName="{d}">'
 f'<matrix><Matrix tx="{p["offset"][0]}" ty="{p["offset"][1]}"/></matrix>'
 f'</DOMBitmapInstance></elements></DOMFrame></frames></DOMLayer>'
 for k,n,p,d in symbols if k["label"]=="y0 p+0")
doc=f'''<?xml version="1.0" encoding="UTF-8"?>
<DOMDocument xmlns="http://ns.adobe.com/xfl/2008/" width="800" height="1200" frameRate="48">
 <media>
{inc}
 </media>
 <symbols/>
 <timelines><DOMTimeline name="cape_jones_puppet"><layers>
{layers}
 </layers></DOMTimeline></timelines>
</DOMDocument>
'''
open(os.path.join(xfl,"DOMDocument.xml"),"w").write(doc)
open(os.path.join(xfl,"cape-jones-puppet.xfl"),"w").write("PROXY-CS5")
with zipfile.ZipFile(os.path.join(B,"puppet-rig/cape-jones-puppet.fla"),"w",zipfile.ZIP_DEFLATED) as z:
    for root,_,files in os.walk(xfl):
        for f in files:
            fp=os.path.join(root,f); z.write(fp,os.path.relpath(fp,xfl))
print("sheet/video/xfl done, xfl bitmaps",len(symbols),"frames",len(frames))
