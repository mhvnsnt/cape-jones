"""Proof movement rendered ONLY from baked-rig.json + baked pieces. — Muse Cape (bake rig lane)"""
import os,json,math,subprocess
from PIL import Image,ImageDraw,ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__)); M=json.load(open(os.path.join(HERE,"baked-rig.json")))
B=M["baked"]; S=M["scale"]; OUT=os.path.expanduser("~/workspace/cape-jones-rig/proof/baked-rig"); os.makedirs(OUT,exist_ok=True)
def load(f,scale=S):
    im=Image.open(os.path.join(HERE,"pieces",f)).convert("RGBA")
    return im.resize((max(1,int(im.size[0]*scale)),max(1,int(im.size[1]*scale))),Image.LANCZOS)
def paste_at(c,f,bob,scale=S):
    im=load(f,scale); c.paste(im,(int(M["centre_x"]-im.size[0]/2),int(B["body_pieces_top_y"][f]+bob)),im)
def limb(c,f,joint,angle,anchor):
    im=load(f); layer=Image.new("RGBA",tuple(M["canvas"]),(0,0,0,0))
    layer.paste(im,(int(joint[0]-anchor[0]*S),int(joint[1]-anchor[1]*S)),im)
    c.alpha_composite(layer.rotate(angle,center=joint,expand=False))
def cap(c,f,joint):
    im=load(f); c.paste(im,(int(joint[0]-im.size[0]/2),int(joint[1]-im.size[1]/2)),im)
def rot(v,a):
    r=math.radians(a); x,y=v; return (x*math.cos(r)+y*math.sin(r),-x*math.sin(r)+y*math.cos(r))
def ease(t): return t*t*(3-2*t)
MOUTHS=["Mouth_Closed_Clean.png","Mouth_Smile_Clean.png","Mouth_Open_Clean.png","Mouth_Teeth_Clean.png","Mouth_Shout_Clean.png","Mouth_Smile_Clean.png"]
def pose(f):
    beat=(f%24)/24.0; sway=math.sin(beat*2*math.pi); hold=1.0 if (f%12)>=10 else ease((f%12)/10.0); tw=sway*18*hold
    return {"arm_upper":{"L":-60+tw,"R":60-tw},"arm_lower":{"L":-60-tw*1.4,"R":60+tw*1.4},
            "leg_upper":{"L":-10+sway*6,"R":10+sway*6},"leg_lower":{"L":-10-sway*6,"R":10-sway*6},
            "bob":int(abs(math.sin(beat*math.pi))*-14),"mouth":MOUTHS[(f//12)%6]}
def frame(cfg):
    bob=cfg["bob"]; c=Image.new("RGBA",tuple(M["canvas"]),(52,58,72,255))
    ImageDraw.Draw(c).rectangle((0,1280,1100,1500),fill=(34,38,48,255))
    paste_at(c,"Cape_Back_Main.png",bob)
    for side,key in (("L","leg_L"),("R","leg_R")):
        hip=(B["joints"][f"hip_{side}"][0],B["joints"][f"hip_{side}"][1]+bob); a=B["anchors"][key]
        vec=(a["ball"][0]-a["upper_anchor"][0],a["ball"][1]-a["upper_anchor"][1]); up,low,cp=B["limb_pieces"][key]
        limb(c,up,hip,cfg["leg_upper"][side],a["upper_anchor"])
        rv=rot(vec,cfg["leg_upper"][side]); knee=(hip[0]+rv[0]*S,hip[1]+rv[1]*S)
        limb(c,low,knee,cfg["leg_lower"][side],a["lower_anchor"]); cap(c,cp,knee)
    elbows={}
    for side,key in (("L","arm_L"),("R","arm_R")):
        a=B["anchors"][key]; vec=(a["ball"][0]-a["upper_anchor"][0],a["ball"][1]-a["upper_anchor"][1])
        sh=(B["joints"][f"shoulder_{side}"][0],B["joints"][f"shoulder_{side}"][1]+bob)
        limb(c,B["limb_pieces"][key][0],sh,cfg["arm_upper"][side],a["upper_anchor"])
        rv=rot(vec,cfg["arm_upper"][side]); elbows[side]=(sh[0]+rv[0]*S,sh[1]+rv[1]*S)
    for f in ("Pelvis.png","Cape_Collar.png","Torso_Chest.png","Belt_Overlay.png"): paste_at(c,f,bob)
    for side,key in (("L","arm_L"),("R","arm_R")):
        limb(c,B["limb_pieces"][key][1],elbows[side],cfg["arm_lower"][side],B["anchors"][key]["lower_anchor"])
        cap(c,B["limb_pieces"][key][2],elbows[side])
    paste_at(c,"Neck.png",bob,scale=B["neck_scale"]); paste_at(c,"Head_Front.png",bob)
    patch=Image.new("RGBA",(76,44),(0,0,0,0)); mask=Image.new("L",(76,44),0)
    ImageDraw.Draw(mask).ellipse((2,2,74,42),fill=255); mask=mask.filter(ImageFilter.GaussianBlur(6))
    for y in range(44):
        t=y/43
        for x in range(76): patch.putpixel((x,y),(int(242-4*t),int(170+4*t),int(122+8*t),mask.getpixel((x,y))))
    c.alpha_composite(patch,(512,352+bob))
    mw=B["mouth"]["widths"][cfg["mouth"]]; m=Image.open(os.path.join(HERE,"pieces",cfg["mouth"])).convert("RGBA")
    m=m.resize((mw,max(1,int(m.size[1]*mw/m.size[0]))),Image.LANCZOS)
    c.alpha_composite(m,(550-mw//2,370+bob-m.size[1]//2))
    return c.convert("RGB")
frames=[frame(pose(f)) for f in range(96)]
os.makedirs(f"{OUT}/frames",exist_ok=True)
for i,im in enumerate(frames):
    s=im.resize((528,720),Image.LANCZOS); cv=Image.new("RGB",(1280,720),(52,58,72)); cv.paste(s,(376,0)); cv.save(f"{OUT}/frames/f{i:03d}.png")
subprocess.run(["ffmpeg","-y","-framerate","24","-i",f"{OUT}/frames/f%03d.png","-c:v","libx264","-pix_fmt","yuv420p","-crf","16",f"{OUT}/baked-rig-movement-proof.mp4"],check=True,capture_output=True)
sheet=Image.new("RGB",(4*320,2*360),(16,14,28))
for i,f in enumerate(range(0,96,12)): sheet.paste(frames[f].resize((264,360)),((i%4)*320+28,(i//4)*360))
sheet.save(f"{OUT}/baked-rig-contact-sheet.jpg",quality=90)
print("frames",len(frames))
