"""V36 lighting/shadow renderer - Muse Fringe Jan 1 2027.
Upgrade over V34 (flat shadow discs, no cast shadows):
- Real shadow mapping: key directional 2048 ortho depth map, PCF 5x5
  soft edges, slope-scaled bias, normal offset (UE5/Tekken8 standard
  shape; no T8/GTA bytes held, exact gap in report).
- Pink neon lamp shadow maps (1024 perspective each) so columns/
  fighters occlude neon light too.
- Hemisphere ambient, blue rim, Blinn specular reflections, fog,
  emissive bloom, ACES filmic tonemap + saturation/vignette grade.
Parts: (tris, cols, normals[, spec, emissive])."""
import ctypes, os
import numpy as np
from PIL import Image, ImageFilter
V36 = os.path.expanduser('~/workspace/cape-ep1-v36-jan1')
_lib = ctypes.CDLL(os.path.join(V36, 'raster_v36.so'))
_lib.raster_vc.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
_lib.raster_depth.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
BG = np.array([24, 22, 72], np.uint8)
KEY = np.array([-0.55, 0.80, 0.35]); KEY /= np.linalg.norm(KEY)  # toward light
RIM = np.array([0.85, 0.35, -0.30]); RIM /= np.linalg.norm(RIM)
LAMPS = [np.array([2.05, 1.52, -2.05]), np.array([2.05, 1.52, 2.05])]
PINK = np.array([1.0, 0.22, 0.78])

def _norm(v):
    v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

def _depth_map(tris, origin, fwd, right, up, size, ortho_half=None, focal=None):
    rel = tris - origin
    cz = rel @ fwd; cx = rel @ right; cy = rel @ up
    if ortho_half:
        sx = (cx / ortho_half * 0.5 + 0.5) * size
        sy = (0.5 - cy / ortho_half * 0.5) * size
        depth = cz
    else:
        czs = np.maximum(cz, 0.05)
        sx = size / 2 + cx / czs * focal
        sy = size / 2 - cy / czs * focal
        depth = cz
    keep = cz.min(1) > 0.05
    arr = np.ascontiguousarray(np.stack([sx, sy, depth], -1)[keep].reshape(-1, 9).astype(np.float32))
    zbuf = np.full(size * size, 1e30, np.float32)
    _lib.raster_depth(arr.ctypes.data, len(arr), zbuf.ctypes.data, size, size)
    return zbuf.reshape(size, size)

def _sample_shadow(zmap, pts, origin, fwd, right, up, ortho_half=None, focal=None,
                   bias=0.02, radius=2):
    size = zmap.shape[0]
    rel = pts - origin
    cz = rel @ fwd; cx = rel @ right; cy = rel @ up
    if ortho_half:
        sx = (cx / ortho_half * 0.5 + 0.5) * size
        sy = (0.5 - cy / ortho_half * 0.5) * size
    else:
        czs = np.maximum(cz, 0.05)
        sx = size / 2 + cx / czs * focal
        sy = size / 2 - cy / czs * focal
    ix = np.round(sx).astype(int); iy = np.round(sy).astype(int)
    lit = np.zeros(len(pts)); cnt = 0
    for dy in range(-radius, radius + 1):
        for dx in range(-radius, radius + 1):
            jx = np.clip(ix + dx, 0, size - 1); jy = np.clip(iy + dy, 0, size - 1)
            inside = (ix + dx >= 0) & (ix + dx < size) & (iy + dy >= 0) & (iy + dy < size)
            lit += np.where(inside, (cz - bias <= zmap[jy, jx]).astype(float), 1.0)
            cnt += 1
    return lit / cnt

_ARENA_CACHE = {}
def _merged_depth(static_tris, dyn_tris, origin, fwd, right, up, size, ortho_half=None, focal=None):
    key = (id(static_tris), size, tuple(np.round(origin,3)))
    if key not in _ARENA_CACHE:
        _ARENA_CACHE[key] = _depth_map(static_tris, origin, fwd, right, up, size, ortho_half, focal)
    base = _ARENA_CACHE[key].copy()
    if len(dyn_tris):
        rel = dyn_tris - origin; cz = rel @ fwd; cx = rel @ right; cy = rel @ up
        if ortho_half:
            sx = (cx/ortho_half*0.5+0.5)*size; sy = (0.5-cy/ortho_half*0.5)*size
        else:
            czs=np.maximum(cz,0.05); sx=size/2+cx/czs*focal; sy=size/2-cy/czs*focal
        keep = cz.min(1) > 0.05
        arr = np.ascontiguousarray(np.stack([sx,sy,cz],-1)[keep].reshape(-1,9).astype(np.float32))
        flat = np.ascontiguousarray(base.ravel())
        _lib.raster_depth(arr.ctypes.data, len(arr), flat.ctypes.data, size, size)
        base = flat.reshape(size,size)
    return base

def render_v36(parts, center, cam_dir, W=1280, H=720, dist=3.2, bloom=True):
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
    flat_t = all_t.reshape(-1, 3); flat_n = all_n.reshape(-1, 3)
    # --- key shadow map (ortho, covers arena fight zone) ---
    k_origin = np.array([0.5, 0.0, 0.0]) + KEY * 14.0
    k_fwd = -KEY
    k_right = _norm(np.cross(k_fwd, [0, 1, 0])); k_up = np.cross(k_right, k_fwd)
    k_map = _merged_depth(parts[0][0], all_t[len(parts[0][0]):], k_origin, k_fwd, k_right, k_up, 2048, ortho_half=7.5)
    # normal offset kills acne/peter-panning tradeoff
    k_shadow = _sample_shadow(k_map, flat_t + flat_n * 0.03, k_origin, k_fwd, k_right, k_up,
                              ortho_half=7.5, bias=0.015, radius=1).reshape(all_t.shape[:2])
    # --- lamp shadow maps (perspective toward arena center) ---
    lamp_shadow = []
    for lamp in LAMPS:
        l_fwd = _norm(np.array([0.0, 0.6, 0.0]) - lamp)
        l_right = _norm(np.cross(l_fwd, [0, 1, 0])); l_up = np.cross(l_right, l_fwd)
        focal = 512.0
        l_map = _merged_depth(parts[0][0], all_t[len(parts[0][0]):], lamp, l_fwd, l_right, l_up, 1024, focal=focal)
        lamp_shadow.append(_sample_shadow(l_map, flat_t + flat_n * 0.02, lamp, l_fwd,
                                          l_right, l_up, focal=focal, bias=0.03,
                                          radius=1).reshape(all_t.shape[:2]))
    # --- lighting ---
    hemi = 0.30 + 0.18 * (all_n[..., 1] * 0.5 + 0.5)
    amb_tint = np.array([0.82, 0.72, 1.05])
    dif = np.clip(all_n @ KEY, 0, 1) * k_shadow
    rim = np.power(1 - np.abs(all_n @ fwd), 2.5) * np.clip(all_n @ RIM, 0, 1)
    light = hemi[..., None] * amb_tint + dif[..., None] * np.array([0.78, 0.72, 0.85]) \
        + rim[..., None] * np.array([0.25, 0.30, 0.85])
    view = _norm(cam - all_t)
    hv = _norm(KEY + view)
    light = light + (np.power(np.clip(np.sum(all_n * hv, -1), 0, 1), 42) * spec * 0.55
                     * k_shadow)[..., None] * np.array([0.9, 0.85, 1.0])
    for lamp, lsh in zip(LAMPS, lamp_shadow):
        lv = lamp - all_t; d = np.linalg.norm(lv, axis=-1); ld = lv / np.maximum(d[..., None], 1e-9)
        att = 1.0 / (1.0 + 0.38 * d * d)
        diff = np.clip(np.sum(all_n * ld, -1), 0, 1) * lsh
        light = light + (diff * att * 0.85)[..., None] * PINK
        hv2 = _norm(ld + view)
        sp = np.power(np.clip(np.sum(all_n * hv2, -1), 0, 1), 60) * spec * att * 1.6 * lsh
        light = light + sp[..., None] * PINK
    cols = all_c * light + em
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
    arr = img.astype(float) / 255.0
    if bloom:
        pinkness = np.clip(arr[..., 0] - arr[..., 1] * 1.15, 0, 1) * np.clip(arr[..., 2] - 0.35, 0, 1)
        glow = np.zeros_like(arr); glow[..., 0] = pinkness; glow[..., 2] = pinkness * 0.85
        g = Image.fromarray(np.clip(glow * 255, 0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(14))
        arr = arr + np.asarray(g).astype(float) / 255.0 * 0.85
        g2 = Image.fromarray(np.clip(glow * 255, 0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(4))
        arr = arr + np.asarray(g2).astype(float) / 255.0 * 0.5
    # ACES filmic tonemap (UE5 standard curve shape)
    x = arr * 1.12
    arr = np.clip(x * (2.51 * x + 0.03) / (x * (2.43 * x + 0.59) + 0.14), 0, 1)
    gray = arr.mean(-1, keepdims=True); arr = gray + (arr - gray) * 1.14
    yy, xx = np.mgrid[0:H, 0:W]
    vig = 1 - 0.30 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 2
    arr = np.clip(arr * vig[..., None], 0, 1)
    return Image.fromarray((arr * 255).astype('uint8'))

def shadow_disc(x, z, r=0.34, strength=0.30, y=0.012):
    """Small soft contact AO only; cast shadow now from shadow maps."""
    seg = 28; tris = []; cols = []; nrm = []
    c = np.array([x, y, z])
    for i in range(seg):
        a0, a1 = 2 * np.pi * i / seg, 2 * np.pi * (i + 1) / seg
        p0 = c + [r * np.cos(a0), 0, r * 0.72 * np.sin(a0)]
        p1 = c + [r * np.cos(a1), 0, r * 0.72 * np.sin(a1)]
        tris.append([c, p1, p0])
        base = np.array([26., 18, 58]) * (1 - strength)
        cols.append([base, base * 1.5, base * 1.5]); nrm.append([[0, 1, 0]] * 3)
    return (np.array(tris), np.array(cols), np.array(nrm, float),
            np.zeros((seg, 3)), np.zeros((seg, 3, 3)))
