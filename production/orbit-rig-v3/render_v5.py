"""v5 FULL 360: 16 yaw (22.5deg, incl diagonals) x 9 pitch (-60..+60/15) = 144 cells.
Source art: production/universal-rig-8dir/spherical-40-dec20/cape-jones/cells
(8 yaw x 5 pitch +60/+30/0/-30/-60, clean alpha, all-white eyes NO pupils default).
No diagonal-yaw or intermediate-pitch source art exists in repo (searched
97,200-path tree Dec 22: no 16dir/diagonal/intermediate Cape cells).
Those cells are transform-derived interpolation between real neighbours and
labelled per-cell in assets/cells144/manifest.json. No hand-painted pupils."""
from PIL import Image, ImageDraw
import os, json, math
B=os.path.expanduser("~/workspace/cape-jones-rig")
SRC=f"{B}/assets/cells144/source40"; OUT=f"{B}/assets/cells144/cells"
os.makedirs(OUT,exist_ok=True)
DIRS=["front","3q-front-right","side-right","3q-back-right","back","3q-back-left","side-left","3q-front-left"]
ROWS=[(60,"top-down"),(30,"high"),(0,"level"),(-30,"low"),(-60,"bottom-up")]
# source[yaw_idx][pitch]
source={}
for ri,(p,row) in enumerate(ROWS):
    for yi,d in enumerate(DIRS):
        n=ri*8+yi+1
        source[(yi,p)]=Image.open(f"{SRC}/cell-{n:02d}-{row}-{d}.png").convert("RGBA")
def warp(im,sx=1.0,sy=1.0,dx=0,dy=0,skew=0.0):
    w,h=im.size
    t=im.resize((max(1,int(w*sx)),max(1,int(h*sy))),Image.LANCZOS)
    canvas=Image.new("RGBA",(w,h),(0,0,0,0))
    canvas.alpha_composite(t,((w-t.width)//2+dx,(h-t.height)//2+dy))
    if skew:
        canvas=canvas.transform((w,h),Image.AFFINE,(1,skew,-skew*h/2,0,1,0),resample=Image.BICUBIC)
    return canvas
def blend(a,b,t=0.5):
    return Image.blend(a,b,t)
def yaw_image(yi16,pitch):
    """image at 16-yaw index, source pitch row"""
    if yi16%2==0: return source[(yi16//2,pitch)],"source-art"
    a=source[((yi16//2)%8,pitch)]
    # diagonal: single-source cylindrical turn warp (foreshorten+skew+shift
    # toward next direction) -- no crossfade ghosting
    return warp(a,sx=0.93,dx=14,skew=0.02),"transform-derived:diagonal-yaw-warp"
def cell_image(yi16,pitch):
    if pitch in (60,30,0,-30,-60):
        return yaw_image(yi16,pitch)
    lo=max(p for p,_ in ROWS if p<pitch); hi=min(p for p,_ in ROWS if p>pitch)
    a,ta=yaw_image(yi16,lo); b,tb=yaw_image(yi16,hi)
    t=(pitch-lo)/(hi-lo)
    img=warp(a,sy=1-0.03*t,dy=int(8*t),skew=0.01*t) if t<0.5 else warp(b,sy=0.97+0.03*(t-0.5)*2,dy=int(-8*(1-t)),skew=-0.01*(1-t))
    kind="transform-derived:pitch-interp" if yi16%2==0 else "transform-derived:diagonal-yaw+pitch-interp"
    return img,kind
YAW_NAMES=[]
for i in range(16):
    if i%2==0: YAW_NAMES.append(DIRS[i//2])
    else: YAW_NAMES.append(f"diag-{DIRS[i//2]}-to-{DIRS[((i//2)+1)%8]}")
PITCHES=[60,45,30,15,0,-15,-30,-45,-60]
cells=[]; counts={}
for p in PITCHES:
    for yi in range(16):
        yaw=yi*22.5
        img,kind=cell_image(yi,p)
        fn="cell-y"+f"{yaw:05.1f}".replace(".","_")+f"-p{p:+03d}.png"
        img.save(f"{OUT}/{fn}",optimize=False)
        counts[kind]=counts.get(kind,0)+1
        cells.append({"id":f"y{yaw:.1f}_p{p:+d}","yaw_deg":yaw,"pitch_deg":p,
          "yaw_name":YAW_NAMES[yi],"diagonal":yi%2==1,"type":kind,
          "file":f"assets/cells144/cells/{fn}",
          "default_eyes":"all-white NO PUPILS",
          "source":"production/universal-rig-8dir/spherical-40-dec20/cape-jones/cells (8x5)" if kind=="source-art" else "interpolation between real neighbouring source cells"})
manifest={"rig":"Cape Jones full-360 v5","grid":"16 yaw x 9 pitch = 144 cells",
 "yaw_deg":[i*22.5 for i in range(16)],"pitch_deg":PITCHES,
 "law":"DEFAULT all-white eyes NO PUPILS; pupils expression-only swappable FLA pieces; no hand-painted pupils",
 "search":"repo tree 97,200 paths searched Dec 22: no diagonal/intermediate-yaw or intermediate-pitch Cape source cells; spherical-40 8x5 is the source set",
 "counts":counts,"total":len(cells),"cells":cells}
json.dump(manifest,open(f"{B}/assets/cells144/manifest.json","w"),indent=1)
print(counts,"total",len(cells))
# proofs
def sheet(items,cols,path,tw=170):
    th=[]
    for lab,im in items:
        c=im.crop(im.getchannel("A").getbbox()); c.thumbnail((tw,int(tw*1.6))); th.append((lab,c))
    cw=max(c.width for _,c in th)+10; ch=max(c.height for _,c in th)+26
    rows=(len(th)+cols-1)//cols
    s=Image.new("RGBA",(cw*cols+10,ch*rows+10),(18,18,24,255)); d=ImageDraw.Draw(s)
    for i,(lab,c) in enumerate(th):
        x,y=10+(i%cols)*cw,10+(i//cols)*ch
        s.alpha_composite(c,(x,y+18)); d.text((x,y+3),lab,fill=(255,255,0))
    s.save(path); print(path,s.size)
def load(yi,p):
    fn="cell-y"+f"{yi*22.5:05.1f}".replace(".","_")+f"-p{p:+03d}.png"
    return Image.open(f"{OUT}/{fn}").convert("RGBA")
sheet([(f"y{yi*22.5:.0f} p{p:+d}"+(" SRC" if yi%2==0 and p in(60,30,0,-30,-60) else " TRF"),load(yi,p))
       for p in PITCHES for yi in range(16)],16,f"{B}/proof/contact-sheet-144.png",150)
sheet([(f"{YAW_NAMES[yi]} y{yi*22.5:.1f}",load(yi,0)) for yi in range(16)],16,
      f"{B}/proof/level-diagonal-row-16yaw.png",190)
sheet([(f"front p{p:+d}",load(0,p)) for p in PITCHES],9,
      f"{B}/proof/pitch-column-9.png",240)
print("done")
