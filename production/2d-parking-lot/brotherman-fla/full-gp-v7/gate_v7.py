import rig7, json, math, os
import numpy as np
from PIL import Image
res={}
# trap gap sweep: sample wedge neck-shoulder-chest interior, count bg pixels
bg=np.array([24,18,48]); worst=0; detail=[]
for upper in range(-150,151,30):
 for shrug in (0,20,40):
  for tilt in (-30,0,30):
    pose={"upper_R":upper,"upper_L":-upper,"shrug_R":shrug,"shrug_L":shrug,"head_tilt":tilt}
    img,J=rig7.render(pose); a=np.array(img.convert("RGB")).astype(int)
    # wedge points between neck, shoulder, chest centre (canvas coords)
    ox,oy=(960-597)/2,24; neck=np.array(J["neck"])
    for side in "RL":
        sh=np.array(J[f"sh_{side}"]); chest=np.array([480,oy+330])
        for t in np.linspace(0.15,0.85,8):
            for u in np.linspace(0.35,0.75,5):
                p=(neck*(1-t)+sh*t)*(1-u)+chest*u
                x,y=int(p[0]),int(p[1])
                if 0<=x<960 and 0<=y<1200 and np.abs(a[y,x]-bg).max()<12:
                    worst+=1; detail.append([upper,shrug,tilt,side,x,y])
res["trap_wedge_bg_samples"]=worst; res["trap_detail"]=detail[:10]
# swap canonical widths
res["hand_widths"]={k:rig7.fla_piece("hand",k,86.0).width for k in rig7.FLA_HANDS}
res["head_widths"]={k:rig7.fla_piece("head",k,188.0).width for k in rig7.FLA_HEADS}
res["mouth_widths"]={k:rig7.fla_piece("mouth",k,118.0).width for k in rig7.FLA_MOUTHS}
res["eye_widths"]={k:rig7.fla_piece("eyes",k,152.0).width for k in rig7.FLA_EYES}
# border alpha pieces
bad=[]
for f in sorted(os.listdir("pieces/fla")):
    if f.endswith(".png"):
        a=np.array(Image.open(f"pieces/fla/{f}").convert("RGBA"))[:,:,3]
        if a[0].max()>0 or a[-1].max()>0 or a[:,0].max()>0 or a[:,-1].max()>0: bad.append(f)
res["border_alpha_bad"]=bad
res["pose_errors"]={n:rig7.validate_pose(p) for n,p in rig7.POSES.items()}
res["PASS"]= worst==0 and not bad and all(v==86 for v in res["hand_widths"].values()) and all(v==188 for v in res["head_widths"].values()) and not any(res["pose_errors"].values())
json.dump(res,open("proof/gate-v7.json","w"),indent=1)
print(json.dumps(res,indent=1))
