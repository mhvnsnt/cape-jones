#!/usr/bin/env python3
"""Movement proof rendered ONLY from baked-side-rig.json + baked pieces.
Runtime inputs: pose angles/bob/timing only. — Muse Cape (bake side rig lane)"""
import os, json, math, subprocess
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(HERE,"..",".."))
M=json.load(open(os.path.join(HERE,"baked-side-rig.json"))); B=M["baked"]
W,H=M["canvas"]; SKEL={k:tuple(v) for k,v in B["skeleton_joints"].items()}
_cache={}
def piece(n):
    if n not in _cache:
        s=B["pieces"][n]; im=Image.open(os.path.join(HERE,s["file"])).convert("RGBA")
        th=s["target_height"]; tw=round(im.width*th/im.height)
        im=im.resize((tw,th),Image.LANCZOS); pf,ef=s["pivot_fraction"],s["end_fraction"]
        _cache[n]=(im,(pf[0]*tw,pf[1]*th),((ef[0]*tw,ef[1]*th) if ef else None))
    return _cache[n]
def rot(v,deg):
    r=math.radians(deg); return (v[0]*math.cos(r)+v[1]*math.sin(r),-v[0]*math.sin(r)+v[1]*math.cos(r))
def place(c,n,pivot,angle=0):
    im,pv,ev=piece(n)
    if angle:
        r=im.rotate(angle,resample=Image.BICUBIC,expand=True)
        d=rot((pv[0]-im.width/2,pv[1]-im.height/2),angle)
        rpv=(r.width/2+d[0],r.height/2+d[1])
        c.alpha_composite(r,(round(pivot[0]-rpv[0]),round(pivot[1]-rpv[1])))
    else:
        c.alpha_composite(im,(round(pivot[0]-pv[0]),round(pivot[1]-pv[1])))
    if ev:
        d=rot((ev[0]-pv[0],ev[1]-pv[1]),angle); return (pivot[0]+d[0],pivot[1]+d[1])
    return pivot
def end_joint(n,pivot,angle):
    _,pv,ev=piece(n); d=rot((ev[0]-pv[0],ev[1]-pv[1]),angle)
    return (pivot[0]+d[0],pivot[1]+d[1])
def render(pose=None,mirror=False,audit=None):
    p=dict(arm_near=0,elbow_near=0,arm_far=6,elbow_far=4,leg_near=0,knee_near=0,
           leg_far=-5,knee_far=3,head=0,torso=0,bob=0,cape=0)
    if pose: p.update(pose)
    c=Image.new("RGBA",(W,H),(38,34,52,255)); J={}
    def SK(k):
        x,y=SKEL[k]; return (x,y+p["bob"])
    def arm(side):
        sh=SK(f"shoulder_{side}"); a=p[f"arm_{side}"]; e=a+p[f"elbow_{side}"]
        el=end_joint(f"upper_arm_{side}",sh,a); wr=end_joint(f"forearm_{side}",el,e)
        if side=="far":  # baked: far fist farthest layer, rendered first
            place(c,"hand_far",wr,e+180); place(c,"upper_arm_far",sh,a); place(c,"forearm_far",el,e)
        else:            # baked: near fist behind forearm
            place(c,"upper_arm_near",sh,a); place(c,"hand_near",wr,e); place(c,"forearm_near",el,e)
        J[f"elbow_{side}"]=el; J[f"wrist_{side}"]=wr
    def leg(side):
        hip=SK(f"hip_{side}"); a=p[f"leg_{side}"]
        place(c,f"hip_{side}",hip,0); kn=place(c,f"thigh_{side}",hip,a)
        place(c,f"shin_boot_{side}",kn,a-p[f"knee_{side}"]); J[f"knee_{side}"]=kn
    arm("far"); leg("far")
    # baked pelvis belt lock: pelvis rigid child of torso transform, behind torso
    ta=-p["torso"]; tp=SK("torso_top"); w=SKEL["waist"]
    d=rot((w[0]-SKEL["torso_top"][0],w[1]-SKEL["torso_top"][1]),ta)
    waist_locked=(tp[0]+d[0],tp[1]+d[1])
    place(c,"pelvis",waist_locked,ta)
    J["pelvis_angle"]=J["torso_angle"]=ta; J["pelvis_waist_locked"]=waist_locked
    leg("near")
    place(c,"head",SK("neck"),p["head"])                       # head behind cape
    place(c,"cape",SK("cape_top"),-2+p["torso"]*0.4+p["cape"]) # cape behind torso
    place(c,"torso",SK("torso_top"),-p["torso"])
    arm("near")
    if audit is not None: audit.update(J)
    if mirror: c=c.transpose(Image.FLIP_LEFT_RIGHT)
    return c
if __name__=="__main__":
    out=os.path.join(ROOT,"proof","baked-side-rig"); os.makedirs(out,exist_ok=True)
    neutral=render(dict(arm_far=0,elbow_far=0,leg_far=0,knee_far=0))
    neutral.convert("RGB").save(os.path.join(out,"neutral-pose.jpg"),quality=92)
    frames=[]
    for i in range(72):
        t=i/72*2*math.pi; s=math.sin(t)
        frames.append(render(dict(leg_near=17*s,knee_near=max(0,16*math.sin(t-0.9)),
            leg_far=-17*s,knee_far=max(0,16*math.sin(t+math.pi-0.9)),
            arm_near=-13*s,elbow_near=-10-4*s,arm_far=13*s,elbow_far=-10+4*s,
            head=1.2*s,torso=2*s,bob=-5*abs(math.cos(t))+2,cape=2.5*math.sin(t-0.8))).convert("RGB"))
    tmp=os.path.join(out,"frames"); os.makedirs(tmp,exist_ok=True)
    for i,f in enumerate(frames): f.save(os.path.join(tmp,f"f{i:03d}.png"))
    subprocess.run(["ffmpeg","-y","-framerate","24","-i",os.path.join(tmp,"f%03d.png"),
        "-c:v","libx264","-pix_fmt","yuv420p","-crf","18",
        os.path.join(out,"baked-side-rig-movement-proof.mp4")],check=True,capture_output=True)
    for f in os.listdir(tmp): os.remove(os.path.join(tmp,f))
    os.rmdir(tmp)
    sheet=Image.new("RGB",(W*3,H),(38,34,52))
    sheet.paste(neutral.convert("RGB"),(0,0))
    sheet.paste(render(dict(arm_far=0,elbow_far=0,leg_far=0,knee_far=0),mirror=True).convert("RGB"),(W,0))
    sheet.paste(frames[18],(2*W,0))
    sheet.save(os.path.join(out,"baked-side-rig-contact-sheet.jpg"),quality=90)
    print("proof frames",len(frames))
