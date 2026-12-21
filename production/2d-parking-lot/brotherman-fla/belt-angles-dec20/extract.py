from PIL import Image
import numpy as np, os
from collections import deque
ROOT=os.path.expanduser("~/workspace/cape-brotherman-belt-angles-dec20")
sheet=Image.open(f"{ROOT}/sheets/media-generation-exploded-2d-cartoon-fla-rig-pi-0-161ddad1-2ef0-4aef-a866-4f6cb49c2078.webp").convert("RGB")
a=np.array(sheet).astype(int)
# white bg mask, flood fill from border
white=(a[:,:,0]>242)&(a[:,:,1]>242)&(a[:,:,2]>242)
h,w=white.shape
bg=np.zeros((h,w),bool); dq=deque()
for x in range(w):
 for y in (0,h-1):
  if white[y,x] and not bg[y,x]: bg[y,x]=True; dq.append((y,x))
for y in range(h):
 for x in (0,w-1):
  if white[y,x] and not bg[y,x]: bg[y,x]=True; dq.append((y,x))
while dq:
 y,x=dq.popleft()
 for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
  ny,nx=y+dy,x+dx
  if 0<=ny<h and 0<=nx<w and white[ny,nx] and not bg[ny,nx]:
   bg[ny,nx]=True; dq.append((ny,nx))
alpha=np.where(bg,0,255).astype(np.uint8)
# decontaminate white fringe: erode alpha 1px where near white
from scipy.ndimage import binary_erosion
alpha=np.where(binary_erosion(alpha>0,iterations=1),255,0).astype(np.uint8)
rgba=np.dstack([np.array(sheet),alpha])
# split by x midpoint of gap: torso left half, pelvis right
for name,(x0,x1) in {"torso":(0,w//2),"pelvis":(w//2,w)}.items():
 sub=rgba[:,x0:x1]
 ys,xs=np.where(sub[:,:,3]>0)
 pad=24
 y0,y1=max(0,ys.min()-pad),min(h,ys.max()+pad+1)
 xx0,xx1=max(0,xs.min()-pad),min(x1-x0,xs.max()+pad+1)
 piece=Image.fromarray(sub[y0:y1,xx0:xx1],"RGBA")
 piece.save(f"{ROOT}/pieces/{name}.png")
 print(name,piece.size,"bbox_in_sheet",x0+xx0,y0,x0+xx1,y1,"border_alpha",int(np.array(piece)[:,:,3][[0,-1],:].max()),int(np.array(piece)[:,:,3][:,[0,-1]].max()))
