import math, os, json
from PIL import Image, ImageDraw
root=os.path.expanduser("~/workspace/cape-brotherman-fla-dec19")
P={}
def piece(n):
    if n not in P: P[n]=Image.open(f"{root}/pieces/{n}.png").convert("RGBA")
    return P[n]
# pivots local (x,y), child offsets are pivot-to-joint in rest (down = +y)
PIV={
 "head":(119,208),"head_closed":(119,208),"head_laugh":(119,208),
 "neck":(81,45),"torso":(153,255),"pelvis":(128,75),
 "upper_arm_R":(86,58),"upper_arm_L":(86,58),
 "forearm_R":(66,58),"forearm_L":(66,58),
 "hand_fist_R":(63,112),"hand_fist_L":(61,112),
 "hand_open_R":(76,140),"hand_open_L":(74,140),
 "hand_grab_R":(60,130),"hand_grab_L":(63,130),
 "hand_point":(55,80),
 "thigh_R":(84,58),"thigh_L":(84,58),
 "shin_R":(70,58),"shin_L":(70,58),
 "boot_R":(132,58),"boot_L":(82,58),
}
# joint offset from piece pivot in rest orientation
OFF={
 "upper_arm":(0,182),"forearm":(0,187),"thigh":(0,182),"shin":(0,167),
}
def draw(canvas,name,joint,phi=0,scale=1.0,mirror=False):
    """phi deg from down, + = clockwise (toward screen right). Piece rest drawn pointing down (head/torso upright phi=0)."""
    im=piece(name)
    if mirror: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    px,py=PIV[name]
    if mirror: px=im.width-px
    if scale!=1.0:
        sx,sy=(scale,scale) if not isinstance(scale,tuple) else scale
        im=im.resize((int(im.width*sx),int(im.height*sy)),Image.LANCZOS); px*=sx; py*=sy
    S=int((im.width**2+im.height**2)**0.5)+24
    lay=Image.new("RGBA",(S,S),(0,0,0,0))
    lay.alpha_composite(im,(int(S/2-px),int(S/2-py)))
    rot=lay.rotate(phi,resample=Image.BICUBIC,expand=False,center=(S/2,S/2))
    canvas.alpha_composite(rot,(int(round(joint[0]-S/2)),int(round(joint[1]-S/2))))
    return joint
def child(joint,off,phi):
    th=math.radians(phi); x,y=off
    return (joint[0]+x*math.cos(th)+y*math.sin(th), joint[1]-x*math.sin(th)+y*math.cos(th))
def render(pose,W=900,H=1150,bg=(0,0,0,0)):
    c=Image.new("RGBA",(W,H),bg)
    d=ImageDraw.Draw(c); d.ellipse([W/2-260,H-95,W/2+260,H-35],fill=(0,0,0,110))
    cx=W/2+pose.get("root_x",0); waist=(cx,470+pose.get("root_y",0))
    lean=pose.get("lean",0)
    # legs first
    for side,sgn in [("R",-1),("L",1)]:
        hip=child(waist,(sgn*66,84),lean)
        tp=pose.get(f"thigh_{side}",sgn*7); sp=pose.get(f"shin_{side}",sgn*4)
        knee=child(hip,(0,OFF["thigh"][1]*1.07),tp); ankle=child(knee,(0,OFF["shin"][1]*1.04),sp)
        draw(c,f"thigh_{side}",hip,tp,scale=1.07)
        draw(c,f"shin_{side}",knee,sp,scale=1.04)
        # boot: R toe left as drawn, L mirrored toe right
        draw(c,f"boot_{side}",ankle,pose.get(f"boot_{side}",0),mirror=(side=="L"))
    # neck behind torso, then torso+pelvis
    neckj=child(waist,(0,-205),lean)
    draw(c,"neck",neckj,lean)
    draw(c,"torso",(waist[0],waist[1]+30),lean,scale=(1.34,1.24))
    draw(c,"pelvis",(waist[0],waist[1]-62),lean,scale=(1.18,1.12))
    headj=child(waist,(0,-215),lean+pose.get("head_tilt",0))
    draw(c,pose.get("head","head"),headj,lean+pose.get("head_tilt",0),scale=1.06)
    # arms over torso
    for side,sgn in [("R",-1),("L",1)]:
        sh=child(waist,(sgn*142,-188),lean)
        up=pose.get(f"upper_{side}",sgn*16); fo=pose.get(f"fore_{side}",sgn*10)
        el=child(sh,(0,OFF["upper_arm"][1]*0.94),up); wr=child(el,(0,OFF["forearm"][1]*0.94),fo)
        draw(c,f"upper_arm_{side}",sh,up,scale=0.94)
        draw(c,f"forearm_{side}",el,fo,scale=0.94)
        hand=pose.get(f"hand_{side}","fist")
        hn=f"hand_{hand}_{side}" if hand!="point" else "hand_point"
        draw(c,hn,wr,pose.get(f"handphi_{side}",fo),mirror=(hand=="point" and side=="R"))
    return c
POSES={
 "rest":dict(handphi_R=190,handphi_L=-190),
 "flex":dict(upper_R=-78,upper_L=78,fore_R=168,fore_L=-168,hand_R="fist",hand_L="fist",handphi_R=8,handphi_L=-8,head="head"),
 "laugh":dict(upper_R=-55,upper_L=55,fore_R=140,fore_L=-140,hand_R="open",hand_L="open",handphi_R=18,handphi_L=-18,head="head_laugh",lean=-3),
 "grab":dict(upper_R=-62,upper_L=62,fore_R=95,fore_L=-95,hand_R="grab",hand_L="grab",handphi_R=25,handphi_L=-25,head="head"),
 "point":dict(upper_R=-14,upper_L=82,fore_R=-8,fore_L=88,hand_R="fist",hand_L="point",handphi_R=190,handphi_L=0,head="head"),
}
if __name__=="__main__":
    sheet=Image.new("RGBA",(900*len(POSES)//2,1150//2),(24,18,48,255))
    for i,(n,p) in enumerate(POSES.items()):
        im=render(p).resize((450,575),Image.LANCZOS)
        sheet.alpha_composite(im,(i*450,0))
        ImageDraw.Draw(sheet).text((i*450+14,10),n,fill=(255,255,255,255))
    sheet.convert("RGB").save(f"{root}/proof/poses-sheet.jpg",quality=90)
    print("saved")
