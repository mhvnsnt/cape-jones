#!/usr/bin/env python3
import os, glob
from PIL import Image, ImageDraw
ROOT=os.path.expanduser("~/workspace/cape-clean-fla-giga-dec20")
os.makedirs(f"{ROOT}/proof",exist_ok=True)
CHARS=["cape-jones","brotherman","velvet","roxie","sable","afrobeatz","jerome","pantera-2d"]
# exploded level-front per char + GP sheet level row
for char in CHARS:
    pieces=sorted(glob.glob(f"{ROOT}/pieces/{char}/cell17-level-front/*.png"))
    if not pieces: continue
    cols=4; cw,ch=340,420
    rows=(len(pieces)+cols-1)//cols
    sheet=Image.new("RGB",(cols*cw,rows*ch+40),(40,40,60)); dr=ImageDraw.Draw(sheet)
    dr.text((10,10),f"{char} cell17 level front - clean FLA pieces exploded, labeled",fill=(255,255,0))
    for i,p in enumerate(pieces):
        im=Image.open(p).convert("RGBA"); im.thumbnail((cw-20,ch-50))
        x,y=(i%cols)*cw+10,(i//cols)*ch+40
        bg=Image.new("RGBA",(cw-20,ch-50),(90,90,120,255)); bg.alpha_composite(im,((cw-20-im.width)//2,0))
        sheet.paste(bg.convert("RGB"),(x,y))
        dr.text((x,y+ch-62),os.path.basename(p).replace(f"{char}_cell17-level-front_","").replace(".png",""),fill=(255,255,255))
    sheet.save(f"{ROOT}/proof/{char}-exploded-level-front.jpg",quality=88)
    gps=[f"{ROOT}/gp-overlays/{char}/{char}_cell{n:02d}-level-{y}_gp-color.jpg" for n,y in
         [(17,"front"),(18,"front-right-corner"),(19,"right-side"),(20,"back-right-corner"),
          (21,"back"),(22,"back-left-corner"),(23,"left-side"),(24,"front-left-corner")]]
    gps=[g for g in gps if os.path.exists(g)]
    if gps:
        ims=[Image.open(g) for g in gps]
        w,h=300,450
        sheet=Image.new("RGB",(4*w,2*(h+24)+40),(30,30,30)); dr=ImageDraw.Draw(sheet)
        dr.text((10,10),f"{char} GP color level row: outline cyan inner magenta shadow blue highlight orange bones red joints yellow",fill=(255,255,0))
        for i,im in enumerate(ims):
            im.thumbnail((w,h)); x,y=(i%4)*w,40+(i//4)*(h+24)
            sheet.paste(im,(x,y)); dr.text((x+6,y+h+4),os.path.basename(gps[i])[:44],fill=(255,255,255))
        sheet.save(f"{ROOT}/proof/{char}-gp-level-row.jpg",quality=88)
print("proof done",sorted(os.listdir(f"{ROOT}/proof")))
