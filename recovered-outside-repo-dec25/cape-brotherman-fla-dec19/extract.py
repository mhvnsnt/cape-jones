import numpy as np, json, os
from PIL import Image
from scipy import ndimage
root=os.path.expanduser("~/workspace/cape-brotherman-fla-dec19")
sheet=f"{root}/sheets/media-generation-create-a-professional-2d-anima-0-eab0ecec-850f-41cd-8b7e-9331e1387da1.webp"
im=np.array(Image.open(sheet).convert("RGB")).astype(int)
# white bg mask, flood from border through near-white
near=(im.min(axis=2)>242)
lab,n=ndimage.label(near)
border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
bg=np.isin(lab,list(border))
fg=~bg
# remove pivot dots: small grey circles - greyish mid value surrounded; detect pixels where channels close, 90<val<190, then components small round -> mark for inpaint later
mx=im.max(axis=2); mn=im.min(axis=2)
grey=(mx-mn<25)&(mn>80)&(mn<200)
gl,gn=ndimage.label(grey)
dots=[]
for i in range(1,gn+1):
    ys,xs=np.where(gl==i)
    if 30<len(ys)<900 and (xs.max()-xs.min())<45 and (ys.max()-ys.min())<45:
        dots.append((int(xs.mean()),int(ys.mean()),len(ys)))
print("dots",dots)
# clean fg components
fg2=ndimage.binary_closing(fg,iterations=1)
lab,n=ndimage.label(fg2)
comps=[]
for i in range(1,n+1):
    ys,xs=np.where(lab==i)
    if len(ys)<2000: continue
    comps.append(dict(id=i,area=len(ys),x0=int(xs.min()),x1=int(xs.max()),y0=int(ys.min()),y1=int(ys.max()),cx=float(xs.mean()),cy=float(ys.mean())))
comps.sort(key=lambda c:(c['y0']//300,c['x0']))
for c in comps: print(c)
json.dump({"comps":comps,"dots":dots},open(f"{root}/comps.json","w"),indent=1)
