#!/usr/bin/env python3
import os, glob, json, sys
from PIL import Image, ImageDraw, ImageFont
ROOT=os.path.expanduser("~/workspace/cape-spherical-fla-dec20")
def font(sz):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(p): return ImageFont.truetype(p,sz)
    return ImageFont.load_default()
def sheet(char, cellprefix, label):
    pieces=sorted(glob.glob(os.path.join(ROOT,char,"pieces",cellprefix+"__*.png")))
    if not pieces:
        print(char,cellprefix,"NO PIECES"); return None
    cols=5; cw,ch=340,380; rows=(len(pieces)+cols-1)//cols
    img=Image.new("RGB",(cols*cw,rows*ch+60),(24,24,32)); d=ImageDraw.Draw(img)
    d.text((16,14),f"{char} {label} exploded FLA pieces ({len(pieces)})",fill=(255,255,255),font=font(28))
    for i,p in enumerate(pieces):
        x=(i%cols)*cw; y=60+(i//cols)*ch
        im=Image.open(p).convert("RGBA"); im.thumbnail((cw-20,ch-60))
        img.paste(im,(x+(cw-im.width)//2,y+8),im)
        name=os.path.basename(p).split("__",1)[1][:-4]
        d.text((x+10,y+ch-42),name,fill=(255,220,120),font=font(24))
        d.rectangle([x+2,y+2,x+cw-3,y+ch-3],outline=(90,90,110))
    out=os.path.join(ROOT,char,"proof",f"exploded-{label}.png")
    os.makedirs(os.path.dirname(out),exist_ok=True); img.save(out,optimize=True)
    print(out,len(pieces)); return out
if __name__=="__main__":
    for char in sys.argv[1:]:
        # find cell names from registry
        reg=json.load(open(os.path.join(ROOT,char,"fla-registry.json")))
        by={}
        for c in reg["cells"]:
            # cell name like cell17-level-front
            by[(c.get("pitch"),c.get("yaw"))]=c["cell"]
        for (pitch,yaw),label in [((0,"front"),"level-front"),((0,"side-right"),"level-side-right"),((60,"front"),"top-down-front")]:
            name=by.get((pitch,yaw))
            if name: sheet(char,name,label)
            else: print(char,label,"OWED cell absent")
