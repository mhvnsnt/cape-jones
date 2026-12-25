import os, glob, json, time
from multiprocessing import Pool
E=None
def init():
    global E
    import rtmlib
    _o=rtmlib.Wholebody
    rtmlib.Wholebody=lambda **k: _o(to_openpose=False,mode="lightweight",backend="onnxruntime",device="cpu")
    import extract_fla; E=extract_fla
def work(args):
    char,f=args
    cid=E.cell_id(os.path.basename(f))
    if not cid: return None
    nn,name,pitch,yaw=cid
    out=os.path.join(E.ROOT,char)
    for attempt in range(6):
        try:
            r=E.extract(f,out+"/pieces",name); break
        except OSError as e:
            print(char,name,"RETRY",attempt,e,flush=True); time.sleep(20)
    else: raise
    r.update({"nn":nn,"pitch":pitch,"yaw":yaw,"source":os.path.basename(f)})
    print(char,name,r["status"],r.get("reassembly_diff_px"),flush=True)
    return r
if __name__=="__main__":
    for char in ["brotherman","cape-jones"]:
        t=time.time(); print("START",char,flush=True)
        out=os.path.expanduser(f"~/workspace/cape-spherical-fla-dec20/{char}")
        os.makedirs(out+"/pieces",exist_ok=True); os.makedirs(out+"/proof",exist_ok=True)
        files=sorted(f for f in glob.glob(f"/home/hatch/workspace/cape-spherical-all-dec20/leads/cells/{char}/*.png") if ".tmp" not in f)
        with Pool(3,initializer=init) as p:
            results=[r for r in p.map(work,[(char,f) for f in files]) if r]
        results.sort(key=lambda r:r["nn"])
        json.dump({"character":char,"cells_present":len(results),"cells_expected":40,
          "parts_per_cell":15,"method":"DWPose landmarks (lightweight) + bone-distance anatomical shaped segmentation, clean alpha border0, underlap, pivots, z-order, exact reassembly gate",
          "cells":results},open(out+"/fla-registry.json","w"),indent=1)
        print("DONE",char,len(results),round(time.time()-t,1),"s",flush=True)
