"""Exp2: basis projection of base delta + per-frame weights, +/- reskin."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core8 import *
from basis import build_basis, solve_weights_frame, frame_A_sd
import numpy as np

t0 = time.time(); core = Core(); cape = core.cape
print('loaded', round(time.time()-t0), flush=True)
r6m = Fast(R6); r6delta = r6m.meshes[1]['targets'][0]
shared = cape['targets'][0]
corr_mean = np.mean(cape['targets'][1:], axis=0)

for K, sigma in [(24,0.075),(36,0.065),(48,0.055)]:
    basis, centers, dirs = build_basis(core, K=K, sigma=sigma)
    # project target delta onto basis (att zone weighted, ridge)
    B = basis[:, core.att, :].reshape(K, -1).T   # (att*3,K)
    for name, target in [('r6',r6delta),('r7shared',shared),('r7+corrmean',shared+corr_mean)]:
        y = target[core.att].reshape(-1)
        for ridge in (1e-4, 3e-3):
            w = np.linalg.solve(B.T@B + ridge*np.eye(K)*len(y), B.T@y)
            proj = np.tensordot(w, basis, axes=1)
            err = np.linalg.norm(proj[core.att]-target[core.att], axis=1)
            print(f'K{K} sig{sigma} proj {name} ridge{ridge} err att mean {err.mean()*1000:.1f}mm p90 {np.percentile(err,90)*1000:.1f} '
                  f'w range {w.min():.2f}..{w.max():.2f} edge {core.edge_stats(proj)} attmag {np.linalg.norm(proj[core.att],axis=1).mean()*1000:.1f}',
                  round(time.time()-t0), flush=True)
    np.savez(f'{OUT}/reports/basis_K{K}.npz', basis=basis, centers=centers)
print('DONE', round(time.time()-t0))
