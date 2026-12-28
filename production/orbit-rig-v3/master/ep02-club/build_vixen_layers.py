#!/usr/bin/env python3
"""VIXEN Gumball-method layered background build. — Muse Cape (VIXEN gumball bg lane)"""
import json, math, hashlib, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

ROOT = Path.home()/"workspace/cape-jones-rig"
SRC = ROOT/"proof/ep02-club/key-card-wide-vixen-magenta.jpg"
AREAS = ROOT/"proof/ep02-club/areas"
LAY = ROOT/"master/ep02-club/layers"; LAY.mkdir(parents=True, exist_ok=True)
PROOF = ROOT/"proof/ep02-club"
random.seed(27)

area_map = {  # generation order: bar, stage/dancefloor, stairs/mezzanine, outside/parking
 "media-generation-same-vixen-club-as-first-image-0-e3a0fed0-07b0-4059-84b4-41cfdeb90d62.webp":"area-bar.jpg",
 "media-generation-same-vixen-club-as-first-image-0-c3773b28-f370-4435-bfcc-7a4d15600dd0.webp":"area-stage-dancefloor.jpg",
 "media-generation-same-vixen-club-as-first-image-0-d6cefebf-4b90-4115-a68c-d15b0c854c13.webp":"area-stairs-mezzanine.jpg",
 "media-generation-same-vixen-club-as-first-image-0-43054b6b-aa95-44f2-b464-7474d4761441.webp":"area-outside-parking.jpg",
}
areas=[]
for src,dst in area_map.items():
    p=AREAS/src
    if p.exists():
        Image.open(p).convert("RGB").save(AREAS/dst, quality=92)
        areas.append(dst)

base = Image.open(SRC).convert("RGBA"); W,H = base.size  # 2048x1152 preserved exact

def masked(poly, feather=3):
    m=Image.new("L",(W,H),0); ImageDraw.Draw(m).polygon(poly,fill=255)
    if feather: m=m.filter(ImageFilter.GaussianBlur(feather))
    out=base.copy(); out.putalpha(m); return out

# Depth separation by shaped (non-square) masks following room geometry.
# L0 back wall / sign / mezzanine / DJ (full plate = clean plate behind everything)
base.save(LAY/"L0-back-wall-cleanplate.png")
# L1 midground: booths, bar, stage, dance floor (below mezzanine line, above fg railing)
mid = masked([(0,430),(760,430),(980,470),(2048,430),(2048,900),(1500,830),(900,880),(300,860),(0,820)])
mid.save(LAY/"L1-midground-stage-bar-booths.png")
# L2 foreground railing + tables: polygon follows railing top diagonal, see-through gaps kept by luminance key
rail_poly=[(0,760),(520,905),(900,1010),(1450,850),(2048,690),(2048,1152),(0,1152)]
rail=masked(rail_poly,2)
# true-gap: darken->transparent inside railing band so character shows through gaps
px=rail.load(); mp=Image.new("L",(W,H),0); ImageDraw.Draw(mp).polygon(rail_poly,fill=255)
ma=mp.load()
for y in range(680,H):
    for x in range(W):
        if ma[x,y]:
            r,g,b,a=px[x,y]
            lum=(r+g+b)//3
            # keep bright neon + dark iron, drop mid-dark see-through voids below top rail
            if y>900 and lum<28: px[x,y]=(r,g,b,0)
rail.save(LAY/"L2-foreground-railing-tables.png")

# FX layers (drawn separate, clean alpha, movable)
def blank(): return Image.new("RGBA",(W,H),(0,0,0,0))
beams=blank(); d=ImageDraw.Draw(beams)
for (x,y,tx,ty,c) in [(330,60,560,760,(255,0,170)),(850,40,760,700,(180,80,255)),
                      (1260,30,1080,720,(255,40,190)),(600,30,430,680,(90,180,255))]:
    d.polygon([(x-18,y),(x+18,y),(tx+150,ty),(tx-150,ty)],fill=c+(70,))
beams=beams.filter(ImageFilter.GaussianBlur(18)); beams.save(LAY/"FX-light-beams.png")

disco=blank(); d=ImageDraw.Draw(disco)
for i in range(260):
    x,y=random.randint(0,W),random.randint(0,H); r=random.randint(2,7)
    c=random.choice([(255,120,220),(160,220,255),(255,255,255),(255,60,190)])
    d.ellipse([x-r,y-r,x+r,y+r],fill=c+(random.randint(90,220),))
disco=disco.filter(ImageFilter.GaussianBlur(1.2)); disco.save(LAY/"FX-disco-sparkles.png")

# money sprite drawn separate
bill=Image.new("RGBA",(220,110),(0,0,0,0)); d=ImageDraw.Draw(bill)
d.rounded_rectangle([4,4,216,106],10,fill=(120,160,105,235),outline=(70,110,70,255),width=5)
d.ellipse([78,18,142,92],outline=(70,110,70,255),width=4)
d.text((100,42),"$",fill=(50,90,50,255))
for cx,cy in [(28,28),(192,28),(28,82),(192,82)]: d.ellipse([cx-13,cy-13,cx+13,cy+13],outline=(70,110,70,255),width=3)
bill.save(LAY/"FX-money-bill-sprite.png")

haze=blank(); d=ImageDraw.Draw(haze)
for i in range(9):
    y=180+i*105; d.ellipse([-300,y-90,W+300,y+90],fill=(255,80,210,16))
haze=haze.filter(ImageFilter.GaussianBlur(60)); haze.save(LAY/"FX-haze.png")

# contact sheet areas (labelled in doc, not on art)
sheet=Image.new("RGB",(1600,920),(18,4,24))
for i,name in enumerate(areas):
    im=Image.open(AREAS/name).resize((790,445))
    sheet.paste(im,((i%2)*800+5,(i//2)*460+5))
sheet.save(PROOF/"areas-contact-sheet.jpg",quality=90)

# exploded layers sheet on checker
def checker(w,h):
    im=Image.new("RGB",(w,h),(40,40,40)); d=ImageDraw.Draw(im)
    for y in range(0,h,32):
        for x in range(0,w,32):
            if (x//32+y//32)%2: d.rectangle([x,y,x+31,y+31],fill=(70,70,70))
    return im
names=["L0-back-wall-cleanplate.png","L1-midground-stage-bar-booths.png","L2-foreground-railing-tables.png","FX-light-beams.png","FX-disco-sparkles.png","FX-haze.png"]
sheet2=checker(1600,920)
for i,n in enumerate(names):
    im=Image.open(LAY/n).resize((790,445))
    sheet2.paste(im,((i%2)*800+5,(i//3)*305+5),im)
sheet2.save(PROOF/"layers-exploded-sheet.jpg",quality=90)

# Proof video frames: parallax + beams sweep + disco + money front/behind + grade states
cape=Image.open(ROOT/"proof/baked-seated-3q-rig/standing-straight-neutral.png").convert("RGBA")
cape=cape.crop(cape.getbbox()); cape.thumbnail((340,500))
def tint(im,color,amt):
    ov=Image.new("RGBA",im.size,color+(255,)); out=Image.blend(im,ov,amt); out.putalpha(im.split()[3]); return out
frames=PROOF/"frames-vixen"; frames.mkdir(exist_ok=True)
L0=base; L1=mid; L2=rail
for f in range(96):
    t=f/95; ph=math.sin(t*math.pi*2)
    canvas=Image.new("RGBA",(W,H),(10,0,18,255))
    canvas.alpha_composite(L0,(int(-14*ph),0))
    canvas.alpha_composite(L1,(int(-30*ph),int(4*ph)))
    # beams sweep (rotate small around top via offset+alpha pulse)
    b=beams.copy(); b.putalpha(b.split()[3].point(lambda a:int(a*(0.65+0.35*math.sin(t*math.pi*4)))))
    canvas.alpha_composite(b,(int(70*ph),0))
    canvas.alpha_composite(haze,(int(-40*ph),0))
    # money BEHIND railing
    for i in range(14):
        x=int((i*173+ f*7)%W); y=int((i*211+f*16)%(H-200))
        s=bill.rotate((f*6+i*40)%360,expand=True).resize((84,50))
        canvas.alpha_composite(s,(x,y))
    # character behind railing, grade by lighting state
    if t<0.45: ch=tint(cape,(255,40,180),0.28)      # CLUB-MAGENTA
    elif t<0.65: ch=tint(cape,(60,200,255),0.28)    # CLUB-CYAN
    elif t<0.85: ch=ImageEnhance.Brightness(tint(cape,(240,245,255),0.45)).enhance(1.25)  # HOUSE-UP
    else: ch=tint(cape,(255,40,180),0.28)
    canvas.alpha_composite(ch,(1260,520))
    canvas.alpha_composite(L2,(int(-55*ph),0))      # fg parallax fastest, character behind it
    # money IN FRONT of railing
    for i in range(8):
        x=int((i*281+300+f*11)%W); y=int((i*167+f*22)%(H-160))
        s=bill.rotate((f*9+i*70)%360,expand=True).resize((104,62))
        canvas.alpha_composite(s,(x,y))
    dsk=disco.copy(); dsk.putalpha(dsk.split()[3].point(lambda a:int(a*(0.5+0.5*abs(math.sin(t*math.pi*6))))))
    canvas.alpha_composite(dsk,(int(25*ph),int(-12*ph)))
    if 0.65<=t<0.85:  # house-up wash over everything
        canvas.alpha_composite(Image.new("RGBA",(W,H),(235,242,255,72)))
    canvas.convert("RGB").resize((1280,720)).save(frames/f"f{f:03d}.jpg",quality=88)

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
manifest={
 "club":"VIXEN","key_card_preserved":{"file":"proof/ep02-club/key-card-wide-vixen-magenta.jpg","sha256":sha(SRC),"status":"owner liked good start Dec27, preserved exact"},
 "areas":areas,
 "layers":[{"file":n,"sha256":sha(LAY/n),"size":list(Image.open(LAY/n).size),
            "alpha_corners":(lambda im:[im.getpixel(c)[3] for c in [(2,2),(im.width-3,2),(2,im.height-3),(im.width-3,im.height-3)]])(Image.open(LAY/n))} for n in names+["FX-money-bill-sprite.png"]],
 "depth_order_back_to_front":["L0 back wall","L1 midground stage/bar/booths","FX beams/haze","money behind","character (grade per light state)","L2 fg railing/tables","money front","FX disco"],
 "light_states":["CLUB-MAGENTA","CLUB-CYAN","HOUSE-UP","CLUB-MAGENTA return"],
 "status":"VERDICT OWED not approved",
 "signature":"— Muse Cape (VIXEN gumball bg lane)"}
(ROOT/"master/ep02-club/vixen-layers-manifest.json").write_text(json.dumps(manifest,indent=2))
print(json.dumps({"areas":areas,"layers":names},indent=2))
