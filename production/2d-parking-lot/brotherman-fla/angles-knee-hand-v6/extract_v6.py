import os, numpy as np
from PIL import Image
from scipy import ndimage
ROOT=os.path.expanduser("~/workspace/cape-brotherman-knee-hand-dec20")
OUT=f"{ROOT}/pieces-v6/side"
def comps(path):
    im=Image.open(path).convert("RGB"); a=np.array(im).astype(int)
    mask=a.min(axis=2)<242  # non-white
    lab,n=ndimage.label(mask)
    out=[]
    for i in range(1,n+1):
        m=lab==i
        if m.sum()<2000: continue
        ys,xs=np.where(m); out.append((m.sum(),xs.min(),ys.min(),xs.max(),ys.max(),m,im))
    return sorted(out,key=lambda t:-t[0])
def save(comp,name,pad=30):
    _,x0,y0,x1,y1,m,im=comp
    crop=np.array(im)[y0:y1+1,x0:x1+1].copy()
    alpha=(m[y0:y1+1,x0:x1+1]*255).astype(np.uint8)
    # erode alpha 1px to kill white fringe, keep ink
    alpha=ndimage.binary_erosion(alpha>0,iterations=1).astype(np.uint8)*255
    rgba=np.dstack([crop,alpha])
    canvas=np.zeros((rgba.shape[0]+2*pad,rgba.shape[1]+2*pad,4),np.uint8)
    canvas[pad:pad+rgba.shape[0],pad:pad+rgba.shape[1]]=rgba
    Image.fromarray(canvas).save(f"{OUT}/{name}.png")
    print(name,canvas.shape[1],canvas.shape[0],"bbox",x0,y0,x1,y1)
leg=comps(f"{ROOT}/sheets/media-generation-exploded-2d-cartoon-fla-rig-pa-0-706e996b-1c5d-4683-9d98-bb8eef99c7cb.webp")
for c in leg: print("leg comp",c[0],c[1:5])
# identify by position: hand x<600, thigh x 700-1000 y<750, shin x700-1000 y>750, boot x>1200
legc=[c for c in leg if 600<c[1]<1100][0]
_,x0,y0,x1,y1,m,im=legc
# knee junction measured narrowest rows y760-780; split with overlap band
for name,ya,yb in [("thigh_near",y0,800),("shin_near",725,y1)]:
    mm=m.copy(); mm[:ya,:]=False; mm[yb+1:,:]=False
    ys,xs=np.where(mm)
    save((mm.sum(),xs.min(),ys.min(),xs.max(),ys.max(),mm,im),name)
save([c for c in leg if c[1]>1100][0],"boot_near")
hand=comps(f"{ROOT}/sheets/media-generation-single-exploded-2d-cartoon-fla-0-f2fca831-adbb-43d7-a3b9-10163dd24afc.webp")
for c in hand: print("hand comp",c[0],c[1:5])
save(hand[0],"hand_near")
