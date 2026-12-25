"""Smooth yoke basis fields (bind space) + per-frame weight solver."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core8 import *
import numpy as np
from scipy.spatial import cKDTree

def outward_dirs(core):
    """nearest body bind normal per cape vert, smoothed over cape mesh."""
    body = core.body
    bsel = np.where((body['pos'][:,1]>0.9)&(body['pos'][:,1]<1.75))[0]
    tree = cKDTree(body['pos'][bsel])
    d, ii = tree.query(core.pos)
    dirs = body['nor'][bsel][ii].copy()
    # only trust near att zone; smooth everywhere with pin by height
    pin = np.clip((core.pos[:,1]-1.05)/0.2, 0, 1)
    for _ in range(30):
        dirs = dirs + 0.5*(core.L@dirs - dirs)*pin[:,None]
    dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)+1e-12
    return dirs

def build_basis(core, K=36, sigma=0.065, amp=0.05, seed=0, dirs_override=None):
    """Farthest-point centers on att verts (y>=1.22), Gaussian falloff x outward dir.
    Taper to zero below y=1.12 so free cape untouched."""
    cand = np.where(core.pos[:,1] >= 1.22)[0]
    P = core.pos[cand]
    rng = np.random.default_rng(seed)
    centers_idx = [int(np.argmax(P[:,1]))]  # top center-ish start
    dmin = np.linalg.norm(P - P[centers_idx[0]], axis=1)
    for _ in range(K-1):
        nxt = int(np.argmax(dmin)); centers_idx.append(nxt)
        dmin = np.minimum(dmin, np.linalg.norm(P - P[nxt], axis=1))
    centers = P[centers_idx]
    dirs = dirs_override if dirs_override is not None else outward_dirs(core)
    taper = np.clip((core.pos[:,1]-1.10)/0.14, 0, 1)
    taper = taper*taper*(3-2*taper)
    basis = []
    for c in centers:
        d = np.linalg.norm(core.pos - c, axis=1)
        g = np.exp(-(d/sigma)**2) * taper
        basis.append((g*amp)[:,None]*dirs)
    basis = np.array(basis)  # K,N,3
    return basis, centers, dirs

def solve_weights_frame(A, sd0, collar_mask, w_init, w_prev=None,
                        target=0.002, float_lim_att=0.055, float_lim_collar=0.032,
                        wp=1.0, wf=0.35, lam_t=0.02, mu=0.004, iters=300,
                        lo=-0.7, hi=1.6):
    """Projected gradient (FISTA-ish plain PG with backtracking-free step from Lipschitz est).
    sd(w)=sd0+A w. Hinge losses in metres; scale x1000 internally (mm)."""
    A = A*1000.0; sd0 = sd0*1000.0; target *= 1000
    fl = np.where(collar_mask, float_lim_collar*1000, float_lim_att*1000)
    # weights per vert: collar verts count more for float
    wv_pen = np.ones(len(sd0)); wv_float = np.where(collar_mask, 1.0, 0.25)
    K = A.shape[1]
    # Lipschitz approx: 2*wp*||A||^2-ish via power iter on A^T diag A / N
    v = np.ones(K)/np.sqrt(K)
    for _ in range(12):
        Av = A@v; v = A.T@(Av)/len(sd0); n = np.linalg.norm(v)+1e-12; v /= n
    L = 2*max(wp, wf)*float(np.linalg.norm(A@v)**2)/len(sd0) + 2*lam_t + 2*mu + 1e-6
    step = 1.0/L
    w = np.clip(w_init.copy(), lo, hi); y = w.copy(); tk = 1.0
    ref = w_prev if w_prev is not None else np.zeros(K)
    for it in range(iters):
        sd = sd0 + A@y
        pen = np.minimum(sd - target, 0.0)          # negative when penetrating
        flo = np.maximum(sd - fl, 0.0)
        r = (2*wp*wv_pen*pen + 2*wf*wv_float*flo)/len(sd0)
        g = A.T@r + 2*lam_t*(y-ref) + 2*mu*y
        w_new = np.clip(y - step*g, lo, hi)
        t_new = 0.5*(1+np.sqrt(1+4*tk*tk))
        y = w_new + ((tk-1)/t_new)*(w_new-w)
        if np.max(np.abs(w_new-w)) < 1e-5:
            w = w_new; break
        w, tk = w_new, t_new
    return w

def frame_A_sd(core, clip, k, base_delta, basis, J=None, W=None, w_cur=None, step=None, sub=None):
    """Linearization at current weights: sd0 at w=0 equivalent (sd_cur - A w_cur), A (att,K)."""
    fi, JM, bp, bn = core.frames(clip, step)[k]
    att = core.att if sub is None else core.att[::sub]
    delta = base_delta if w_cur is None else base_delta + np.tensordot(w_cur, basis, axes=1)
    cp = core.skin_cape(JM, delta, att, J, W)
    tree = core._trees.get((clip, step, k))
    if tree is None:
        tree = cKDTree(bp); core._trees[(clip, step, k)] = tree
    dist, ii = tree.query(cp, workers=2)
    n = bn[ii]
    sd_cur = np.einsum('ij,ij->i', cp-bp[ii], n)
    M = core.skin_M(JM, att, J, W)
    B = basis[:, att, :]
    # world basis disp: M @ B_k  -> att,K,3 ; A = n . that
    MB = np.einsum('aij,kaj->aki', M, B)
    A = np.einsum('ai,aki->ak', n, MB)
    sd0 = sd_cur if w_cur is None else sd_cur - A@w_cur
    return A, sd0, fi
