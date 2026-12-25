import sys, os, json, glob, time
sys.path.insert(0, os.path.expanduser("~/workspace/cape-spherical-fla-dec20"))
import numpy as np
from PIL import Image
import extract_fla as E

# speed/memory patches, identical segmentation semantics (same as run_cast2.py):
def seg_dist_fast(shape,p,q):
    H,W=shape
    xx=np.arange(W,dtype=np.float32)[None,:]; yy=np.arange(H,dtype=np.float32)[:,None]
    px,py=p; qx,qy=q; dx,dy=qx-px,qy-py; L2=dx*dx+dy*dy+1e-6
    t=np.clip(((xx-px)*dx+(yy-py)*dy)/L2,0,1)
    return np.hypot(xx-(px+t*dx),yy-(py+t*dy)).astype(np.float32)
E.seg_dist=seg_dist_fast
Image.Image.quantize=lambda self,*a,**k: self  # exact RGBA, no lossy quantize
_orig_save=Image.Image.save
Image.Image.save=lambda self,fp,*a,**k: _orig_save(self,fp)  # no optimize pass

ROOT=E.ROOT
PRIORITY={17:0,19:1,1:2}  # level-front, level-side-right, top-down-front proof cells first
CHARS=["velvet","roxie","sable"]
DEADLINE=time.time()+float(sys.argv[1])*60 if len(sys.argv)>1 else time.time()+1500

def celldir(char):
    return os.path.expanduser(f"~/workspace/cape-spherical-all-dec20/dancers/{char}/cells")

def load_done(char):
    reg=os.path.join(ROOT,char,"fla-registry.json")
    if os.path.exists(reg):
        try: return {c["nn"]:c for c in json.load(open(reg))["cells"]}
        except Exception: return {}
    return {}

def save_reg(char,done):
    cells=[done[k] for k in sorted(done)]
    json.dump({"character":char,"cells_present":len(cells),"cells_expected":40,"parts_per_cell":15,
      "method":"DWPose landmarks + bone-distance anatomical shaped segmentation, clean alpha border0, underlap, pivots, z-order, exact reassembly gate (extract_fla.py; broadcast seg_dist + exact RGBA save, no quantize)",
      "cells":cells},open(os.path.join(ROOT,char,"fla-registry.json"),"w"),indent=1)

done={c:load_done(c) for c in CHARS}
for c in CHARS:
    os.makedirs(os.path.join(ROOT,c,"pieces"),exist_ok=True)
    os.makedirs(os.path.join(ROOT,c,"proof"),exist_ok=True)
    print(c,"cells on disk",len(glob.glob(celldir(c)+"/*.png")),"registered",len(done[c]),flush=True)

while time.time()<DEADLINE:
    progressed=False
    for char in CHARS:
        if time.time()>=DEADLINE: break
        todo=[]
        for f in sorted(glob.glob(celldir(char)+"/*.png")):
            cid=E.cell_id(os.path.basename(f))
            if cid and cid[0] not in done[char]: todo.append((PRIORITY.get(cid[0],10),cid[0],cid,f))
        if not todo: continue
        todo.sort()
        _,nn,(nn2,name,pitch,yaw),f=todo[0]
        t0=time.time()
        try:
            r=E.extract(f,os.path.join(ROOT,char,"pieces"),name)
        except Exception as e:
            r={"cell":name,"status":f"OWED extract error: {e}"}
        r.update({"nn":nn,"pitch":pitch,"yaw":yaw,"source":os.path.basename(f)})
        done[char][nn]=r; save_reg(char,done[char]); progressed=True
        print(char,name,r["status"],r.get("reassembly_diff_px"),
              "pieces",sum(1 for p in r.get("pieces",[]) if "file" in p),
              f"{time.time()-t0:.0f}s registered {len(done[char])}/40 cells-on-disk {len(glob.glob(celldir(char)+'/*.png'))}",flush=True)
    if all(len(done[c])>=40 for c in CHARS): break
    if not progressed:
        print("waiting for cells...",{c:len(glob.glob(celldir(c)+'/*.png')) for c in CHARS},flush=True)
        time.sleep(20)
for c in CHARS:
    print(c,"FINAL registered",len(done[c]),"/40 cells-on-disk",len(glob.glob(celldir(c)+"/*.png")),flush=True)
