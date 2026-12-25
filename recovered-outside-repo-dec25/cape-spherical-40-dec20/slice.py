import os,glob
import numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage
WS=os.path.expanduser("~/workspace"); OUT=f"{WS}/cape-spherical-40-dec20/staging"
YAW=["front","3q-front-right","side-right","3q-back-right","back","3q-back-left","side-left","3q-front-left"]
def key_green(im):
    a=np.array(im.convert("RGB")).astype(int); r,g,b=a[:,:,0],a[:,:,1],a[:,:,2]
    green=(g>90)&(g>r+25)&(g>b+25); alpha=np.where(green,0,255).astype(np.uint8)
    out=np.array(im.convert("RGB")); m=(g>r+15)&(g>b+15)&~green
    out[:,:,1]=np.where(m,np.minimum(g,np.maximum(r,b)+10),g)
    return Image.fromarray(np.dstack([out,alpha]).astype(np.uint8),"RGBA")
def cutout_white(im):
    a=np.asarray(im.convert("RGB")).astype(int)
    near=(a.min(2)>232)&((a.max(2)-a.min(2))<28)
    lab,n=ndimage.label(near); border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    alpha=np.where(np.isin(lab,list(border)),0,255).astype(np.uint8)
    lab2,n2=ndimage.label(alpha>0)
    if n2:
        sizes=ndimage.sum(alpha>0,lab2,range(1,n2+1)); keep=np.zeros(n2+1,bool)
        keep[1:]=sizes>max(200,0.002*alpha.size); keep[1+int(np.argmax(sizes))]=True
        alpha=np.where(keep[lab2],alpha,0).astype(np.uint8)
    img=Image.fromarray(np.dstack([a.astype(np.uint8),alpha]),"RGBA")
    img.putalpha(img.getchannel("A").filter(ImageFilter.GaussianBlur(0.6))); return img
def normalize(im):
    bb=im.getchannel("A").getbbox(); crop=im.crop(bb)
    s=min(1400/crop.height,960/crop.width); nw,nh=max(1,round(crop.width*s)),max(1,round(crop.height*s))
    crop=crop.resize((nw,nh),Image.BILINEAR); canvas=Image.new("RGBA",(1000,1500),(0,0,0,0))
    canvas.alpha_composite(crop,((1000-nw)//2,1460-nh)); return canvas
# green 8x4 sheets: jerome, pantera-2d (rows +60,+30,-30,-60) + level row
LEVEL={"jerome":f"{WS}/cape-cast-8dir-dec20/sable-jerome/jerome/directions",
       "pantera-2d":f"{WS}/cape-cast-8dir-dec20/afrobeatz-pantera/pantera-2d/directions"}
for char in LEVEL:
    os.makedirs(f"{OUT}/{char}",exist_ok=True)
    sheet=Image.open(glob.glob(f"{WS}/cape-spherical-all-dec20/cast2/{char}/source/*.webp")[0])
    for row,pitch in enumerate([60,30,-30,-60]):
        for yi in range(8):
            cell=normalize(key_green(sheet.crop((yi*400,row*360,(yi+1)*400,(row+1)*360))))
            cell.save(f"{OUT}/{char}/yaw{yi}-0{yi+1}-{YAW[yi]}_pitch{pitch:+d}.png",compress_level=0)
    for yi in range(8):
        im=Image.open(f"{LEVEL[char]}/0{yi+1}-{YAW[yi]}.png").convert("RGBA")
        if im.size!=(1000,1500): im=normalize(im)
        im.save(f"{OUT}/{char}/yaw{yi}-0{yi+1}-{YAW[yi]}_pitch+0.png",compress_level=0)
    print(char,"40 staged")
# white 5x4 sheets: cape-jones, brotherman (cols yaw0-4, mirror 5,6,7 from 3,2,1) + level
SHEETS={"brotherman":"a144cf9c","cape-jones":"a3ddf5ae"}
LVL={"brotherman":[f"{WS}/cape-measure-rig-dec20/corrected/brotherman/0{i+1}-{YAW[i]}.png" for i in range(8)],
     "cape-jones":[f"{WS}/cape-measure-rig-dec20/corrected/cape-jones/cape-jones-{YAW[i]}.png" for i in range(8)]}
for char,tag in SHEETS.items():
    os.makedirs(f"{OUT}/{char}",exist_ok=True)
    p=glob.glob(f"{WS}/cape-spherical-all-dec20/leads/sheets/*{tag}*.webp")[0]
    sheet=Image.open(p).convert("RGB"); cw,ch=sheet.width//5,sheet.height//4
    for row,pitch in enumerate([60,30,-30,-60]):
        pname={60:"p60-topdown",30:"p30-high",-30:"m30-low",-60:"m60-bottomup"}[pitch]
        cells={}
        for yi in range(5):
            cells[yi]=normalize(cutout_white(sheet.crop((yi*cw+4,row*ch+4,(yi+1)*cw-4,(row+1)*ch-4))))
        for yi,src in [(5,3),(6,2),(7,1)]: cells[yi]=cells[src].transpose(Image.FLIP_LEFT_RIGHT)
        for yi in range(8):
            cells[yi].save(f"{OUT}/{char}/{pname}__yaw{yi*45:03d}-{YAW[yi]}.png",compress_level=0)
    for yi in range(8):
        im=Image.open(LVL[char][yi]).convert("RGBA")
        if im.size!=(1000,1500): im=normalize(im)
        im.save(f"{OUT}/{char}/p0-level__yaw{yi*45:03d}-{YAW[yi]}.png",compress_level=0)
    print(char,"40 staged (left half baked mirror)")
# velvet bottom-up left cells: baked mirrors of right counterparts if lane hasn't landed them
os.makedirs(f"{OUT}/velvet",exist_ok=True)
for yi,src in [(5,3),(6,2),(7,1)]:
    s=f"{WS}/cape-spherical-all-dec20/dancers/velvet/cells/pitch-60_{YAW[src]}.png"
    if os.path.exists(s):
        Image.open(s).transpose(Image.FLIP_LEFT_RIGHT).save(f"{OUT}/velvet/pitch-60_{YAW[yi]}.png",compress_level=0)
print("velvet mirrors staged")
