import rtmlib, time
_orig=rtmlib.Wholebody
rtmlib.Wholebody=lambda **k: _orig(to_openpose=False,mode="lightweight",backend="onnxruntime",device="cpu")
import extract_fla
for char in ["brotherman","cape-jones"]:
    t=time.time(); print("START",char,flush=True)
    extract_fla.run_char(char,f"/home/hatch/workspace/cape-spherical-all-dec20/leads/cells/{char}")
    print("DONE",char,round(time.time()-t,1),"s",flush=True)
