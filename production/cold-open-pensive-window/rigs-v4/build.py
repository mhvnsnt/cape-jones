#!/usr/bin/env python3
"""Dancers rig v4: whole-component clean-alpha parts at native sheet scale,
ONE uniform scale per character (no per-part guessed resizing), measured
pivot-to-pivot segment lengths, full-canvas paste (no per-character crop
window/clip rect anywhere), assembled character performing only."""
import math, pathlib, json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT=pathlib.Path.home()/"workspace/cape-dancers-rig-v4-dec19"
W,H,FPS=1280,720,24
MAP={
 "velvet":{"hair_back":13,"head":14,"hair_front":15,"neck":16,"calf_l":17,"calf_r":18,
  "thigh_r":19,"thigh_l":20,"torso":21,"pelvis":22,"uarm_l":23,"uarm_r":24,"farm_l":25,
  "farm_r":26,"heel_l":27,"heel_r":28,"hand_relaxed":29,"hand_open":30,"hand_gesture":31,
  "hand_fist":32,"mouth_a":33,"mouth_o":34,"mouth_u":35,"hand_point":36,"mouth_e":37,
  "hand_grip":38,"mouth_fv":39,"mouth_rest":40},
 "roxie":{"torso":0,"thigh_l":1,"thigh_r":2,"hair_back":3,"hair_front":4,"uarm_l":5,
  "uarm_r":6,"head":7,"farm_l":8,"farm_r":9,"calf_l":10,"calf_r":11,"pelvis":12,"neck":13,
  "heel_l":14,"heel_r":15,"pendant":16,"mouth_ah":17,"hand_open":18,"hand_gesture":19,
  "mouth_rest":20,"mouth_smile":21,"mouth_oh":22,"mouth_ee":23,"mouth_mbp":24,
  "hand_relaxed":25,"hand_grip":26,"hand_point":27,"hand_fist":28},
 "sable":{"arm_l_both":3,"uarm_r":4,"head":5,"hair_back":6,"hair_front":7,"thigh_l":8,
  "thigh_r":9,"farm_r":10,"neck":11,"torso":12,"calf_l":13,"calf_r":14,"straps":15,
  "pelvis":16,"heel_l":17,"heel_r":18,"hand_open":19,"hand_relaxed":30,"hand_gesture":31,
  "hand_fist":32,"hand_grip":33,"hand_point":34},
}
# native-space assembly offsets from pelvis centre; measured from part sizes
CFG={
 "velvet":{"scale":0.47,"torso":(0,-215),"neck":(0,-352),"head":(0,-468),"hair_back":(0,-492),
   "hair_front":(0,-578),"hip":(62,72),"shoulder":(86,-308),"mouth":(0,-428)},
 "roxie":{"scale":0.45,"torso":(0,-248),"neck":(0,-408),"head":(0,-528),"hair_back":(0,-462),
   "hair_front":(0,-596),"hip":(80,88),"shoulder":(128,-338),"mouth":(0,-478)},
 "sable":{"scale":0.54,"torso":(0,-182),"neck":(0,-322),"head":(0,-424),"hair_back":(0,-446),
   "hair_front":(0,-450),"hip":(60,40),"shoulder":(98,-292),"mouth":(0,-398)},
}
def load(name):
    parts={}
    for part,idx in MAP[name].items():
        parts[part]=Image.open(ROOT/"components"/name/f"c{idx:02d}.png").convert("RGBA")
    if name=="sable":
        both=parts.pop("arm_l_both"); a=np.asarray(both)
        # upper arm = top-right diagonal piece, forearm = bottom-left piece
        for key,ys,xs in (("uarm_l",slice(0,175),slice(55,186)),("farm_l",slice(150,326),slice(0,95))):
            sub=Image.fromarray(a[ys,xs].copy(),"RGBA")
            bbox=sub.getbbox(); parts[key]=sub.crop(bbox)
        parts["uarm_l"]=parts["uarm_l"].rotate(45,resample=Image.BICUBIC,expand=True)
        parts["farm_l"]=parts["farm_l"].rotate(45,resample=Image.BICUBIC,expand=True)
        parts["uarm_r"]=parts["uarm_r"].rotate(-45,resample=Image.BICUBIC,expand=True)
        parts["farm_r"]=parts["farm_r"].rotate(-45,resample=Image.BICUBIC,expand=True)
        for k in ("uarm_l","farm_l","uarm_r","farm_r"):
            parts[k]=parts[k].crop(parts[k].getbbox())
    for part,im in list(parts.items()):
        if any(k in part for k in ("uarm","farm","thigh","calf")):
            a=np.asarray(im).copy()
            for fx,fy in ((0.5,0.07),(0.5,0.93)):
                cx,cy=int(fx*im.width),int(fy*im.height); r=10
                yy,xx=np.mgrid[0:im.height,0:im.width]
                disc=((xx-cx)**2+(yy-cy)**2<=r*r)&(a[...,3]>200)
                ring=(((xx-cx)**2+(yy-cy)**2<=(r+7)**2)&~disc&(a[...,3]>200))
                if ring.sum()>20:
                    a[disc,:3]=np.median(a[ring][:,:3],axis=0)
            parts[part]=Image.fromarray(a,"RGBA"); im=parts[part]
        a=np.asarray(im).astype(np.int16)
        grey=(np.abs(a[...,0]-a[...,1])<22)&(np.abs(a[...,1]-a[...,2])<22)&(a[...,0]>95)&(a[...,0]<190)&(a[...,3]>200)
        if grey.sum()>8 and grey.sum()<900:
            from scipy import ndimage as _nd
            lab,n=_nd.label(grey)
            for i in range(1,n+1):
                m=lab==i
                if m.sum()<6 or m.sum()>260: continue
                ring=_nd.binary_dilation(m,iterations=5)&~m&(a[...,3]>200)&~grey
                if ring.sum()<10: continue
                col=np.median(a[ring][:,:3],axis=0)
                a[m,:3]=col
            parts[part]=Image.fromarray(np.clip(a,0,255).astype(np.uint8),"RGBA")
    return parts
P={n:load(n) for n in MAP}
_cache={}
def paste(cv,name,part,pivot,dst,deg,scale,mirror=False):
    """Rotate part about pivot on an expanded canvas, paste onto FULL frame.
    No crop window: expanded canvas is sized to the part diagonal."""
    key=(name,part,mirror)
    if key not in _cache:
        im=P[name][part]
        if mirror: im=im.transpose(Image.FLIP_LEFT_RIGHT)
        im=im.resize((max(1,round(im.width*scale)),max(1,round(im.height*scale))),Image.LANCZOS)
        px,py=(pivot[0] if not mirror else 1-pivot[0])*im.width,pivot[1]*im.height
        R=int(math.hypot(max(px,im.width-px),max(py,im.height-py)))+4
        sq=Image.new("RGBA",(2*R,2*R),(0,0,0,0))
        sq.alpha_composite(im,(round(R-px),round(R-py)))
        _cache[key]=(sq,R)
    sq,R=_cache[key]
    im=sq.rotate(-deg,resample=Image.BICUBIC,center=(R,R)) if abs(deg)>0.01 else sq
    cv.alpha_composite(im,(round(dst[0]-R),round(dst[1]-R)))
SEG_OVERRIDE={("sable","uarm_l"):158,("sable","uarm_r"):158,("sable","farm_l"):142,("sable","farm_r"):142}
def seg(name,part,scale,top=0.07,bottom=0.93):
    if (name,part) in SEG_OVERRIDE: return SEG_OVERRIDE[(name,part)]*scale
    return (bottom-top)*P[name][part].height*scale
def limb(cv,name,part,root,deg,scale,mirror=False):
    piv=(0.5,0.07)
    if name=="sable" and part.startswith("uarm"): piv=(0.68,0.05) if part.endswith("_l") else (0.32,0.05)
    if name=="sable" and part.startswith("farm"): piv=(0.5,0.04)
    paste(cv,name,part,piv,root,deg,scale,mirror)
    L=seg(name,part,scale)
    return np.array(root,float)+np.array([-math.sin(math.radians(deg)),math.cos(math.radians(deg))])*L
def rot(p,c,deg):
    t=math.radians(deg); d=np.array(p,float)-np.array(c,float)
    return np.array(c,float)+np.array([d[0]*math.cos(t)-d[1]*math.sin(t),d[0]*math.sin(t)+d[1]*math.cos(t)])

def render(cv,name,cx,floor_y,t,phase):
    cfg=CFG[name]; sc=cfg["scale"]
    beat=t*2+phase; s=math.sin(beat*math.pi)
    bounce=-7*abs(math.sin(beat*math.pi))
    # pelvis centre height: leg chain straight length minus knee-bend allowance
    leg=(seg(name,"thigh_l",sc)+seg(name,"calf_l",sc)+
         (P[name]["heel_l"].height*0.82)*sc+cfg["hip"][1]*sc)
    pelvis=np.array([cx+9*s,floor_y-leg+16+bounce])
    torso_deg=6*s
    def at(off):  # native offset -> canvas, rotated by torso lean about pelvis
        p=pelvis+np.array(off,float)*sc
        return rot(p,pelvis,torso_deg)
    # hair back (lag)
    lag=5*math.sin(beat*math.pi-0.9)
    paste(cv,name,"hair_back",(0.5,0.5),at(cfg["hair_back"]),torso_deg+lag,sc)
    # legs + heels
    for side,ph in (("l",s),("r",-s)):
        hip=at((cfg["hip"][0]*(-1 if side=="l" else 1),cfg["hip"][1]))
        th=15*ph; knee=limb(cv,name,f"thigh_{side}",hip,th,sc)
        ca=th-24*max(0.0,ph)-4
        ankle=limb(cv,name,f"calf_{side}",knee,ca,sc)
        paste(cv,name,f"heel_{side}",(0.48,0.16),ankle,ca*0.35,sc,mirror=False)
    # pelvis, torso, extras
    paste(cv,name,"pelvis",(0.5,0.5),pelvis,torso_deg*0.5,sc)
    paste(cv,name,"torso",(0.5,0.5),at(cfg["torso"]),torso_deg,sc)
    if name=="sable":
        paste(cv,name,"straps",(0.5,0.5),at((0,-78)),torso_deg*0.75,sc)
    if name=="roxie":
        paste(cv,name,"pendant",(0.5,0.04),at((0,-352)),12*math.sin(beat*math.pi-1.2),sc)
    # arms + hands (behind torso at shoulder, hands land outside silhouette)
    hand="hand_open" if int(t*2+phase)%2==0 else "hand_gesture"
    for side,ph in (("l",s),("r",-s)):
        sh=at((cfg["shoulder"][0]*(-1 if side=="l" else 1),cfg["shoulder"][1]))
        base=14 if side=="l" else -14
        ua=base+34*ph
        elbow=limb(cv,name,f"uarm_{side}",sh,ua,sc)
        fa=ua+(26*math.sin(beat*math.pi*2+(0 if side=="l" else 2.1)))+(18 if side=="l" else -18)
        wrist=limb(cv,name,f"farm_{side}",elbow,fa,sc)
        # hand art: wrist at right edge, fingers left; mirror for right side.
        # rotate so fingers continue the forearm line, slight outward flare.
        paste(cv,name,hand,(0.9,0.38),wrist,fa-78,sc,mirror=(side=="r"))
    # neck, head, hair front
    paste(cv,name,"neck",(0.5,0.5),at(cfg["neck"]),torso_deg,sc)
    head_deg=torso_deg+6*-s
    paste(cv,name,"head",(0.5,0.55),at(cfg["head"]),head_deg,sc)
    paste(cv,name,"hair_front",(0.5,0.5),at(cfg["hair_front"]),head_deg+lag*0.6,sc) if name!="velvet" else None
    return pelvis

yy,xx=np.mgrid[0:H,0:W].astype(np.float32); grad=1-yy/H
bg=np.zeros((H,W,3),np.float32)
bg[...,0]=24+34*grad; bg[...,1]=7+9*grad; bg[...,2]=42+50*grad
dd=np.sqrt(((xx-W/2)/700)**2+((yy-320)/410)**2); glow=np.clip(1-dd,0,1)**2
bg[...,0]+=66*glow; bg[...,1]+=20*glow; bg[...,2]+=44*glow; bg[628:]=[16,5,28]
BG=Image.fromarray(np.clip(bg,0,255).astype(np.uint8)).convert("RGBA")
ov=Image.new("RGBA",(W,H),(0,0,0,0)); dr=ImageDraw.Draw(ov)
for c in (215,640,1065): dr.polygon([(c-32,0),(c+32,0),(c+190,628),(c-190,628)],fill=(255,210,240,24))
dr.line([0,628,W,628],fill=(255,120,200,140),width=3)
BG.alpha_composite(ov.filter(ImageFilter.GaussianBlur(6)))
sh=Image.new("RGBA",(W,H),(0,0,0,0))
for c in (215,640,1065): ImageDraw.Draw(sh).ellipse([c-135,618,c+135,648],fill=(0,0,0,135))
BG.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
# unmoving plaid patterns, screen space
cell=44.; cxg=(xx+(np.floor(yy/cell)%2)*cell/2)%cell-cell/2; cyg=yy%cell-cell/2
d=np.sqrt(cxg*cxg+cyg*cyg)
PAT={"velvet":np.maximum(np.clip(1-np.abs(d-10)/3.5,0,1)*.75,np.clip(1-d/4.5,0,1)),
     "roxie":np.clip(1-np.abs(((xx+yy*0.35)%50)-25)/6,0,1),
     "sable":np.clip(1-d/8,0,1)*0.65}
def outfit_mask(a,name):
    r,g,b=a[...,0],a[...,1],a[...,2]
    if name=="velvet": m=(r>150)&(g>95)&(b<130)&(r-b>80)
    elif name=="roxie": m=(r>160)&(g>80)&(g<180)&(b<110)&(r-b>90)
    else: m=(r>175)&(g>175)&(b>175)&(np.abs(r-b)<30)
    ink=(r<75)&(g<75)&(b<75)
    return (m&~ink).astype(np.float32)
CENTERS={"velvet":228,"roxie":640,"sable":1052}
def frame(t):
    # characters rendered on their own full-frame alpha layer: no window
    layer=Image.new("RGBA",(W,H),(0,0,0,0))
    for i,name in enumerate(["velvet","roxie","sable"]):
        one=Image.new("RGBA",(W,H),(0,0,0,0))
        render(one,name,CENTERS[name],640,t,i*0.66)
        aa=np.asarray(one).astype(np.float32)
        m=outfit_mask(aa,name); comb=(PAT[name]*m*(0.32 if name=="sable" else 0.5))[...,None]
        col=np.array([44,24,10],np.float32)
        aa[...,:3]=aa[...,:3]*(1-comb)+col*comb
        layer.alpha_composite(Image.fromarray(np.clip(aa,0,255).astype(np.uint8),"RGBA"))
    a=np.asarray(layer).astype(np.float32)
    # GATE: no character alpha clipped at frame bounds (invisible window check)
    alpha=a[...,3]
    edge=int((alpha[0]>10).sum()+(alpha[:,0]>10).sum()+(alpha[:,-1]>10).sum())
    if edge: raise RuntimeError(f"GATE FAIL: {edge} character pixels clipped at frame edge t={t}")
    canvas=BG.copy(); canvas.alpha_composite(Image.fromarray(np.clip(a,0,255).astype(np.uint8),"RGBA"))
    return canvas.convert("RGB")
if __name__=="__main__":
    mode=sys.argv[1] if len(sys.argv)>1 else "stills"
    if mode=="stills":
        for i,t in enumerate([0.0,0.25,0.5,0.75]):
            frame(t).save(ROOT/f"still-{i}.png")
        print("stills ok, gate pass")
    else:
        fd=ROOT/"frames"; fd.mkdir(exist_ok=True)
        for f in range(FPS*6): frame(f/FPS).save(fd/f"f{f:04d}.png")
        print("frames",FPS*6,"gate pass all")
