"""Pink lip fix Dec22: targeted-12 minus owner-kept #84/#93.
Outer-lip pixels only: 50% blend toward tan skin (233,171,130).
Rose anchor ~(217,105,110) -> pale tan-pink ~(225,138,120).
Per-pixel blend preserves shading/gradient (not flat fill).
Tongue/gums: strict-pink interior components not touching alpha edge
are protected (r-growl tongue) + 2px dilation. Teeth/interior untouched.
Alpha untouched. Originals archived superseded-do-not-use/rose-lip-originals/.
"""
from PIL import Image
import numpy as np, os, json, shutil
from collections import deque
B=os.path.expanduser("~/workspace/cape-jones-rig")
FIX=[(33,"bite-lip"),(34,"chew"),(47,"pout"),(48,"puff-cheeks"),(55,"stern-soft"),
     (59,"talk-1"),(85,"viseme-oo-wide"),(86,"viseme-r-growl"),(92,"viseme-w-pucker"),
     (94,"whisper-small")]
KEEP=[(84,"viseme-oo-small"),(93,"viseme-w-small")]  # owner: exact current color
TAN=np.array([233,171,130],float); FRAC=0.5

def comps(mask):
    seen=np.zeros_like(mask); out=[]
    ys,xs=np.where(mask)
    for y,x in zip(ys,xs):
        if seen[y,x]: continue
        q=deque([(y,x)]); seen[y,x]=1; pts=[]
        while q:
            cy,cx=q.popleft(); pts.append((cy,cx))
            for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
                ny,nx=cy+dy,cx+dx
                if 0<=ny<mask.shape[0] and 0<=nx<mask.shape[1] and mask[ny,nx] and not seen[ny,nx]:
                    seen[ny,nx]=1; q.append((ny,nx))
        out.append(pts)
    return out

def lip_mask(im):
    a=im[:,:,3]>200; r,g,b=[im[:,:,i].astype(int) for i in range(3)]
    core=a&(r>175)&(g>50)&(g<160)&(b>50)&(b<175)&(r-g>45)
    edge=np.zeros_like(a)
    edge[1:,:]|=a[1:,:]&~a[:-1,:]; edge[:-1,:]|=a[:-1,:]&~a[1:,:]
    edge[:,1:]|=a[:,1:]&~a[:,:-1]; edge[:,:-1]|=a[:,:-1]&~a[:,1:]
    e=edge.copy()
    for _ in range(2):
        d=e.copy(); d[1:,:]|=e[:-1,:]; d[:-1,:]|=e[1:,:]; d[:,1:]|=e[:,:-1]; d[:,:-1]|=e[:,1:]; e=d
    protect=np.zeros_like(a)
    for pts in comps(core):
        touch=sum(1 for cy,cx in pts if e[cy,cx])/len(pts)
        if len(pts)>80 and touch<0.05:
            for cy,cx in pts: protect[cy,cx]=True
    for _ in range(2):
        d=protect.copy(); d[1:,:]|=protect[:-1,:]; d[:-1,:]|=protect[1:,:]
        d[:,1:]|=protect[:,:-1]; d[:,:-1]|=protect[:,1:]; protect=d
    pink=a&(r>150)&(g>40)&(g<175)&(b>40)&(b<190)&(r-g>38)&(r-b>25)
    return pink&~protect, protect

if __name__=="__main__":
    arch=f"{B}/assets/superseded-do-not-use/rose-lip-originals"; os.makedirs(arch,exist_ok=True)
    report={}
    for idx,lab in FIX:
        p=f"{B}/assets/banks/mouths-{lab}.png"
        if not os.path.exists(f"{arch}/mouths-{lab}.png"): shutil.copyfile(p,f"{arch}/mouths-{lab}.png")
        im=np.asarray(Image.open(p).convert("RGBA"))
        mask,prot=lip_mask(im.astype(int))
        before=im[mask][:,:3].mean(axis=0)
        out=im.copy().astype(float)
        out[mask,:3]=out[mask,:3]*(1-FRAC)+TAN*FRAC
        out=np.clip(np.round(out),0,255).astype(np.uint8)
        assert (out[:,:,3]==im[:,:,3]).all()
        changed=int((np.abs(out.astype(int)-im.astype(int)).sum(axis=2)>0).sum())
        Image.fromarray(out).save(p)
        after=out[mask][:,:3].mean(axis=0)
        report[lab]={"index":idx,"lip_px_recolored":int(mask.sum()),"protected_px":int(prot.sum()),
                     "changed_px":changed,"lip_mean_before":before.round(1).tolist(),
                     "lip_mean_after":after.round(1).tolist()}
        print(idx,lab,report[lab])
    for idx,lab in KEEP: report[lab]={"index":idx,"kept_exact_owner":True}
    json.dump({"blend":"50% outer-lip toward tan (233,171,130); anchor 217,105,110 -> 225,138,120",
               "pieces":report},open(f"{B}/verdict/lip-fix-dec22.json","w"),indent=1)
    # provenance in bank.json
    bank=json.load(open(f"{B}/assets/banks/bank.json"))
    for idx,lab in FIX:
        e=bank["mouths"][lab]
        if "lip-fix Dec22" not in e.get("provenance",""):
            e["provenance"]+="; lip-fix Dec22: outer-lip 50% blend to tan-pale-pink, tongue/gums preserved"
    json.dump(bank,open(f"{B}/assets/banks/bank.json","w"),indent=1)
