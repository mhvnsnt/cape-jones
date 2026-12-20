"""Extract expanded FLA pieces from generated sheet: flood white->alpha,
connected components, row classification. Clean shaped alpha, no crops."""
import os, json
import numpy as np
from PIL import Image
from scipy import ndimage
ROOT=os.path.expanduser("~/workspace/cape-brotherman-gp-v7-dec19")
sheet=[f for f in os.listdir(f"{ROOT}/sheets") if f.endswith(".webp")][0]
im=Image.open(f"{ROOT}/sheets/{sheet}").convert("RGB")
a=np.array(im).astype(int)
white=(a>242).all(axis=2)
lab,n=ndimage.label(~white)
objs=ndimage.find_objects(lab)
comps=[]
for i,sl in enumerate(objs,1):
    area=(lab[sl]==i).sum()
    if area<3000: continue
    comps.append((sl[0].start,sl[1].start,sl,area,i))
comps.sort()
# group rows by y center proximity
rows=[]
for c in comps:
    yc=(c[2][0].start+c[2][0].stop)/2
    for r in rows:
        if abs(r[0]-yc)<120: r[1].append(c); break
    else: rows.append([yc,[c]])
rows.sort(key=lambda r:r[0])
for r in rows: r[1].sort(key=lambda c:c[1])
print([(len(r[1]),round(r[0])) for r in rows])
names=[["head_grin","head_smirk","head_shout","head_grimace","head_laugh2","head_angry"],
["hand_thumbsup","hand_peace","hand_rockon","hand_chop","hand_relaxed","hand_beckon","hand_fistpump","hand_point2"],
["mouth_grin","mouth_smirk","mouth_shout","mouth_grimace","mouth_laugh","mouth_frown"],
["eyes_wide","eyes_angry","eyes_happy","eyes_wink","eyes_halflid","eyes_glance"]]
os.makedirs(f"{ROOT}/pieces/fla",exist_ok=True)
meta={}
for ri,row in enumerate(rows[:4]):
    for ci,(y,x,sl,area,i) in enumerate(row[1]):
        pad=6
        y0=max(0,sl[0].start-pad); y1=min(a.shape[0],sl[0].stop+pad)
        x0=max(0,sl[1].start-pad); x1=min(a.shape[1],sl[1].stop+pad)
        crop=a[y0:y1,x0:x1].copy()
        mask=(lab[y0:y1,x0:x1]==i)
        # dilate mask 2px to keep ink AA, alpha from whiteness inside
        mask=ndimage.binary_dilation(mask,iterations=2)
        alpha=np.where(mask,255,0).astype(np.uint8)
        # soften: white pixels inside mask -> transparent unless enclosed detail (teeth/eyes white kept via component? teeth are holes)
        out=np.dstack([crop.astype(np.uint8),alpha])
        img=Image.fromarray(out,"RGBA")
        name=names[ri][ci]
        img.save(f"{ROOT}/pieces/fla/{name}.png")
        meta[name]={"size":img.size,"area":int(area)}
        print(name,img.size)
json.dump(meta,open(f"{ROOT}/pieces/fla/meta.json","w"),indent=1)

# heads row touches: split head_grin strip into 6 by ink-column valleys
strip=Image.open(f"{ROOT}/pieces/fla/head_grin.png").convert("RGBA")
arr=np.array(strip); col=(arr[:,:,3]>0).sum(axis=0)
# expected centers approx every 189px; find min col in windows
bounds=[0]
for k in range(1,6):
    c=int(k*strip.width/6); w=col[max(0,c-40):c+40]
    bounds.append(max(0,c-40)+int(np.argmin(w)))
bounds.append(strip.width)
for k,name in enumerate(names[0]):
    part=strip.crop((bounds[k],0,bounds[k+1],strip.height))
    bb=part.getchannel("A").getbbox(); part=part.crop(bb)
    part.save(f"{ROOT}/pieces/fla/{name}.png"); print("split",name,part.size)
