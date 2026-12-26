#!/usr/bin/env python3
"""Bake side rig (owner-approved placements through cape/head layer lane,
main 02d294c0) industry standard, like front baked rig ff80a94.
BAKED/frozen hash-locked: 16 pieces byte-identical, target heights/scales,
pivot+end fractions, skeleton joints, layer/peg order, pelvis belt lock,
cape placement, wrist flush offsets, mirror rule, canvas.
RUNTIME free: pose angles, bob, cape lag, hand swap choice, mouth label
slot, timing preset. Nothing runtime may move a pivot/layer/scale.
— Muse Cape (bake side rig lane)"""
import os, json, hashlib, zipfile, shutil
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(HERE,"..",".."))
SRC=os.path.join(ROOT,"assets","side-rig-aligned"); PIECES=os.path.join(HERE,"pieces")
side=json.load(open(os.path.join(SRC,"side-rig.json")))
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()
os.makedirs(PIECES,exist_ok=True); pieces={}
for name,spec in side["spec"].items():
    src=os.path.join(SRC,"pieces",name+".png"); dst=os.path.join(PIECES,name+".png")
    shutil.copyfile(src,dst)  # byte-identical, raw alpha untouched
    assert sha(src)==sha(dst)==side["pieces"][name]["sha256"], name
    im=Image.open(dst)
    pieces[name]={"file":f"pieces/{name}.png","sha256":sha(dst),"size":list(im.size),
      "target_height":spec["target_height"],"pivot_fraction":spec["pivot_fraction"],
      "end_fraction":spec["end_fraction"],
      "registration_px":[round(spec["pivot_fraction"][0]*im.width,2),round(spec["pivot_fraction"][1]*im.height,2)]}
manifest={
 "name":"cape-jones-baked-side-rig","version":"2026-12-25",
 "owner_base":"side rig owner-directed fixes through cape/head layer main 02d294c0; owner: bake what needs baking, don't bake what shouldn't",
 "law":"GOLDEN-RIG-METHOD-LAW + BAND-SLICE/SQUARE BAN: drawn/bank clean-alpha pieces only; no partition/square/band; raw alpha untouched; no crossfade; default all-white eye no pupils; alternate unused skinny forearm NOT in rig",
 "canvas":side["canvas"],
 "baked":{
  "pieces":pieces,
  "skeleton_joints":side["skeleton"],
  "layer_order_back_to_front":side["layering"],
  "render_steps":["arm_far(hand_far FIRST farthest,upper_arm_far,forearm_far)",
    "leg_far(hip_far,thigh_far,shin_boot_far)",
    "pelvis_belt_locked","leg_near(hip_near,thigh_near,shin_boot_near)",
    "head(behind cape)","cape(behind torso,cape_top 422,274.5)",
    "torso","arm_near(upper_arm_near,hand_near behind forearm,forearm_near)"],
  "joint_rule":"child pivot placed at parent end-joint exactly (measured joint-center FK); gap 0 by construction, gate-swept",
  "pelvis_belt_lock":side["pelvis_belt_lock"],
  "belt_measure":side["belt_measure"],
  "pelvis_pivot":side["pelvis_pivot"],
  "leg_hip_alignment":side["leg_hip_alignment"],
  "head_eye":side["head_eye"],
  "hand_placements":{"hand_far":"puppet library #5 hand-fist-pump exact bytes, farthest layer, base-rotated 180, target_h 93, pivot (0.599,0.8855), wrist flush gap 0",
                     "hand_near":"target_h 99 (+10% owner), pivot (0.23,0.05), behind forearm layer, wrist flush"},
  "cape":{"cape_top":side["skeleton"]["cape_top"],"base_angle_deg":-2,
          "layer":"behind torso, in front of head; far limbs behind cape"},
  "mirror_rule":"exact horizontal flip of rendered canvas; pivots mirror x'=800-x; mirror diff 0",
  "alternates_excluded":side["alternates"]},
 "runtime":{
  "pose_angles_deg":["arm_near","elbow_near","arm_far","elbow_far","leg_near","knee_near","leg_far","knee_far","head","torso","cape_lag"],
  "bob_px":"whole-rig vertical offset",
  "hand_swap":"swap hand piece art at baked wrist pivot/scale/layer (far base-rot 180, near behind forearm); pivot/scale/layer never change",
  "mouth_label":"runtime mouth/expression label slot; head piece currently carries eye+mouth, per-angle mouth/eye swap art still owed — not claimed baked",
  "timing":"ones/twos/threes exposure + cycle preset (walk 72f proof); exact drawn frames, no crossfade"},
 "regression_gate":"gate_baked_side_rig.py: hashes, blocklist, banned paths, clean alpha, joint-gap sweep, belt-lock invariant, layer order, mirror diff, FLA entries",
 "signature":"— Muse Cape (bake side rig lane)"}
json.dump(manifest,open(os.path.join(HERE,"baked-side-rig.json"),"w"),indent=1)
# FLA/XFL: symbols registration at baked pivot (source px), baked pieces only
fla=os.path.join(HERE,"fla","cape-jones-baked-side"); shutil.rmtree(os.path.join(HERE,"fla"),ignore_errors=True)
os.makedirs(os.path.join(fla,"LIBRARY","media")); os.makedirs(os.path.join(fla,"META-INF"))
media=""; symbols=""
for name in sorted(pieces):
    f=name+".png"; shutil.copy(os.path.join(PIECES,f),os.path.join(fla,"LIBRARY","media",f))
    media+=f'<DOMBitmapItem name="media/{f}" href="media/{f}"/>'
    ax,ay=pieces[name]["registration_px"]
    sym=(f'<?xml version="1.0" encoding="UTF-8"?>\n<DOMSymbolItem xmlns="http://ns.adobe.com/xfl/2008/" '
         f'name="pieces/{name}" symbolType="graphic"><timeline><DOMTimeline name="pieces/{name}"><layers>'
         f'<DOMLayer name="art"><frames><DOMFrame index="0" duration="1" name="{name}" labelType="name"><elements>'
         f'<DOMBitmapInstance libraryItemName="media/{f}"><matrix><Matrix tx="{-ax}" ty="{-ay}"/></matrix>'
         f'</DOMBitmapInstance></elements></DOMFrame></frames></DOMLayer></layers></DOMTimeline></timeline></DOMSymbolItem>')
    open(os.path.join(fla,"LIBRARY",name+".xml"),"w").write(sym)
    symbols+=f'<Include href="{name}.xml"/>'
dom=(f'<?xml version="1.0" encoding="UTF-8"?>\n<DOMDocument xmlns="http://ns.adobe.com/xfl/2008/" '
     f'width="800" height="1200" frameRate="24" backgroundColor="#262234"><media>{media}</media>'
     f'<symbols>{symbols}</symbols><timelines><DOMTimeline name="cape-jones-baked-side"><layers>'
     f'<DOMLayer name="rig"><frames><DOMFrame index="0" duration="1"/></frames></DOMLayer></layers>'
     f'</DOMTimeline></timelines></DOMDocument>')
open(os.path.join(fla,"DOMDocument.xml"),"w").write(dom)
open(os.path.join(fla,"META-INF","mimetype"),"w").write("application/vnd.adobe.xfl")
with zipfile.ZipFile(os.path.join(HERE,"cape-jones-baked-side.fla"),"w",zipfile.ZIP_DEFLATED) as z:
    for root,_,files in os.walk(fla):
        for f in files: z.write(os.path.join(root,f),os.path.relpath(os.path.join(root,f),fla))
print("pieces",len(pieces),"fla bytes",os.path.getsize(os.path.join(HERE,"cape-jones-baked-side.fla")))
