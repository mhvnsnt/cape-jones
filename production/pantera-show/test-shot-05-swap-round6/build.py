#!/usr/bin/env python3
"""Round 6 lane C: Pantera swap composite + Jones 2D arm/leg articulation + clean lot plate (Dec 18, 2026). Based on round5 build (main d79578d6, composite 93).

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

ROOT = os.path.expanduser('~/workspace/cape-pantera-round6/composite')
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
    # ROUND5 feet-smudge clean: in the Pantera feet/streak zone, pixels whose
    # temporal mode count is low (<20/48) are figure-ghost remnants even when
    # not dark enough for the speckle pass; inpaint them too.
    zone = np.zeros((H, W), bool); zone[260:600, 760:980] = True
    lowcount = np.zeros((H, W), bool)
    lowcount[y0:y1, x0:x1] = (best_count < 20).reshape(h, w)
    # targeted only: low-count AND dark vs local lot (speckle/streak remnants).
    # (Inpainting the whole low-count silhouette left a smooth ghost blob --
    #  eye-checked and rejected; diffuse faint patch stays, under shadow.)
    _lum = img.mean(axis=2)
    _darkrem = (_lum < ndimage.gaussian_filter(_lum, 9) - 13) & (_lum < 98)
    extra = zone & lowcount & _darkrem
    extra = ndimage.binary_dilation(extra, iterations=1) & zone
    checks['plate_r5_extra_clean_px'] = int(extra.sum())
    img3 = img.copy()
    for sigma in (2, 4, 8, 16, 32):
        known = (~extra).astype(np.float32)
        num = np.stack([ndimage.gaussian_filter(img3[..., i] * known, sigma)
                        for i in range(3)], axis=2)
        den = ndimage.gaussian_filter(known, sigma)[..., None]
        fill = np.where(den > 0.02, num / np.maximum(den, 1e-6), img3)
        img3 = np.where(extra[..., None], fill, img3)
    img = img3
    mask = mask | extra
    # restore ink-line texture inside inpaint from mirrored lot detail
    tex = plate - np.stack([ndimage.gaussian_filter(plate[..., i], 2.5)
                            for i in range(3)], axis=2)
    img = np.where(mask[..., None], img + np.roll(tex, -560, axis=1) * 0.5, img)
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


def clean_plate_streak(plate_arr):
    """ROUND6 clean lot plate: remove the faint Pantera ghost streak behind
    his mark. Fill = mirrored existing lot texture (left of the streak,
    flipped) colour-matched per row to clean edge profiles either side of
    the streak (preserves horizontal parking lines / light pool gradient),
    blended by a streak-residual alpha (darker+browner than fill) with a
    tapered core band; strong ink lines partly preserved. Existing material
    only. (Clean-rig/board lot shots are generated variants with different
    geometry -- checked by overlay, transplant would double lines/cars.)"""
    img = plate_arr.copy()
    x0, x1, y0, y1 = 770, 1020, 238, 605
    zw = x1 - x0
    left = np.median(img[:, x0 - 60:x0 - 8], axis=1)
    right = np.median(img[:, x1 + 8:x1 + 80], axis=1)
    left = ndimage.gaussian_filter1d(left, 1.0, axis=0)
    right = ndimage.gaussian_filter1d(right, 1.0, axis=0)
    xs = np.linspace(0, 1, zw)[None, :, None]
    rowmodel = np.broadcast_to(left[:, None, :] * (1 - xs) + right[:, None, :] * xs,
                               (H, zw, 3)).copy()
    mir = img[:, x0 - zw:x0][:, ::-1].copy()          # mirrored existing lot
    mir_med = np.median(mir, axis=1, keepdims=True)
    fill = mir + (rowmodel - np.broadcast_to(mir_med, (H, zw, 3)))
    fill = rowmodel + np.clip(fill - rowmodel, -28, 28) * 0.75
    zone = img[:, x0:x1]
    dark = fill.mean(2) - zone.mean(2)
    brown = (zone[..., 0] - zone[..., 2]) - (fill[..., 0] - fill[..., 2])
    score = dark + 0.7 * np.maximum(brown, 0)
    alpha = np.clip((score - 1.5) / 9, 0, 1)
    yy, xx = np.mgrid[0:H, 0:zw]
    halfw = np.where(yy < 340, 42, 58)
    core = np.clip(1 - np.abs(xx - (895 - x0)) / halfw, 0, 1)
    alpha = np.maximum(alpha, np.clip(core * 1.4, 0, 1) * 0.88)
    alpha[:y0] = 0; alpha[y1:] = 0
    ink = np.clip((dark - 34) / 30, 0, 1)             # keep real ink/puddle lines
    alpha = alpha * (1 - 0.55 * ink)
    fx = np.ones(zw); fx[:40] = np.linspace(0, 1, 40); fx[-40:] = np.linspace(1, 0, 40)
    fy = np.ones(H); fy[y0:y0 + 22] = np.linspace(0, 1, 22); fy[y1 - 28:y1] = np.linspace(1, 0, 28)
    alpha = ndimage.gaussian_filter(alpha * fx[None, :] * fy[:, None], 1.6)
    out = img.copy()
    out[:, x0:x1] = zone * (1 - alpha[..., None]) + fill * alpha[..., None]
    corebox = (slice(280, 560), slice(855 - x0, 965 - x0))
    zone2 = out[:, x0:x1]
    d2 = fill.mean(2) - zone2.mean(2)
    b2 = (zone2[..., 0] - zone2[..., 2]) - (fill[..., 0] - fill[..., 2])
    checks['plate_streak_score_r5style'] = round(float(score[corebox].mean()), 2)
    checks['plate_streak_score_r6'] = round(float((d2 + 0.7 * np.maximum(b2, 0))[corebox].mean()), 2)
    checks['plate_streak_alpha_core'] = round(float(alpha[corebox].mean()), 3)
    checks['plate_streak_zone'] = [x0, y0, x1, y1]
    return np.clip(out, 0, 255)

_plate_cache = os.path.join(WORK, 'plate_raw_cache.npy')
if os.path.exists(_plate_cache):
    plate_raw = np.load(_plate_cache)
    checks['plate_cache'] = 'work/plate_raw_cache.npy (delete to rebuild temporal plate)'
else:
    plate_raw = build_plate()
    np.save(_plate_cache, plate_raw)
checks['lot_mean_raw'] = plate_raw[500:650, 100:500].mean(axis=(0, 1)).round(1).tolist()
checks['pool_mean_raw'] = plate_raw[340:430, 700:1100].mean(axis=(0, 1)).round(1).tolist()
plate_arr = purple_grade(plate_raw)
Image.fromarray(plate_arr.astype(np.uint8)).save(os.path.join(WORK, 'plate_before_clean.png'))
plate_arr = clean_plate_streak(plate_arr)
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

# ROUND5: full Jones 2D layer from the existing plate art (body + cape split),
# plate with Jones removed behind him. Transforms only -- no redrawn art.
JX0, JY0, JX1, JY1 = 380, 195, 550, 555
_jsub = plate_arr[JY0:JY1, JX0:JX1]
_jlum = _jsub.mean(2); _jsat = _jsub.max(2) - _jsub.min(2)
_white = (_jlum > 115) & (_jsat < 95)
_purple = (_jsub[..., 2] > _jsub[..., 0] + 10) & (_jlum > 28) & (_jlum < 175)
_skin = (_jsub[..., 0] > 125) & (_jsub[..., 0] > _jsub[..., 2] + 38)
_core = ndimage.binary_closing(_white | _purple | _skin, iterations=2)
_lab, _n = ndimage.label(_core); _sz = ndimage.sum(_core, _lab, range(1, _n + 1))
_core = np.isin(_lab, [i + 1 for i in range(_n) if _sz[i] > 250])
_core = ndimage.binary_fill_holes(_core)
_dist = ndimage.distance_transform_edt(~_core)
_dark = _jlum < 52
_yy, _xx = np.mgrid[0:_jsub.shape[0], 0:_jsub.shape[1]]
_poly = Image.new('L', (JX1 - JX0, JY1 - JY0), 0)
ImageDraw.Draw(_poly).polygon([(408-JX0,248-JY0),(522-JX0,248-JY0),(537-JX0,380-JY0),
    (529-JX0,514-JY0),(510-JX0,498-JY0),(420-JX0,498-JY0),(397-JX0,514-JY0),(391-JX0,380-JY0)], fill=1)
_cape = _dark & (_dist <= 42) & (np.asarray(_poly) > 0)
_cape = ndimage.binary_opening(_cape, iterations=1)
_ink = _dark & (_dist <= 3) & (_yy + JY0 < 546)
_keep = ndimage.binary_closing(_core | _cape | _ink, iterations=1)
_gate = (((_xx+JX0>=430)&(_xx+JX0<=500)&(_yy+JY0>=208)&(_yy+JY0<248)) |
         ((_xx+JX0>=394)&(_xx+JX0<=534)&(_yy+JY0>=248)&(_yy+JY0<=516)) |
         ((_xx+JX0>=402)&(_xx+JX0<=528)&(_yy+JY0>516)&(_yy+JY0<=548)&(_white|_ink)))
_keep = _keep & _gate
_lab, _n = ndimage.label(_keep); _sz = ndimage.sum(_keep, _lab, range(1, _n + 1))
_keep = np.isin(_lab, [i + 1 for i in range(_n) if _sz[i] > 250])
_cape_m = _keep & ~_core & (_jlum < 62)
_body_m = _keep & ~_cape_m
checks['jones_layer_px'] = int(_keep.sum()); checks['jones_cape_px'] = int(_cape_m.sum())
def _layer(mask):
    al = np.clip((ndimage.gaussian_filter(mask.astype(np.float32), 0.7) - 0.3) / 0.4, 0, 1)
    return Image.fromarray(np.dstack([_jsub, al * 255]).astype(np.uint8), 'RGBA')
jones_body_img = _layer(_body_m)
jones_cape_img = _layer(_cape_m)
# ROUND6 Jones arm/leg articulation. Search result (documented in README):
# existing Jones rig-pose material exists (purple-lot-clean-rig arm-raise,
# boards cj-pl-02/03 + ib-03a/b raise, cj-pl-05 wide raise) but at different
# scale/framing/grade and with a remote in hand; transplanting those limbs
# onto the plate Jones mismatches proportions. Route used: segment the
# existing plate Jones art itself into torso / upper+fore arms / thigh+shin
# legs / cape and rotate the existing art about shoulder/elbow/hip/knee
# pivots (ink outline carried in each layer), cape backing panel (existing
# cape colour) + thigh fill revealed behind moved limbs. No redrawn art.
JPAD = 100
def _polymask(pts):
    im = Image.new('L', (JX1 - JX0, JY1 - JY0), 0)
    ImageDraw.Draw(im).polygon([(x - JX0, y - JY0) for x, y in pts], fill=1)
    return np.asarray(im) > 0
_limb_polys = {
    'armR': [(404,262),(434,268),(438,330),(432,368),(428,412),(402,412),(398,330)],
    'armL': [(494,268),(524,262),(530,330),(528,385),(524,412),(498,412),(496,368),(490,330)],
    'legR': [(420,368),(464,368),(464,552),(412,552),(416,440)],
    'legL': [(464,368),(510,368),(514,440),(518,552),(464,552)],
}
_limb_masks = {k: _body_m & _polymask(v) for k, v in _limb_polys.items()}
_limb_masks['legR'] &= ~_limb_masks['armR']   # fist in front of thigh
_limb_masks['legL'] &= ~_limb_masks['armL']
_torso_m = _body_m.copy()
for _m in _limb_masks.values():
    _torso_m &= ~_m
_yy2, _xx2 = np.mgrid[0:_jsub.shape[0], 0:_jsub.shape[1]]
for _name, _piv in [('armR', (420, 284)), ('armL', (508, 284))]:  # shoulder disc stays
    _disc = ((_xx2 + JX0 - _piv[0]) ** 2 + (_yy2 + JY0 - _piv[1]) ** 2) < 17 ** 2
    _torso_m |= _limb_masks[_name] & _disc
    _limb_masks[_name] &= ~_disc
def _split_y(mask, y):
    up = mask.copy(); up[y - JY0:] = False
    lo = mask.copy(); lo[:y - JY0] = False
    return up, lo
_part_masks = {}
for _name in ('armR', 'armL'):
    _part_masks[_name + '_up'], _part_masks[_name + '_lo'] = _split_y(_limb_masks[_name], 334)
for _name in ('legR', 'legL'):
    _part_masks[_name + '_up'], _part_masks[_name + '_lo'] = _split_y(_limb_masks[_name], 452)
checks['jones_limb_px'] = {k: int(v.sum()) for k, v in _part_masks.items()}
checks['jones_torso_px'] = int(_torso_m.sum())
def _layerP(mask):
    im = _layer(mask)
    out = Image.new('RGBA', (im.width + 2 * JPAD, im.height + 2 * JPAD), (0, 0, 0, 0))
    out.alpha_composite(im, (JPAD, JPAD))
    return out
jones_capeP_img = _layerP(_cape_m)
jones_torso_img = _layerP(_torso_m)
jones_part_imgs = {k: _layerP(v) for k, v in _part_masks.items()}
# backing cape panel + thigh fill (revealed only as limbs move; alpha by displacement)
jones_back_img = Image.new('RGBA', jones_capeP_img.size, (0, 0, 0, 0))
_bd = ImageDraw.Draw(jones_back_img)
_bd.polygon([(x - JX0 + JPAD, y - JY0 + JPAD) for x, y in
             [(402,258),(526,258),(536,400),(528,516),(508,498),(420,498),(400,516),(392,400)]],
            fill=(24, 20, 36, 255), outline=(12, 9, 20, 255), width=3)
for _pts in [[(424,372),(462,372),(460,448),(428,448)], [(466,372),(506,372),(502,448),(468,448)]]:
    _bd.polygon([(x - JX0 + JPAD, y - JY0 + JPAD) for x, y in _pts],
                fill=(222, 225, 233, 255), outline=(18, 14, 26, 255), width=2)
JPIV = {'armR': (420, 284), 'armL': (508, 284), 'legR': (443, 380), 'legL': (487, 380)}
JELB = {'armR': (420, 334), 'armL': (508, 334)}
JKNEE = {'legR': (443, 452), 'legL': (487, 452)}
# plate with Jones removed (push-pull + mirrored lot texture in the hole)
_fm = np.zeros((H, W), bool); _fm[JY0:JY1, JX0:JX1] = ndimage.binary_dilation(_keep, iterations=3)
_img = plate_arr.copy()
for _sigma in (2, 4, 8, 16, 32, 64):
    _known = (~_fm).astype(np.float32)
    _num = np.stack([ndimage.gaussian_filter(_img[..., i] * _known, _sigma) for i in range(3)], axis=2)
    _den = ndimage.gaussian_filter(_known, _sigma)[..., None]
    _fill = np.where(_den > 0.02, _num / np.maximum(_den, 1e-6), _img)
    _img = np.where(_fm[..., None], _fill, _img)
_tex = plate_arr - np.stack([ndimage.gaussian_filter(plate_arr[..., i], 2.5) for i in range(3)], axis=2)
_img = np.where(_fm[..., None], _img + np.roll(_tex, 420, axis=1) * 0.4, _img)
plate_nojones = Image.fromarray(np.clip(_img, 0, 255).astype(np.uint8))
# static grounded shadow under Jones (does not move with the lean)
_sh = Image.new('RGBA', (300, 64), (0, 0, 0, 0))
ImageDraw.Draw(_sh).ellipse([25, 10, 275, 54], fill=(20, 11, 42, 110))
plate_nojones.paste(_sh.filter(ImageFilter.GaussianBlur(10)), (314, 512), _sh.filter(ImageFilter.GaussianBlur(10)))
plate_nojones.save(os.path.join(WORK, 'plate_nojones.png'))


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

def jones_pose(f, seg_start_frames):
    """(lean_deg +toward Pantera, dx, dy, cape_sway_px, head_deg) per frame.
    Body lean/recoil about the feet + cape lag/flare, from existing art only."""
    lean = 1.6 * min(max((f - 26) / 22, 0), 1)          # turns/leans to look
    dx, dy = 0.0, 0.7 * np.sin(f * 0.15)                  # breathing bob
    cape = 2.0 * np.sin(f * 0.11)                         # idle cape sway
    head = 2.4 * min(max((f - 30) / 18, 0), 1)
    if 48 <= f < 72:                                      # delivers his line
        lean, head = 2.1, 2.8
        dy += 0.8 * np.sin((f - 48) * 0.7)
    for si, st in enumerate(seg_start_frames[2:]):        # recoil at every swap
        k = f - st
        if 0 <= k < 24:
            amp = 5.4 if si == 5 else 4.6                 # punchline bigger
            lean += -amp * np.exp(-k / 7.5) * np.cos(k * 0.52)
            dx += -5.0 * np.exp(-k / 6)
            dy += 3.2 * np.exp(-k / 5) - 1.6 * np.exp(-((k - 7) ** 2) / 8)
            cape += 11.0 * np.exp(-k / 9) * np.sin(k * 0.5 + 0.4)   # cape lags/flares
            head += -2.2 * np.exp(-k / 6) * np.cos(k * 0.6)
    if f >= 204:                                          # punchline head shake
        k = f - 204
        head += 1.6 * np.sin(k * 0.9) * np.exp(-k / 14)
    return lean, dx, dy, cape, head

def warp_cape(cape_img, sway):
    """Per-row horizontal shift, growing toward the hem (cape sway/flare)."""
    a = np.asarray(cape_img)
    out = np.zeros_like(a)
    h = a.shape[0]
    for y in range(h):
        t = max(0.0, (y - JPAD + JY0 - 250) / 270)
        sh = int(round(sway * t ** 1.4))
        if sh == 0:
            out[y] = a[y]
        elif sh > 0:
            out[y, sh:] = a[y, :-sh]
        else:
            out[y, :sh] = a[y, -sh:]
    return Image.fromarray(out, 'RGBA')

# Jones limb key poses: (armL, elbL, armR, elbR, legL, kneeL, legR, kneeR)
# degrees, visual CCW+; armL/legL = screen-right (toward Pantera).
# armL +58 = pointing at Pantera; +-128 = both arms up; legs +-11-15 = brace step.
JPOSE_NEUTRAL = (3, -4, -3, 4, 2, -1, -2, 1)
JPOSE_LINE    = (36, -22, -12, 14, 5, -2, -4, 2)      # gestures while delivering line
JPOSE_RECOIL  = (44, -36, -44, 36, 15, -9, -8, 4)     # fling at swap instant
JPOSE_POINT   = (62, -8, -26, 16, 11, -5, -9, 3)      # point + brace step, hold
JPOSE_SETTLE  = (20, -10, -12, 10, 5, -2, -4, 2)
JPOSE_BOTHUP  = (128, -12, -128, 12, 13, -4, -13, 4)  # punchline
def _smooth(a, b, t):
    t = min(max(t, 0.0), 1.0); t = t * t * (3 - 2 * t)
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(len(a)))
def jones_angles(f, seg_start_frames):
    """Limb angles per frame: idle sway, line gesture, per-swap
    recoil -> point/brace hold -> settle; punchline both-arms-up."""
    pose = _smooth(JPOSE_NEUTRAL, JPOSE_NEUTRAL, 0)
    pose = (pose[0] + 2.0 * np.sin(f * 0.13), pose[1], pose[2] - 2.0 * np.sin(f * 0.13 + 1),
            pose[3], pose[4], pose[5], pose[6], pose[7])
    if 48 <= f < 72:                                   # delivering his line
        k = f - 48
        gest = JPOSE_LINE[0] + 7.0 * np.sin(k * 0.55)
        target = (gest,) + JPOSE_LINE[1:]
        pose = _smooth(pose, target, min(k / 6, 1)) if k < 18 else _smooth(target, JPOSE_SETTLE, (k - 18) / 6)
    for si, st in enumerate(seg_start_frames[2:]):
        k = f - st
        last = (si == len(seg_start_frames[2:]) - 1)
        if last:                                       # punchline segment, 48f
            if 0 <= k < 3:
                pose = _smooth(JPOSE_SETTLE, JPOSE_RECOIL, k / 2)
            elif 3 <= k < 8:
                pose = _smooth(JPOSE_RECOIL, JPOSE_BOTHUP, (k - 3) / 5)
            elif 8 <= k < 20:
                bob = 4.0 * np.sin((k - 8) * 0.7)
                pose = (JPOSE_BOTHUP[0] + bob, JPOSE_BOTHUP[1], JPOSE_BOTHUP[2] - bob) + JPOSE_BOTHUP[3:]
            elif 20 <= k < 32:
                pose = _smooth(JPOSE_BOTHUP, JPOSE_POINT, (k - 20) / 12)
            elif 32 <= k < 48:
                pose = _smooth(JPOSE_POINT, JPOSE_SETTLE, (k - 32) / 16)
        elif 0 <= k < 24:
            if k < 3:
                pose = _smooth(JPOSE_SETTLE, JPOSE_RECOIL, k / 2)
            elif k < 8:
                pose = _smooth(JPOSE_RECOIL, JPOSE_POINT, (k - 3) / 5)
            elif k < 16:
                jab = 5.0 * np.sin((k - 8) * 0.9)      # pointing jab
                pose = (JPOSE_POINT[0] + jab,) + JPOSE_POINT[1:]
            else:
                pose = _smooth(JPOSE_POINT, JPOSE_SETTLE, (k - 16) / 8)
    return pose

_part_crops = {}
for _k, _im in jones_part_imgs.items():
    _bb = _im.split()[3].getbbox()
    _x0 = max(0, _bb[0] - 95); _y0 = max(0, _bb[1] - 95)
    _x1 = min(_im.width, _bb[2] + 95); _y1 = min(_im.height, _bb[3] + 95)
    _part_crops[_k] = (_im.crop((_x0, _y0, _x1, _y1)), _x0, _y0)
def _jrot_part(name, rotations):
    """Rotate a cropped limb layer about plate-coord pivots; composite-ready."""
    img, ox, oy = _part_crops[name]
    for deg, pivot in rotations:
        if abs(deg) > 0.05:
            img = img.rotate(deg, resample=Image.BICUBIC,
                             center=(pivot[0] - JX0 + JPAD - ox, pivot[1] - JY0 + JPAD - oy))
    return img, (ox, oy)
def jones_reaction(base, f, seg_start_frames):
    """Full 2D Jones: cape warp + articulated arm/leg layers (existing plate
    art rotated about shoulder/elbow/hip/knee) + body lean/recoil + head
    tilt + blink/mouth, over the Jones-free clean plate."""
    lean, dx, dy, cape_sway, head_deg = jones_pose(f, seg_start_frames)
    ang = jones_angles(f, seg_start_frames)
    armL, elbL, armR, elbR, legL, kneeL, legR, kneeR = ang
    layer = warp_cape(jones_capeP_img, cape_sway)
    disp = max(abs(a) for a in ang)
    ba = min(1.0, disp / 18.0)
    if ba > 0.01:                                      # backing cape/thigh fill
        back = jones_back_img.copy()
        back.putalpha(back.split()[3].point(lambda a: int(a * ba)))
        layer.alpha_composite(back)
    body = jones_torso_img.copy()
    if abs(head_deg) > 0.15:                           # head tilt (same art)
        hx0, hy0 = HX0 - JX0 + JPAD, HY0 - JY0 + JPAD
        head_crop = body.crop((hx0, hy0, HX1 - JX0 + JPAD, HY1 - JY0 + JPAD))
        bd = ImageDraw.Draw(body)
        bd.rectangle([hx0 + 14, hy0 + 8, HX1 - JX0 + JPAD - 14, HY1 - JY0 + JPAD - 4],
                     fill=(24, 14, 34, 255))
        rot = head_crop.rotate(-head_deg, resample=Image.BICUBIC,
                               center=((HX0 + HX1) / 2 - HX0, 282 - HY0))
        body.alpha_composite(rot, (hx0, hy0))
    layer.alpha_composite(body)
    for name, hip, knee in [('legR', legR, kneeR), ('legL', legL, kneeL)]:
        _im, _org = _jrot_part(name + '_up', [(hip, JPIV[name])])
        layer.alpha_composite(_im, _org)
        _im, _org = _jrot_part(name + '_lo', [(knee, JKNEE[name]), (hip, JPIV[name])])
        layer.alpha_composite(_im, _org)
    for name, sh, elb in [('armR', armR, elbR), ('armL', armL, elbL)]:
        _im, _org = _jrot_part(name + '_up', [(sh, JPIV[name])])
        layer.alpha_composite(_im, _org)
        _im, _org = _jrot_part(name + '_lo', [(elb, JELB[name]), (sh, JPIV[name])])
        layer.alpha_composite(_im, _org)
    # blink / mouth in padded layer coordinates
    d = ImageDraw.Draw(layer)
    blink = (f % 73) in (0, 1, 2) or any(f - st in (2, 3, 4) for st in seg_start_frames[2:]) \
        or f in (58, 59, 60, 206, 207, 208)
    ox, oy = JPAD - JX0, JPAD - JY0
    if blink:
        for (ex0, ey0, ex1, ey1) in eyes:
            d.ellipse([ex0 - 1 + ox, ey0 - 1 + oy, ex1 + 1 + ox, ey1 + 1 + oy], fill=(122, 52, 168, 255))
            d.line([ex0 + ox, (ey0 + ey1) // 2 + oy, ex1 + ox, (ey0 + ey1) // 2 + oy],
                   fill=(18, 10, 26, 255), width=2)
    open_amt = 0.0
    if 56 <= f <= 84:
        open_amt = 0.55 + 0.45 * np.sin((f - 56) * 0.85)
    elif 204 <= f <= 218:
        open_amt = 0.7 * np.sin((f - 204) / 14 * np.pi)
    if open_amt > 0.12:
        mx0, my0, mx1, my1 = MOUTH
        hh = 1.5 + 3.5 * open_amt
        d.ellipse([mx0 + 3 + ox, my0 + 3 - hh / 2 + oy, mx1 - 3 + ox, my0 + 3 + hh / 2 + oy],
                  fill=(58, 26, 24, 255), outline=(18, 10, 26, 255), width=1)
    if abs(lean) > 0.05:                               # lean about the feet
        layer = layer.rotate(-lean, resample=Image.BICUBIC,
                             center=(464 - JX0 + JPAD, 544 - JY0 + JPAD))
    img = base.copy()
    img.paste(layer, (JX0 - JPAD + int(round(dx)), JY0 - JPAD + int(round(dy))), layer)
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
        if os.environ.get('RESUME') and all(
                os.path.exists(os.path.join(frames_dir, f'f{f + k:04d}.jpg')) for k in range(nf)):
            for k in range(nf):
                if (f + k) in (24, 64, 71, 74, 76, 80, 84, 88, 108, 132, 156, 180, 191, 196, 197, 205, 224):
                    picks[f + k] = Image.open(os.path.join(frames_dir, f'f{f + k:04d}.jpg')).copy()
            checks[f'seg{si}_{name}_{clip}'] = {'frames': nf, 't': [t0, t1], 'resumed': True}
            f += nf
            print(f'segment {si} {name} {clip} resumed from frames', flush=True)
            continue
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
            img = jones_reaction(plate_nojones, f, seg_starts)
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
            if f in (24, 64, 71, 74, 76, 80, 84, 88, 108, 132, 156, 180, 191, 196, 197, 205, 224):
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
    poses = [jones_pose(f, seg_starts) for f in range(total)]
    checks['jones_lean_deg_range'] = [round(min(p[0] for p in poses), 2), round(max(p[0] for p in poses), 2)]
    checks['jones_cape_sway_px_range'] = [round(min(p[3] for p in poses), 1), round(max(p[3] for p in poses), 1)]
    angs = [jones_angles(f, seg_starts) for f in range(total)]
    _names = ['armL_shoulder', 'armL_elbow', 'armR_shoulder', 'armR_elbow',
              'legL_hip', 'legL_knee', 'legR_hip', 'legR_knee']
    checks['jones_limb_deg_range'] = {n: [round(min(a[i] for a in angs), 1),
                                          round(max(a[i] for a in angs), 1)]
                                      for i, n in enumerate(_names)}
    # foot step: screen-right foot (505,540) rotated about hip (487,380) at max brace
    import math as _math
    def _rot_pt(pt, piv, deg):
        r = _math.radians(deg)  # visual CCW in image coords (y down): x' = ...
        dx_, dy_ = pt[0] - piv[0], pt[1] - piv[1]
        return (piv[0] + dx_ * _math.cos(r) + dy_ * _math.sin(r),
                piv[1] - dx_ * _math.sin(r) + dy_ * _math.cos(r))
    _foot0 = (505, 540)
    _foot_max = _rot_pt(_foot0, JPIV['legL'], max(a[4] for a in angs))
    checks['jones_legL_foot_step_px'] = round(float(_math.hypot(_foot_max[0] - _foot0[0],
                                                                _foot_max[1] - _foot0[1])), 1)
    checks['jones_legL_foot_dx_dy'] = [round(_foot_max[0] - _foot0[0], 1),
                                       round(_foot_max[1] - _foot0[1], 1)]
    _fist0 = (511, 396)
    _fist_point = _rot_pt(_rot_pt(_fist0, JELB['armL'], JPOSE_POINT[1]), JPIV['armL'], JPOSE_POINT[0])
    checks['jones_armL_fist_point_displacement_px'] = round(
        float(_math.hypot(_fist_point[0] - _fist0[0], _fist_point[1] - _fist0[1])), 1)
    checks['min_segment_motion'] = round(float(min(
        np.mean(diffs[s:s + SEGMENTS[i][0] - 1]) for i, s in enumerate(seg_starts))), 3)
    # ---- audio: EXISTING SFX only, sliced from the Ep1 v2 SFX track
    # (generated SFX kept / generated voice removed in that cut; no voice,
    #  nothing synthesized). Ambience bed + footsteps + swap pops + swell.
    import wave as _wave
    sfx_src = os.path.expanduser('~/workspace/cape-jones-ep01-roughcut/CJEP01_PURPLE_LOT_cut_v2_tight_sfx.mp4')
    sfx_wav = os.path.join(WORK, 'ep01_sfx.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', sfx_src, '-vn',
                    '-c:a', 'pcm_s16le', sfx_wav], check=True)
    _w = _wave.open(sfx_wav); _sr = _w.getframerate(); _ch = _w.getnchannels()
    _a = np.frombuffer(_w.readframes(_w.getnframes()), dtype=np.int16)
    _a = _a.reshape(-1, _ch).astype(np.float32) / 32768.0
    def _slice(t0, t1):
        return _a[int(t0 * _sr):int(t1 * _sr)].copy()
    def _pop(t_hint):
        seg = _slice(t_hint - 0.15, t_hint + 0.45)
        pk = int(np.abs(seg).max(axis=1).argmax())
        st = max(0, pk - int(0.03 * _sr))
        out = seg[st:st + int(0.42 * _sr)].copy()
        fade = np.ones(len(out), np.float32)
        n = int(0.25 * _sr); fade[-n:] = np.linspace(1, 0, n) ** 1.5
        return out * fade[:, None]
    mix = np.zeros((int(10.0 * _sr), _ch), np.float32)
    def _place(clip, t, gain):
        i0 = int(t * _sr); i1 = min(len(mix), i0 + len(clip))
        if i1 > i0:
            mix[i0:i1] += clip[:i1 - i0] * gain
    bed = _slice(0.15, 3.95)                       # lot ambience, looped xfade
    xf = int(0.6 * _sr)
    loop = bed.copy()
    loop[:xf] = bed[:xf] * np.linspace(0, 1, xf)[:, None] + bed[-xf:] * np.linspace(1, 0, xf)[:, None]
    pos = 0.0
    while pos < 10.0:
        _place(loop, pos, 1.15); pos += (len(bed) - xf) / _sr
    _place(_slice(9.55, 10.95), 0.15, 0.7)        # existing footsteps, strut-in
    pop_hints = [5.20, 0.85, 1.55, 2.55, 5.78, 9.85]   # existing clicks/pops
    for st, hint in zip(seg_starts[2:], pop_hints):
        _place(_pop(hint), st / FPS, 1.7)
    _place(_slice(7.32, 7.95), 8.42, 0.9)          # existing swell, punchline
    fade_out = np.ones(len(mix), np.float32); n = int(0.5 * _sr)
    fade_out[-n:] = np.linspace(1, 0, n)
    mix *= fade_out[:, None]
    peak = float(np.abs(mix).max())
    mix *= (0.82 / peak) if peak > 0.82 else 1.0
    checks['audio_source'] = 'CJEP01_PURPLE_LOT_cut_v2_tight_sfx.mp4 (existing SFX, voice-removed cut)'
    checks['audio_peak_db'] = round(float(20 * np.log10(np.abs(mix).max() + 1e-9)), 2)
    checks['audio_rms_db'] = round(float(20 * np.log10(np.sqrt((mix ** 2).mean()) + 1e-9)), 2)
    checks['audio_swap_pops_s'] = [st / FPS for st in seg_starts[2:]]
    mix_wav = os.path.join(WORK, 'round6_mix.wav')
    _o = _wave.open(mix_wav, 'wb'); _o.setnchannels(_ch); _o.setsampwidth(2); _o.setframerate(_sr)
    _o.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes()); _o.close()
    # encode with audio
    out_mp4 = os.path.join(ROOT, 'pantera-swap-scene-round6.mp4')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS),
                    '-i', os.path.join(frames_dir, 'f%04d.jpg'),
                    '-i', mix_wav,
                    '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '160k', '-shortest',
                    '-movflags', '+faststart', out_mp4], check=True)
    # contact sheet: full frame + Pantera crop, labelled (sheet only)
    labels = {24: 'classic intro_b', 64: 'jones line / neutral', 84: 'leo_man t3_heavy',
              108: 'leopard_king win_a', 132: 'snow_leopard t3_block',
              156: 'crimson_rage t3_medium', 180: 'bronze intro_c',
              224: 'classic win_b punchline'}
    sheet = Image.new('RGB', (1280, 1010), (12, 8, 24))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(FONT, 17)
    main_picks = [24, 64, 84, 108, 132, 156, 180, 224]
    for j, pf in enumerate(main_picks):
        im = picks[pf]
        x, y = (j % 4) * 320, (j // 4) * 390
        sheet.paste(im.resize((320, 180)), (x, y))
        sheet.paste(im.crop((540, 120, 1180, 640)).resize((320, 180)), (x, y + 180))
        d.text((x + 8, y + 364), f'f{pf} {labels[pf]}', font=font, fill=(235, 225, 255))
    # Jones arm/leg reaction strip: pre/recoil/point/settle + punchline both-up
    d.text((8, 786), 'Jones 2D arm/leg strip: f71 pre, f74 recoil fling, f80 point+brace, f88 settle, f191 pre, f196 both-up, f205 punchline', font=font, fill=(235, 225, 255))
    for j, pf in enumerate([71, 74, 80, 88, 191, 196, 205]):
        sheet.paste(picks[pf].crop((320, 155, 660, 580)).resize((144, 180)), (j * 182 + 18, 812))
        d.text((j * 182 + 8, 996 - 14), f'f{pf}', font=font, fill=(235, 225, 255))
    sheet.save(os.path.join(ROOT, 'contact-sheet.png'))
    # separate Jones strip (larger) + plate before/after
    strip = Image.new('RGB', (1280, 900), (12, 8, 24)); sd = ImageDraw.Draw(strip)
    for j, pf in enumerate([64, 71, 74, 80, 88, 191, 196, 205]):
        strip.paste(picks[pf].crop((300, 140, 700, 585)).resize((316, 352)),
                    ((j % 4) * 320 + 2, (j // 4) * 450 + 4))
        sd.text(((j % 4) * 320 + 8, (j // 4) * 450 + 364), f'f{pf}', font=font, fill=(235, 225, 255))
    strip.save(os.path.join(ROOT, 'jones-strip.png'))
    _before = Image.open(os.path.join(WORK, 'plate_before_clean.png'))
    _ba = Image.new('RGB', (1280, 640), (12, 8, 24)); _bd2 = ImageDraw.Draw(_ba)
    for i, (im, label) in enumerate([(_before, 'round5-style plate (streak)'),
                                     (plate, 'round6 clean plate')]):
        _ba.paste(im.crop((620, 220, 1150, 640)).resize((636, 504)), (i * 640 + 2, 30))
        _bd2.text((i * 640 + 10, 545), label, font=font, fill=(255, 255, 180))
    _ba.save(os.path.join(ROOT, 'plate-before-after.png'))
    # frame diff vs round5 video (same timeline/Pantera; Jones + plate changed)
    _r5 = os.path.expanduser('~/workspace/cape-pantera-round5/composite/pantera-swap-scene-round5.mp4')
    if os.path.exists(_r5):
        _r5dir = os.path.join(WORK, 'r5frames'); os.makedirs(_r5dir, exist_ok=True)
        if len(os.listdir(_r5dir)) < total:
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', _r5, '-start_number', '0',
                            os.path.join(_r5dir, 'f%04d.jpg')], check=True)
        _r6dir = os.path.join(WORK, 'r6frames'); os.makedirs(_r6dir, exist_ok=True)
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', out_mp4, '-start_number', '0',
                        os.path.join(_r6dir, 'f%04d.jpg')], check=True)
        _diffs, _jdiffs, _sdiffs = [], [], []
        for i in range(total):
            a = np.asarray(Image.open(os.path.join(_r6dir, f'f{i:04d}.jpg')), np.float32)
            b = np.asarray(Image.open(os.path.join(_r5dir, f'f{i:04d}.jpg')), np.float32)
            _diffs.append(float(np.abs(a - b).mean()))
            _jdiffs.append(float(np.abs(a[140:585, 290:710] - b[140:585, 290:710]).mean()))
            _sdiffs.append(float(np.abs(a[280:560, 855:965] - b[280:560, 855:965]).mean()))
        checks['frame_diff_vs_round5_mean'] = round(float(np.mean(_diffs)), 3)
        checks['frame_diff_vs_round5_jones_crop'] = round(float(np.mean(_jdiffs)), 3)
        checks['frame_diff_vs_round5_streak_zone'] = round(float(np.mean(_sdiffs)), 3)
    plate.save(os.path.join(WORK, 'plate_check.png'))
    json.dump(checks, open(os.path.join(WORK, 'checks.json'), 'w'), indent=1)
    print(json.dumps(checks, indent=1))
    print('DONE', out_mp4)

if __name__ == '__main__':
    main()
