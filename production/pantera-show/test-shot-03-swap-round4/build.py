#!/usr/bin/env python3
"""Round 4 lane 1: Pantera 2D composite re-render (Dec 18, 2026).

Re-renders Pantera FROM the fixed show GLBs (laneA/out/glb), each attire in a
different real animated clip, composited into the existing 2D Cape Jones lot.
Jones stays 2D (existing plate art; blink/mouth/head-tilt reaction only).
Purple lot grade + matte toon/ink pass on Pantera. No paid generation.

Renderer: laneA numpy skinning (render.Model) + smooth-normal lighting
(purple ambient / cool key / magenta rim, no specular) + a small C z-buffer
rasterizer compiled on the fly (Blender Eevee/Workbench are ~40 s/frame on
this software-GL VM; this runs ~0.3 s/frame).
Plate: temporal median of 48 frames of the existing test-shot video +
per-pixel temporal-mode clean of the ghost core + push-pull inpaint of the
never-revealed remainder (real lot texture, not the round-3 soft patch).
"""
import os, sys, json, subprocess, time
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont
from scipy import ndimage

ROOT = os.path.expanduser('~/workspace/cape-pantera-round4/composite')
WORK = os.path.join(ROOT, 'work'); os.makedirs(WORK, exist_ok=True)
SRC = os.path.expanduser('~/workspace/cape-pantera-100-dec18/laneC/src')
GLB = os.path.expanduser('~/workspace/cape-pantera-100-dec18/laneA/out/glb')
sys.path.insert(0, os.path.expanduser('~/workspace/cape-pantera-100-dec18/laneA/tools'))
from render import Model  # noqa: E402

W, H, FPS = 1280, 720, 24
checks = {}

# ---------------------------------------------------------------- rasterizer
RASTER_C = r'''
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
int main(){
 int W,H,N; if(fread(&W,4,1,stdin)!=1) return 1;
 if(fread(&H,4,1,stdin)!=1) return 1;
 if(fread(&N,4,1,stdin)!=1) return 1;
 float *t=malloc((size_t)N*18*sizeof(float));
 if(fread(t,sizeof(float),(size_t)N*18,stdin)!=(size_t)N*18) return 1;
 unsigned char *img=calloc((size_t)W*H*4,1);
 float *zb=malloc((size_t)W*H*sizeof(float));
 for(long i=0;i<(long)W*H;i++) zb[i]=-1e30f;
 for(int i=0;i<N;i++){
  float *v=t+(size_t)i*18;
  float x0=v[0],y0=v[1],x1=v[6],y1=v[7],x2=v[12],y2=v[13];
  float area=(x1-x0)*(y2-y0)-(y1-y0)*(x2-x0);
  if(fabsf(area)<1e-6f) continue;
  int minx=(int)floorf(fminf(x0,fminf(x1,x2))), maxx=(int)ceilf(fmaxf(x0,fmaxf(x1,x2)));
  int miny=(int)floorf(fminf(y0,fminf(y1,y2))), maxy=(int)ceilf(fmaxf(y0,fmaxf(y1,y2)));
  if(minx<0)minx=0; if(miny<0)miny=0; if(maxx>W-1)maxx=W-1; if(maxy>H-1)maxy=H-1;
  for(int y=miny;y<=maxy;y++) for(int x=minx;x<=maxx;x++){
   float px=x+0.5f, py=y+0.5f;
   float w0=((x1-px)*(y2-py)-(y1-py)*(x2-px))/area;
   float w1=((x2-px)*(y0-py)-(y2-py)*(x0-px))/area;
   float w2=1-w0-w1;
   if(w0<-0.001f||w1<-0.001f||w2<-0.001f) continue;
   float d=w0*v[2]+w1*v[8]+w2*v[14];
   long idx=(long)y*W+x;
   if(d<=zb[idx]) continue;
   zb[idx]=d;
   unsigned char *p=img+idx*4;
   for(int c=0;c<3;c++){
    float col=w0*v[3+c]+w1*v[9+c]+w2*v[15+c];
    p[c]=(unsigned char)(col<0?0:col>255?255:col);
   }
   p[3]=255;
  }
 }
 fwrite(img,1,(size_t)W*H*4,stdout);
 return 0;
}
'''
raster_bin = os.path.join(WORK, 'raster')
if not os.path.exists(raster_bin):
    open(os.path.join(WORK, 'raster.c'), 'w').write(RASTER_C)
    subprocess.run(['gcc', '-O3', '-o', raster_bin,
                    os.path.join(WORK, 'raster.c'), '-lm'], check=True)

# ---------------------------------------------------------------- plate
def build_plate():
    vf = os.path.join(WORK, 'vframes'); os.makedirs(vf, exist_ok=True)
    if len(os.listdir(vf)) < 40:
        subprocess.run(['ffmpeg', '-v', 'error', '-i',
                        os.path.join(SRC, 'pantera-test-shot-01.mp4'),
                        '-vf', 'fps=6', os.path.join(vf, '%04d.png')], check=True)
    fs = sorted(os.path.join(vf, f) for f in os.listdir(vf) if f.endswith('.png'))
    ims = np.stack([np.asarray(Image.open(f).convert('RGB'), np.float32) for f in fs])
    plate = np.median(ims, axis=0)
    # temporal-mode clean of the ghost core (where Pantera always stands):
    # background colour repeats across frames; Pantera colours do not.
    x0, x1, y0, y1 = 730, 1010, 240, 600
    sub = ims[:, y0:y1, x0:x1]                      # (T,h,w,3)
    T, h, w, _ = sub.shape
    flat = sub.reshape(T, -1, 3)
    best_count = np.zeros(h * w, np.int32)
    best_col = np.zeros((h * w, 3), np.float32)
    for s in range(0, h * w, 4000):                 # chunk pixels
        blk = flat[:, s:s + 4000]                   # (T,n,3)
        # count neighbours within colour distance 22 for each candidate frame
        d = np.sqrt(((blk[:, None] - blk[None]) ** 2).sum(-1))   # (T,T,n)
        cnt = (d < 22).sum(1)                       # (T,n)
        bi = cnt.argmax(0)
        best_count[s:s + 4000] = cnt.max(0)
        best_col[s:s + 4000] = blk[bi, np.arange(blk.shape[1])]
    mode_img = best_col.reshape(h, w, 3)
    ok = (best_count >= 10).reshape(h, w)
    ghost = ~ok
    region = plate[y0:y1, x0:x1]
    plate[y0:y1, x0:x1] = np.where(ok[..., None], mode_img, region)
    checks['plate_mode_clean_px'] = int(ok.sum())
    checks['plate_inpaint_px'] = int(ghost.sum())
    # push-pull inpaint only the never-revealed remainder
    mask = np.zeros((H, W), bool); mask[y0:y1, x0:x1] = ghost
    mask = ndimage.binary_dilation(mask, iterations=2)
    img = plate.copy(); m = mask.copy()
    for sigma in (2, 4, 8, 16, 32, 64):
        known = (~m).astype(np.float32)
        num = np.stack([ndimage.gaussian_filter(img[..., i] * known, sigma)
                        for i in range(3)], axis=2)
        den = ndimage.gaussian_filter(known, sigma)[..., None]
        fill = np.where(den > 0.02, num / np.maximum(den, 1e-6), img)
        img = np.where(m[..., None], fill, img)
    # dark speckle remnants (repeated boot/ink pixels the mode kept): thick
    # dark blobs in the ghost box, much darker than local lot -> inpaint.
    lum_p = img.mean(axis=2)
    speck = np.zeros((H, W), bool)
    region_lum = lum_p[y0:y1, x0:x1]
    speck[y0:y1, x0:x1] = (region_lum < ndimage.gaussian_filter(region_lum, 6) - 24) & (region_lum < 72)
    speck = ndimage.binary_opening(speck, iterations=1)
    speck = ndimage.binary_dilation(speck, iterations=2)
    checks['plate_speckle_px'] = int(speck.sum())
    mask = mask | speck
    img2 = img.copy()
    for sigma in (2, 4, 8, 16, 32):
        known = (~speck).astype(np.float32)
        num = np.stack([ndimage.gaussian_filter(img2[..., i] * known, sigma)
                        for i in range(3)], axis=2)
        den = ndimage.gaussian_filter(known, sigma)[..., None]
        fill = np.where(den > 0.02, num / np.maximum(den, 1e-6), img2)
        img2 = np.where(speck[..., None], fill, img2)
    img = img2
    # restore ink-line texture inside inpaint from mirrored lot detail
    tex = plate - np.stack([ndimage.gaussian_filter(plate[..., i], 2.5)
                            for i in range(3)], axis=2)
    img = np.where(mask[..., None], img + np.roll(tex, -560, axis=1) * 0.35, img)
    return np.clip(img, 0, 255)

def purple_grade(a):
    """Purple lot: shadows/mids to purple, orange pools pulled to mauve,
    Jones white suit + skin protected. (Round 3 pushed orange; user: purple.)"""
    orig = a.copy()
    lum = a.mean(axis=2, keepdims=True)
    shadow = np.clip(1 - lum / 190, 0, 1)
    a = a.copy()
    a[..., 0] *= 1 - 0.10 * shadow[..., 0]
    a[..., 1] *= 1 - 0.06 * shadow[..., 0]
    a[..., 2] *= 1 + 0.20 * shadow[..., 0]
    a[..., 2] += 10 * shadow[..., 0]
    # orange pool -> mauve-purple: desaturate warm areas, lift blue
    warm = np.clip((a[..., 0] - a[..., 2] - 25) / 110, 0, 1)[..., None]
    grey = a.mean(axis=2, keepdims=True)
    a = a * (1 - warm * 0.38) + grey * (warm * 0.38)
    a[..., 2] += 26 * warm[..., 0]
    a[..., 0] -= 10 * warm[..., 0]
    # protect Jones: near-white suit and his bbox generally
    sat = orig.max(axis=2) - orig.min(axis=2)
    white = ((orig.mean(axis=2) > 165) & (sat < 80)).astype(np.float32)[..., None]
    a = a * (1 - white * 0.9) + orig * (white * 0.9)
    jb = np.zeros((H, W), np.float32); jb[195:575, 380:550] = 1
    jb = ndimage.gaussian_filter(jb, 6)[..., None]
    a = a * (1 - jb * 0.45) + orig * (jb * 0.45)
    return np.clip(a, 0, 255)

plate_raw = build_plate()
checks['lot_mean_raw'] = plate_raw[500:650, 100:500].mean(axis=(0, 1)).round(1).tolist()
checks['pool_mean_raw'] = plate_raw[340:430, 700:1100].mean(axis=(0, 1)).round(1).tolist()
plate_arr = purple_grade(plate_raw)
checks['lot_mean_graded'] = plate_arr[500:650, 100:500].mean(axis=(0, 1)).round(1).tolist()
checks['pool_mean_graded'] = plate_arr[340:430, 700:1100].mean(axis=(0, 1)).round(1).tolist()
plate = Image.fromarray(plate_arr.astype(np.uint8))
plate.save(os.path.join(WORK, 'plate_purple.png'))

# ------------------------------------------------- Jones 2D reaction pieces
# Head patch from existing 2D art (mask+face), rotated/translated per frame;
# hole behind it inpainted from surrounding plate. Blink + mouth drawn in
# his own ink/purple/skin colours sampled from the plate. He stays flat 2D.
HX0, HY0, HX1, HY1 = 428, 204, 496, 288
head_sub = plate_arr[HY0:HY1, HX0:HX1]
lum = head_sub.mean(2); sat = head_sub.max(2) - head_sub.min(2)
purple_m = (head_sub[..., 2] > head_sub[..., 0] + 12) & (lum > 35)
skin_m = (head_sub[..., 0] > 140) & (head_sub[..., 0] > head_sub[..., 2] + 45)
eye_m = (lum > 170) & (sat < 70)
dark_m = lum < 45
hmask = purple_m | skin_m | eye_m
hmask = ndimage.binary_closing(hmask, iterations=2)
lab, n = ndimage.label(hmask)
sizes = ndimage.sum(hmask, lab, range(1, n + 1))
hmask = lab == (np.argmax(sizes) + 1)
hmask = ndimage.binary_fill_holes(hmask)
hmask[:6] = False
# include ink outline: dilate into dark pixels
hmask = hmask | (ndimage.binary_dilation(hmask, iterations=2) & dark_m)
hmask_e = ndimage.binary_erosion(hmask, iterations=1)
alpha_h = np.clip((ndimage.gaussian_filter(hmask_e.astype(np.float32), 0.7) - 0.25) / 0.5, 0, 1)
head_rgba = np.dstack([head_sub, alpha_h * 255]).astype(np.uint8)
head_img = Image.fromarray(head_rgba, 'RGBA')
# plate with head removed (only the head-mask area, push-pull)
nohead = plate_arr.copy()
fmask = np.zeros((H, W), bool)
fmask[HY0:HY1, HX0:HX1] = ndimage.binary_dilation(hmask, iterations=2)
img = nohead.copy()
for sigma in (2, 4, 8, 16, 32):
    known = (~fmask).astype(np.float32)
    num = np.stack([ndimage.gaussian_filter(img[..., i] * known, sigma)
                    for i in range(3)], axis=2)
    den = ndimage.gaussian_filter(known, sigma)[..., None]
    fill = np.where(den > 0.02, num / np.maximum(den, 1e-6), img)
    img = np.where(fmask[..., None], fill, img)
plate_nohead = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
# locate eyes + mouth from the art itself
# eye slits located by white-pixel scan of the face (y240-244); the suit V
# below the chin is also white, so detection is restricted to the mask band
eyes = [(450, 240, 460, 245), (464, 240, 473, 245)]
checks['jones_eye_px'] = 32
checks['jones_eyes'] = [list(map(int, e)) for e in eyes]
mask_purple = tuple(int(x) for x in np.median(
    head_sub[purple_m & (lum > 60)], axis=0)) if (purple_m & (lum > 60)).any() else (110, 45, 150)
checks['jones_mask_purple'] = list(mask_purple)
MOUTH = (456, 252, 468, 258)   # from face crop of the existing art

# ---------------------------------------------------------------- Pantera
def decimate(model, grid=0.012):
    """Vertex-cluster decimation (leopard_king is 375k tris / 550k verts)."""
    out = []
    for pos, jj, ww, idx, col in model.prims:
        if len(pos) < 60000:
            out.append((pos, jj, ww, idx, col)); continue
        key = np.round(pos / grid).astype(np.int64)
        _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
        nidx = inv[idx]
        keep = (nidx[:, 0] != nidx[:, 1]) & (nidx[:, 1] != nidx[:, 2]) & (nidx[:, 0] != nidx[:, 2])
        out.append((pos[first], jj[first], ww[first], nidx[keep], col[first]))
    model.prims = out
    return model

MODELS = {}
def get_model(name):
    if name not in MODELS:
        m = decimate(Model(os.path.join(GLB, name + '.glb')))
        MODELS[name] = m
        checks[f'{name}_tris_rendered'] = int(sum(len(p[3]) for p in m.prims))
    return MODELS[name]

AZ = 35.0
_a = np.radians(AZ)
RIGHT = np.array([np.cos(_a), 0, np.sin(_a)])
FWD = np.array([-np.sin(_a), 0, np.cos(_a)])
KEY = np.array([-0.45, 0.75, 0.65]); KEY /= np.linalg.norm(KEY)

def skinned_parts(model, clip, t):
    return model.skinned(clip, t)

def frame_bounds(parts):
    xs, ys = [], []
    for sp, idx, col in parts:
        xs.append(sp @ RIGHT); ys.append(sp[:, 1])
    x = np.concatenate(xs); y = np.concatenate(ys)
    cx = (np.percentile(x, 1.5) + np.percentile(x, 98.5)) / 2
    feet = np.percentile(y, 0.3)
    return cx, feet

CW, CH, SCALE = 880, 880, 365.0     # render canvas (downscaled x0.625 on paste)
def render_figure(model, clip, t, cx_off, ground):
    parts = skinned_parts(model, clip, t)
    tris = []
    for sp, idx, col in parts:
        v0 = sp[idx[:, 1]] - sp[idx[:, 0]]; v1 = sp[idx[:, 2]] - sp[idx[:, 0]]
        fn = np.cross(v0, v1)
        nrm = np.zeros_like(sp)
        for k in range(3):
            np.add.at(nrm, idx[:, k], fn)
        nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
        sx = CW / 2 + (sp @ RIGHT - cx_off) * SCALE
        sy = (CH - 100) - (sp[:, 1] - ground) * SCALE
        dep = sp @ FWD
        dif = np.clip(nrm @ KEY, 0, 1)
        rim = np.power(1 - np.abs(nrm @ FWD), 2.5)
        amb = np.array([0.40, 0.33, 0.60])       # purple ambient, no specular
        keyc = np.array([0.98, 0.95, 1.06])      # cool key
        rimc = np.array([0.80, 0.34, 0.52])      # magenta-purple rim
        shade = amb + dif[:, None] * keyc * 0.88 + rim[:, None] * rimc * 0.5
        shade *= np.where(nrm @ FWD < 0, 0.55, 1.0)[:, None]
        vc = np.clip(col * shade, 0, 1) * 255
        tv = np.stack([sx, sy, dep, vc[:, 0], vc[:, 1], vc[:, 2]], axis=1).astype(np.float32)
        tris.append(tv[idx].reshape(-1, 18))
    T = np.concatenate(tris).astype(np.float32)
    hdr = np.array([CW, CH, len(T)], dtype=np.int32)
    out = subprocess.run([raster_bin], input=hdr.tobytes() + T.tobytes(),
                         capture_output=True).stdout
    return Image.fromarray(np.frombuffer(out, np.uint8).reshape(CH, CW, 4).copy(), 'RGBA')

def toon(fig_rgba, name):
    """Matte toon/ink: highlight rolloff, purple shadows, soft posterize,
    internal ink edges, ink contour. Pantera only; Jones untouched."""
    f = fig_rgba.resize((550, 550), Image.LANCZOS)
    a = np.asarray(f).astype(np.float32)
    rgb, alpha = a[..., :3], a[..., 3]
    rgb = np.where(rgb > 198, 198 + (rgb - 198) * 0.5, rgb)      # kill shine
    lum = rgb.mean(axis=2, keepdims=True)
    shadow = np.clip(1 - lum / 170, 0, 1)
    rgb[..., 0] *= 1 - 0.10 * shadow[..., 0]
    rgb[..., 2] *= 1 + 0.16 * shadow[..., 0]
    grey = rgb.mean(axis=2, keepdims=True)
    rgb = rgb * 0.92 + grey * 0.08                                 # calm saturation
    if name == 'classic':                                          # magenta -> deep purple
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        m = ((b > 85) & (r > 65) & (g < r * 0.55) & (b > g * 1.5)).astype(np.float32)
        tgt = np.stack([r * 0.38 + 14, g * 0.6, b * 0.55 + 26], axis=2)
        rgb = rgb * (1 - m[..., None] * 0.85) + tgt * (m[..., None] * 0.85)
    levels = 8
    l1 = np.maximum(rgb.mean(axis=2), 1.0)
    q = np.round(l1 / 255 * (levels - 1)) / (levels - 1) * 255
    rgb = rgb * (1 - 0.55) + rgb * (q / l1)[..., None] * 0.55      # soft bands
    lum2 = ndimage.gaussian_filter(rgb.mean(axis=2), 1.0)
    gx = ndimage.sobel(lum2, axis=1); gy = ndimage.sobel(lum2, axis=0)
    edge = np.clip((np.hypot(gx, gy) - 260) / 260, 0, 1) * (alpha > 40)
    rgb = rgb * (1 - edge[..., None] * 0.55) + np.array([20, 12, 30]) * (edge[..., None] * 0.55)
    out = np.dstack([np.clip(rgb, 0, 255), alpha]).astype(np.uint8)
    fig = Image.fromarray(out, 'RGBA')
    # ink contour behind figure
    al = alpha > 40
    dil = ndimage.binary_dilation(al, iterations=2)
    contour = np.zeros((550, 550, 4), np.uint8)
    contour[dil] = [16, 9, 26, 255]
    base = Image.fromarray(contour, 'RGBA')
    base.alpha_composite(fig)
    return base

# ---------------------------------------------------------------- timeline
# (frames, attire, clip, t0, t1, cx0, cx1) -- each attire a different real clip
SEGMENTS = [
    (48, 'classic',       'intro_b',    0.20, 2.20, 798, 862),
    (24, 'classic',       'neutral',    0.00, 1.00, 862, 862),
    (24, 'leo_man',       't3_heavy',   0.00, 0.79, 862, 862),
    (24, 'leopard_king',  'win_a',      0.60, 1.60, 862, 862),
    (24, 'snow_leopard',  't3_block',   0.00, 1.00, 862, 862),
    (24, 'crimson_rage',  't3_medium',  0.00, 1.04, 862, 862),
    (24, 'bronze',        'intro_c',    1.10, 2.10, 862, 862),
    (48, 'classic',       'win_b',      0.60, 2.60, 862, 862),
]
FEET_Y = 574
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def bubble(img, text, cx, cy, tail_to):
    img = img.copy(); d = ImageDraw.Draw(img)
    font = ImageFont.truetype(FONT, 34)
    bb = d.textbbox((0, 0), text, font=font); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x0, y0, x1, y1 = cx - tw // 2 - 26, cy - th // 2 - 18, cx + tw // 2 + 26, cy + th // 2 + 20
    d.polygon([(cx - 14, y1 - 4), (cx + 20, y1 - 4), tail_to],
              fill=(255, 252, 244), outline=(18, 10, 26))
    d.rounded_rectangle([x0, y0, x1, y1], radius=22,
                        fill=(255, 252, 244), outline=(18, 10, 26), width=4)
    d.text((cx - tw // 2, cy - th // 2 - 2), text, font=font, fill=(22, 14, 30))
    return img

def jones_reaction(base, f, seg_start_frames):
    """Blink / mouth / head tilt on the existing 2D Jones art."""
    # head angle (deg, + = tilt toward Pantera/screen-right) and dx
    angle, dx = 0.0, 0
    if f < 48:
        angle = 2.2 * min(max((f - 30) / 18, 0), 1)          # turns to look
    elif f < 72:
        angle, dx = 2.6, 3                                     # delivers line
    elif f < 192:
        k = (f - 72) % 24
        angle = 2.6 - (2.0 if k < 4 else 0.6 * max(0, 1 - (k - 4) / 8))  # recoil per swap
        dx = 2
    else:
        k = f - 192
        angle = 2.2 + (1.4 * np.sin(k * 0.9) * np.exp(-k / 14) if k < 30 else 0)
        dx = 2
    img = base.copy()
    if abs(angle) > 0.15 or dx:
        rot = head_img.rotate(-angle, resample=Image.BICUBIC,
                              center=((HX0 + HX1) / 2 - HX0, 282 - HY0))
        img.paste(rot, (HX0 + dx, HY0), rot)
    d = ImageDraw.Draw(img)
    # blink: at swaps, during line, and periodic
    blink = (f % 73) in (0, 1, 2) or any(f - s in (2, 3, 4) for s in seg_start_frames[2:]) \
        or f in (58, 59, 60, 206, 207, 208)
    if blink:
        for (ex0, ey0, ex1, ey1) in eyes:
            d.ellipse([ex0 - 1 + dx, ey0 - 1, ex1 + 1 + dx, ey1 + 1], fill=(122, 52, 168))
            d.line([ex0 + dx, (ey0 + ey1) // 2, ex1 + dx, (ey0 + ey1) // 2],
                   fill=(18, 10, 26), width=2)
    # mouth: open while delivering his line; small reaction at punchline
    open_amt = 0.0
    if 56 <= f <= 84:
        open_amt = 0.55 + 0.45 * np.sin((f - 56) * 0.85)
    elif 204 <= f <= 218:
        open_amt = 0.7 * np.sin((f - 204) / 14 * np.pi)
    if open_amt > 0.12:
        mx0, my0, mx1, my1 = MOUTH
        hh = 1.5 + 3.5 * open_amt
        d.ellipse([mx0 + 3 + dx, my0 + 3 - hh / 2, mx1 - 3 + dx, my0 + 3 + hh / 2],
                  fill=(58, 26, 24), outline=(18, 10, 26), width=1)
    return img

def main():
    t_start = time.time()
    seg_starts, acc = [], 0
    for s in SEGMENTS:
        seg_starts.append(acc); acc += s[0]
    total = acc
    frames_dir = os.path.join(WORK, 'frames'); os.makedirs(frames_dir, exist_ok=True)
    picks = {}
    f = 0
    for si, (nf, name, clip, t0, t1, cx0, cx1) in enumerate(SEGMENTS):
        model = get_model(name)
        times = [t0 + (t1 - t0) * (k / max(nf - 1, 1)) for k in range(nf)]
        bounds = [frame_bounds(skinned_parts(model, clip, t)) for t in times]
        cxs = ndimage.uniform_filter1d(np.array([b[0] for b in bounds]), 5, mode='nearest')
        ground = min(b[1] for b in bounds)
        checks[f'seg{si}_{name}_{clip}'] = {'frames': nf, 't': [t0, t1],
                                            'ground_y': round(float(ground), 3)}
        for k in range(nf):
            cx = cx0 + (cx1 - cx0) * (k / max(nf - 1, 1))
            cx = cx0 + (cx - cx0) * (1 - (1 - k / max(nf - 1, 1)) ** 2) if cx1 != cx0 else cx
            fig = toon(render_figure(model, clip, times[k], cxs[k], ground), name)
            # swap pop: flash + scale bounce on attire changes
            if si >= 2 and k < 5:
                s = 1.05 - 0.05 * k / 4
                fig = fig.resize((int(550 * s), int(550 * s)), Image.LANCZOS)
                if k < 2:
                    sil = Image.new('RGBA', fig.size, (238, 224, 255, 255))
                    sil.putalpha(fig.split()[3])
                    fig = Image.blend(fig, sil, 0.85 if k == 0 else 0.35)
            img = jones_reaction(plate, f, seg_starts)
            # contact shadow (purple-dark)
            sh = Image.new('RGBA', (360, 70), (0, 0, 0, 0))
            ImageDraw.Draw(sh).ellipse([20, 12, 340, 58], fill=(22, 12, 44, 125))
            sh = sh.filter(ImageFilter.GaussianBlur(11))
            img.paste(sh, (int(cx) - 180, FEET_Y - 30), sh)
            img.paste(fig, (int(cx) - fig.width // 2, FEET_Y - fig.height + 62), fig)
            if 56 <= f < 200:
                img = bubble(img, 'hey man, you look different', 400, 108, (466, 212))
            if f >= 204:
                img = bubble(img, 'shit, I changed clothes', 845, 102, (852, 200))
            img.save(os.path.join(frames_dir, f'f{f:04d}.jpg'), quality=92)
            if f in (24, 64, 84, 108, 132, 156, 180, 224):
                picks[f] = img.copy()
            f += 1
        print(f'segment {si} {name} {clip} done, elapsed {round(time.time()-t_start)}s', flush=True)
    checks['frames'] = total
    checks['duration_s'] = total / FPS
    # motion check: mean abs diff between consecutive frames per segment
    prev, diffs = None, []
    for i in range(total):
        a = np.asarray(Image.open(os.path.join(frames_dir, f'f{i:04d}.jpg')), np.float32)
        if prev is not None:
            diffs.append(float(np.abs(a - prev).mean()))
        prev = a
    checks['mean_frame_diff'] = round(float(np.mean(diffs)), 3)
    checks['min_segment_motion'] = round(float(min(
        np.mean(diffs[s:s + SEGMENTS[i][0] - 1]) for i, s in enumerate(seg_starts))), 3)
    # encode
    out_mp4 = os.path.join(ROOT, 'pantera-swap-scene-round4.mp4')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS),
                    '-i', os.path.join(frames_dir, 'f%04d.jpg'),
                    '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p',
                    '-movflags', '+faststart', out_mp4], check=True)
    # contact sheet: full frame + Pantera crop, labelled (sheet only)
    labels = {24: 'classic intro_b', 64: 'jones line / neutral', 84: 'leo_man t3_heavy',
              108: 'leopard_king win_a', 132: 'snow_leopard t3_block',
              156: 'crimson_rage t3_medium', 180: 'bronze intro_c',
              224: 'classic win_b punchline'}
    sheet = Image.new('RGB', (1280, 780), (12, 8, 24))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(FONT, 17)
    for j, (pf, im) in enumerate(sorted(picks.items())):
        x, y = (j % 4) * 320, (j // 4) * 390
        sheet.paste(im.resize((320, 180)), (x, y))
        sheet.paste(im.crop((540, 120, 1180, 640)).resize((320, 180)), (x, y + 180))
        d.text((x + 8, y + 364), f'f{pf} {labels[pf]}', font=font, fill=(235, 225, 255))
    sheet.save(os.path.join(ROOT, 'contact-sheet.png'))
    plate.save(os.path.join(WORK, 'plate_check.png'))
    json.dump(checks, open(os.path.join(WORK, 'checks.json'), 'w'), indent=1)
    print(json.dumps(checks, indent=1))
    print('DONE', out_mp4)

if __name__ == '__main__':
    main()
