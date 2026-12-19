#!/usr/bin/env python3
"""Chowder moving-texture proof REDO on high-quality material only.
Characters are cut from actual painted concept art (Velvet painted v2 sheet,
Jerome front/laugh/watch panels) with clean alpha keyed from the solid
concept background. No procedural character shapes anywhere.
Chowder effect: outfit pattern is fixed in SCREEN space; the character
moves through it, pattern clipped to the outfit mask from the concept art.
"""
import math, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = pathlib.Path.home()/"workspace/cape-chowder-hq-dec18"
SRC_V = pathlib.Path.home()/"workspace/cape-tekken-duet-dec18/wave3-dancers/concept/velvet-concept-painted-v2.webp"
SRC_J = pathlib.Path.home()/"workspace/cape-tekken-duet-dec18/wave4-chowder/concept"
W,H,FPS,DUR = 1280,720,24,10
N = FPS*DUR

def key_alpha(img, bg, tol=46, feather=1.0):
    """Clean alpha: border-connected dark-purple concept background only."""
    from scipy import ndimage
    a = np.asarray(img.convert("RGB")).astype(np.int16)
    r,g,b = a[...,0],a[...,1],a[...,2]
    cand = (b>=r-6)&(b>g+8)&(r<78)&(g<62)&(b<150)
    lab,n = ndimage.label(cand)
    border = set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]]))) - {0}
    bgmask = np.isin(lab, list(border))
    alpha = np.where(bgmask,0,255).astype(np.uint8)
    out = Image.fromarray(np.dstack([a.astype(np.uint8),alpha]),"RGBA")
    out.putalpha(out.split()[3].filter(ImageFilter.GaussianBlur(feather)))
    return out

def trim(img):
    bbox = img.split()[3].point(lambda v:255 if v>24 else 0).getbbox()
    return img.crop(bbox)

# --- Velvet: 3 painted poses from concept sheet panels ---
sheet = Image.open(SRC_V).convert("RGB"); sw,sh = sheet.size
panels = [(0.004,0.085,0.249,0.948),(0.253,0.085,0.499,0.948),(0.503,0.085,0.749,0.948)]
velvet = []
for (x0,y0,x1,y1) in panels:
    p = sheet.crop((int(sw*x0),int(sh*y0),int(sw*x1),int(sh*y1)))
    bg = np.asarray(p)[4,4]
    velvet.append(trim(key_alpha(p,bg)))
# --- Jerome: front / laugh / watch painted panels ---
jerome = []
for name in ["jerome-front-v1.png","jerome-laugh-v1.png","jerome-watch-v1.png"]:
    p = Image.open(SRC_J/name).convert("RGB")
    p = p.crop((0,0,p.width,int(p.height*0.965)))  # drop caption strip
    bg = np.asarray(p)[4,4]
    jerome.append(trim(key_alpha(p,bg)))

def outfit_mask(img, kind):
    a = np.asarray(img).astype(np.int16); r,g,b,al = a[...,0],a[...,1],a[...,2],a[...,3]
    if kind=="velvet":  # yellow cheetah one-piece
        m = (r>150)&(g>95)&(b<110)&(r-b>90)
    else:               # Jerome purple suit (not skin/shirt/shoes)
        m = (b>r+18)&(b>70)&(r<170)&(g<130)
    m &= al>128
    return Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.0))

def pattern_canvas(kind, t):
    """Screen-space fixed pattern (slow drift only)."""
    yy,xx = np.mgrid[0:H,0:W].astype(np.float32)
    if kind=="velvet":  # cheetah rosettes
        cell=54.0
        cx=(xx+ (np.floor(yy/cell)%2)*cell/2)%cell-cell/2
        cy=yy%cell-cell/2
        d=np.sqrt(cx*cx+cy*cy)
        ring=np.clip(1-np.abs(d-13)/5,0,1)
        core=np.clip(1-d/6,0,1)
        pat=np.maximum(ring*0.85,core)
        col=np.zeros((H,W,3),np.uint8); col[:]=[46,26,10]
        return col, (pat*200).astype(np.uint8)
    else:  # paisley-ish sparkle diamonds for suit + jewelry glint
        cell=46.0
        cx=np.abs((xx%cell)-cell/2); cy=np.abs((yy%cell)-cell/2)
        dia=np.clip(1-(cx+cy)/16,0,1)
        tw=0.55+0.45*np.sin(t*3.0+ (np.floor(xx/cell)+np.floor(yy/cell))*1.7)
        pat=dia*tw
        col=np.zeros((H,W,3),np.uint8); col[:]=[255,205,120]
        return col,(pat*190).astype(np.uint8)

def place(canvas, img, kind, cx, base_y, height, t):
    scale = height/img.height
    im = img.resize((max(1,int(img.width*scale)),height), Image.LANCZOS)
    x = int(cx-im.width/2); y = int(base_y-height)
    # Chowder: blend screen-fixed pattern into outfit region
    mask = outfit_mask(im,kind)
    col,pat = PATTERNS[(kind,int(t*4)%8)]
    # crop pattern at screen position
    px0,py0=max(0,x),max(0,y); px1,py1=min(W,x+im.width),min(H,y+im.height)
    if px1<=px0 or py1<=py0: return
    sub_col = Image.fromarray(col[py0:py1,px0:px1])
    sub_pat = Image.fromarray(pat[py0:py1,px0:px1])
    sub_mask = mask.crop((px0-x,py0-y,px1-x,py1-y))
    comb = np.minimum(np.asarray(sub_pat).astype(np.int16), np.asarray(sub_mask).astype(np.int16)).astype(np.uint8)
    region = im.crop((px0-x,py0-y,px1-x,py1-y)).convert("RGB")
    blended = Image.composite(sub_col, region, Image.fromarray(comb))
    out = blended.convert("RGBA"); out.putalpha(im.crop((px0-x,py0-y,px1-x,py1-y)).split()[3])
    canvas.alpha_composite(out,(px0,py0))

def background(t):
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    grad = 1-yy/H
    img=np.zeros((H,W,3),np.float32)
    img[...,0]=26+38*grad; img[...,1]=8+10*grad; img[...,2]=44+52*grad
    # warm club glow center
    d=np.sqrt(((xx-W/2)/620)**2+((yy-330)/380)**2)
    glow=np.clip(1-d,0,1)**2
    img[...,0]+=70*glow; img[...,1]+=22*glow; img[...,2]+=46*glow
    im=Image.fromarray(np.clip(img,0,255).astype(np.uint8)).convert("RGBA")
    dr=ImageDraw.Draw(im,"RGBA")
    # stage floor sheen + spotlight cones (lighting, not character shapes)
    dr.rectangle([0,600,W,H],fill=(18,6,30,255))
    dr.line([0,600,W,600],fill=(255,120,200,160),width=3)
    for cx in (430,850):
        dr.polygon([(cx-40,0),(cx+40,0),(cx+230,610),(cx-230,610)],fill=(255,210,240,26))
    shadow=Image.new("RGBA",(W,H),(0,0,0,0)); sd=ImageDraw.Draw(shadow)
    for cx in (430,850):
        sd.ellipse([cx-150,596,cx+150,632],fill=(0,0,0,150))
    im.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(14)))
    return im

PATTERNS={(k,i):pattern_canvas(k,i/4) for k in ("velvet","jerome") for i in range(8)}
BG=background(0)
_yy,_xx=np.mgrid[0:H,0:W].astype(np.float32)
VIG=(1-0.38*np.clip(((_xx-W/2)/760)**2+((_yy-H/2)/470)**2-0.25,0,1))[...,None].astype(np.float32)
frames_dir = ROOT/"frames"; frames_dir.mkdir(exist_ok=True)
for f in range(N):
    t=f/FPS
    canvas=BG.copy()
    beat=math.sin(t*math.pi*2*1.0)  # 1Hz dance bounce
    # Velvet pose cycle on the beat (hard pose changes, drawn poses)
    pose = [0,2,1,2][int(t*2)%4]
    vx = 430 + 46*math.sin(t*math.pi)          # travels through fixed pattern
    vy = 612 - abs(beat)*16
    place(canvas, velvet[pose], "velvet", vx, vy, 560, t)
    # Jerome groove: panel swaps + sway through his suit pattern
    jpose = [0,1,0,2][int(t*1)%4] if int(t)%4 else 0
    jx = 850 + 38*math.sin(t*math.pi*0.5+1.2)
    jy = 612 - abs(math.sin(t*math.pi*2+0.6))*8
    place(canvas, jerome[jpose], "jerome", jx, jy, 575, t)
    # post: bloom highlights, vignette, grain, purple-lot grade
    rgb=np.asarray(canvas.convert("RGB")).astype(np.float32)
    hi=np.clip(rgb-165,0,None)*1.6
    bloom=np.asarray(Image.fromarray(np.clip(hi,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))).astype(np.float32)
    rgb=np.clip(rgb+bloom*0.55,0,255)
    rgb*=VIG
    rng=np.random.default_rng(f); rgb+=rng.normal(0,2.6,(H,W,1))
    Image.fromarray(np.clip(rgb,0,255).astype(np.uint8)).save(frames_dir/f"f{f:04d}.png")
print("frames",N,"velvet poses",[v.size for v in velvet],"jerome",[j.size for j in jerome])
