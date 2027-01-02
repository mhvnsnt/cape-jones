"""V34 lighting renderer - Muse Fringe Jan 1 2027.
Tekken 8 stage standard in painter: hemisphere ambient (purple sky /
magenta ground bounce), key directional, blue back rim, two pink neon
point lights at lamp eggs with distance falloff, Blinn specular
(reflections on wet floor/stone/stepping stones), depth fog to deep
blue, emissive lamps + bloom, vignette + saturation grade.
Parts: (tris, cols, normals[, spec, emissive]). Fighters default
spec 0.18. Contact shadow discs added by caller as dark geometry."""
import ctypes, os
import numpy as np
from PIL import Image, ImageFilter
V34 = os.path.expanduser('~/workspace/cape-ep1-v35-jan1')
_so = os.path.join(V34, 'raster_v27.so')
_lib = ctypes.CDLL(_so)
_lib.raster_vc.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
BG = np.array([24, 22, 72], np.uint8)
KEY = np.array([-0.55, 0.80, 0.35]); KEY /= np.linalg.norm(KEY)
RIM = np.array([0.85, 0.35, -0.30]); RIM /= np.linalg.norm(RIM)
LAMPS = [np.array([2.05, 1.52, -2.05]), np.array([2.05, 1.52, 2.05])]
PINK = np.array([1.0, 0.22, 0.78])

def _norm(v):
    v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

def render_v34(parts, center, cam_dir, W=1280, H=720, dist=3.2, bloom=True):
    cam = np.asarray(center, float) + np.asarray(cam_dir, float) * dist
    fwd = _norm(np.asarray(center, float) - cam)
    right = _norm(np.cross(fwd, [0, 1, 0])); up = np.cross(right, fwd)
    tris_l, cols_l, nrm_l, spec_l, em_l = [], [], [], [], []
    for p in parts:
        t, c, n = p[0], p[1], p[2]
        tris_l.append(t); cols_l.append(np.asarray(c, float)); nrm_l.append(n)
        spec_l.append(np.asarray(p[3], float) if len(p) > 3 else np.full(t.shape[:2], 0.18))
        em_l.append(np.asarray(p[4], float) if len(p) > 4 else np.zeros(t.shape[:2] + (3,)))
    all_t = np.concatenate(tris_l); all_c = np.concatenate(cols_l)
    all_n = _norm(np.concatenate(nrm_l)); spec = np.concatenate(spec_l); em = np.concatenate(em_l)
    # lighting per vertex
    hemi = 0.34 + 0.20 * (all_n[..., 1] * 0.5 + 0.5)
    amb_tint = np.array([0.82, 0.72, 1.05])
    dif = np.clip(all_n @ KEY, 0, 1)
    rim = np.power(1 - np.abs(all_n @ fwd), 2.5) * np.clip(all_n @ RIM, 0, 1)
    light = hemi[..., None] * amb_tint + dif[..., None] * np.array([0.72, 0.66, 0.78]) \
        + rim[..., None] * np.array([0.25, 0.30, 0.85])
    view = _norm(cam - all_t)
    # key specular
    hv = _norm(KEY + view)
    light = light + (np.power(np.clip(np.sum(all_n * hv, -1), 0, 1), 42) * spec * 0.55)[..., None] \
        * np.array([0.9, 0.85, 1.0])
    # pink neon point lights + specular reflections
    for lamp in LAMPS:
        lv = lamp - all_t; d = np.linalg.norm(lv, axis=-1); ld = lv / np.maximum(d[..., None], 1e-9)
        att = 1.0 / (1.0 + 0.38 * d * d)
        diff = np.clip(np.sum(all_n * ld, -1), 0, 1)
        light = light + (diff * att * 0.78)[..., None] * PINK
        hv2 = _norm(ld + view)
        sp = np.power(np.clip(np.sum(all_n * hv2, -1), 0, 1), 60) * spec * att * 1.5
        light = light + sp[..., None] * PINK
    cols = all_c * light + em
    # fog by camera depth
    rel = all_t - cam; cz = rel @ fwd; cx = rel @ right; cy = rel @ up
    fog = np.clip((cz - 5.5) / 9.0, 0, 0.72)[..., None]
    cols = cols * (1 - fog) + np.array([30., 28, 96]) * fog
    focal = H * 1.05
    sx = W / 2 + cx / np.maximum(cz, 0.05) * focal
    sy = H / 2 - cy / np.maximum(cz, 0.05) * focal
    keep = cz.min(1) > 0.2
    verts = np.stack([sx, sy, cz, cols[..., 0], cols[..., 1], cols[..., 2]], -1)
    tris_arr = np.ascontiguousarray(verts[keep].reshape(-1, 18).astype(np.float32))
    img = np.tile(BG, (H, W, 1)).copy()
    _lib.raster_vc(tris_arr.ctypes.data, len(tris_arr), img.ctypes.data, W, H)
    arr = img.astype(float)
    if bloom:
        # pink/bright bloom: threshold, blur, additive
        pinkness = np.clip(arr[..., 0] - arr[..., 1] * 1.15, 0, 255) * np.clip(arr[..., 2] - 90, 0, 255) / 255
        glow = np.zeros_like(arr); glow[..., 0] = pinkness; glow[..., 2] = pinkness * 0.85
        g = Image.fromarray(np.clip(glow, 0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(14))
        arr = arr + np.asarray(g).astype(float) * 0.85
        g2 = Image.fromarray(np.clip(glow, 0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(4))
        arr = arr + np.asarray(g2).astype(float) * 0.5
    # grade: saturation + vignette
    gray = arr.mean(-1, keepdims=True); arr = gray + (arr - gray) * 1.14
    yy, xx = np.mgrid[0:H, 0:W]
    vig = 1 - 0.30 * (((xx - W/2) / (W/2))**2 + ((yy - H/2) / (H/2))**2) / 2
    arr = np.clip(arr * vig[..., None] * 1.04, 0, 255)
    return Image.fromarray(arr.astype('uint8'))

def shadow_disc(x, z, r=0.42, strength=0.45, y=0.012):
    """Contact shadow geometry just above floor."""
    seg = 28; tris = []; cols = []; nrm = []
    c = np.array([x, y, z])
    for i in range(seg):
        a0, a1 = 2*np.pi*i/seg, 2*np.pi*(i+1)/seg
        p0 = c + [r*np.cos(a0), 0, r*0.72*np.sin(a0)]
        p1 = c + [r*np.cos(a1), 0, r*0.72*np.sin(a1)]
        tris.append([c, p1, p0])
        base = np.array([26., 18, 58]) * (1 - strength)
        cols.append([base, base*1.5, base*1.5]); nrm.append([[0, 1, 0]]*3)
    return (np.array(tris), np.array(cols), np.array(nrm, float),
            np.zeros((seg, 3)), np.zeros((seg, 3, 3)))
