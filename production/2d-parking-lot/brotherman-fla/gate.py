import math, os
from PIL import Image
import rig3
ROOT = rig3.ROOT
fails = []
# 1. Landmark error: rest skeleton vs GP landmarks (canvas transform)
img, J, ep = rig3.render({})
maxerr = 0
for k, v in rig3.LM.items():
    t = rig3.T(v); e = math.hypot(J[k][0]-t[0], J[k][1]-t[1]); maxerr = max(maxerr, e)
    print(f"landmark {k}: err {e:.2f}px")
if maxerr > 1.0: fails.append(f"landmark max err {maxerr:.2f}px > 1")
# 2. Piece distal endpoints vs target joints (solved segment alignment)
seg_target = {"upper_arm_R":"el_R","upper_arm_L":"el_L","forearm_R":"wr_R","forearm_L":"wr_L",
 "thigh_R":"knee_R","thigh_L":"knee_L","shin_R":"ank_R","shin_L":"ank_L",
 "boot_R":"toe_R","boot_L":"toe_L"}
maxep = 0
for name, jk in seg_target.items():
    e = math.hypot(ep[name][0]-J[jk][0], ep[name][1]-J[jk][1]); maxep = max(maxep, e)
    print(f"endpoint {name}->{jk}: err {e:.2f}px scale {rig3.SCALE[name]:.3f}")
if maxep > 2.0: fails.append(f"endpoint max err {maxep:.2f}px > 2")
# 3. Clean alpha: zero opaque border px on every piece (no square crops/windows)
for f in sorted(os.listdir(f"{ROOT}/pieces")):
    im = Image.open(f"{ROOT}/pieces/{f}").convert("RGBA"); a = im.getchannel("A")
    w, h = im.size
    border = max(max(a.crop((0,0,w,1)).getdata()), max(a.crop((0,h-1,w,h)).getdata()),
                 max(a.crop((0,0,1,h)).getdata()), max(a.crop((w-1,0,w,h)).getdata()))
    print(f"piece {f}: border alpha max {border}")
    if border > 0: fails.append(f"{f} border alpha {border}")
# 4. Anatomy: idle toes opposite; walk knees+feet same direction
_, Ji, _ = rig3.render({})
if not (Ji["toe_R"][0] < Ji["ank_R"][0] and Ji["toe_L"][0] > Ji["ank_L"][0]):
    fails.append("idle toes not opposite")
for name in ("walk_right", "walk_left"):
    _, Jw, _ = rig3.render(rig3.POSES[name]); sgn = rig3.POSES[name]["facing"]
    for side in "RL":
        if (Jw[f"toe_{side}"][0]-Jw[f"ank_{side}"][0])*sgn <= 0:
            fails.append(f"{name} toe_{side} not facing direction")
    print(f"{name}: toes both facing {sgn:+d}, knee swing R {rig3.POSES[name]['thigh_R']} L {rig3.POSES[name]['thigh_L']}")
print("GATE", "FAIL: " + "; ".join(fails) if fails else
      f"PASS landmark_max_err={maxerr:.2f}px endpoint_max_err={maxep:.2f}px border=0 anatomy=ok")
raise SystemExit(1 if fails else 0)
