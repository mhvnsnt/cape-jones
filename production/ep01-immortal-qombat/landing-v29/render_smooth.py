"""V27 smooth presentation renderer — restores V18-V22 look (vertex-color
texture sampling + smooth normals + key/rim shading, cf round8 render3d.py)
instead of V23-V26 painter per-tri flat centroid color (patchy degradation).
Muse Fringe Dec 27 2026."""
import ctypes, os
import numpy as np
from PIL import Image
V27 = os.path.expanduser('~/workspace/cape-ep1-v27-dec27')
_so = os.path.join(V27, 'raster_v27.so')
if not os.path.exists(_so):
    import subprocess
    subprocess.run(['gcc', '-O3', '-shared', '-fPIC', '-o', _so, os.path.join(V27, 'raster_v27.c'), '-lm'], check=True)
_lib = ctypes.CDLL(_so)
_lib.raster_vc.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
BG = np.array([38, 34, 52], np.uint8)
KEY = np.array([-0.45, 0.75, 0.65]); KEY /= np.linalg.norm(KEY)

def vertex_colors(rig):
    """Cache per-mesh per-vertex texture color (rest UV)."""
    if hasattr(rig, '_vcols'): return rig._vcols
    out = []
    for pos, idx, jnt, w, uv, mat in rig.meshes:
        if uv is not None and mat in rig.tex:
            im = rig.tex[mat]
            px = np.clip((uv[:, 0] % 1) * (im.shape[1] - 1), 0, im.shape[1] - 1).astype(int)
            py = np.clip((uv[:, 1] % 1) * (im.shape[0] - 1), 0, im.shape[0] - 1).astype(int)
            out.append(im[py, px])
        else:
            out.append(np.tile(np.array([180., 140, 120]), (len(pos), 1)))
    rig._vcols = out
    return out

def skinned_parts(rig, skip_meshes=()):
    """Returns (tris Nx3x3, vcols Nx3x3, vnormals Nx3x3) smooth-shaded."""
    mats = rig.skin_mats(); vcols = vertex_colors(rig)
    tris_l, cols_l, nrm_l = [], [], []
    for mi, (pos, idx, jnt, w, uv, mat) in enumerate(rig.meshes):
        if mi in skip_meshes: continue
        sm = np.einsum('vwij,vw->vij', mats[jnt], w)
        p = np.einsum('vij,vj->vi', sm, np.c_[pos, np.ones(len(pos))])[:, :3]
        tri = idx.reshape(-1, 3)
        fn = np.cross(p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]])
        nrm = np.zeros_like(p)
        for k in range(3): np.add.at(nrm, tri[:, k], fn)
        nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
        tris_l.append(p[tri]); cols_l.append(vcols[mi][tri]); nrm_l.append(nrm[tri])
    return np.concatenate(tris_l), np.concatenate(cols_l), np.concatenate(nrm_l)

def cape_cloth_parts(rig, levels=1):
    """Cape mesh subdivided, vertex colors + smooth normals from subdivided tris."""
    pos, idx, jnt, w, uv, mat = rig.meshes[1]
    mats = rig.skin_mats()
    sm = np.einsum('vwij,vw->vij', mats[jnt], w)
    p = np.einsum('vij,vj->vi', sm, np.c_[pos, np.ones(len(pos))])[:, :3]
    tri = idx.reshape(-1, 3); tp = p[tri]; tu = uv[tri]
    for _ in range(levels):
        m01, m12, m20 = (tp[:, 0] + tp[:, 1]) / 2, (tp[:, 1] + tp[:, 2]) / 2, (tp[:, 2] + tp[:, 0]) / 2
        u01, u12, u20 = (tu[:, 0] + tu[:, 1]) / 2, (tu[:, 1] + tu[:, 2]) / 2, (tu[:, 2] + tu[:, 0]) / 2
        tp = np.concatenate([np.stack([tp[:, 0], m01, m20], 1), np.stack([m01, tp[:, 1], m12], 1),
                             np.stack([m20, m12, tp[:, 2]], 1), np.stack([m01, m12, m20], 1)])
        tu = np.concatenate([np.stack([tu[:, 0], u01, u20], 1), np.stack([u01, tu[:, 1], u12], 1),
                             np.stack([u20, u12, tu[:, 2]], 1), np.stack([u01, u12, u20], 1)])
    im = rig.tex[mat]
    px = np.clip((tu[..., 0] % 1) * (im.shape[1] - 1), 0, im.shape[1] - 1).astype(int)
    py = np.clip((tu[..., 1] % 1) * (im.shape[0] - 1), 0, im.shape[0] - 1).astype(int)
    cols = im[py, px]
    fn = np.cross(tp[:, 1] - tp[:, 0], tp[:, 2] - tp[:, 0])
    fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9)
    nrm = np.repeat(fn[:, None, :], 3, axis=1)
    return tp, cols, nrm

def render_smooth(parts, center, cam_dir, W=1280, H=720, dist=3.2):
    cam = np.asarray(center, float) + np.asarray(cam_dir, float) * dist
    fwd = np.asarray(center, float) - cam; fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, [0, 1, 0]); right /= np.linalg.norm(right); up = np.cross(right, fwd)
    img = np.tile(BG, (H, W, 1)).copy()
    all_t = np.concatenate([t for t, c, n in parts])
    all_c = np.concatenate([c for t, c, n in parts]).astype(float)
    all_n = np.concatenate([n for t, c, n in parts])
    dif = np.clip(all_n @ KEY, 0, 1)
    rim = np.power(1 - np.abs(all_n @ fwd), 2.5)
    shade = 0.52 + 0.62 * dif + 0.18 * rim
    cols = np.clip(all_c * shade[..., None], 0, 255)
    rel = all_t - cam; cz = rel @ fwd; cx = rel @ right; cy = rel @ up; focal = H * 1.05
    sx = W / 2 + cx / np.maximum(cz, 0.05) * focal; sy = H / 2 - cy / np.maximum(cz, 0.05) * focal
    keep = cz.min(1) > 0.2
    verts = np.stack([sx, sy, cz, cols[..., 0], cols[..., 1], cols[..., 2]], -1)
    tris_arr = np.ascontiguousarray(verts[keep].reshape(-1, 18).astype(np.float32))
    _lib.raster_vc(tris_arr.ctypes.data, len(tris_arr), img.ctypes.data, W, H)
    return Image.fromarray(img)
