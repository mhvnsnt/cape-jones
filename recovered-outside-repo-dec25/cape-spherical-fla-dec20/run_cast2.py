import sys, os, json, glob
sys.path.insert(0, os.path.expanduser("~/workspace/cape-spherical-fla-dec20"))
import numpy as np
from PIL import Image
import rtmlib
_origWB=rtmlib.Wholebody
rtmlib.Wholebody=lambda **k: _origWB(to_openpose=False,mode="lightweight",backend="onnxruntime",device="cpu")
import extract_fla as E

# memory/speed patches, identical segmentation semantics:
# broadcast coords instead of full mgrid; skip lossy quantize (exact RGBA, cleaner alpha); no PNG optimize pass
def seg_dist_fast(shape,p,q):
    H,W=shape
    xx=np.arange(W,dtype=np.float32)[None,:]; yy=np.arange(H,dtype=np.float32)[:,None]
    px,py=p; qx,qy=q; dx,dy=qx-px,qy-py; L2=dx*dx+dy*dy+1e-6
    t=np.clip(((xx-px)*dx+(yy-py)*dy)/L2,0,1)
    return np.hypot(xx-(px+t*dx),yy-(py+t*dy)).astype(np.float32)
E.seg_dist=seg_dist_fast
Image.Image.quantize=lambda self,*a,**k: self
_orig_save=Image.Image.save
Image.Image.save=lambda self,fp,*a,**k: _orig_save(self,fp)

_orig_lm=E.landmarks
def landmarks_fast(a):
    # pose on downscaled composite (detector resizes internally anyway), landmarks scaled back exact
    import cv2 as _cv
    H,W=a.shape[:2]; scale=400.0/W
    small=_cv.resize(a,(400,int(H*scale)),interpolation=_cv.INTER_AREA)
    lm=_orig_lm(small)
    if lm is None: return None
    return {n:(p/scale,s) for n,(p,s) in lm.items()}
E.landmarks=landmarks_fast
ROOT=E.ROOT
PRIORITY={17:0,19:1,1:2}  # level-front, level-side-right, top-down-front proof cells first
def run(char):
    celldir=os.path.expanduser(f"~/workspace/cape-spherical-all-dec20/cast2/{char}/cells")
    out=os.path.join(ROOT,char); os.makedirs(out+"/pieces",exist_ok=True); os.makedirs(out+"/proof",exist_ok=True)
    reg_path=out+"/fla-registry.json"; done={}
    if os.path.exists(reg_path):
        try: done={c["nn"]:c for c in json.load(open(reg_path))["cells"]}
        except Exception: done={}
    todo=[]
    for f in sorted(glob.glob(celldir+"/*.png")):
        cid=E.cell_id(os.path.basename(f))
        if cid and cid[0] not in done: todo.append((PRIORITY.get(cid[0],10),cid,f))
    todo.sort(key=lambda t:(t[0],t[1][0]))
    print(char,"cells on disk",len(glob.glob(celldir+'/*.png')),"already registered",len(done),"todo",len(todo),flush=True)
    for _,(nn,name,pitch,yaw),f in todo:
        r=E.extract(f,out+"/pieces",name)
        r.update({"nn":nn,"pitch":pitch,"yaw":yaw,"source":os.path.basename(f)})
        done[nn]=r
        cells=[done[k] for k in sorted(done)]
        json.dump({"character":char,"cells_present":len(cells),"cells_expected":40,"parts_per_cell":15,
          "method":"DWPose landmarks + bone-distance anatomical shaped segmentation, clean alpha border0, underlap, pivots, z-order, exact reassembly gate (extract_fla.py; broadcast seg_dist + exact RGBA save, no quantize, for OOM safety)",
          "cells":cells},open(reg_path,"w"),indent=1)
        print(char,name,r["status"],r.get("reassembly_diff_px"),"pieces",sum(1 for p in r.get("pieces",[]) if "file" in p),flush=True)
    print(char,"DONE registered",len(done),"/40",flush=True)
# round-robin: proof cells for every char first, then remaining cells by nn across chars; rescans disk each pass for newly built cells
import time
chars=sys.argv[1:]
for attempt in range(200):
    progress=False
    # collect todo across chars
    alltodo=[]
    for char in chars:
        celldir=os.path.expanduser(f"~/workspace/cape-spherical-all-dec20/cast2/{char}/cells")
        reg=os.path.join(ROOT,char,"fla-registry.json"); done=set()
        if os.path.exists(reg):
            try: done={c["nn"] for c in json.load(open(reg))["cells"]}
            except Exception: pass
        for f in sorted(glob.glob(celldir+"/*.png")):
            cid=E.cell_id(os.path.basename(f))
            if cid and cid[0] not in done: alltodo.append((PRIORITY.get(cid[0],10),cid[0],char))
    if not alltodo:
        print("ALL REGISTERED",flush=True); break
    alltodo.sort()
    # do one cell: the top priority, via run() limited by env hack -> call extract directly
    _,nn,char=alltodo[0]
    celldir=os.path.expanduser(f"~/workspace/cape-spherical-all-dec20/cast2/{char}/cells")
    out=os.path.join(ROOT,char); os.makedirs(out+"/pieces",exist_ok=True); os.makedirs(out+"/proof",exist_ok=True)
    reg_path=out+"/fla-registry.json"; done={}
    if os.path.exists(reg_path):
        try: done={c["nn"]:c for c in json.load(open(reg_path))["cells"]}
        except Exception: done={}
    for f in sorted(glob.glob(celldir+"/*.png")):
        cid=E.cell_id(os.path.basename(f))
        if cid and cid[0]==nn:
            _,name,pitch,yaw=cid
            r=E.extract(f,out+"/pieces",name); r.update({"nn":nn,"pitch":pitch,"yaw":yaw,"source":os.path.basename(f)})
            done[nn]=r; cells=[done[k] for k in sorted(done)]
            json.dump({"character":char,"cells_present":len(cells),"cells_expected":40,"parts_per_cell":15,
              "method":"DWPose (lightweight; balanced OOM under parallel load) landmarks + bone-distance anatomical shaped segmentation, clean alpha border0, underlap, pivots, z-order, exact reassembly gate (extract_fla.py; broadcast seg_dist + exact RGBA save, no quantize)",
              "cells":cells},open(reg_path,"w"),indent=1)
            print(char,name,r["status"],r.get("reassembly_diff_px"),"pieces",sum(1 for p in r.get("pieces",[]) if "file" in p),"registered",len(done),"/40",flush=True)
            progress=True; break
    if not progress: time.sleep(20)

