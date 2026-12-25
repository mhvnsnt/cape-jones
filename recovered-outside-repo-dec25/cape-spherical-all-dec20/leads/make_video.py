import os,subprocess
from PIL import Image,ImageDraw,ImageFont
ROOT=os.path.expanduser("~/workspace/cape-spherical-all-dec20/leads")
YAW=["front","3q-front-right","side-right","3q-back-right","back","3q-back-left","side-left","3q-front-left"]
PITCH=[(60,"p60-topdown"),(30,"p30-high"),(0,"p0-level"),(-30,"m30-low"),(-60,"m60-bottomup")]
def font(s):
    try:return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",s)
    except:return ImageFont.load_default()
def cell(char,pname,yi):
    return Image.open(f"{ROOT}/cells/{char}/{pname}__yaw{yi*45:03d}-{YAW[yi]}.png")
frames=[]
# 1) level turntable 8 yaw x2 loops ; 2) pitch sweep at front/3q/side/3qback/back ; 3) spherical spiral all 40
seq=[]
for loop in range(2):
    for yi in range(8): seq.append(("p0-level",yi,f"LEVEL TURNTABLE yaw {yi*45}"))
for yi in [0,1,2,3,4]:
    for deg,pname in PITCH: seq.append((pname,yi,f"PITCH SWEEP {YAW[yi]} pitch {deg:+d}"))
for deg,pname in PITCH:
    for yi in range(8): seq.append((pname,yi,f"SPHERICAL 40 {YAW[yi]} pitch {deg:+d}"))
os.makedirs(f"{ROOT}/proof/frames",exist_ok=True)
for i,(pname,yi,label) in enumerate(seq):
    if os.path.exists(f"{ROOT}/proof/frames/f{i:03d}.jpg"): continue
    im=Image.new("RGB",(1280,760),(22,22,32)); d=ImageDraw.Draw(im)
    d.text((30,18),label+"   NOT APPROVED",fill=(255,255,140),font=font(30))
    for j,char in enumerate(["brotherman","cape-jones"]):
        c=cell(char,pname,yi); c.thumbnail((560,640))
        bg=Image.new("RGBA",c.size,(245,245,245,255)); bg.alpha_composite(c)
        im.paste(bg.convert("RGB"),(40+j*640+(560-c.width)//2,80))
        d.text((40+j*640,730),char.upper(),fill=(180,255,200),font=font(24))
    im.save(f"{ROOT}/proof/frames/f{i:03d}.jpg",quality=88)
subprocess.run(["ffmpeg","-y","-framerate","2","-i",f"{ROOT}/proof/frames/f%03d.jpg","-c:v","libx264","-pix_fmt","yuv420p","-r","24",f"{ROOT}/proof/leads-spherical-turntable-proof.mp4"],check=True)
print("frames",len(seq))
