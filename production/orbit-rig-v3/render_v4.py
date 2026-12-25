"""v4 proofs. DEFAULT NO PUPILS everywhere (owner law Dec 22); pupils only in
expression-bank sheet. Pitch rows = squash/skew transform of level art,
labelled honestly (no pitch-row source art exists)."""
from PIL import Image, ImageDraw
import os
B=os.path.expanduser("~/workspace/cape-jones-rig")
DIRS=["front","3q-front-right","side-right","3q-back-right","back","3q-back-left","side-left","3q-front-left"]
def nopup(d): return Image.open(f"{B}/assets/banks/base-figure-front-clean-nopupils.png" if d=="front" else f"{B}/assets/expressions/nopupils/directions-nopupils/cape-jones-{d}-nopupils.png").convert("RGBA")
def sheet(cells,cols,path,cellw=360):
    rows=(len(cells)+cols-1)//cols; th=[]
    for lab,im in cells:
        c=im.crop(im.getchannel("A").getbbox()); c.thumbnail((cellw,900)); th.append((lab,c))
    cw=max(c.width for _,c in th)+16; ch=max(c.height for _,c in th)+34
    s=Image.new("RGBA",(cw*cols+16,ch*rows+16),(18,18,24,255)); d=ImageDraw.Draw(s)
    for i,(lab,c) in enumerate(th):
        x,y=16+(i%cols)*cw,16+(i//cols)*ch
        s.alpha_composite(c,(x,y+24)); d.text((x,y+4),lab,fill=(255,255,0))
    s.save(path); print(path,s.size)
# level row, no-pupils default
sheet([(f"{d} NO-PUPILS DEFAULT",nopup(d)) for d in DIRS],8,f"{B}/proof/level-row-8yaw.png",300)
# 40-cell: 8 yaw x 5 pitch (transform, labelled)
cells=[]
for p in [40,20,0,-20,-40]:
    for d in DIRS:
        im=nopup(d); w,h=im.size
        t=im.resize((w,int(h*(1-abs(p)/220))),Image.LANCZOS)
        t=t.transform(t.size,Image.AFFINE,(1,0,0,-p/900,1,0),resample=Image.BICUBIC)
        cells.append((f"{d} pitch{p:+d}"+(" LEVEL" if p==0 else " transform"),t))
sheet(cells,8,f"{B}/proof/contact-sheet-40.png",240)
# expression bank sheet on nopupils front head
head=Image.open(f"{B}/assets/banks/base-head-clean-nopupils.png").convert("RGBA")
def comp(eyes=None,mouth=None,brow=None):
    im=head.copy()
    if mouth:  # erase default stern mouth by sampled-pixel interpolation, NO flat fill (owner law Dec22)
        x0,y0,x1,y1=208,140,272,172
        for x in range(x0,x1+1):
            top=head.getpixel((x,y0-2)); bot=head.getpixel((x,y1+2))
            for y in range(y0,y1+1):
                t=(y-y0)/(y1-y0); im.putpixel((x,y),tuple(round(top[i]*(1-t)+bot[i]*t) for i in range(3))+(255,))
    for kind,name in [("brows",brow),("eyes",eyes),("mouths",mouth)]:
        if name: im.alpha_composite(Image.open(f"{B}/assets/banks/{kind}-{name}.png").convert("RGBA"))
    return im.crop((150,20,330,215))
cells=[("DEFAULT blank+stern",comp(None,"stern-default","neutral"))]  # minimal base already clean; no eye overlay
for e in ["pupils-center","pupils-audience","look-left","look-down","look-up","angry","closed","sideeye","smug-sideeye"]:
    cells.append((f"eyes {e} (expr)",comp(e,"stern-default")))
for m in ["open","shout","smile","teeth","halfsmile","viseme-ah","viseme-ee","viseme-oh","viseme-mbp","viseme-fv"]:
    cells.append((f"mouth {m}",comp(None,m)))
for b in []:
    cells.append((f"brow {b}",comp("default-blank","stern-default",b)))
sheet(cells,5,f"{B}/proof/expression-bank.png",300)
# body FK: nopupils whole + nopupils head on v3 assembly proof base
whole=nopup("front")
cells=[("whole front NO-PUPILS DEFAULT",whole),
       ("pupils EXPRESSION ONLY",Image.open(f"{B}/assets/directions/cape-jones-front.png").convert("RGBA"))]
sheet(cells,2,f"{B}/proof/default-nopupils-vs-pupils-expression.png",420)
print("done")
