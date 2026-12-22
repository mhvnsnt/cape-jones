"""v4: DEFAULT NO PUPILS head/whole. v3: measured piece placement (exact template match), estimated joint pivots,
body assembly proof + FK pose test with socket-masked limb copies.
Original pieces untouched; masks are derived socket cuts (labelled)."""
from PIL import Image, ImageDraw
import json, os, math
B=os.path.expanduser("~/workspace/cape-jones-rig")
# measured offsets in front whole-figure coords (644x1416), mean RGB diff 0.0
OFFSETS={"cape":(6,213),"head":(97,7),"torso":(57,207),"pelvis":(45,627),
"upper_arm_L":(74,270),"upper_arm_R":(329,270),"forearm_hand_L":(29,529),"forearm_hand_R":(329,529),
"thigh_L":(15,704),"thigh_R":(329,704),"shin_boot_L":(7,977),"shin_boot_R":(341,977)}
# estimated anatomical pivots, figure coords (visually checked on overlay)
JOINTS={"neck":(322,235),"waist":(322,640),"shoulder_L":(140,340),"shoulder_R":(505,340),
"elbow_L":(125,525),"elbow_R":(520,525),"wrist_L":(125,775),"wrist_R":(525,775),
"hip_L":(250,730),"hip_R":(400,730),"knee_L":(240,1000),"knee_R":(410,1000),
"ankle_L":(220,1315),"ankle_R":(430,1315)}
PIECE_JOINT={"head":"neck","torso":"waist","pelvis":"waist","cape":"neck",
"upper_arm_L":"shoulder_L","upper_arm_R":"shoulder_R","forearm_hand_L":"elbow_L","forearm_hand_R":"elbow_R",
"thigh_L":"hip_L","thigh_R":"hip_R","shin_boot_L":"knee_L","shin_boot_R":"knee_R"}
ORDER=["cape","shin_boot_L","shin_boot_R","thigh_L","thigh_R","pelvis","torso",
"upper_arm_L","upper_arm_R","forearm_hand_L","forearm_hand_R","head"]
# socket-cut masks (figure coords) for limb pieces: exclude neighbour-body chunks
def mirror(poly): return [(644-x,y) for x,y in poly]
MASKS={
"upper_arm_L":[(55,285),(190,285),(180,480),(165,565),(60,565)],
"forearm_hand_L":[(40,515),(190,515),(190,875),(55,875)],
"thigh_L":[(195,705),(322,705),(322,1035),(170,1035),(170,885),(195,885)],
"shin_boot_L":[(145,980),(322,980),(322,1412),(55,1412)],
}
for k in list(MASKS): MASKS[k.replace("_L","_R")]=mirror(MASKS[k])
MASKS["torso"]=[(138,322),(235,215),(410,215),(507,322),(462,652),(183,652)]
MASKS["pelvis"]=[(183,628),(462,628),(462,778),(183,778)]

def piece(name,masked=False):
    im=Image.open(f"{B}/assets/expressions/nopupils/pieces-nopupils/front/head.png" if name=="head" else f"{B}/assets/pieces-front/{name}.png").convert("RGBA")
    if masked and name=="cape":
        ox,oy=OFFSETS[name]
        m=Image.new("L",im.size,255); d=ImageDraw.Draw(m)
        body=[(85,215),(560,215),(560,880),(458,880),(452,1412),(193,1412),(187,880),(85,880)]
        d.polygon([(x-ox,y-oy) for x,y in body],fill=0)
        a=im.getchannel("A"); im.putalpha(Image.composite(a,Image.new("L",im.size,0),m))
    elif masked and name in MASKS:
        ox,oy=OFFSETS[name]
        m=Image.new("L",im.size,0); d=ImageDraw.Draw(m)
        d.polygon([(x-ox,y-oy) for x,y in MASKS[name]],fill=255)
        a=im.getchannel("A"); im.putalpha(Image.composite(a,Image.new("L",im.size,0),m))
    return im

def layer(name,masked=False,pad=320):
    c=Image.new("RGBA",(644+2*pad,1416+2*pad),(0,0,0,0))
    ox,oy=OFFSETS[name]; c.alpha_composite(piece(name,masked),(ox+pad,oy+pad)); return c

def rot_pt(pt,pivot,deg):
    # PIL Image.rotate(deg) is counter-clockwise in visual terms (y-down coords: math below)
    a=math.radians(deg); x,y=pt[0]-pivot[0],pt[1]-pivot[1]
    return (pivot[0]+x*math.cos(a)+y*math.sin(a), pivot[1]-x*math.sin(a)+y*math.cos(a))

def assemble(pose=None,pad=320):
    """pose: {piece:(deg,pivot_fig)} applied in ORDER; masked limbs when posed."""
    pose=pose or {}
    canvas=Image.new("RGBA",(644+2*pad,1416+2*pad),(0,0,0,0))
    for name in ORDER:
        lay=layer(name,masked=bool(pose) and (name in pose or name in ("torso","pelvis","cape")),pad=pad)
        if name in pose:
            deg,piv=pose[name]
            lay=lay.rotate(deg,resample=Image.BICUBIC,center=(piv[0]+pad,piv[1]+pad))
        canvas.alpha_composite(lay)
    return canvas

def save_pivots():
    out={"provenance":"offsets measured by exact template match vs whole-figure front (mean RGB diff 0.0 all 12); joint pivots estimated anatomically, visually checked; no pivot JSON found in cape-jones-v2 pack listing",
         "figure_size":[644,1416],"joints_fig":JOINTS,"pieces":{}}
    for n,(ox,oy) in OFFSETS.items():
        j=JOINTS[PIECE_JOINT[n]]
        out["pieces"][n]={"offset_fig":[ox,oy],"joint":PIECE_JOINT[n],
                          "pivot_in_piece":[j[0]-ox,j[1]-oy],"pivot_estimated":True}
    json.dump(out,open(f"{B}/assets/pieces-front/body-pivots.json","w"),indent=1)
    # masked copies
    os.makedirs(f"{B}/assets/pieces-front-masked",exist_ok=True)
    for n in list(MASKS)+["cape"]: piece(n,masked=True).save(f"{B}/assets/pieces-front-masked/{n}.png")

if __name__=="__main__":
    save_pivots()
    whole=Image.open(f"{B}/assets/expressions/nopupils/directions-nopupils/cape-jones-front-nopupils.png").convert("RGBA")
    neutral=assemble().crop((320,320,320+644,320+1416))
    import numpy as np
    a=np.asarray(whole).astype(int); b=np.asarray(neutral).astype(int)
    m=a[...,3]>10
    print("assembly vs whole meanRGBdiff",round(float(np.abs(a[...,:3]-b[...,:3])[m].mean()),3),
          "alpha px whole/asm",int(m.sum()),int((b[...,3]>10).sum()))
    # FK poses (deg: PIL CCW visual; viewer-left arm raise outward = +deg, right = -deg)
    arm={"upper_arm_L":(-48,JOINTS["shoulder_L"]),
         "forearm_hand_L":(85,JOINTS["elbow_L"])}  # forearm total 85 about original elbow approx via shoulder-rotated elbow below
    # proper FK: rotate forearm about elbow first, then whole arm about shoulder -> emulate by two-step in assemble is not supported;
    # use total rotation about shoulder-rotated elbow:
    e2=rot_pt(JOINTS["elbow_L"],JOINTS["shoulder_L"],-48)
    arm["forearm_hand_L"]=(-78,e2)
    # translate forearm so its elbow lands on e2: rotate about e2 keeps elbow-at-e2 only if piece elbow starts at e2; instead offset via extra layer shift handled by rotating about original elbow then shifting canvas
    legs={"thigh_L":(-10,JOINTS["hip_L"]),"thigh_R":(9,JOINTS["hip_R"])}
    k2=rot_pt(JOINTS["knee_L"],JOINTS["hip_L"],-13); legs["shin_boot_L"]=(-4,k2)
    k3=rot_pt(JOINTS["knee_R"],JOINTS["hip_R"],11); legs["shin_boot_R"]=(20,k3)
    frames=[("assembled neutral",assemble()),("FK arm raise L",assemble(arm)),("FK leg swing",assemble(legs))]
    # fix forearm translation: rebuild arm frame manually
    pad=320; canvas=Image.new("RGBA",(644+2*pad,1416+2*pad),(0,0,0,0))
    for name in ORDER:
        if name=="forearm_hand_L":
            lay=layer(name,masked=True,pad=pad)
            lay=lay.rotate(-30,resample=Image.BICUBIC,center=(JOINTS["elbow_L"][0]+pad,JOINTS["elbow_L"][1]+pad))
            lay=lay.rotate(-48,resample=Image.BICUBIC,center=(JOINTS["shoulder_L"][0]+pad,JOINTS["shoulder_L"][1]+pad))
        elif name in arm:
            lay=layer(name,masked=True,pad=pad).rotate(arm[name][0],resample=Image.BICUBIC,center=(arm[name][1][0]+pad,arm[name][1][1]+pad))
        else:
            lay=layer(name,masked=name!="head",pad=pad)
        canvas.alpha_composite(lay)
    frames[1]=("FK arm raise L",canvas)
    # same two-step for shins
    canvas=Image.new("RGBA",(644+2*pad,1416+2*pad),(0,0,0,0))
    for name in ORDER:
        if name=="shin_boot_L":
            lay=layer(name,masked=True,pad=pad).rotate(6,resample=Image.BICUBIC,center=(JOINTS["knee_L"][0]+pad,JOINTS["knee_L"][1]+pad))
            lay=lay.rotate(-10,resample=Image.BICUBIC,center=(JOINTS["hip_L"][0]+pad,JOINTS["hip_L"][1]+pad))
        elif name=="shin_boot_R":
            lay=layer(name,masked=True,pad=pad).rotate(5,resample=Image.BICUBIC,center=(JOINTS["knee_R"][0]+pad,JOINTS["knee_R"][1]+pad))
            lay=lay.rotate(9,resample=Image.BICUBIC,center=(JOINTS["hip_R"][0]+pad,JOINTS["hip_R"][1]+pad))
        elif name in legs:
            lay=layer(name,masked=True,pad=pad).rotate(legs[name][0],resample=Image.BICUBIC,center=(legs[name][1][0]+pad,legs[name][1][1]+pad))
        else:
            lay=layer(name,masked=name!="head",pad=pad)
        canvas.alpha_composite(lay)
    frames[2]=("FK leg swing",canvas)
    # sheet: whole | assembled | arm | legs
    cells=[]
    w=Image.new("RGBA",(644+2*pad,1416+2*pad),(0,0,0,0)); w.alpha_composite(whole,(pad,pad))
    allf=[("whole-figure front",w)]+frames
    for lab,im in allf:
        bb=im.getchannel("A").getbbox(); c=im.crop(bb); c.thumbnail((520,1150)); cells.append((lab,c))
    W=sum(c.width for _,c in cells)+40*5; H=max(c.height for _,c in cells)+70
    sheet=Image.new("RGBA",(W,H),(18,18,24,255)); d=ImageDraw.Draw(sheet); x=40
    for lab,c in cells:
        sheet.alpha_composite(c,(x,50)); d.text((x,18),lab,fill=(255,255,0)); x+=c.width+40
    os.makedirs(f"{B}/proof",exist_ok=True)
    sheet.save(f"{B}/proof/body-assembly-fk.png"); print("sheet",sheet.size)
