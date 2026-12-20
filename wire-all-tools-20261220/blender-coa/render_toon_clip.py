"""Render Cape Jones movement clip driven by Cape Jones Toon own_version.
Uses cjtoon.smoothstep/inbetween (copied toon-run) + sliced pieces at the
prior Blender cutout placement (480x600, ortho_scale 8 => 60px/unit, y up).
ArmFront peg (shoulder, top-centre) waves -10 -> -55 -> -10 deg; head bobs.
Wiring test only, not approved rig placement."""
import sys, math, os
from pathlib import Path
from PIL import Image
W = Path.home()/"workspace/cape-jones-rig/wire-all-tools-20261220/blender-coa"
sys.path.insert(0, str(W/"toon-run/own_version"))
from cjtoon import smoothstep, inbetween
SLICED = Path.home()/"workspace/cape-jones-rig/sliced"
OUT = W/"output/toon-frames"; OUT.mkdir(parents=True, exist_ok=True)
# name, file, x, y, z, width_units  (from prior build_cape_jones_cutout.py)
PIECES=[("CapeBack","Cape_Back_Main.png",0.2,-0.6,-0.30,3.2),
("LegBack","Leg_Back_CLEAN.png",0.75,-2.2,-0.20,1.1),
("LegFront","Leg_Front_CLEAN.png",-0.55,-2.2,-0.10,1.0),
("ArmBack","Arm_Back.png",1.15,0.55,-0.05,0.85),
("Pelvis","Pelvis.png",0.1,-0.85,0.0,1.5),
("Torso","Torso_Chest.png",0.1,0.75,0.10,2.0),
("CapeCollar","Cape_Collar.png",0.1,1.45,0.05,2.3),
("Neck","Neck.png",0.1,1.70,0.12,0.7),
("Head","Head_Front.png",0.1,2.35,0.20,1.5),
("ArmFront","Arm_Front.png",-1.05,0.55,0.25,0.85)]
PX=60.0; CW,CH=480,600
def to_px(x,y): return (CW/2+x*PX, CH/2-y*PX)
imgs={}
for name,fn,x,y,z,w in PIECES:
    im=Image.open(SLICED/fn).convert("RGBA")
    nw=int(w*PX); nh=int(nw*im.height/im.width)
    imgs[name]=im.resize((nw,nh), Image.LANCZOS)
# key poses via cjtoon.inbetween: A=(arm -10, head dy 0) B=(arm -55, head dy .08)
key_a={"ArmFront":(0,0,-10),"Head":(0,0,0)}
key_b={"ArmFront":(0,0,-55),"Head":(0,0.08,0)}
for f in range(1,25):
    # ping-pong A->B (1-12) ->A (13-24) using smoothstep inbetween
    if f<=12: pose=inbetween(key_a,key_b,f-1,11)
    else: pose=inbetween(key_b,key_a,f-13,11)
    arm_deg=pose["ArmFront"][2]; head_dy=pose["Head"][1]
    canvas=Image.new("RGBA",(CW,CH),(217,217,217,255))
    for name,fn,x,y,z,w in sorted(PIECES,key=lambda p:p[4]):
        im=imgs[name]
        if name.startswith("Arm"):
            # peg at top-centre (shoulder); rotate about it. PIL rotate is CCW
            # positive; Blender z-rotation CCW in xy, screen y flipped => sign flip.
            deg = arm_deg if name=="ArmFront" else 0
            # pad so rotation about top-centre: expand canvas 3x, paste with top-centre at centre
            pad=Image.new("RGBA",(im.width*3,im.height*3),(0,0,0,0))
            pad.alpha_composite(im,(im.width, im.height*3//2))  # top edge at pad centre y
            rot=pad.rotate(-deg, resample=Image.BICUBIC, center=(pad.width/2,pad.height/2))
            cx,cy=to_px(x, y+ (w* (Image.open(SLICED/fn).height/Image.open(SLICED/fn).width))/2)
            canvas.alpha_composite(rot,(int(cx-rot.width/2),int(cy-rot.height/2)))
        else:
            yy=y+(head_dy if name=="Head" else 0)
            cx,cy=to_px(x,yy)
            canvas.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))
    canvas.convert("RGB").save(OUT/f"toon-{f:04d}.png")
print("TOON_CLIP_OK frames=24 smoothstep(0.5)=",smoothstep(0.5))
