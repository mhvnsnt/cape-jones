s=open('rig7.py').read()

v7 = '''
# --- v7: MESH-SKINNED TRAPEZIUS (owner Dec19 18:42 CST) ---
# Owner-specified BROTHERMAN mesh skinning (opt-in registry). The v6 fan
# sat BEHIND torso/neck, so pivoting still opened a visible gap at the
# neck/shoulder/torso junction. v7: triangulated grid mesh over the
# trap region sampled from rest art, vertices weighted head/shoulder/
# torso bones, warped continuously, drawn OVER torso/neck junction and
# UNDER upper arm/head. Stretch is in the mesh, no butt joint anywhere.
_rest_cache=None
def rest_composite():
    global _rest_cache
    if _rest_cache is not None: return _rest_cache
    c=Image.new("RGBA",(597,1200),(0,0,0,0))
    for n in ["torso","neck","upper_arm_R","upper_arm_L","head"]:
        c.alpha_composite(piece(n),tuple(META[n]["origin"]))
    _rest_cache=c; return c
TRAP_POLY_R=[(298,178),(246,200),(176,232),(108,262),(66,322),(92,392),(172,406),(242,362),(288,326),(298,292)]
def trap_source(side):
    sgn=-1 if side=="R" else 1
    poly=[(298+sgn*(298-x),y) for x,y in TRAP_POLY_R]
    xs=[p[0] for p in poly]; ys=[p[1] for p in poly]
    bbox=(min(xs),min(ys),max(xs),max(ys))
    src=Image.new("RGBA",(bbox[2]-bbox[0],bbox[3]-bbox[1]),(0,0,0,0))
    d=ImageDraw.Draw(src,"RGBA"); lp=[(x-bbox[0],y-bbox[1]) for x,y in poly]
    d.polygon(lp,fill=(232,160,110,255))
    d.polygon([lp[4],lp[5],lp[6],lp[7],lp[8]],fill=(198,118,74,255))
    rest=rest_composite().crop(bbox)
    mask=Image.new("L",src.size,0); ImageDraw.Draw(mask).polygon(lp,fill=255)
    src.paste(rest,(0,0),Image.composite(rest.getchannel("A"),Image.new("L",src.size,0),mask))
    return src,bbox,poly
_trap_cache={}
def draw_trap_mesh(c,side,pose,J,waist,neck,lean,ox,oy):
    if side not in _trap_cache: _trap_cache[side]=trap_source(side)
    src,bbox,poly=_trap_cache[side]
    tilt=pose.get("head_tilt",0); upper=pose.get(f"upper_{side}",0)
    waist0=(298+ox,515+oy); neck0=(298+ox,215+oy)
    sh0=add(JOINTS0[f"sh_{side}"],(ox,oy)); sh=J[f"sh_{side}"]
    def warp(p):
        pc=(p[0]+ox,p[1]+oy)
        d_neck=math.hypot(pc[0]-neck0[0],pc[1]-neck0[1])
        d_sh=math.hypot(pc[0]-sh0[0],pc[1]-sh0[1])
        d_waist=math.hypot(pc[0]-waist0[0],pc[1]-waist0[1])
        wh=math.exp(-d_neck/85.0); ws=math.exp(-d_sh/105.0); wt=0.30+math.exp(-d_waist/320.0)
        tot=wh+ws+wt; wh,ws,wt=wh/tot,ws/tot,wt/tot
        th=add(neck,rot(sub(pc,neck0),lean+tilt))
        ts=add(sh,rot(sub(pc,sh0),lean+upper*0.45))
        tt=add(waist,rot(sub(pc,waist0),lean))
        return (wh*th[0]+ws*ts[0]+wt*tt[0], wh*th[1]+ws*ts[1]+wt*tt[1])
    step=14; mesh=[]
    for gy in range(0,src.height,step):
        for gx in range(0,src.width,step):
            x1=min(gx+step,src.width); y1=min(gy+step,src.height)
            corners=[(bbox[0]+gx,bbox[1]+gy),(bbox[0]+gx,bbox[1]+y1),
                     (bbox[0]+x1,bbox[1]+y1),(bbox[0]+x1,bbox[1]+gy)]
            quad=[]
            for p in corners:
                w=warp(p); quad += [w[0],w[1]]
            mesh.append(((gx,gy,x1,y1),tuple(quad)))
    warped=src.transform(c.size,Image.MESH,mesh,resample=Image.BICUBIC)
    c.alpha_composite(warped,(0,0))
    # ink top edge neck->shoulder follows mesh
    d=ImageDraw.Draw(c,"RGBA"); sgn=-1 if side=="R" else 1
    edge=[warp((298+sgn*t*150,196+t*62)) for t in [i/12 for i in range(13)]]
    d.line(edge,fill=(20,14,10,255),width=5)
    return warp

# --- v7 EXPANDED FLA PIECES (generated sheet, likeness locked) ---
# 6 heads, 8 hands, 6 mouths, 6 eye pairs. Canonical scale/anchor per
# kind, pose-authored view, no per-pose scale/flip overrides.
FLA_HANDS=["thumbsup","peace","rockon","chop","relaxed","beckon","fistpump","point2"]
FLA_HEADS=["grin","smirk","shout","grimace","laugh2","angry"]
FLA_MOUTHS=["grin","smirk","shout","grimace","laugh","frown"]
FLA_EYES=["wide","angry","happy","wink","halflid","glance"]
_fla_cache={}
def fla_piece(cat,name,target_w):
    key=(cat,name)
    if key in _fla_cache: return _fla_cache[key]
    im=Image.open(f"{ROOT}/pieces/fla/{cat}_{name}.png").convert("RGBA")
    bb=im.getchannel("A").getbbox(); im=im.crop(bb)
    if cat=="hand": im=im.crop((0,0,im.width,round(im.height*0.80)))  # wristband seat, stub off
    scale=target_w/im.width
    im=im.resize((round(target_w),round(im.height*scale)),Image.LANCZOS)
    _fla_cache[key]=im; return im
def draw_fla_hand(c,kind,side,wrist,fore_angle):
    im=fla_piece("hand",kind,86.0)
    if side=="L": im=im.transpose(Image.FLIP_LEFT_RIGHT)  # baked L/R, thumb medial
    anchor=(im.width//2,im.height-14); total=180+fore_angle
    S=int(2*max(math.hypot(im.width,im.height),anchor[0],anchor[1]))+20
    lay=Image.new("RGBA",(S,S),(0,0,0,0))
    lay.alpha_composite(im,(round(S/2-anchor[0]),round(S/2-anchor[1])))
    lay=lay.rotate(-total,resample=Image.BICUBIC,center=(S/2,S/2))
    c.alpha_composite(lay,(round(wrist[0]-S/2),round(wrist[1]-S/2)))
    return {"width":im.width,"view":HAND_VIEW[kind]}
def draw_fla_head(c,name,neck,angle):
    im=fla_piece("head",name,188.0); anchor=(im.width//2,im.height-10)
    S=560; lay=Image.new("RGBA",(S,S),(0,0,0,0))
    lay.alpha_composite(im,(round(S/2-anchor[0]),round(S/2-anchor[1])))
    if angle: lay=lay.rotate(-angle,resample=Image.BICUBIC,center=(S/2,S/2))
    c.alpha_composite(lay,(round(neck[0]-S/2),round(neck[1]+8-S/2)))
    return {"width":im.width}
def draw_fla_face(c,neck,angle,mouth,eyes):
    if not mouth and not eyes: return
    im=Image.new("RGBA",(188,191),(0,0,0,0))
    if eyes:
        e=fla_piece("eyes",eyes,152.0); im.alpha_composite(e,(94-e.width//2,84-e.height//2))
    if mouth:
        m=fla_piece("mouth",mouth,118.0); im.alpha_composite(m,(94-m.width//2,142-m.height//2))
    S=560; lay=Image.new("RGBA",(S,S),(0,0,0,0))
    lay.alpha_composite(im,(round(S/2-93),round(S/2-185)))
    if angle: lay=lay.rotate(-angle,resample=Image.BICUBIC,center=(S/2,S/2))
    c.alpha_composite(lay,(round(neck[0]-S/2),round(neck[1]-S/2)))
'''

s=s.replace("def render(pose", v7+"\ndef render(pose")

# remove v6 fan (behind torso = gap), mesh drawn over junction instead
s=s.replace("""    for side in "RL":
        draw_trapezius(c, side, neck, J[f"sh_{side}"], J[f"el_{side}"], waist, lean)
""","")
s=s.replace("""    draw(c, "pelvis", waist, lean*0.4)
""","""    draw(c, "pelvis", waist, lean*0.4)
    for side in "RL":
        draw_trap_mesh(c, side, pose, J, waist, neck, lean, ox, oy)
""")
# hands: fla kinds
s=s.replace("""        if kind == "contour": draw(c, f"hand_{side}", J[f"wr_{side}"], ang[f"fore_{side}"])
        else: draw_swap_hand(c, kind, side, J[f"wr_{side}"], ang[f"fore_{side}"])""",
"""        if kind == "contour": draw(c, f"hand_{side}", J[f"wr_{side}"], ang[f"fore_{side}"])
        elif kind in FLA_HANDS: draw_fla_hand(c, kind, side, J[f"wr_{side}"], ang[f"fore_{side}"])
        else: draw_swap_hand(c, kind, side, J[f"wr_{side}"], ang[f"fore_{side}"])""")
# head expr + mouth/eyes
s=s.replace("""    hk = pose.get("head", "contour")
    if hk == "contour":
        draw(c, "head", neck, lean + pose.get("head_tilt", 0))
        draw_face(c, neck, lean + pose.get("head_tilt", 0),
                  pose.get("blink", 0), pose.get("viseme", "rest"))
    else: draw_swap_head(c, hk, neck, lean + pose.get("head_tilt", 0))""",
"""    hk = pose.get("head", "contour"); ha = lean + pose.get("head_tilt", 0)
    if pose.get("head_expr"):
        draw_fla_head(c, pose["head_expr"], neck, ha)
    elif hk == "contour":
        draw(c, "head", neck, ha)
        draw_face(c, neck, ha, pose.get("blink", 0), pose.get("viseme", "rest"))
        draw_fla_face(c, neck, ha, pose.get("mouth_expr"), pose.get("eye_expr"))
    else: draw_swap_head(c, hk, neck, ha)""")

# poses v7 additions
s=s.replace(''' "head_turn":''',''' "trap_stress": {"shrug_R": 34, "shrug_L": 6, "head_tilt": -26, "lean": 6,
                "upper_R": 120, "upper_L": -45, "fore_R": 40, "fore_L": -30,
                "hand_R": "thumbsup", "hand_L": "peace", "head_expr": "grin"},
 "expr_shout": {"head_expr": "shout", "upper_R": 70, "upper_L": -70,
                "fore_R": 90, "fore_L": -90, "hand_R": "rockon", "hand_L": "rockon"},
 "expr_angry": {"head_expr": "angry", "lean": 5, "upper_R": 30, "upper_L": -30,
                "fore_R": 55, "fore_L": -55, "hand_R": "fistpump", "hand_L": "chop"},
 "face_swap": {"mouth_expr": "laugh", "eye_expr": "happy",
               "hand_R": "beckon", "hand_L": "relaxed",
               "upper_R": 38, "fore_R": 42, "upper_L": -24, "fore_L": -18},
 "head_turn":''')
s=s.replace('poses-v6.jpg','poses-v7.jpg')
open('rig7.py','w').write(s)
print("patched")
