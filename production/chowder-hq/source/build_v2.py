#!/usr/bin/env python3
import math, pathlib, sys
sys.path.insert(0,str(pathlib.Path(__file__).parent))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
ROOT=pathlib.Path.home()/"workspace/cape-chowder-hq-dec18"
W,H,FPS,DUR=1280,720,24,8; N=FPS*DUR
def key(img):
    a=np.asarray(img.convert("RGB")).astype(np.int16); r,g,b=a[...,0],a[...,1],a[...,2]
    cand=((b>=r-6)&(b>g+8)&(r<52)&(g<42)&(b<105))|((r>225)&(g>225)&(b>225))
    lab,_=ndimage.label(cand)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    alpha=np.where(np.isin(lab,list(border)),0,255).astype(np.uint8)
    out=Image.fromarray(np.dstack([a.astype(np.uint8),alpha]),"RGBA")
    out.putalpha(out.split()[3].filter(ImageFilter.GaussianBlur(1.0)))
    bb=out.split()[3].point(lambda v:255 if v>24 else 0).getbbox()
    return out.crop(bb)
sheet=Image.open(pathlib.Path.home()/"workspace/cape-tekken-duet-dec18/wave3-dancers/concept/velvet-concept-painted-v2.webp").convert("RGB")
sw,sh=sheet.size; velvet=[]
for x0,x1 in [(0.008,0.246),(0.257,0.496),(0.507,0.746)]:
    velvet.append(key(sheet.crop((int(sw*x0),int(sh*0.085),int(sw*x1),int(sh*0.948)))))
jerome=[]
for n in ["jerome-front-v1.png","jerome-laugh-v1.png","jerome-watch-v1.png"]:
    p=Image.open(pathlib.Path.home()/f"workspace/cape-tekken-duet-dec18/wave4-chowder/concept/{n}").convert("RGB")
    jerome.append(key(p.crop((int(p.width*0.02),int(p.height*0.01),int(p.width*0.98),int(p.height*0.955)))))
def prep(img,kind,height):
    im=img.resize((int(img.width*height/img.height),height),Image.LANCZOS)
    a=np.asarray(im).astype(np.int16); r,g,b,al=a[...,0],a[...,1],a[...,2],a[...,3]
    m=((r>150)&(g>95)&(b<110)&(r-b>90)) if kind=="velvet" else ((b>r+18)&(b>70)&(r<170)&(g<130))
    mask=np.asarray(Image.fromarray(((m&(al>128))*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.0)))
    return np.asarray(im),mask
V=[prep(v,"velvet",560) for v in velvet]; J=[prep(j,"jerome",575) for j in jerome]
# screen-space patterns precomputed once
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
cell=54.; cx=(xx+(np.floor(yy/cell)%2)*cell/2)%cell-cell/2; cy=yy%cell-cell/2
d=np.sqrt(cx*cx+cy*cy); pat_v=(np.maximum(np.clip(1-np.abs(d-13)/5,0,1)*0.85,np.clip(1-d/6,0,1))*200).astype(np.uint8)
cell=46.; cx=np.abs((xx%cell)-cell/2); cy=np.abs((yy%cell)-cell/2)
pat_j=(np.clip(1-(cx+cy)/16,0,1)*95).astype(np.uint8)
# background once
grad=(1-yy/H); bg=np.zeros((H,W,3),np.float32)
bg[...,0]=26+38*grad; bg[...,1]=8+10*grad; bg[...,2]=44+52*grad
dd=np.sqrt(((xx-W/2)/620)**2+((yy-330)/380)**2); glow=np.clip(1-dd,0,1)**2
bg[...,0]+=70*glow; bg[...,1]+=22*glow; bg[...,2]+=46*glow
bg[600:]=[18,6,30]
BG=Image.fromarray(np.clip(bg,0,255).astype(np.uint8)).convert("RGBA")
ov=Image.new("RGBA",(W,H),(0,0,0,0)); dr=ImageDraw.Draw(ov)
for c in (430,850): dr.polygon([(c-40,0),(c+40,0),(c+230,610),(c-230,610)],fill=(255,210,240,30))
dr.line([0,600,W,600],fill=(255,120,200,160),width=3)
BG.alpha_composite(ov.filter(ImageFilter.GaussianBlur(6)))
sh=Image.new("RGBA",(W,H),(0,0,0,0)); sd=ImageDraw.Draw(sh)
for c in (430,850): sd.ellipse([c-150,596,c+150,632],fill=(0,0,0,150))
BG.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
def place(canvas,prep_,kind,cx_,base_y):
    arr,mask=prep_; h,w=mask.shape; x=int(cx_-w/2); y=int(base_y-h)
    pat=(pat_v if kind=="velvet" else pat_j)[y:y+h,x:x+w]
    col=np.array([46,26,10] if kind=="velvet" else [255,205,120],np.float32)
    comb=(np.minimum(pat,mask).astype(np.float32)/255)[...,None]
    rgb=arr[...,:3].astype(np.float32)*(1-comb)+col*comb
    out=Image.fromarray(np.dstack([rgb.astype(np.uint8),arr[...,3]]),"RGBA")
    canvas.alpha_composite(out,(x,y))
fd=ROOT/"frames"; fd.mkdir(exist_ok=True)
for f in range(N):
    t=f/FPS; canvas=BG.copy()
    pose=[0,2,1,2][int(t*2)%4]
    place(canvas,V[pose],"velvet",430+46*math.sin(t*math.pi),612-abs(math.sin(t*math.pi*2))*16)
    jpose=[0,1,0,2][int(t)%4]
    place(canvas,J[jpose],"jerome",850+38*math.sin(t*math.pi*0.5+1.2),612-abs(math.sin(t*math.pi*2+0.6))*8)
    canvas.convert("RGB").save(fd/f"f{f:04d}.png")
print("done",N)
