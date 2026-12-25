import os,glob,sys
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
WS=os.path.expanduser("~/workspace"); OUT=f"{WS}/cape-spherical-40-dec20/staging"
YAW=["front","3q-front-right","side-right","3q-back-right","back","3q-back-left","side-left","3q-front-left"]
def cutout_white(im):
    a=np.asarray(im.convert("RGB")).astype(int)
    near=((a.min(2)>230)&((a.max(2)-a.min(2))<30))
    # background = near-white connected to border (label at half res for speed)
    small=near[::2,::2]
    lab,n=ndimage.label(small)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    bg_small=np.isin(lab,list(border))
    bg=np.repeat(np.repeat(bg_small,2,0),2,1)[:near.shape[0],:near.shape[1]]
    alpha=np.where(bg,0,255).astype(np.uint8)
    # keep largest alpha component (kills neighbour bleed slivers)
    lab2,n2=ndimage.label((alpha>0)[::2,::2])
    if n2>1:
        sizes=ndimage.sum((alpha>0)[::2,::2],lab2,range(1,n2+1))
        keep=1+int(np.argmax(sizes))
        m=np.repeat(np.repeat(lab2==keep,2,0),2,1)[:alpha.shape[0],:alpha.shape[1]]
        alpha=np.where(m,alpha,0).astype(np.uint8)
    return Image.fromarray(np.dstack([a.astype(np.uint8),alpha]),"RGBA")
def normalize(im):
    bb=im.getchannel("A").getbbox(); crop=im.crop(bb)
    s=min(1400/crop.height,960/crop.width); nw,nh=max(1,round(crop.width*s)),max(1,round(crop.height*s))
    crop=crop.resize((nw,nh),Image.BILINEAR); canvas=Image.new("RGBA",(1000,1500),(0,0,0,0))
    canvas.alpha_composite(crop,((1000-nw)//2,1460-nh)); return canvas
SHEETS={"brotherman":"a144cf9c","cape-jones":"a3ddf5ae"}
for char in sys.argv[1:]:
    sheet=Image.open(glob.glob(f"{WS}/cape-spherical-all-dec20/leads/sheets/*{SHEETS[char]}*.webp")[0]).convert("RGB")
    cw,ch=sheet.width//5,sheet.height//4
    for row,pitch in enumerate([60,30,-30,-60]):
        pname={60:"p60-topdown",30:"p30-high",-30:"m30-low",-60:"m60-bottomup"}[pitch]
        cells={}
        for yi in range(5):
            cells[yi]=normalize(cutout_white(sheet.crop((yi*cw+2,row*ch+2,(yi+1)*cw-2,(row+1)*ch-2))))
        for yi,src in [(5,3),(6,2),(7,1)]: cells[yi]=cells[src].transpose(Image.FLIP_LEFT_RIGHT)
        for yi in range(8): cells[yi].save(f"{OUT}/{char}/{pname}__yaw{yi*45:03d}-{YAW[yi]}.png",compress_level=6)
        print(char,pname,flush=True)
