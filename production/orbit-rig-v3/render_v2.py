from PIL import Image
import os
B=os.path.expanduser("~/workspace/cape-jones-rig")
DIRS=["front","3q-front-right","side-right","3q-back-right","back","3q-back-left","side-left","3q-front-left"]
def load(d): return Image.open(f"{B}/assets/directions/cape-jones-{d}.png").convert("RGBA")
def trim(im):
    bb=im.getchannel("A").getbbox(); return im.crop(bb) if bb else im
# level row
H=900; cells=[]
for d in DIRS:
    im=trim(load(d)); w=int(im.width*H/im.height); cells.append(im.resize((w,H),Image.LANCZOS))
W=sum(c.width for c in cells)+30*9
sheet=Image.new("RGBA",(W,H+60),(18,18,24,255)); x=30
for c in cells: sheet.alpha_composite(c,(x,30)); x+=c.width+30
sheet.save(f"{B}/proof/level-row-8yaw.png")
# contact 40: pitch rows transform (squash+skew), honest pending pitch art
pitches=[-40,-20,0,20,40]; cw,ch=360,560
sheet=Image.new("RGBA",(cw*8+90,ch*5+60),(18,18,24,255))
for r,p in enumerate(pitches):
    for i,d in enumerate(DIRS):
        im=trim(load(d)); sy=1-abs(p)/220; h=int(500*sy); w=int(im.width*h/im.height)
        im=im.resize((w,h),Image.LANCZOS)
        if p: im=im.transform((w+abs(p)//2,h),Image.AFFINE,(1,-p/300,abs(p)/6 if p<0 else 0,0,1,0),resample=Image.BICUBIC)
        sheet.alpha_composite(im,(30+i*cw+(cw-im.width)//2,30+r*ch+(500-h)//2))
sheet.save(f"{B}/proof/contact-sheet-40.png")
# expression/head swaps: head-360 real pieces
heads=[trim(Image.open(f"{B}/assets/head360/head-{d}.png").convert("RGBA")) for d in DIRS]
hh=340; hs=[h.resize((int(h.width*hh/h.height),hh),Image.LANCZOS) for h in heads]
sheet=Image.new("RGBA",(sum(h.width for h in hs)+270,hh+60),(18,18,24,255)); x=30
for h in hs: sheet.alpha_composite(h,(x,30)); x+=h.width+30
sheet.save(f"{B}/proof/expression-swaps.png")
print("done",sheet.size)
