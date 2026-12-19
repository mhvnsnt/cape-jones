#!/usr/bin/env python3
"""Chowder moving-texture proof for Cape Jones (wave4, Dec 18 2026).
SCREEN-SPACE RULE: every pattern is a full-frame 1280x720 image generated ONCE.
Per frame we only move the SHAPE MASK; pattern pixels are sampled in screen
coordinates, so the pattern stays fixed while shapes move through it.
Original characters only. Dancers reuse wave3 dancers.py silhouette mode.
"""
import sys, os, math, random
sys.path.insert(0, os.path.expanduser(
    '~/workspace/cape-tekken-duet-dec18/wave3-dancers/.pylibs'))
sys.path.insert(0, os.path.expanduser(
    '~/workspace/cape-tekken-duet-dec18/wave3-dancers/source'))
import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from dancers import Dancer, dance_pose

W, H, FPS = 1280, 720, 24
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
INK = (18, 8, 26)
random.seed(18)

# ---------------- full-frame screen-space patterns (generated once) --------
def tile_pattern(tile, tw, th):
    img = Image.new('RGB', (W, H))
    for y in range(0, H, th):
        for x in range(0, W, tw):
            img.paste(tile, (x, y))
    return img

def damask():
    t = Image.new('RGB', (160, 160), (122, 18, 74))
    d = ImageDraw.Draw(t)
    for cx, cy in [(0, 0), (160, 0), (0, 160), (160, 160), (80, 80)]:
        d.polygon([(cx, cy-52), (cx+34, cy), (cx, cy+52), (cx-34, cy)],
                  fill=(168, 32, 102), outline=(240, 190, 90), width=3)
        d.polygon([(cx, cy-30), (cx+18, cy), (cx, cy+30), (cx-18, cy)],
                  fill=(92, 10, 58))
        d.ellipse([cx-8, cy-8, cx+8, cy+8], fill=(255, 214, 120))
        for a in range(0, 360, 45):
            px, py = cx+44*math.cos(math.radians(a)), cy+44*math.sin(math.radians(a))
            d.ellipse([px-5, py-5, px+5, py+5], fill=(255, 150, 200))
    for cx, cy in [(80, 0), (0, 80), (160, 80), (80, 160)]:
        d.ellipse([cx-7, cy-7, cx+7, cy+7], fill=(240, 190, 90))
    return tile_pattern(t, 160, 160)

def paisley():
    t = Image.new('RGB', (104, 104), (44, 16, 74))   # deep plum suit
    d = ImageDraw.Draw(t)
    def drop(cx, cy, s, col, flip=1):
        pts = []
        for i in range(41):
            a = i/40*2*math.pi
            r = s*(0.62+0.38*math.sin(a))
            pts.append((cx+flip*r*math.cos(a)*0.72, cy+r*math.sin(a)-s*0.25*math.cos(a)))
        d.polygon(pts, fill=col)
        d.ellipse([cx-4, cy-4, cx+4, cy+4], fill=(255, 225, 150))
    for cx, cy in [(0, 0), (104, 0), (0, 104), (104, 104)]:
        drop(cx, cy, 30, (196, 140, 44))
    drop(52, 52, 34, (214, 64, 140), flip=-1)
    drop(52, 52, 20, (120, 40, 160), flip=-1)
    for cx, cy in [(52, 0), (0, 52), (104, 52), (52, 104)]:
        d.ellipse([cx-5, cy-5, cx+5, cy+5], fill=(90, 220, 210))
    return tile_pattern(t, 104, 104)

def sparkle(base, cols, cell=26, seed=5):
    rnd = random.Random(seed)
    img = Image.new('RGB', (W, H), base)
    d = ImageDraw.Draw(img)
    for y in range(-cell, H+cell, cell):
        for x in range(-cell, W+cell, cell):
            cx, cy = x+cell//2, y+cell//2
            c = cols[rnd.randrange(len(cols))]
            d.polygon([(cx, cy-cell//2), (cx+cell//2, cy), (cx, cy+cell//2),
                       (cx-cell//2, cy)], fill=c, outline=(255, 255, 255))
            d.polygon([(cx, cy-cell//2), (cx+cell//2, cy), (cx, cy)],
                      fill=tuple(min(255, v+55) for v in c))
    return img

def cape_stars():
    t = Image.new('RGB', (140, 140), (74, 10, 54))
    d = ImageDraw.Draw(t)
    for cx, cy in [(35, 35), (105, 105), (105, 35), (35, 105)]:
        pts = []
        for i in range(10):
            a = -math.pi/2 + i*math.pi/5
            r = 17 if i % 2 == 0 else 7
            pts.append((cx+r*math.cos(a), cy+r*math.sin(a)))
        d.polygon(pts, fill=(255, 205, 80))
    d.ellipse([64, 64, 76, 76], fill=(120, 230, 255))
    return tile_pattern(t, 140, 140)

def animal(kind):
    img = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(img)
    rnd = random.Random(hash(kind) & 9999)
    if kind == 'tiger':
        d.rectangle([0, 0, W, H], fill=(238, 124, 32))
        for x in range(-60, W+60, 50):
            pts = [(x+26*math.sin(y/90.0+x), y) for y in range(-20, H+21, 24)]
            d.line(pts, fill=(26, 14, 10), width=11)
            pts2 = [(x+30+20*math.sin(y/70.0+x*2), y) for y in range(-20, H+21, 24)]
            d.line(pts2, fill=(250, 170, 70), width=7)
    else:
        base = (227, 174, 58) if kind == 'cheetah' else (233, 230, 236)
        dark = (58, 36, 16) if kind == 'cheetah' else (109, 104, 115)
        d.rectangle([0, 0, W, H], fill=base)
        for _ in range(1150):
            cx, cy = rnd.randrange(W), rnd.randrange(H)
            r = rnd.randrange(7, 14)
            for a in range(0, 360, 72):
                if rnd.random() < 0.3:
                    continue
                px, py = cx+r*math.cos(math.radians(a+rnd.randrange(40))), \
                         cy+r*0.8*math.sin(math.radians(a))
                d.ellipse([px-5, py-4, px+5, py+4], fill=dark)
            if kind == 'cheetah':
                d.ellipse([cx-4, cy-3, cx+4, cy+3], fill=(160, 105, 30))
    return img

PAT = {
    'damask': damask(), 'paisley': paisley(), 'cape': cape_stars(),
    'diamond': sparkle((200, 215, 230),
                       [(255, 255, 255), (170, 225, 255), (255, 205, 235),
                        (255, 240, 180), (190, 255, 240)], 24, 5),
    'grill': sparkle((212, 160, 40),
                     [(255, 215, 90), (255, 240, 170), (230, 180, 60),
                      (255, 255, 255)], 15, 9),
    'cheetah': animal('cheetah'), 'tiger': animal('tiger'), 'snow': animal('snow'),
}

_g = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ImageDraw.Draw(_g).ellipse([340, 60, 940, 700], fill=(255, 180, 90, 90))
GLOW = _g.filter(ImageFilter.GaussianBlur(60))

# twinkle stars: positions FIXED in screen space, only alpha breathes
STARS = [(random.randrange(W), random.randrange(H), random.uniform(0, 6.28),
          random.randrange(7, 15)) for _ in range(260)]

def twinkle(img, t, mask=None, density=1.0):
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for i, (x, y, ph, r) in enumerate(STARS):
        if i % 100 > density*100:
            continue
        a = max(0.0, math.sin(t*5+ph))**3
        if a < 0.08:
            continue
        al = int(230*a)
        d.polygon([(x, y-r), (x+r*0.22, y-r*0.22), (x+r, y), (x+r*0.22, y+r*0.22),
                   (x, y+r), (x-r*0.22, y+r*0.22), (x-r, y), (x-r*0.22, y-r*0.22)],
                  fill=(255, 250, 225, al))
    if mask is not None:
        bb = mask.getbbox()
        if not bb:
            return
        ov = ov.crop(bb)
        ov.putalpha(ImageChops.multiply(ov.getchannel('A'), mask.crop(bb)))
        img.alpha_composite(ov, bb[:2])
    else:
        img.alpha_composite(ov)

# ---------------- compositing helpers --------------------------------------
def new_mask():
    return Image.new('L', (W, H), 0)

def _dilate(mask, r):
    a = np.pad(np.asarray(mask) > 0, r)
    out = np.zeros_like(a)
    h, w = a.shape
    for dy in range(-r, r+1):
        for dx in range(-r, r+1):
            if dx*dx+dy*dy <= r*r+1:
                out |= np.roll(np.roll(a, dy, 0), dx, 1)
    out = out[r:h-r, r:w-r]
    return Image.fromarray((out*255).astype('uint8'))

def fill_pattern(img, pat, mask, outline=INK, ow=7):
    """Pattern sampled in SCREEN coords through moving mask + ink outline.
    Work is cropped to the mask bbox; pattern crop uses same screen coords."""
    bb = mask.getbbox()
    if not bb:
        return
    pad = ow+2
    box = (max(0, bb[0]-pad), max(0, bb[1]-pad),
           min(W, bb[2]+pad), min(H, bb[3]+pad))
    m = mask.crop(box)
    region = img.crop(box)
    if ow:
        region.paste(Image.new('RGB', region.size, outline), (0, 0),
                     _dilate(m, max(2, ow//2)))
    region.paste(pat.crop(box), (0, 0), m)
    img.paste(region, box[:2])

def capsule(draw, a, b, w, fill=255):
    draw.line([a, b], fill=fill, width=int(w))
    for p in (a, b):
        draw.ellipse([p[0]-w/2, p[1]-w/2, p[0]+w/2, p[1]+w/2], fill=fill)

_BG_CACHE = {}
def club_bg(warm=0.0):
    if warm in _BG_CACHE:
        return _BG_CACHE[warm].copy()
    img = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        f = y/H
        d.line([(0, y), (W, y)], fill=(int(38+30*f+warm*30), int(10+8*f),
                                        int(66-18*f)))
    rnd = random.Random(4)
    _ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bok = ImageDraw.Draw(_ov)
    for _ in range(70):  # bokeh, fixed
        x, y, r = rnd.randrange(W), rnd.randrange(430), rnd.randrange(6, 30)
        c = rnd.choice([(255, 170, 220), (150, 220, 255), (255, 215, 140)])
        bok.ellipse([x-r, y-r, x+r, y+r], fill=c+(26,))
    img = Image.alpha_composite(img.convert('RGBA'), _ov).convert('RGB')
    d = ImageDraw.Draw(img)
    d.rectangle([0, 600, W, H], fill=(30, 8, 44))          # stage floor
    d.line([(0, 600), (W, 600)], fill=(255, 190, 90), width=3)
    for x in range(0, W, 90):
        d.line([(x, 720), (x+260, 600)], fill=(52, 20, 74), width=3)
    _BG_CACHE[warm] = img
    return img.copy()

def neon(img, text, cx, cy, size=54, col=(255, 110, 200)):
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FB, size)
    for wdt, c in [(9, (90, 10, 70)), (5, col)]:
        d.text((cx, cy), text, font=f, fill=c, anchor='mm',
               stroke_width=wdt//2, stroke_fill=c)
    d.text((cx, cy), text, font=f, fill=(255, 240, 250), anchor='mm')

def caption(img, text):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([18, H-46, 18+d.textlength(text, font=ImageFont.truetype(FB, 21))+24, H-12],
                        8, fill=(14, 6, 24))
    d.text((30, H-29), text, font=ImageFont.truetype(FB, 21),
           fill=(255, 230, 190), anchor='lm')

def ease(u):
    return u*u*(3-2*u)

# ---------------- scene 1: curtains + Jones walks through ------------------
def scene1(t):  # t 0..3.2
    img = club_bg().convert('RGBA')
    neon(img, 'THE VELVET MOON', 640, 152, 46)
    d = ImageDraw.Draw(img)
    # warm doorway glow behind curtains
    img.alpha_composite(GLOW)
    open_u = ease(min(1.0, max(0.0, (t-0.35)/1.7)))
    inner = 640 - 430*open_u            # inner edge x of left curtain
    # --- Jones (behind curtain edges, in front of glow) ---
    walk = ease(min(1.0, max(0.0, (t-0.7)/2.3)))
    s = 0.52 + 0.62*walk                # walks toward camera
    cx = 640 + 14*math.sin(t*3.4)
    feet = 585 + 118*walk
    bob = abs(math.sin(t*6.8))*10*s
    hip = (cx, feet-235*s-bob); sho = (cx, feet-375*s-bob)
    head = (cx, feet-440*s-bob)
    # cape: flowing shape, star pattern FIXED to screen
    sway = math.sin(t*3.2)*36*s
    cape = new_mask(); cd = ImageDraw.Draw(cape)
    cd.polygon([(sho[0]-58*s, sho[1]), (sho[0]+58*s, sho[1]),
                (cx+150*s+sway, feet-30*s), (cx+70*s+sway*0.5, feet+6*s),
                (cx, feet-46*s), (cx-70*s+sway*0.5, feet+6*s),
                (cx-150*s+sway, feet-30*s)], fill=255)
    fill_pattern(img, PAT['cape'], cape, ow=7)
    m = new_mask(); md = ImageDraw.Draw(m)   # body silhouette suit
    step = math.sin(t*6.8)*52*s
    for sgn, ph in [(-1, step), (1, -step)]:
        knee = (cx+sgn*42*s+ph*0.4, feet-118*s)
        foot = (cx+sgn*52*s+ph, feet-abs(ph)*0.22)
        capsule(md, hip, knee, 44*s); capsule(md, knee, foot, 34*s)
    md.polygon([(sho[0]-62*s, sho[1]-6*s), (sho[0]+62*s, sho[1]-6*s),
                (hip[0]+46*s, hip[1]+16*s), (hip[0]-46*s, hip[1]+16*s)], fill=255)
    for sgn, ph in [(-1, -step), (1, step)]:  # arms swing
        elb = (sho[0]+sgn*92*s, sho[1]+88*s)
        hand = (elb[0]-sgn*16*s+ph*0.55, elb[1]+86*s)
        capsule(md, (sho[0]+sgn*52*s, sho[1]+8*s), elb, 36*s)
        capsule(md, elb, hand, 30*s)
    fill_pattern(img, Image.new('RGB', (W, H), (26, 16, 44)), m, ow=7)
    d = ImageDraw.Draw(img)  # chest emblem + belt (solid, on body)
    d.polygon([(cx, sho[1]+34*s), (cx+24*s, sho[1]+66*s), (cx, sho[1]+98*s),
               (cx-24*s, sho[1]+66*s)], fill=(255, 205, 80), outline=INK)
    d.rectangle([hip[0]-46*s, hip[1]-4*s, hip[0]+46*s, hip[1]+14*s],
                fill=(255, 205, 80), outline=INK)
    # head
    r = 46*s
    d.ellipse([head[0]-r*0.82, head[1]-r, head[0]+r*0.82, head[1]+r],
              fill=(150, 98, 64), outline=INK, width=max(2, int(5*s)))
    d.pieslice([head[0]-r*0.88, head[1]-r*1.12, head[0]+r*0.88, head[1]+r*0.25],
               180, 360, fill=(20, 12, 20))   # hair cap
    for sgn in (-1, 1):
        ex = head[0]+sgn*r*0.34
        d.ellipse([ex-5*s, head[1]-4*s, ex+5*s, head[1]+7*s], fill=INK)
        d.line([(ex-11*s, head[1]-15*s), (ex+11*s, head[1]-11*s)], fill=INK,
               width=max(2, int(5*s)))
    d.arc([head[0]-16*s, head[1]+12*s, head[0]+16*s, head[1]+34*s], 15, 165,
          fill=INK, width=max(2, int(4*s)))
    # --- curtains: shape moves, damask pattern FIXED ---
    for side in (-1, 1):
        cm = new_mask(); cdm = ImageDraw.Draw(cm)
        edge_x = 640 + side*(640-inner) if side > 0 else inner
        outer_x = 1280 if side > 0 else 0
        pts = [(outer_x, 0)]
        for i in range(25):
            y = i/24*H
            wave = math.sin(y/72.0 + t*1.6)*26*(0.35+0.65*open_u)
            bunch = math.sin(y/46.0)*10*open_u
            pts.append((edge_x + side*(wave+bunch) - side*abs(math.sin(y/210.0))*70*open_u, y))
        pts.append((outer_x, H))
        cdm.polygon(pts, fill=255)
        fill_pattern(img, PAT['damask'], cm, ow=9)
        # fold shading moves WITH the cloth (overlay, pattern beneath fixed)
        shade = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(shade)
        for k in range(9):
            fx = outer_x + (edge_x-outer_x)*(k/8.0)
            for i in range(24):
                y0, y1 = i/24*H, (i+1)/24*H
                off = math.sin(y0/72.0+t*1.6)*26*(0.35+0.65*open_u)*(k/8.0)
                a = int(70*(0.5+0.5*math.sin(k*2.4+t*1.6)))
                sd.line([(fx+side*off, y0), (fx+side*off, y1)],
                        fill=(30, 0, 30, a), width=16)
        bb = cm.getbbox(); sh = shade.crop(bb)
        sh.putalpha(ImageChops.multiply(sh.getchannel('A'), cm.crop(bb)))
        img.alpha_composite(sh, bb[:2])
        twinkle(img, t, mask=cm, density=0.5)
        # gold fringe balls along inner edge
        d = ImageDraw.Draw(img)
        for i in range(13):
            y = 30+i*56
            wave = math.sin(y/72.0+t*1.6)*26*(0.35+0.65*open_u)
            x = edge_x + side*wave - side*abs(math.sin(y/210.0))*70*open_u
            d.ellipse([x-9, y-9, x+9, y+9], fill=(255, 205, 80), outline=INK, width=2)
    # bead strands in the opening, swaying
    d = ImageDraw.Draw(img)
    for k in range(7):
        bx = 470+k*57
        for i in range(15):
            y = 96+i*34
            x = bx + math.sin(t*2.2+i*0.35+k)*7*(i/15)
            if abs(x-640) < 120+60*walk and y > feet-470*s:
                x += 90 if x > 640 else -90   # beads part around Jones
            d.ellipse([x-6, y-6, x+6, y+6],
                      fill=(255, 190, 90) if i % 2 else (255, 130, 200), outline=INK)
    # valance top
    vm = new_mask(); vd = ImageDraw.Draw(vm)
    vd.polygon([(0, 0), (W, 0)] + [(x, 92+34*math.sin(x/95.0)) for x in range(W, -1, -40)],
               fill=255)
    fill_pattern(img, PAT['damask'], vm, ow=7)
    caption(img, '1  CURTAINS PART - damask pattern stays fixed to the screen')
    return img.convert('RGB')

# ---------------- scene 2: JEROME ------------------------------------------
def scene2(t):  # t 0..3.6 local
    img = club_bg(warm=0.4).convert('RGBA')
    neon(img, 'JEROME', 1010, 92, 64, col=(255, 200, 80))
    bob = math.sin(t*4.6)*9
    tilt = math.sin(t*2.3)*0.07
    cx = 520
    neck = (cx, 330+bob)
    # raised gesturing arm (viewer right) with diamond watch
    wave = math.sin(t*5.2)*26
    shoR = (cx+235, 400+bob*0.6); elbR = (cx+360, 330+bob+wave*0.4)
    handR = (cx+395+wave, 205+bob+wave*0.5)
    shoL = (cx-235, 400+bob*0.6); elbL = (cx-320, 560+bob)
    handL = (cx-230, 648+bob)   # hand on hip-ish / pointing low
    # suit torso: paisley FIXED to screen while body bobs
    sm = new_mask(); sd = ImageDraw.Draw(sm)
    sd.polygon([(shoL[0]-30, 385+bob*0.6), (shoR[0]+30, 385+bob*0.6),
                (cx+285, 720), (cx-285, 720)], fill=255)
    capsule(sd, shoR, elbR, 104); capsule(sd, elbR, handR, 88)
    capsule(sd, shoL, elbL, 104); capsule(sd, elbL, handL, 88)
    fill_pattern(img, PAT['paisley'], sm, ow=9)
    d = ImageDraw.Draw(img)
    # shirt + tie + lapels (solid layers over suit)
    d.polygon([(cx-88, 372+bob*0.7), (cx+88, 372+bob*0.7), (cx+40, 720),
               (cx-40, 720)], fill=(250, 240, 220), outline=INK, width=4)
    d.polygon([(cx-88, 372+bob*0.7), (cx-6, 500+bob*0.7), (cx-120, 720),
               (cx-205, 720), (cx-160, 430+bob*0.7)], fill=(30, 12, 52), outline=INK, width=4)
    d.polygon([(cx+88, 372+bob*0.7), (cx+6, 500+bob*0.7), (cx+120, 720),
               (cx+205, 720), (cx+160, 430+bob*0.7)], fill=(30, 12, 52), outline=INK, width=4)
    d.polygon([(cx-24, 392+bob*0.7), (cx+24, 392+bob*0.7), (cx+34, 640),
               (cx, 700), (cx-34, 640)], fill=(214, 40, 110), outline=INK, width=4)
    for yy in range(440, 660, 44):
        d.ellipse([cx-6, yy+bob*0.7, cx+6, yy+12+bob*0.7], fill=(255, 230, 160))
    # chain: thick arc, diamond sparkle FIXED, pendant
    chm = new_mask(); chd = ImageDraw.Draw(chm)
    chd.arc([cx-118, 330+bob*0.7, cx+118, 560+bob*0.7], 18, 162, fill=255, width=17)
    chd.ellipse([cx-30, 508+bob*0.7, cx+30, 574+bob*0.7], fill=255)
    fill_pattern(img, PAT['grill'], chm, ow=5)
    twinkle(img, t, mask=chm, density=0.9)
    # hands (skin)
    for hp, ang in [(handR, wave), (handL, 0)]:
        d.ellipse([hp[0]-40, hp[1]-46, hp[0]+40, hp[1]+46],
                  fill=(110, 66, 40), outline=INK, width=5)
        for i in range(4):  # fingers, short + rounded
            fx = hp[0]-26+i*17
            tip = (fx+ang*0.2, hp[1]-62+abs(i-1.5)*5)
            d.line([(fx, hp[1]-30), tip], fill=INK, width=17)
            d.line([(fx, hp[1]-30), tip], fill=(110, 66, 40), width=12)
            d.ellipse([tip[0]-7, tip[1]-7, tip[0]+7, tip[1]+7],
                      fill=(110, 66, 40), outline=INK, width=2)
    # diamond watch on raised wrist: band + face, sparkle FIXED
    wm = new_mask(); wd = ImageDraw.Draw(wm)
    capsule(wd, (elbR[0]+(handR[0]-elbR[0])*0.62, elbR[1]+(handR[1]-elbR[1])*0.62),
            (elbR[0]+(handR[0]-elbR[0])*0.86, elbR[1]+(handR[1]-elbR[1])*0.86), 96)
    fill_pattern(img, PAT['diamond'], wm, ow=6)
    wx, wy = elbR[0]+(handR[0]-elbR[0])*0.74, elbR[1]+(handR[1]-elbR[1])*0.74
    fm = new_mask(); ImageDraw.Draw(fm).ellipse([wx-45, wy-45, wx+45, wy+45], fill=255)
    fill_pattern(img, PAT['diamond'], fm, ow=7)
    d = ImageDraw.Draw(img)
    d.ellipse([wx-29, wy-29, wx+29, wy+29], outline=(255, 215, 90), width=7)
    d.line([(wx, wy), (wx+20, wy-16)], fill=INK, width=6)
    d.line([(wx, wy), (wx-6, wy-26)], fill=INK, width=6)
    twinkle(img, t, mask=ImageChops.lighter(wm, fm), density=1.0)
    # neck + head (local coords, tilt/bob; grill pattern stays screen-fixed)
    d.rectangle([cx-42, 268+bob, cx+42, 392+bob], fill=(96, 56, 34), outline=INK, width=4)
    def hp(x, y):  # head-local -> screen
        ca, sa = math.cos(tilt), math.sin(tilt)
        return (neck[0]+x*ca-y*sa, neck[1]-95+bob*0.4+x*sa+y*ca)
    skin, skin_d = (110, 66, 40), (86, 48, 28)
    face = [hp(-102, -96), hp(-112, 6), hp(-72, 92), hp(0, 122), hp(72, 92),
            hp(112, 6), hp(102, -96)]
    d.polygon(face, fill=skin, outline=INK, width=6)
    for sgn in (-1, 1):  # ears + diamond stud
        ex, ey = hp(sgn*110, 4)
        d.ellipse([ex-17, ey-24, ex+17, ey+24], fill=skin_d, outline=INK, width=4)
        sx, sy = hp(sgn*112, 30)
        d.polygon([(sx, sy-13), (sx+11, sy), (sx, sy+13), (sx-11, sy)],
                  fill=(220, 245, 255), outline=INK, width=2)
    # beard + hair
    beard = [hp(-104, 18), hp(-76, 94), hp(0, 126), hp(76, 94), hp(104, 18),
             hp(88, 30), hp(58, 82), hp(0, 96), hp(-58, 82), hp(-88, 30)]
    d.polygon(beard, fill=(22, 14, 16))
    hair = [hp(-106, -70), hp(-98, -128), hp(-40, -152), hp(46, -152),
            hp(100, -126), hp(106, -68), hp(70, -104), hp(0, -116), hp(-70, -104)]
    d.polygon(hair, fill=(22, 14, 16), outline=INK, width=4)
    # laughing mouth with GRILL: shape moves, gold sparkle FIXED
    laugh = 0.55+0.45*math.sin(t*4.6+0.6)
    mw, mh = 74, 24+22*laugh
    mc = hp(0, 58)
    gm = new_mask(); gd = ImageDraw.Draw(gm)
    gd.pieslice([mc[0]-mw, mc[1]-mh, mc[0]+mw, mc[1]+mh], 0, 180, fill=255)
    gd.rectangle([mc[0]-mw, mc[1]-8, mc[0]+mw, mc[1]+2], fill=255)
    # mouth interior behind grill band
    d.pieslice([mc[0]-mw, mc[1]-mh, mc[0]+mw, mc[1]+mh], 0, 180,
               fill=(92, 18, 30), outline=INK, width=5)
    band = new_mask(); bd = ImageDraw.Draw(band)
    bd.rectangle([mc[0]-mw+4, mc[1]-4, mc[0]+mw-4, mc[1]+mh*0.68], fill=255)
    band = ImageChops.multiply(band, gm)
    fill_pattern(img, PAT['grill'], band, ow=4)
    d = ImageDraw.Draw(img)
    for i in range(-3, 4):  # teeth separations move with mouth
        x = mc[0]+i*mw/3.6
        d.line([(x, mc[1]-2), (x, mc[1]+mh*0.66)], fill=(120, 80, 10), width=3)
    d.line([(mc[0]-mw, mc[1]-4), (mc[0]+mw, mc[1]-4)], fill=INK, width=5)
    twinkle(img, t, mask=band, density=1.0)
    # nose, brows, glasses with glint
    n1, n2 = hp(0, -6), hp(-13, 30)
    d.line([n1, n2, hp(14, 32)], fill=skin_d, width=6)
    for sgn in (-1, 1):
        b1, b2 = hp(sgn*72, -58), hp(sgn*22, -66)
        d.line([b1, b2], fill=INK, width=10)
        gx, gy = hp(sgn*50, -34)
        d.rounded_rectangle([gx-46, gy-34, gx+46, gy+34], 14,
                            outline=(255, 205, 80), width=7)
        d.polygon([(gx-34, gy+26), (gx-6, gy-28), (gx+12, gy-28), (gx-16, gy+26)],
                  fill=(200, 240, 255))
        ex, ey = hp(sgn*50, -30)
        d.ellipse([ex-8, ey-10, ex+8, ey+10], fill=INK)
    g1, g2 = hp(-6, -40), hp(6, -40)
    d.line([g1, g2], fill=(255, 205, 80), width=7)
    caption(img, '2  JEROME - paisley suit, grill, chain + diamond watch: all screen-fixed')
    return img.convert('RGB')

# ---------------- scene 3: dancers silhouettes ------------------------------
def dancer_mask(key, x, feet_y, scale, pose):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    Dancer(key).draw(c, x, feet_y, scale, pose, mode='silhouette',
                     sil=(1, 1, 1, 1))
    img = Image.frombuffer('RGBA', (W, H), s.get_data(), 'raw', 'BGRA',
                           s.get_stride(), 1).copy()
    return img.getchannel('A')

def scene3(t):  # t local 0..2.9
    img = club_bg().convert('RGBA')
    neon(img, 'VELVET - ROXIE - SABLE', 640, 60, 44)
    d = ImageDraw.Draw(img)
    for i, cx in enumerate([300, 640, 980]):  # spot cones
        cone = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(cone).polygon(
            [(cx-40, 96), (cx+40, 96), (cx+190, 640), (cx-190, 640)],
            fill=[(255, 170, 220, 34), (255, 220, 150, 40), (150, 220, 255, 34)][i])
        img.alpha_composite(cone)
    cast = [('velvet', 'cheetah', 300, 0, 0.0), ('roxie', 'tiger', 640, 2, 0.5),
            ('sable', 'snow', 980, 1, 1.0)]
    for key, pat, cx, style, ph in cast:
        pose = dance_pose(t*1.55, phase=ph, style=style, energy=1.0)
        feet = 668 + pose.get('bounce', 0)*0.35
        d.ellipse([cx-120, 648, cx+120, 684], fill=(16, 4, 26))
        mask = dancer_mask(key, cx, feet, 0.45, pose)
        fill_pattern(img, PAT[pat], mask, ow=7)
        twinkle(img, t, mask=mask, density=0.35)
    caption(img, '3  DANCERS - animal prints fixed to screen while they dance through them')
    return img.convert('RGB')

# ---------------- render ----------------------------------------------------
SCENES = [(scene1, 3.2), (scene2, 3.6), (scene3, 2.9)]
TOTAL = sum(d for _, d in SCENES)
FADE = 0.25

def frame_at(time):
    acc = 0.0
    for i, (fn, dur) in enumerate(SCENES):
        if time < acc+dur or i == len(SCENES)-1:
            local = time-acc
            img = fn(local)
            if i+1 < len(SCENES) and local > dur-FADE:
                nxt = SCENES[i+1][0](0.0)
                img = Image.blend(img, nxt, (local-(dur-FADE))/FADE)
            return img
        acc += dur

if __name__ == '__main__':
    outdir = os.path.join(ROOT, 'proof')
    fdir = os.path.join(ROOT, 'frames')
    os.makedirs(outdir, exist_ok=True); os.makedirs(fdir, exist_ok=True)
    n = int(TOTAL*FPS)
    for i in range(n):
        frame_at(i/FPS).save(os.path.join(fdir, f'f{i:04d}.png'))
        if i % 48 == 0:
            print(i, '/', n, flush=True)
    for name, tt in [('frame1-curtains-jones.png', 2.2),
                     ('frame2-jerome.png', 3.2+1.8),
                     ('frame3-dancers.png', 6.8+1.5)]:
        frame_at(tt).save(os.path.join(outdir, name))
        print(name, tt)
    print('frames', n, 'dur', TOTAL)
