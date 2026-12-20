from PIL import Image,ImageDraw,ImageFilter
import numpy as np, os
from scipy import ndimage
plate=Image.open('/home/hatch/workspace/pantera-crop-fix-20261220/plate-scene.png').convert('RGB')
os.makedirs('/home/hatch/workspace/pantera-crop-fix-20261220/out',exist_ok=True)
cells=[(0,30),(360,30),(720,30),(0,540),(360,540),(720,540)]
centers=[125,325,525,735,940,1145]
feet=655; target_h=405
def extract(im,cx,ry):
 cell=im.crop((cx+4,ry+62,cx+356,ry+(475 if ry<100 else 462))).convert('RGB')
 a=np.asarray(cell).astype(int)
 # bg candidates: near the two flat colors
 d1=np.abs(a-np.array([22,25,34])).sum(axis=2)
 d2=np.abs(a-np.array([42,48,62])).sum(axis=2)
 bgcand=(d1<36)|(d2<36)
 lab,n=ndimage.label(bgcand)
 border=set(np.unique(np.concatenate([lab[0,:],lab[-1,:],lab[:,0],lab[:,-1]])))-{0}
 bg=np.isin(lab,list(border))
 alpha=np.where(bg,0,255).astype('uint8')
 # feather 1px
 alpha=np.asarray(Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(0.7)))
 out=np.dstack([np.asarray(cell),alpha])
 img=Image.fromarray(out,'RGBA')
 bbox=img.getbbox()
 return img.crop(bbox) if bbox else img
frames=list(range(21,49))
seq=frames*2
for oi,fi in enumerate(seq):
 im=Image.open(f'/home/hatch/workspace/pantera-crop-fix-20261220/src/f{fi:03d}.png')
 canvas=plate.copy()
 d=ImageDraw.Draw(canvas,'RGBA')
 for (cx,ry),cen in zip(cells,centers):
  fig=extract(im,cx,ry)
  scale=target_h/fig.height
  fig=fig.resize((max(1,int(fig.width*scale)),target_h),Image.LANCZOS)
  x=int(cen-fig.width/2); y=feet-target_h
  d.ellipse([cen-70,feet-12,cen+70,feet+14],fill=(0,0,20,90))
  canvas.paste(fig,(x,y),fig)
 canvas.save(f'/home/hatch/workspace/pantera-crop-fix-20261220/out/o{oi:03d}.png')
 if oi==10: canvas.save('/home/hatch/workspace/pantera-crop-fix-20261220/check-frame.png')
print('frames',len(seq))
