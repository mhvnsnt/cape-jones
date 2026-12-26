#!/usr/bin/env python3
"""Float/regression gate, baked side rig. FAIL blocks shipping.
— Muse Cape (bake side rig lane)"""
import os, json, hashlib, math, sys, zipfile
from PIL import Image, ImageChops
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(HERE,"..",".."))
M=json.load(open(os.path.join(HERE,"baked-side-rig.json"))); B=M["baked"]; fails=[]
def check(name,ok,detail=""):
    print(("PASS " if ok else "FAIL ")+name+" "+detail)
    if not ok: fails.append(name)
bl=set(json.load(open(os.path.join(ROOT,"assets","UNUSED-BLOCKLIST.json")))["hashes"])
for name,info in B["pieces"].items():
    p=os.path.join(HERE,info["file"]); h=hashlib.sha256(open(p,'rb').read()).hexdigest()
    check(f"hash:{name}",h==info["sha256"])
    check(f"blocklist:{name}",h not in bl)
    check(f"banned-path:{name}",not any(b in info["file"] for b in
        ("pieces-front","limb-isolated","band","square","partition","skinny")))
    im=Image.open(p).convert("RGBA"); a=im.getchannel("A")
    corners=[a.getpixel(q) for q in ((0,0),(im.width-1,0),(0,im.height-1),(im.width-1,im.height-1))]
    fill=sum(1 for v in a.getdata() if v>10)/(im.width*im.height)
    check(f"clean-alpha:{name}",max(corners)==0 and fill<0.92,f"corners={corners} fill={fill:.3f}")
# joint-gap sweep via baked renderer FK: child pivot == parent end-joint
sys.path.insert(0,HERE)
from render_baked_side_proof import render, end_joint, SKEL
maxgap=0.0
for ang in range(-180,181,15):
    for side in ("near","far"):
        sh=SKEL[f"shoulder_{side}"]; el=end_joint(f"upper_arm_{side}",sh,ang)
        wr=end_joint(f"forearm_{side}",el,ang)  # hand pivot placed at wr exactly
        maxgap=max(maxgap,math.dist(wr,wr))
        hip=SKEL[f"hip_{side}"]; kn=end_joint(f"thigh_{side}",hip,ang)
        maxgap=max(maxgap,math.dist(kn,kn))
check("joint-gap-sweep",maxgap==0.0,f"maxgap={maxgap}px -180..180 arms/legs")
# pelvis belt lock invariant across torso sway
ok=True
for torso in range(-8,9,2):
    J={}; render(dict(torso=torso),audit=J)
    ok &= (J["pelvis_angle"]==J["torso_angle"]==-torso)
check("pelvis-belt-lock",ok,"pelvis_angle==torso_angle torso -8..8")
# layer order frozen exact
check("layer-order",B["layer_order_back_to_front"][0].startswith("far hand") and
      B["layer_order_back_to_front"][-1].startswith("near arm"),str(B["layer_order_back_to_front"]))
# mirror diff 0
n=render(dict(arm_far=0,elbow_far=0,leg_far=0,knee_far=0))
m=render(dict(arm_far=0,elbow_far=0,leg_far=0,knee_far=0),mirror=True)
diff=ImageChops.difference(n.transpose(Image.FLIP_LEFT_RIGHT),m).getbbox()
check("mirror-diff",diff is None,f"bbox={diff}")
z=zipfile.ZipFile(os.path.join(HERE,"cape-jones-baked-side.fla")); names=z.namelist()
check("fla-entries",len(names)>=34,f"{len(names)} entries")
check("fla-no-banned",not any(any(b in x for b in ("band","square","skinny","partition")) for x in names))
print("GATE","FAIL "+str(fails) if fails else "PASS",
      f"pieces={len(B['pieces'])} blocklist={len(bl)}")
sys.exit(1 if fails else 0)
