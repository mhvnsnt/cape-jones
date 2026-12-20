import sys,json,os
sys.path.insert(0,os.path.expanduser("~/workspace/cape-brotherman-gp-v6-dec19"))
import numpy as np, rig6
from rig6 import POSES, render, validate_pose, swap_hand_image, HAND_VIEW, TARGET_HAND_W
checks={}
# pose suite + joint limits + authored hand views
checks["pose_errors"]={n:validate_pose(p) for n,p in POSES.items()}
checks["joint_limits_and_views"]=all(not e for e in checks["pose_errors"].values())
checks["bad_pose_rejected"]=len(validate_pose({"upper_R":999,"hand_R":"open","hand_view_R":"back"}))>=2
# hand scale locked canonical
w={f"{k}_{s}":swap_hand_image(k,s)[0].width for k in ["fist","open","grab"] for s in "RL"}
checks["hand_widths"]=w; checks["hand_scale_locked"]=all(abs(v-TARGET_HAND_W)<=1 for v in w.values())
checks["hand_views"]=HAND_VIEW
# trap + armpit zero-gap sweep: bg samples in neck-shoulder wedge
def wedge_bg(pose):
 im,J=render(pose); a=np.array(im.convert("RGB"))
 bg=np.all(np.abs(a.astype(int)-np.array([24,18,48]))<12,axis=2); total=0
 for side,sgn in [("R",-1),("L",1)]:
  sh=np.array(J[f"sh_{side}"]); neck=np.array(J["neck"])
  pts=[neck+np.array([sgn*52,13]),sh,neck+np.array([sgn*66,47])]
  cen=sum(pts)/3
  for t in np.linspace(.2,.8,9):
   for u in np.linspace(.15,.7,8):
    p=cen+((pts[0]+(pts[1]-pts[0])*t)-cen)*u; x,y=int(p[0]),int(p[1])
    if bg[y,x]: total+=1
 return total
sweep={}
for ang in range(0,151,30):
 sweep[f"arm{ang}"]=wedge_bg({"upper_R":ang,"upper_L":-ang,"fore_R":10,"fore_L":-10})
sweep["shrug"]=wedge_bg(POSES["shrug_tilt"]); sweep["tilt"]=wedge_bg(POSES["head_turn"])
checks["trapezius_sweep_bg"]=sweep; checks["trapezius_zero_gap"]=max(sweep.values())<=2
# face life renders
for v in rig6.VISEMES: render({"viseme":v})
render({"blink":1.0}); render({"blink":0.5,"viseme":"A"})
checks["face_life"]=True
checks["pass"]=all(v for v in checks.values() if isinstance(v,bool))
json.dump(checks,open(os.path.expanduser("~/workspace/cape-brotherman-gp-v6-dec19/proof/gate-v6.json"),"w"),indent=1)
print(json.dumps(checks,indent=1))
