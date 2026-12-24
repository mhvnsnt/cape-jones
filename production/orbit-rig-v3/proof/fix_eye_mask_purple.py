#!/usr/bin/env python3
"""Fix purple blotch defect across mask/eye line in drawn in-betweens (owner, Dec24).
Root cause: in-betweens came from 3-panel generation sheets; magenta key +
registration resample + cowl palette correction amplified sheet texture into
dark/bright purple blotches across the mask (median cowl speckle 0.055 vs
0.019 for the 360 keys, which are flat). Eyes themselves are white; blotch
band crosses the eye line.
OWNER LAW (Dec24): generated images/alphas arrive clean; our post-processing
introduces defects. Minimal processing only, preserve originals, before/after
diff audit per cell, any step altering eyes/mask/alpha outside its target =
FAIL. Prefer redraw/re-key clean over corrective stacks.
Fix (minimal, target-only): masked gaussian smooth INSIDE cowl+emblem purple
components only (eroded 3px, edges/linework untouched). Alpha untouched,
eye whites/skin/suit/cape untouched — diff audit proves changed px are a
subset of cowl interior, eye-white px identical before/after.
Originals archived assets/superseded-do-not-use/eye-mask-purple-ib-dec24/.
— Muse Cape (eye/mask purple fix lane)"""
from PIL import Image
import numpy as np, os, glob, json, shutil
from scipy import ndimage
B = os.path.expanduser("~/workspace/cape-jones-rig")
ARCH = f"{B}/assets/superseded-do-not-use/eye-mask-purple-ib-dec24"
os.makedirs(ARCH, exist_ok=True)

def cowl_comp(a):
    r,g,b,al = [a[...,i] for i in range(4)]
    purple = (al>200)&(r>g+15)&(b>g+15)&(r<180)&(b<180)&(r>40)
    lab,n = ndimage.label(purple)
    if n == 0: return purple
    sizes = ndimage.sum(purple, lab, range(1,n+1))
    order = np.argsort(-sizes)+1
    return np.isin(lab, order[:2])

def speckle(a):
    comp = ndimage.binary_erosion(cowl_comp(a), iterations=3)
    if comp.sum() < 500: return 0.0
    r = a[...,0].astype(float)
    d = np.abs(r-np.roll(r,2,axis=1)) + np.abs(r-np.roll(r,2,axis=0))
    return float((d[comp] > 35).mean())

def eye_white(a):
    r,g,b,al = [a[...,i] for i in range(4)]
    return int(((al>200)&(r>200)&(g>200)&(b>200)).sum())

def fix(a):
    comp = cowl_comp(a)
    inner = ndimage.binary_erosion(comp, iterations=3)
    out = a.astype(float).copy()
    for c in range(3):
        num = ndimage.gaussian_filter(np.where(comp, a[...,c].astype(float), 0), 5)
        den = ndimage.gaussian_filter(comp.astype(float), 5)
        blur = num/np.maximum(den, 1e-6)
        out[...,c] = np.where(inner, blur, a[...,c])
    return np.clip(out,0,255).astype(np.uint8), inner

report = []
for f in sorted(glob.glob(f"{B}/assets/inbetween-path/ib-*.png")):
    a = np.array(Image.open(f).convert("RGBA"))
    sp = speckle(a)
    if sp <= 0.025: continue
    name = os.path.basename(f)
    shutil.copy2(f, os.path.join(ARCH, name))
    out, inner = fix(a)
    changed = np.any(out != a, axis=2)
    outside = int((changed & ~inner).sum())
    assert outside == 0, (name, outside)          # diff audit: target only
    assert np.array_equal(out[...,3], a[...,3])   # alpha untouched
    assert eye_white(out) == eye_white(a)          # eyes untouched
    Image.fromarray(out).save(f)
    gj = f + ".gate.json"
    if os.path.exists(gj):
        d = json.load(open(gj))
        d["method"] = d.get("method","") + "; eye/mask purple fix Dec24: cowl-interior-only masked smooth, eyes/alpha untouched, diff-audited (proof/fix_eye_mask_purple.py), original archived superseded-do-not-use/eye-mask-purple-ib-dec24/"
        d["signed"] = "— Muse Cape (eye/mask purple fix lane)"
        json.dump(d, open(gj,"w"), indent=1)
    report.append(dict(file=os.path.relpath(f,B), speckle_before=round(sp,4),
        speckle_after=round(speckle(out),4), changed_px=int(changed.sum()),
        changed_outside_cowl=outside, eye_white_px=eye_white(a)))
    print(name, report[-1])
json.dump(report, open(f"{B}/proof/eye-mask-purple-fix.json","w"), indent=1)
print("fixed", len(report))
