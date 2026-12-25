"""Drone orbit video: full 354 grid, above/below/top-to-bottom every angle.
Edit in master workspace; cells are master assets, proofs are exports only.
Camera path: level 360 -> spiral up to top pole (+90) -> descend front
through every pitch to bottom pole (-90) -> spiral back to level -> diagonal.
In-betweens: crossfade+skew between nearest key cells (CN method).
— Muse Cape"""
from PIL import Image, ImageDraw, ImageFont
import os, math, json, subprocess, shutil
B=os.path.expanduser("~/workspace/cape-jones-rig")
m=json.load(open(f"{B}/assets/cells354-spherical/manifest.json"))
cells={}
for c in m['cells']:
    cells[(c.get('yaw_deg'),c['pitch_deg'])]=c
cache={}
def load(yaw,pitch):
    if pitch>=90: k=(None,90)
    elif pitch<=-90: k=(None,-90)
    else:
        yaw=round((yaw%360)/11.25)*11.25%360
        pitch=max(-75,min(75,round(pitch/15)*15))
        k=(yaw,pitch)
    if k not in cache:
        c=cells.get(k) or cells.get((float(k[0]),k[1]))
        cache[k]=Image.open(os.path.join(B,c['file'])).convert("RGBA")
    return cache[k]
def sample(yaw,pitch):
    # blend nearest pitch rows + yaw neighbours for smooth in-betweens
    if pitch>=82.5 or pitch<=-82.5:
        pole=load(yaw,90 if pitch>0 else -90)
        row=load(yaw,75 if pitch>0 else -75)
        t=(abs(pitch)-75)/15
        return Image.blend(row,pole,max(0,min(1,t)))
    y0=math.floor((yaw%360)/11.25)*11.25; ty=((yaw%360)-y0)/11.25
    p0=max(-75,min(60,math.floor(pitch/15)*15)); tp=(pitch-p0)/15
    a=Image.blend(load(y0,p0),load(y0+11.25,p0),ty)
    b=Image.blend(load(y0,p0+15),load(y0+11.25,p0+15),ty)
    img=Image.blend(a,b,max(0,min(1,tp)))
    frac=ty-0.5
    if abs(frac)>0.05:
        img=img.transform(img.size,Image.AFFINE,(1,frac*0.03,-frac*0.03*img.height/2,0,1,0),resample=Image.BICUBIC)
    return img
try: font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",28)
except: font=ImageFont.load_default()
def frame(yaw,pitch,label):
    im=sample(yaw,pitch)
    f=Image.new("RGBA",(720,1080),(16,16,24,255))
    d=ImageDraw.Draw(f)
    # ground ellipse / horizon cue shifting with pitch
    gy=int(880-pitch*3); d.ellipse([110,gy-40,610,gy+40],outline=(90,70,140,255),width=3)
    scaled=im.resize((640,960),Image.LANCZOS)
    f.alpha_composite(scaled,(40,60))
    d.rectangle([0,0,720,54],fill=(0,0,0,200))
    d.text((18,12),label,fill=(255,220,80),font=font)
    d.text((18,1036),"CAPE JONES 354 drone orbit — Muse Cape",fill=(200,200,220),font=font)
    return f.convert("RGB")
path=[]
for i in range(96): path.append((i*360/96,0,"LEVEL ORBIT"))
for i in range(1,73):
    t=i/72; path.append((t*360,90*math.sin(t*math.pi/2),"SPIRAL UP -> TOP-DOWN +90"))
for i in range(1,73):
    t=i/72; path.append((0,90-180*t,"TOP -> BOTTOM every pitch"))
for i in range(1,73):
    t=i/72; path.append((t*360,-90+90*math.sin(t*math.pi/2),"SPIRAL UP from BOTTOM-UP -90"))
for i in range(96):
    yaw=i*360/96; path.append((yaw,60*math.sin(math.radians(yaw*2)),"DIAGONAL ORBIT"))
out=f"{B}/proof/drone-frames-spherical"; shutil.rmtree(out,ignore_errors=True); os.makedirs(out)
for i,(yaw,pitch,seg) in enumerate(path):
    frame(yaw,pitch,f"{seg}  yaw {yaw%360:.0f} pitch {pitch:+.0f}").save(f"{out}/{i:04d}.png")
print(len(path),"frames")
subprocess.run(["ffmpeg","-y","-framerate","24","-i",f"{out}/%04d.png","-c:v","libx264","-pix_fmt","yuv420p","-crf","18",f"{B}/proof/drone-orbit-354-spherical.mp4"],check=True,capture_output=True)
subprocess.run(["ffmpeg","-y","-i",f"{B}/proof/drone-orbit-354-spherical.mp4","-vf","fps=8,scale=360:-1:flags=lanczos","-loop","0",f"{B}/proof/drone-orbit-354-spherical.gif"],check=True,capture_output=True)
# poster sheet from master cells
poster=Image.new("RGB",(1440,1080),(16,16,24))
for idx,(yaw,pitch) in enumerate([(0,90),(0,75),(45,45),(90,0),(180,0),(270,-45),(0,-75),(0,-90)]):
    im=sample(yaw,pitch).resize((360,540),Image.LANCZOS)
    poster.paste(im,((idx%4)*360,(idx//4)*540),im)
poster.save(f"{B}/proof/drone-orbit-354-spherical-poster.png")
print("mp4/gif/poster done")
