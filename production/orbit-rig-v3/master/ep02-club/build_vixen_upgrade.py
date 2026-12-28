#!/usr/bin/env python3
"""VIXEN upgrade: real clean-alpha separation, moving lights, graded money, posed moving Cape.
Owner defects Dec28: lights not moving, baked floating money, flat FX/money, stiff rig.
Preserves liked key card exact as source base. — Muse Cape (VIXEN upgrade all lane)"""
import json, math, hashlib, random, subprocess, shutil
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageChops

ROOT = Path.home()/"workspace/cape-jones-rig"
SRC = ROOT/"proof/ep02-club/key-card-wide-vixen-magenta.jpg"
LAY = ROOT/"master/ep02-club/layers-upgrade"; LAY.mkdir(parents=True, exist_ok=True)
PROOF = ROOT/"proof/ep02-club"
random.seed(28); np.random.seed(28)

base = Image.open(SRC).convert("RGB"); W,H = base.size  # 2048x1152

# ---------- 1. CLEAN PLATE: remove baked airborne money by diffusion inpaint ----------
# bill centres read off key card (airborne only; floor money on stage stays - it belongs there)
bills = [(925,95,70,42,-25),(1315,195,80,45,20),(1195,255,55,32,35),(748,288,62,38,-30),
         (738,452,48,30,40),(722,518,42,28,-35),(468,452,95,58,-28),(1038,542,88,55,-32),
         (1232,538,72,42,28),(642,642,58,36,30),(698,678,46,28,-20),(928,702,62,38,-30),
         (668,812,58,36,25),(572,878,64,38,-15),(1158,150,40,26,15),(1510,355,58,34,-20)]
arr = np.asarray(base).astype(np.float32)
mask = np.zeros((H,W), bool)
yy,xx = np.mgrid[0:H,0:W]
for cx,cy,rx,ry,ang in bills:
    a=math.radians(ang); dx,dy=xx-cx,yy-cy
    u=dx*math.cos(a)+dy*math.sin(a); v=-dx*math.sin(a)+dy*math.cos(a)
    mask |= (u/rx)**2+(v/ry)**2 < 1.0
# plus colour-detect every green airborne bill (floor money y>760 on stage kept)
ba=arr.astype(int); green=(ba[...,1]>ba[...,0]+14)&(ba[...,1]>ba[...,2]+6)&(ba[...,1]>55)
air=np.zeros((H,W),bool); air[:760,:]=True
gm=Image.fromarray(((green&air)*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(21))
mask |= np.asarray(gm)>0
# Laplace diffusion inpaint per connected bbox region (whole mask, vectorised)
known = ~mask
img = arr.copy()
img[mask] = np.array([70,10,80],dtype=np.float32)
for it in range(600):
    avg = (np.roll(img,1,0)+np.roll(img,-1,0)+np.roll(img,1,1)+np.roll(img,-1,1))/4.0
    img[mask] = avg[mask]
# restore texture: add high-freq from a shifted copy inside mask only
shifted = np.roll(arr, 37, axis=1)
hf = arr - np.asarray(base.filter(ImageFilter.GaussianBlur(6))).astype(np.float32)
img[mask] = np.clip(img[mask] + np.roll(hf,37,axis=1)[mask]*0.8, 0, 255)
clean = Image.fromarray(img.astype(np.uint8))
clean.save(LAY/"L0-cleanplate-no-baked-money.png")
print("clean plate: inpainted", int(mask.sum()), "px,", len(bills), "baked bills removed")

def shaped_mask(poly, feather=2):
    m=Image.new("L",(W,H),0); ImageDraw.Draw(m).polygon(poly,fill=255)
    return m.filter(ImageFilter.GaussianBlur(feather)) if feather else m

# ---------- 2. REAL SEPARATION: shaped clean-alpha pieces from clean plate ----------
def cut(poly, name, feather=2):
    out=clean.convert("RGBA"); out.putalpha(shaped_mask(poly,feather)); out.save(LAY/name); return out

# L1 midground stage/bar/booths (below mezzanine, above fg rail)
L1 = cut([(0,470),(700,455),(1050,480),(2048,455),(2048,880),(1500,820),(950,860),(350,840),(0,800)],
         "L1-midground-stage-bar-booths.png")
# L2 foreground railing: colour-segmented true gaps (dark iron + neon rail kept, floor-through-gaps dropped)
rail_top = [(0,790),(520,930),(900,1030),(1450,875),(2048,715)]
region = np.asarray(shaped_mask(rail_top+[(2048,H),(0,H)],0))>0
ca = np.asarray(clean).astype(int); r,g,b = ca[...,0],ca[...,1],ca[...,2]
lum=(r+g+b)/3
neon = (r>120)&(b>60)&(g<110)                    # pink neon rail / table candles
iron = lum<52                                      # dark ironwork
tables = np.zeros((H,W),bool); tables[980:,:520]=True; tables[1000:,1600:]=True
keep = region & (neon | iron | (tables & (lum<150)))
km = Image.fromarray((keep*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(3))
km = km.filter(ImageFilter.GaussianBlur(1.2))
L2 = clean.convert("RGBA"); L2.putalpha(km); L2.save(LAY/"L2-foreground-railing-truegap.png")
print("railing true-gap alpha coverage %.3f of region" % ((np.asarray(km)>10)[region].mean()))
# disco ball separate piece (ellipse cutout, feathered)
disco_box=(255,25,445,215)
db=clean.crop(disco_box).convert("RGBA")
dm=Image.new("L",db.size,0); ImageDraw.Draw(dm).ellipse([8,8,db.width-8,db.height-8],fill=255)
db.putalpha(dm.filter(ImageFilter.GaussianBlur(3))); db.save(LAY/"FX-disco-ball-piece.png")
# neon sign glow piece: bright pink extraction, blurred (screen layer, pulses)
sign=clean.crop((980,120,1740,430))
sa=np.asarray(sign).astype(int)
smask=((sa[...,0]>150)&(sa[...,2]>90)&(sa[...,1]<130)).astype(np.uint8)*255
glow=Image.new("RGBA",sign.size,(255,40,180,0)); glow.putalpha(Image.fromarray(smask))
glow=glow.filter(ImageFilter.GaussianBlur(14)); glow.save(LAY/"FX-neon-sign-glow.png")

# ---------- 3. PAINTED SHADED MONEY SPRITE (gradient, fold, engraving, rim light) ----------
def money_sprite():
    w,h=300,150; im=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    # body gradient dark->light green with centre fold shading
    px=np.zeros((h,w,4),np.uint8)
    for x in range(w):
        fold=0.72+0.28*math.cos((x/w-0.5)*math.pi)      # fold highlight centre
        edge=1.0-0.25*abs(x/w-0.5)*2
        for y in range(h):
            v=fold*edge*(0.9+0.1*y/h)
            px[y,x]=[int(105*v),int(150*v),int(95*v),255]
    im=Image.fromarray(px); d=ImageDraw.Draw(im)
    d.rounded_rectangle([3,3,w-4,h-4],8,outline=(52,88,52,255),width=5)
    d.rounded_rectangle([14,14,w-15,h-15],6,outline=(70,110,66,220),width=2)
    d.ellipse([w//2-42,22,w//2+42,h-22],outline=(58,96,56,255),width=4)
    d.ellipse([w//2-30,34,w//2+30,h-34],fill=(88,128,80,160))
    for cx,cy in [(36,36),(w-36,36),(36,h-36),(w-36,h-36)]:
        d.ellipse([cx-20,cy-20,cx+20,cy+20],outline=(58,96,56,255),width=3)
    # engraved lines
    for i in range(6):
        d.line([26,34+i*15,86,34+i*15],fill=(66,104,62,150),width=2)
        d.line([w-86,34+i*15,w-26,34+i*15],fill=(66,104,62,150),width=2)
    # rim light: magenta top edge, cyan bottom edge (club grade baked into sprite edges)
    d.line([6,5,w-7,5],fill=(255,90,210,255),width=4)
    d.line([6,h-6,w-7,h-6],fill=(90,210,255,200),width=3)
    # alpha rounded corners
    m=Image.new("L",(w,h),0); ImageDraw.Draw(m).rounded_rectangle([2,2,w-3,h-3],9,fill=255)
    im.putalpha(m.filter(ImageFilter.GaussianBlur(1)))
    return im
bill=money_sprite(); bill.save(LAY/"FX-money-bill-painted.png")

def grade_bill(im, color, amt):
    """Colour-grade a bill toward club light colour, keep shading."""
    ov=Image.new("RGBA",im.size,color+(255,))
    out=Image.blend(im,ov,amt); out.putalpha(im.split()[3]); return out

# ---------- 4. CAPE RIG POSED + MOVING (baked front rig pieces, club groove) ----------
RIG=ROOT/"master/baked-rig"; M=json.load(open(RIG/"baked-rig.json")); B=M["baked"]; S=M["scale"]
def loadp(f):
    im=Image.open(RIG/"pieces"/f).convert("RGBA")
    return im.resize((max(1,int(im.size[0]*S)),max(1,int(im.size[1]*S))),Image.LANCZOS)
def paste_at(c,f,bob,sway=0):
    im=loadp(f); c.alpha_composite(im,(int(M["centre_x"]-im.size[0]/2+sway),int(B["body_pieces_top_y"][f]+bob)))
def limb(c,f,joint,angle,anchor):
    im=loadp(f); layer=Image.new("RGBA",tuple(M["canvas"]),(0,0,0,0))
    layer.paste(im,(int(joint[0]-anchor[0]*S),int(joint[1]-anchor[1]*S)),im)
    c.alpha_composite(layer.rotate(angle,center=joint,expand=False))
def cap(c,f,joint):
    im=loadp(f); c.alpha_composite(im,(int(joint[0]-im.size[0]/2),int(joint[1]-im.size[1]/2)))
def rotv(v,a):
    r=math.radians(a); x,y=v; return (x*math.cos(r)+y*math.sin(r),-x*math.sin(r)+y*math.cos(r))
MOUTHS=["Mouth_Smile_Clean.png","Mouth_Open_Clean.png","Mouth_Smile_Clean.png","Mouth_Teeth_Clean.png"]

def cape_frame(f):
    beat=(f%24)/24.0; ph=beat*2*math.pi
    sway=math.sin(ph); bob=int(-16*abs(math.sin(ph)))          # groove bounce on beat
    c=Image.new("RGBA",tuple(M["canvas"]),(0,0,0,0))
    # cape behind, swaying opposite body (lag)
    cape_layer=Image.new("RGBA",tuple(M["canvas"]),(0,0,0,0))
    paste_at(cape_layer,"Cape_Back_Main.png",bob,int(-14*math.sin(ph-0.7)))
    c.alpha_composite(cape_layer.rotate(3.5*math.sin(ph-0.7),center=(550,430),expand=False))
    # legs: step-touch groove
    for side,key in (("L","leg_L"),("R","leg_R")):
        sgn=-1 if side=="L" else 1
        hip=(B["joints"][f"hip_{side}"][0],B["joints"][f"hip_{side}"][1]+bob); a=B["anchors"][key]
        vec=(a["ball"][0]-a["upper_anchor"][0],a["ball"][1]-a["upper_anchor"][1]); up,low,cp=B["limb_pieces"][key]
        ua=sgn*13+sway*7; limb(c,up,hip,ua,a["upper_anchor"])
        rv=rotv(vec,ua); knee=(hip[0]+rv[0]*S,hip[1]+rv[1]*S)
        limb(c,low,knee,sgn*9-sway*8,a["lower_anchor"]); cap(c,cp,knee)
    # arms: one up throwing money / waving, other grooving low (asymmetric, alive)
    elbows={}
    arm_pose={"L":(-152+18*math.sin(ph), -42+24*math.sin(ph+0.5)),   # left arm up, wave
              "R":(46+14*math.sin(ph+math.pi), 58+18*math.sin(ph+2.2))}  # right arm low groove
    for side,key in (("L","arm_L"),("R","arm_R")):
        a=B["anchors"][key]; vec=(a["ball"][0]-a["upper_anchor"][0],a["ball"][1]-a["upper_anchor"][1])
        sh=(B["joints"][f"shoulder_{side}"][0],B["joints"][f"shoulder_{side}"][1]+bob)
        limb(c,B["limb_pieces"][key][0],sh,arm_pose[side][0],a["upper_anchor"])
        rv=rotv(vec,arm_pose[side][0]); elbows[side]=(sh[0]+rv[0]*S,sh[1]+rv[1]*S)
    for f_ in ("Pelvis.png","Cape_Collar.png","Torso_Chest.png","Belt_Overlay.png"):
        paste_at(c,f_,bob,int(6*sway))
    for side,key in (("L","arm_L"),("R","arm_R")):
        limb(c,B["limb_pieces"][key][1],elbows[side],arm_pose[side][1],B["anchors"][key]["lower_anchor"])
        cap(c,B["limb_pieces"][key][2],elbows[side])
    # head tilt to beat
    head=Image.new("RGBA",tuple(M["canvas"]),(0,0,0,0))
    paste_at(head,"Neck.png",bob,int(6*sway))
    im=loadp("Head_Front.png"); head.alpha_composite(im,(int(550-im.size[0]/2+6*sway),int(B["body_pieces_top_y"]["Head_Front.png"]+bob)))
    mouth=MOUTHS[(f//12)%4]; mw=B["mouth"]["widths"][mouth]
    m=Image.open(RIG/"pieces"/mouth).convert("RGBA"); m=m.resize((mw,max(1,int(m.size[1]*mw/m.size[0]))),Image.LANCZOS)
    head.alpha_composite(m,(int(550-mw/2+6*sway),int(370+bob-m.size[1]/2)))
    c.alpha_composite(head.rotate(5*math.sin(ph),center=(550,430+bob),expand=False))
    return c

def grade_character(im, color, amt):
    """Club grade: tint shadows toward light, keep highlights, magenta rim glow."""
    alpha=im.split()[3]
    ov=Image.new("RGBA",im.size,color+(255,))
    graded=Image.blend(im,ov,amt); graded.putalpha(alpha)
    # rim: silhouette glow behind, offset toward light
    sil=Image.new("RGBA",im.size,color+(0,)); sil.putalpha(alpha.point(lambda a:int(a*0.85)))
    sil=sil.filter(ImageFilter.GaussianBlur(9))
    out=Image.new("RGBA",im.size,(0,0,0,0))
    out.alpha_composite(sil,(-7,-5)); out.alpha_composite(graded)
    return out

# ---------- 5. MOVING LIGHTS / POST (volumetric beams, haze, disco, bloom) ----------
FIXTURES=[(585,95),(835,80),(1085,70),(1300,60)]  # ceiling spot positions on plate
def beam_layer(f, colors):
    """Sweeping volumetric cones: gradient alpha, hot core, floor pool. Actually moves."""
    layer=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(layer)
    pools=Image.new("RGBA",(W,H),(0,0,0,0)); pd=ImageDraw.Draw(pools)
    for i,(fx,fy) in enumerate(FIXTURES):
        sweep=math.sin(f/24*math.pi + i*1.7)            # each fixture own phase
        tx=fx + sweep*430 + (i-1.5)*60; ty=790
        col=colors[i%len(colors)]
        # cone with length gradient: stacked slices fading down
        for s in range(26):
            t0,t1=s/26,(s+1)/26
            cx0,cy0=fx+(tx-fx)*t0, fy+(ty-fy)*t0; cx1,cy1=fx+(tx-fx)*t1, fy+(ty-fy)*t1
            w0,w1=16+150*t0,16+150*t1
            a=int(58*(1-t0)**1.4)+5
            d.polygon([(cx0-w0,cy0),(cx0+w0,cy0),(cx1+w1,cy1),(cx1-w1,cy1)],fill=col+(a,))
        # hot core
        d.polygon([(fx-7,fy),(fx+7,fy),(tx+42,ty),(tx-42,ty)],fill=(255,235,250,46))
        # fixture glow + floor pool where beam lands
        d.ellipse([fx-46,fy-46,fx+46,fy+46],fill=col+(150,))
        pd.ellipse([tx-230,ty-52,tx+230,ty+52],fill=col+(72,))
    layer=layer.filter(ImageFilter.GaussianBlur(13))
    pools=pools.filter(ImageFilter.GaussianBlur(38))
    out=Image.new("RGBA",(W,H),(0,0,0,0)); out.alpha_composite(pools); out.alpha_composite(layer)
    return out

def haze_layer(f):
    rng=np.random.default_rng(7)
    small=rng.random((36,64)).astype(np.float32)
    im=Image.fromarray((small*255).astype(np.uint8)).resize((W,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur(46))
    a=np.asarray(im).astype(np.float32)
    a=np.clip((a-95)*1.1,0,46)
    ey=np.minimum(np.arange(H),np.arange(H)[::-1])/220; ex=np.minimum(np.arange(W),np.arange(W)[::-1])/300
    a=a*np.clip(ey,0,1)[:,None]*np.clip(ex,0,1)[None,:]
    out=np.zeros((H,W,4),np.uint8); out[...,0]=255; out[...,1]=110; out[...,2]=220; out[...,3]=a.astype(np.uint8)
    lay=Image.fromarray(out)
    # drift two copies opposite directions
    canvas=Image.new("RGBA",(W,H),(0,0,0,0))
    canvas.alpha_composite(lay,(int(90*math.sin(f/48*math.pi)),int(14*math.sin(f/31))))
    canvas.alpha_composite(lay,(int(-120*math.sin(f/57*math.pi+1)),40))
    return canvas

def disco_spots(f):
    """Rotating disco-ball light spots across walls/floor."""
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    rng=random.Random(99)
    for i in range(150):
        ang=rng.uniform(0,6.28)+f*0.055; rad=rng.uniform(120,1050)
        x=350+math.cos(ang)*rad*1.35; y=120+abs(math.sin(ang))*rad*0.78
        if 0<x<W and 0<y<H:
            r=rng.uniform(3,11)*(0.6+rad/1100)
            col=rng.choice([(255,120,220),(150,220,255),(255,255,255),(200,140,255)])
            d.ellipse([x-r,y-r*0.6,x+r,y+r*0.6],fill=col+(rng.randint(60,170),))
    return lay.filter(ImageFilter.GaussianBlur(2.5))

def bloom(im, thresh=165, amt=0.55):
    a=np.asarray(im.convert("RGB")).astype(np.float32)
    bright=np.clip(a-thresh,0,None)* (255/(255-thresh))
    glow=Image.fromarray(bright.astype(np.uint8)).filter(ImageFilter.GaussianBlur(16))
    return ImageChops.screen(im.convert("RGB"), ImageEnhance.Brightness(glow).enhance(amt))

# light colour cycle magenta -> purple -> cyan -> magenta over loop
def light_color(f):
    stops=[(255,45,185),(165,70,255),(55,195,255),(255,45,185)]
    t=(f%144)/144*3; i=int(t); u=t-i
    return tuple(int(stops[i][k]+(stops[i+1][k]-stops[i][k])*u) for k in range(3))

# ---------- 6. COMPOSITE 144f ----------
FR=144
frames_dir=PROOF/"frames-vixen-upgrade"; shutil.rmtree(frames_dir,ignore_errors=True); frames_dir.mkdir()
# money instances: depth, phase
rng=random.Random(41)
money=[{"x":rng.uniform(0,W),"y":rng.uniform(-H,0),"sp":rng.uniform(3.2,6.5),"sw":rng.uniform(20,70),
        "ph":rng.uniform(0,6.28),"rot":rng.uniform(-40,40),"rs":rng.uniform(-4,4),
        "sc":rng.uniform(0.20,0.40),"front":i%3==0} for i in range(34)]
L0=clean.convert("RGBA")
for f in range(FR):
    col=light_color(f); col2=light_color(f+48)
    cam=math.sin(f/FR*2*math.pi)          # slow camera sway, parallax by depth
    push=1.0+0.035*(f/FR)                  # slow push-in
    canvas=Image.new("RGBA",(W,H),(12,2,22,255))
    canvas.alpha_composite(L0,(int(-8*cam),0))
    canvas.alpha_composite(L1,(int(-18*cam),int(3*cam)))
    # neon glow pulse (screen)
    pulse=0.55+0.45*math.sin(f/24*math.pi*2)
    g=glow.copy(); g.putalpha(g.split()[3].point(lambda a:int(a*pulse)))
    canvas.alpha_composite(g,(980+int(-8*cam),120))
    # disco ball piece slowly rotating sparkle = spots layer + ball glow pulse
    canvas.alpha_composite(db,(disco_box[0]+int(-8*cam),disco_box[1]))
    canvas.alpha_composite(disco_spots(f))
    # moving beams + haze (behind character, in the room air)
    canvas.alpha_composite(beam_layer(f,[col,col2,col,col2]))
    canvas.alpha_composite(haze_layer(f))
    # money BEHIND railing, graded + shaded, flutter flip
    def draw_money(front):
        for m in money:
            if m["front"]!=front: continue
            y=(m["y"]+f*m["sp"]*4)%(H+220)-110
            x=m["x"]+m["sw"]*math.sin(f/13+m["ph"])+cam*(70 if front else 38)
            flip=abs(math.cos(f/7.5+m["ph"]))            # flutter: bill turns edge-on
            wdt=max(10,int(300*m["sc"]*(0.25+0.75*flip))); hgt=int(150*m["sc"])
            b=grade_bill(bill,col,0.20 if not front else 0.15).resize((wdt,hgt),Image.LANCZOS)
            b=b.rotate(m["rot"]+f*m["rs"]*0.4,expand=True,resample=Image.BICUBIC)
            if not front: b=b.filter(ImageFilter.GaussianBlur(1.1))   # depth
            # soft drop shadow
            sh=Image.new("RGBA",b.size,(0,0,0,0)); sh.putalpha(b.split()[3].point(lambda a:int(a*0.4)))
            sh=sh.filter(ImageFilter.GaussianBlur(7))
            canvas.alpha_composite(sh,(int(x)+10,int(y)+16))
            canvas.alpha_composite(b,(int(x),int(y)))
    draw_money(False)
    # Cape posed/moving, graded, feet on dance floor, behind fg railing
    ch=cape_frame(f); ch=ch.crop(ch.getbbox())
    target_h=600; ch=ch.resize((int(ch.width*target_h/ch.height),target_h),Image.LANCZOS)
    ch=grade_character(ch,col,0.17)
    cx=int(1010-ch.width/2-46*cam); cy=858-target_h
    # contact shadow pool under feet, tinted by light
    pool=Image.new("RGBA",(520,110),(0,0,0,0)); pd=ImageDraw.Draw(pool)
    pd.ellipse([10,18,510,92],fill=(0,0,0,150)); pool=pool.filter(ImageFilter.GaussianBlur(20))
    canvas.alpha_composite(pool,(cx+ch.width//2-260,838))
    canvas.alpha_composite(ch,(cx,cy))
    # foreground railing true-gap in front (fastest parallax)
    canvas.alpha_composite(L2,(int(-34*cam),int(4*cam)))
    draw_money(True)
    # front haze wisp + bloom post (not flat)
    canvas.alpha_composite(haze_layer(f+70))
    out=bloom(canvas,175,0.42)
    # vignette
    vig=np.zeros((H,W),np.float32); yy2,xx2=np.mgrid[0:H,0:W]
    d2=((xx2-W/2)/(W*0.72))**2+((yy2-H/2)/(H*0.72))**2
    vig=np.clip(1-0.34*np.clip(d2-0.35,0,None),0.55,1)
    out=Image.fromarray((np.asarray(out).astype(np.float32)*vig[...,None]).astype(np.uint8))
    # push-in crop
    cw,chh=int(W/push),int(H/push); x0,y0=(W-cw)//2,(H-chh)//2
    out.crop((x0,y0,x0+cw,y0+chh)).resize((1280,720),Image.LANCZOS).save(frames_dir/f"f{f:03d}.jpg",quality=90)
    if f in (12,60,108):
        out.resize((1280,720),Image.LANCZOS).save(PROOF/f"proof-upgrade-frame-{f}.jpg",quality=92)
print("frames",FR)

subprocess.run(["ffmpeg","-y","-framerate","24","-i",str(frames_dir/"f%03d.jpg"),
                "-c:v","libx264","-pix_fmt","yuv420p","-crf","15",
                str(PROOF/"vixen-layered-upgrade-proof.mp4")],check=True,capture_output=True)

# exploded sheet on checker (clean alpha proof)
def checker(w,h):
    im=Image.new("RGB",(w,h),(42,42,42)); d=ImageDraw.Draw(im)
    for y in range(0,h,30):
        for x in range(0,w,30):
            if (x//30+y//30)%2: d.rectangle([x,y,x+29,y+29],fill=(74,74,74))
    return im
sheet=checker(1600,1080)
pieces=[("L0-cleanplate-no-baked-money.png",None),("L1-midground-stage-bar-booths.png",None),
        ("L2-foreground-railing-truegap.png",None),("FX-disco-ball-piece.png",(380,380)),
        ("FX-neon-sign-glow.png",(760,310)),("FX-money-bill-painted.png",(600,300))]
for i,(n,sz) in enumerate(pieces):
    im=Image.open(LAY/n); im.thumbnail(sz or (790,440))
    x,y=(i%2)*800+5,(i//2)*360+5
    sheet.paste(im,(x,y),im if im.mode=="RGBA" else None)
sheet.save(PROOF/"layers-upgrade-exploded-sheet.jpg",quality=90)

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
manifest={
 "club":"VIXEN","status":"VERDICT OWED not approved",
 "key_card_preserved":{"file":"proof/ep02-club/key-card-wide-vixen-magenta.jpg","sha256":sha(SRC)},
 "owner_defects_addressed":["lights actually move: 4 sweeping volumetric beams own phase + floor pools + disco spots rotate + neon pulse + haze drift",
   "baked floating money removed: 16 airborne bills diffusion-inpainted clean plate (floor money kept)",
   "clean alpha separate pieces: L0 clean plate / L1 stage-bar-booths shaped / L2 railing colour-segmented true-gap / disco ball piece / neon glow piece / painted money sprite",
   "money painted shaded gradient+fold+engraving+magenta/cyan rim, graded per light colour, flutter flip, depth blur, drop shadow",
   "lighting/post not flat: volumetric gradient beams, bloom, vignette, haze, disco spots, colour cycle magenta-purple-cyan",
   "Cape baked front rig posed club groove: arm up wave, low arm groove, step-touch legs, head tilt, cape lag sway, bounce, mouth swaps; graded + rim + contact shadow"],
 "layers":[{"file":n,"sha256":sha(LAY/n)} for n in sorted(p.name for p in LAY.glob("*.png"))],
 "proof":"proof/ep02-club/vixen-layered-upgrade-proof.mp4 144f/24fps 1280x720",
 "honest_defects":["baked beams in key card still visible under moving beams (clean plate kept them; removing = repaint)",
   "railing segmentation is colour-keyed from plate, not hand-cut ironwork; some table/floor pixels may ride along",
   "area plates bar/stairs/outside still single plates, not separated this lane",
   "money sprite painted procedural, not hand-painted bill art"],
 "signature":"— Muse Cape (VIXEN upgrade all lane)"}
(ROOT/"master/ep02-club/vixen-upgrade-manifest.json").write_text(json.dumps(manifest,indent=2))
print("done")
