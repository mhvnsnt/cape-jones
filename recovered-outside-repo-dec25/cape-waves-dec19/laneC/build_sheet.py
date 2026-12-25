#!/usr/bin/env python3
"""Jerome locked sheet v3: deterministic composite of EXISTING canon art only.
Source: jerome-cross-pendant-lock-v1.webp (front w/ cross, head w/ grill+cross).
No new generation, no redraw. Panels cropped from source, detail callouts are
enlarged crops of the same source head close-up."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import pathlib
ROOT = pathlib.Path(__file__).parent
src = Image.open(ROOT/"src/jerome-cross-pendant-lock-v1.webp").convert("RGB")
# source panels (detected separators): y 106-1031
FRONT = (9,106,541,1032)
HEAD  = (1682,106,2279,1032)
front = src.crop(FRONT)
head  = src.crop(HEAD)
# detail crops in source coords: grill mouth / cross pendant+chain
grill = src.crop((1815,345,2155,645))     # sunglasses bottom, nose, grill mouth, chin
pend  = src.crop((1795,720,2175,1032))    # gold chain, chest tattoo, black/gold cross

W,H = 2560,1440
BG=(232,230,238); INK=(18,16,38); NAVY=(22,18,64); GOLD=(212,160,32); RED=(178,24,32)
sheet = Image.new("RGB",(W,H),BG)
d = ImageDraw.Draw(sheet)
FB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def font(p,s): return ImageFont.truetype(p,s)

d.text((36,26),"JEROME - LOCKED SHEET V3 (CORRECTED)",font=font(FB,58),fill=INK)
d.text((38,98),"Florida wicks + sunglasses + tattoos + open leopard jacket + diamond grill + black/gold CROSS pendant (J retired)",
       font=font(FB,31),fill=(52,52,96))
# NOT APPROVED badge top-right
badge="NOT APPROVED - OWNER VERDICT PENDING"
bf=font(FB,30); tw=d.textlength(badge,font=bf)
d.rounded_rectangle([W-tw-76,24,W-32,84],radius=12,fill=RED)
d.text((W-tw-54,38),badge,font=bf,fill=(255,255,255))

def cover(img,w,h,focus=(0.5,0.5)):
    s=max(w/img.width,h/img.height)
    r=img.resize((round(img.width*s),round(img.height*s)),Image.LANCZOS)
    x=int((r.width-w)*focus[0]); y=int((r.height-h)*focus[1])
    return r.crop((x,y,x+w,y+h))

def panel(img,x,y,w,h,label,sub,focus=(0.5,0.5)):
    sheet.paste(cover(img,w,h-64,focus),(x,y))
    d.rectangle([x,y,x+w-1,y+h-1],outline=(255,255,255),width=3)
    d.rectangle([x,y+h-64,x+w,y+h],fill=BG)
    d.text((x+6,y+h-58),label,font=font(FB,32),fill=INK)
    if sub: d.text((x+6+d.textlength(label+"  ",font=font(FB,32)),y+h-52),sub,font=font(FR,26),fill=(52,52,96))

Y,PH=158,1130
panel(front,32,Y,600,PH,"FRONT","cross pendant, open leopard jacket")
panel(head,656,Y,720,PH,"HEAD CLOSE-UP","wicks, sunglasses, grill, cross",focus=(0.5,0.78))
RX,RW=1400,1128
panel(grill,RX,Y,RW,555,"DIAMOND GRILL DETAIL","top + bottom grill, sparkle",focus=(0.5,0.55))
panel(pend,RX,Y+575,RW,555,"CROSS PENDANT DETAIL","black fill, gold outline, gold chain - J retired",focus=(0.5,0.97))

foot="CANON CHECK:  Florida wicks  |  sunglasses  |  tattoos  |  open leopard jacket  |  diamond grill visible  |  CROSS pendant, not J"
d.text((36,H-118),foot,font=font(FB,30),fill=INK)
d.text((36,H-72),"Composite of existing canon art only (jerome-cross-pendant-lock-v1 + V2/grill direction). No rig, no scene until owner approves this sheet.",
       font=font(FR,27),fill=(52,52,96))
sheet.save(ROOT/"jerome-locked-sheet-v3.png")
sheet.save(ROOT/"jerome-locked-sheet-v3.webp",quality=92,method=6)
print("saved",sheet.size)
for f in ["jerome-locked-sheet-v3.png","jerome-locked-sheet-v3.webp"]:
    print(f,(ROOT/f).stat().st_size)
