"""Bake approved dance rig (Motorcycle Version 1 / cut-limbs-v7c) into manifest + FLA.
Baked: pieces+hashes, pivots/joints/anchors/ball centres, peg/layer order, scale, canvas, mouth placement.
Runtime: pose angles, bob, mouth label choice. Nothing else may move pieces.
— Muse Cape (bake rig lane)"""
import os, json, hashlib, zipfile, shutil
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); PIECES=os.path.join(HERE,"pieces")
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()
pieces={}
for f in sorted(os.listdir(PIECES)):
    p=os.path.join(PIECES,f); im=Image.open(p)
    pieces[f]={"file":f"pieces/{f}","sha256":sha(p),"size":list(im.size),"mode":im.mode}
manifest={
 "name":"cape-jones-baked-rig","version":"2026-12-25","owner_approved_base":"Motorcycle Version 1 locked dance (2026-12-20) + approved-pieces production shot 2026-12-25",
 "law":"GOLDEN-RIG-METHOD-LAW + BAND-SLICE BAN: drawn/bank clean-alpha pieces only; no partition/square/band-sliced pieces; raw alpha untouched; no crossfade; default eyes all-white no pupils",
 "canvas":[1100,1500],"scale":0.95,"centre_x":550,
 "baked":{"pieces":pieces,
  "joints":{"shoulder_L":[430,445],"shoulder_R":[670,445],"hip_L":[470,740],"hip_R":[615,740]},
  "anchors":{"arm_L":{"ball":[60,222],"upper_anchor":[76,30],"lower_anchor":[60,0]},
             "arm_R":{"ball":[99,222],"upper_anchor":[76,30],"lower_anchor":[99,0]},
             "leg_L":{"ball":[95,314],"upper_anchor":[77,40],"lower_anchor":[95,0]},
             "leg_R":{"ball":[100,314],"upper_anchor":[84,40],"lower_anchor":[100,0]}},
  "limb_pieces":{"arm_L":["Arm_Front_Upper.png","Arm_Front_Lower.png","Arm_Front_Cap.png"],
                 "arm_R":["Arm_Back_Upper.png","Arm_Back_Lower.png","Arm_Back_Cap.png"],
                 "leg_L":["Leg_Front_Upper.png","Leg_Front_Lower.png","Leg_Front_Cap.png"],
                 "leg_R":["Leg_Back_Upper.png","Leg_Back_Lower.png","Leg_Back_Cap.png"]},
  "body_pieces_top_y":{"Cape_Back_Main.png":410,"Pelvis.png":680,"Cape_Collar.png":370,"Torso_Chest.png":400,"Belt_Overlay.png":670,"Neck.png":360,"Head_Front.png":250},
  "neck_scale":1.05,
  "peg_order":["Cape_Back_Main","legs upper/lower/cap","upper arms","Pelvis","Cape_Collar","Torso_Chest","Belt_Overlay","lower arms + elbow caps","Neck","Head_Front","mouth swap"],
  "joint_rule":"lower joint = parent joint + rot(ball-anchor, upper_angle)*scale; cap centred on joint; same rot_vec upper/lower; gap 0 by construction",
  "mouth":{"centre":[550,370],"widths":{"Mouth_Closed_Clean.png":42,"Mouth_Smile_Clean.png":48,"Mouth_Open_Clean.png":26,"Mouth_Teeth_Clean.png":46,"Mouth_Shout_Clean.png":34},
           "skin_cover":{"centre":[550,352],"size":[76,44],"note":"feathered skin tone, no outline (mouth rule 2026-12-20)"}}},
 "runtime":{"pose_angles":"arm_upper/arm_lower/leg_upper/leg_lower degrees per side","bob_px":"whole-rig vertical offset","mouth_label":"one of baked mouth pieces","preset":"Motorcycle Version 1 pose() 24f beat, sway twist, held accent, mouth swap/12f"},
 "regression_gate":"gate_baked_rig.py: hashes, blocklist, banned paths, joint gap 0 across angle sweep, cap coverage, peg order, single-arm torso check",
 "signature":"— Muse Cape (bake rig lane)"}
json.dump(manifest,open(os.path.join(HERE,"baked-rig.json"),"w"),indent=1)
# FLA/XFL rebuild from baked pieces only
fla=os.path.join(HERE,"fla","cape-jones-baked"); shutil.rmtree(os.path.join(HERE,"fla"),ignore_errors=True)
os.makedirs(os.path.join(fla,"LIBRARY","media")); os.makedirs(os.path.join(fla,"META-INF"))
media=""; symbols=""
for f in sorted(pieces):
    shutil.copy(os.path.join(PIECES,f),os.path.join(fla,"LIBRARY","media",f))
    media+=f'<DOMBitmapItem name="media/{f}" href="media/{f}"/>'
    name=f[:-4]; w,h=pieces[f]["size"]
    # registration at baked anchor where limb, else centre
    ax,ay=w//2,h//2
    for side in ("arm_L","arm_R","leg_L","leg_R"):
        if f in manifest["baked"]["limb_pieces"][side]:
            idx=manifest["baked"]["limb_pieces"][side].index(f)
            ax,ay=(manifest["baked"]["anchors"][side]["upper_anchor"] if idx==0 else
                   manifest["baked"]["anchors"][side]["lower_anchor"] if idx==1 else (w//2,h//2))
    sym=(f'<?xml version="1.0" encoding="UTF-8"?>\n<DOMSymbolItem xmlns="http://ns.adobe.com/xfl/2008/" '
         f'name="pieces/{name}" symbolType="graphic"><timeline><DOMTimeline name="pieces/{name}"><layers>'
         f'<DOMLayer name="art"><frames><DOMFrame index="0" duration="1" name="{name}" labelType="name"><elements>'
         f'<DOMBitmapInstance libraryItemName="media/{f}"><matrix><Matrix tx="{-ax}" ty="{-ay}"/></matrix>'
         f'</DOMBitmapInstance></elements></DOMFrame></frames></DOMLayer></layers></DOMTimeline></timeline></DOMSymbolItem>')
    open(os.path.join(fla,"LIBRARY",name+".xml"),"w").write(sym)
    symbols+=f'<Include href="{name}.xml"/>'
dom=(f'<?xml version="1.0" encoding="UTF-8"?>\n<DOMDocument xmlns="http://ns.adobe.com/xfl/2008/" '
     f'width="1100" height="1500" frameRate="24" backgroundColor="#343a48"><media>{media}</media>'
     f'<symbols>{symbols}</symbols><timelines><DOMTimeline name="cape-jones-baked"><layers>'
     f'<DOMLayer name="rig"><frames><DOMFrame index="0" duration="1"/></frames></DOMLayer></layers>'
     f'</DOMTimeline></timelines></DOMDocument>')
open(os.path.join(fla,"DOMDocument.xml"),"w").write(dom)
open(os.path.join(fla,"META-INF","mimetype"),"w").write("application/vnd.adobe.xfl")
with zipfile.ZipFile(os.path.join(HERE,"cape-jones-baked.fla"),"w",zipfile.ZIP_DEFLATED) as z:
    for root,_,files in os.walk(fla):
        for f in files: z.write(os.path.join(root,f),os.path.relpath(os.path.join(root,f),fla))
print("pieces",len(pieces),"fla bytes",os.path.getsize(os.path.join(HERE,"cape-jones-baked.fla")))
