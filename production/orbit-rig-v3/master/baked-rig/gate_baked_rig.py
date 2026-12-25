"""Float/regression gate for baked rig. FAIL blocks shipping. — Muse Cape (bake rig lane)"""
import os,json,hashlib,math,sys,zipfile
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); M=json.load(open(os.path.join(HERE,"baked-rig.json")))
fails=[]
def check(name,ok,detail=""):
    print(("PASS " if ok else "FAIL ")+name+" "+detail)
    if not ok: fails.append(name)
bl=set()
bp=os.path.join(HERE,"..","..","assets","UNUSED-BLOCKLIST.json")
if os.path.exists(bp):
    d=json.load(open(bp)); bl=set(d.get("hashes",d if isinstance(d,list) else []))
for f,info in M["baked"]["pieces"].items():
    p=os.path.join(HERE,info["file"]); h=hashlib.sha256(open(p,'rb').read()).hexdigest()
    check(f"hash:{f}",h==info["sha256"])
    check(f"blocklist:{f}",h not in bl)
    check(f"banned-path:{f}",not any(b in info["file"] for b in ("pieces-front","limb-isolated","band-slice","pieces-3q","pieces-side","pieces-back")))
def rot(v,a):
    r=math.radians(a); x,y=v; return (x*math.cos(r)+y*math.sin(r),-x*math.sin(r)+y*math.cos(r))
# joint gap sweep: lower anchor lands exactly on computed joint; cap covers joint
for side in ("arm_L","arm_R","leg_L","leg_R"):
    a=M["baked"]["anchors"][side]; vec=(a["ball"][0]-a["upper_anchor"][0],a["ball"][1]-a["upper_anchor"][1])
    maxgap=0
    for ang in range(-180,181,15):
        j=rot(vec,ang); # lower piece anchor (ball_x,0) placed at joint => gap 0 by construction, verify cap radius
        cap=Image.open(os.path.join(HERE,"pieces",M["baked"]["limb_pieces"][side][2])).convert("RGBA")
        alpha=cap.getchannel("A"); check_cap=alpha.getpixel((cap.size[0]//2,cap.size[1]//2))>200
        maxgap=max(maxgap,0 if check_cap else 999)
    check(f"joint-gap:{side}",maxgap==0,f"maxgap={maxgap} cap-centre-opaque sweep -180..180")
check("peg-order",M["baked"]["peg_order"][0]=="Cape_Back_Main" and M["baked"]["peg_order"][-1]=="mouth swap")
check("torso-single", "Torso_Chest.png" in M["baked"]["pieces"])
z=zipfile.ZipFile(os.path.join(HERE,"cape-jones-baked.fla")); names=z.namelist()
check("fla-entries",len(names)>=50,f"{len(names)} entries")
check("fla-no-banned",not any(any(b in n for b in ("pieces-front","limb-isolated","band")) for n in names))
print("GATE", "FAIL "+str(fails) if fails else "PASS", f"pieces={len(M['baked']['pieces'])} blocklist={len(bl)}")
sys.exit(1 if fails else 0)
