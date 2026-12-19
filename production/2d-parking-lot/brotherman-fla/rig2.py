import math,os
from PIL import Image,ImageDraw
ROOT=os.path.expanduser("~/workspace/cape-brotherman-gp-dec19")
P={}
def piece(n):
 if n not in P:P[n]=Image.open(f"{ROOT}/pieces/{n}.png").convert("RGBA")
 return P[n]
PIV={"head":(119,208),"head_closed":(119,208),"head_laugh":(119,208),"neck":(81,45),"torso":(153,255),"pelvis":(128,75),
"upper_arm_R":(86,58),"upper_arm_L":(86,58),"forearm_R":(66,58),"forearm_L":(66,58),
"hand_fist_R":(63,112),"hand_fist_L":(61,112),"hand_open_R":(76,140),"hand_open_L":(74,140),
"hand_grab_R":(60,130),"hand_grab_L":(63,130),"hand_point":(55,80),
"thigh_R":(84,58),"thigh_L":(84,58),"shin_R":(70,58),"shin_L":(70,58),"boot_R":(132,58),"boot_L":(82,58)}
def draw(c,name,joint,phi=0,scale=1.0,mirror=False):
 im=piece(name)
 if mirror:im=im.transpose(Image.FLIP_LEFT_RIGHT)
 px,py=PIV[name]
 if mirror:px=im.width-px
 im=im.resize((int(im.width*scale),int(im.height*scale)),Image.LANCZOS);px*=scale;py*=scale
 S=int((im.width**2+im.height**2)**.5)+24
 lay=Image.new("RGBA",(S,S),(0,0,0,0));lay.alpha_composite(im,(int(S/2-px),int(S/2-py)))
 c.alpha_composite(lay.rotate(phi,resample=Image.BICUBIC,center=(S/2,S/2)),(int(joint[0]-S/2),int(joint[1]-S/2)))
def child(j,off,phi):
 t=math.radians(phi);x,y=off;return(j[0]+x*math.cos(t)+y*math.sin(t),j[1]-x*math.sin(t)+y*math.cos(t))
# Placement from Grease Pencil landmarks on concept front view, uniform scales only.
# Anatomy rule: idle feet opposite (R toe screen-left, L toe screen-right);
# facing/walking: knees+feet same direction (boot mirror chosen by facing, shin/thigh swing same sign).
def render(pose,W=1000,H=1280):
 c=Image.new("RGBA",(W,H),(24,18,48,255));d=ImageDraw.Draw(c)
 d.ellipse([W/2-300,H-70,W/2+300,H-20],fill=(0,0,0,120))
 cx=W/2+pose.get("root_x",0);waist=(cx,545+pose.get("root_y",0));lean=pose.get("lean",0)
 facing=pose.get("facing",0)  # 0 front idle, -1 left, +1 right
 for side,sgn in [("R",-1),("L",1)]:
  hip=child(waist,(sgn*88,78),lean)
  tp=pose.get(f"thigh_{side}",sgn*6);sp=pose.get(f"shin_{side}",sgn*3)
  knee=child(hip,(0,205),tp);ankle=child(knee,(0,180),sp)
  draw(c,f"thigh_{side}",hip,tp,1.13);draw(c,f"shin_{side}",knee,sp,1.08)
  if facing==0: mirror=(side=="L")  # toes opposite
  else: mirror=(facing>0)  # both toes facing direction
  draw(c,f"boot_{side}",ankle,pose.get(f"boot_{side}",0),1.02,mirror=mirror)
 draw(c,"neck",child(waist,(0,-238),lean),lean,1.05)
 draw(c,"torso",(waist[0],waist[1]+42),lean,1.30)
 draw(c,"pelvis",(waist[0],waist[1]+28),lean,1.18)
 draw(c,pose.get("head","head"),child(waist,(0,-248),lean+pose.get("head_tilt",0)),lean+pose.get("head_tilt",0),1.08)
 for side,sgn in [("R",-1),("L",1)]:
  sh=child(waist,(sgn*158,-252),lean)
  up=pose.get(f"upper_{side}",sgn*13);fo=pose.get(f"fore_{side}",sgn*8)
  el=child(sh,(0,178),up);wr=child(el,(0,183),fo)
  draw(c,f"upper_arm_{side}",sh,up,1.05);draw(c,f"forearm_{side}",el,fo,1.05)
  hand=pose.get(f"hand_{side}","fist");hn=f"hand_{hand}_{side}" if hand!="point" else "hand_point"
  draw(c,hn,wr,pose.get(f"handphi_{side}",fo),0.98,mirror=(hand=="point" and side=="R"))
 return c
POSES={
 "idle_front":dict(handphi_R=185,handphi_L=-185),
 "flex":dict(upper_R=-80,upper_L=80,fore_R=170,fore_L=-170,handphi_R=5,handphi_L=-5),
 "walk_right":dict(facing=1,thigh_L=11,shin_L=7,thigh_R=-10,shin_R=-4,upper_R=-9,upper_L=9,fore_R=-6,fore_L=6,handphi_R=175,handphi_L=-175,lean=3),
 "walk_left":dict(facing=-1,thigh_R=-11,shin_R=-7,thigh_L=10,shin_L=4,upper_R=-9,upper_L=9,fore_R=-6,fore_L=6,handphi_R=175,handphi_L=-175,lean=-3),
}
if __name__=="__main__":
 sheet=Image.new("RGBA",(2000,640),(24,18,48,255))
 for i,(n,p) in enumerate(POSES.items()):
  sheet.alpha_composite(render(p).resize((500,640),Image.LANCZOS),(i*500,0))
  ImageDraw.Draw(sheet).text((i*500+14,10),n,fill=(255,255,255,255))
 sheet.convert("RGB").save(f"{ROOT}/proof/poses-v2.jpg",quality=92);print("saved")
