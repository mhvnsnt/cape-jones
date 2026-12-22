"""Full-360 orbit proof + in-between sheets.
Industry method (Gumball/Foster's/Harmony Master Controller): key angle
drawings (144 cells) + in-betweens by transform/skew + swap at thresholds.
Orbit frames interpolate yaw/pitch continuously through cells AND in-betweens."""
from PIL import Image, ImageDraw
import os, math
B=os.path.expanduser("~/workspace/cape-jones-rig"); C=f"{B}/assets/cells144/cells"
def cell(yi,p):
    fn="cell-y"+f"{yi*22.5:05.1f}".replace(".","_")+f"-p{p:+03d}.png"
    return Image.open(f"{C}/{fn}").convert("RGBA")
def sample(yaw,pitch):
    """bilinear-ish: nearest yaw cell + pitch blend, skew by fractional yaw"""
    yi=int(round(yaw/22.5))%16
    pitches=[60,45,30,15,0,-15,-30,-45,-60]
    p=max(-60,min(60,pitch))
    hi=min([x for x in pitches if x>=p],default=60); lo=max([x for x in pitches if x<=p],default=-60)
    a=cell(yi,lo); b=cell(yi,hi)
    img=a if lo==hi else Image.blend(a,b,(p-lo)/(hi-lo))
    frac=(yaw-yi*22.5)/22.5
    if abs(frac)>0.02:
        img=img.transform(img.size,Image.AFFINE,(1,frac*0.04,-frac*0.04*img.height/2,0,1,0),resample=Image.BICUBIC)
    return img
def frame(yaw,pitch,label):
    im=sample(yaw%360,pitch); im.thumbnail((440,660))
    f=Image.new("RGBA",(480,720),(18,18,24,255))
    f.alpha_composite(im,((480-im.width)//2,40))
    ImageDraw.Draw(f).text((16,12),label,fill=(255,255,0))
    return f.convert("RGB")
frames=[]
for i in range(48): frames.append(frame(i*7.5,0,f"ORBIT level yaw {i*7.5:.1f}"))
for i in range(25):
    p=60-120*i/24; frames.append(frame(0,p,f"PITCH front {p:+.0f}"))
for i in range(48):
    yaw=i*7.5; p=45*math.sin(math.radians(yaw*2))
    frames.append(frame(yaw,p,f"DIAGONAL orbit yaw {yaw:.1f} pitch {p:+.0f}"))
frames[0].save(f"{B}/proof/orbit-360.gif",save_all=True,append_images=frames[1:],duration=90,loop=0)
print("orbit-360.gif",len(frames),"frames")
# in-between sheet: keys + in-betweens front->3q->side at level
items=[]
for yaw in [0,11.25,22.5,33.75,45,56.25,67.5,78.75,90]:
    kind="KEY source" if yaw in (0,45,90) else "DIAG cell" if yaw in (22.5,67.5) else "IN-BETWEEN"
    items.append((f"y{yaw} {kind}",sample(yaw,0)))
th=[]
for lab,im in items:
    c=im.crop(im.getchannel("A").getbbox()); c.thumbnail((260,420)); th.append((lab,c))
cw=max(c.width for _,c in th)+10; ch=max(c.height for _,c in th)+26
s=Image.new("RGBA",(cw*9+10,ch+10),(18,18,24,255)); d=ImageDraw.Draw(s)
for i,(lab,c) in enumerate(th):
    x=10+i*cw; s.alpha_composite(c,(x,28)); d.text((x,8),lab,fill=(255,255,0))
s.save(f"{B}/proof/inbetween-front-to-side.png"); print("inbetween sheet",s.size)
