import os,glob
import numpy as np
from PIL import Image,ImageDraw
WS=os.path.expanduser("~/workspace"); OUT=f"{WS}/cape-spherical-40-dec20/staging"
YAW=["front","3q-front-right","side-right","3q-back-right","back","3q-back-left","side-left","3q-front-left"]
def cutout_white(im):
    a=np.asarray(im.convert("RGB")).astype(int)
    near=((a.min(2)>232)&((a.max(2)-a.min(2))<28)).astype(np.uint8)*255
    mask=Image.fromarray(near,"L")
    # flood background-connected near-white from corners/edges with marker 128
    w,h=mask.size
    for xy in [(0,0),(w-1,0),(0,h-1),(w-1,h-1),(w//2,0),(w//2,h-1),(0,h//2),(w-1,h//2)]:
        if mask.getpixel(xy)==255: ImageDraw.floodfill(mask,xy,128,thresh=0)
    m=np.asarray(mask); alpha=np.where(m==128,0,255).astype(np.uint8)
    return Image.fromarray(np.dstack([a.astype(np.uint8),alpha]),"RGBA")
def normalize(im):
    bb=im.getchannel("A").getbbox(); crop=im.crop(bb)
    s=min(1400/crop.height,960/crop.width); nw,nh=max(1,round(crop.width*s)),max(1,round(crop.height*s))
    crop=crop.resize((nw,nh),Image.BILINEAR); canvas=Image.new("RGBA",(1000,1500),(0,0,0,0))
    canvas.alpha_composite(crop,((1000-nw)//2,1460-nh)); return canvas
SHEETS={"brotherman":"a144cf9c","cape-jones":"a3ddf5ae"}
LVL={"brotherman":[f"{WS}/cape-measure-rig-dec20/corrected/brotherman/0{i+1}-{YAW[i]}.png" for i in range(8)],
     "cape-jones":[f"{WS}/cape-measure-rig-dec20/corrected/cape-jones/cape-jones-{YAW[i]}.png" for i in range(8)]}
for char,tag in SHEETS.items():
    if len(os.listdir(f"{OUT}/{char}"))>=40 if os.path.exists(f"{OUT}/{char}") else False: continue
    os.makedirs(f"{OUT}/{char}",exist_ok=True)
    sheet=Image.open(glob.glob(f"{WS}/cape-spherical-all-dec20/leads/sheets/*{tag}*.webp")[0]).convert("RGB")
    cw,ch=sheet.width//5,sheet.height//4
    for row,pitch in enumerate([60,30,-30,-60]):
        pname={60:"p60-topdown",30:"p30-high",-30:"m30-low",-60:"m60-bottomup"}[pitch]
        cells={}
        for yi in range(5):
            cells[yi]=normalize(cutout_white(sheet.crop((yi*cw+4,row*ch+4,(yi+1)*cw-4,(row+1)*ch-4))))
        for yi,src in [(5,3),(6,2),(7,1)]: cells[yi]=cells[src].transpose(Image.FLIP_LEFT_RIGHT)
        for yi in range(8): cells[yi].save(f"{OUT}/{char}/{pname}__yaw{yi*45:03d}-{YAW[yi]}.png",compress_level=0)
        print(char,pname,flush=True)
    for yi in range(8):
        im=Image.open(LVL[char][yi]).convert("RGBA")
        if im.size!=(1000,1500): im=normalize(im)
        im.save(f"{OUT}/{char}/p0-level__yaw{yi*45:03d}-{YAW[yi]}.png",compress_level=0)
    print(char,"40 staged",flush=True)
os.makedirs(f"{OUT}/velvet",exist_ok=True)
for yi,src in [(5,3),(6,2),(7,1)]:
    s=f"{WS}/cape-spherical-all-dec20/dancers/velvet/cells/pitch-60_{YAW[src]}.png"
    if os.path.exists(s): Image.open(s).transpose(Image.FLIP_LEFT_RIGHT).save(f"{OUT}/velvet/pitch-60_{YAW[yi]}.png",compress_level=0)
print("velvet mirrors staged",flush=True)
