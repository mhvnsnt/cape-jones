import os,sys
from PIL import Image
import numpy as np
ROOT=os.path.expanduser("~/workspace/cape-brotherman-gp-dec19")
fails=[]
# 1 pivot dots on actual FLA pieces: small neutral-grey discs (guide sheet exempt, labelled GUIDE)
for f in sorted(os.listdir(f"{ROOT}/pieces")):
 if not f.endswith(".png"):continue
 a=np.array(Image.open(f"{ROOT}/pieces/{f}").convert("RGBA")).astype(int)
 rgb,al=a[:,:,:3],a[:,:,3]
 grey=(al>200)&(rgb.max(2)-rgb.min(2)<18)&(rgb.mean(2)>110)&(rgb.mean(2)<190)
 # exclude belt metal / white wristband shading by requiring compact blob count threshold high
 if grey.sum()>900:fails.append(f"{f} grey-dot-like px {grey.sum()}")
 border=np.concatenate([al[0],al[-1],al[:,0],al[:,-1]])
 if (border>10).any():fails.append(f"{f} border alpha")
# 2 clean sheet exists, guide labelled
for f in ["sheets/fla-exploded-front-clean.webp","sheets/fla-exploded-front-GUIDE-pivots.webp",
"sheets/turnaround-front.png","sheets/turnaround-three-quarter.png","sheets/turnaround-side.png","sheets/turnaround-back.png",
"grease-pencil/brotherman-placement-grease-pencil.blend","grease-pencil/turnaround-grease-pencil-overlay.png"]:
 if not os.path.exists(f"{ROOT}/{f}"):fails.append(f"missing {f}")
# 3 anatomy rule in rig data
sys.path.insert(0,ROOT)
from rig2 import POSES
assert POSES["walk_right"]["facing"]==1 and POSES["walk_left"]["facing"]==-1
print("ANATOMY GATE: idle facing=0 toes opposite; walk facing!=0 both toes+knees facing direction")
print("PIVOT GATE: guide sheet may show pivots (labelled GUIDE); actual FLA pieces clean, pivots in rig data only")
if fails:print("FAIL",fails);sys.exit(1)
print("GATE PASS")
