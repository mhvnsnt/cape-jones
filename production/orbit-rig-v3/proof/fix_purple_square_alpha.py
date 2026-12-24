#!/usr/bin/env python3
"""Fix purple-square defect in drawn in-betweens (owner, Dec 24).
Root cause: 33 in-between batches generated on dark-purple background
~(30,0,30) (ib-249..251: ~(86,28,86)) instead of magenta; magenta keyer
signature (r>120,g<12) missed it, leaving an opaque rectangle around the
figure. Gate clean-alpha audit checked corners/halo only, so it PASSed.
Fix: flood-key the background-signature component connected to the alpha
bbox border + enclosed background pockets + 2px fringe. Figure pixels are
never repainted; background pixels become transparent (clean alpha).
Originals archived to assets/superseded-do-not-use/purple-square-ib-dec24/.
— Muse Cape (alpha fix lane)"""
from PIL import Image
import numpy as np, os, glob, json, shutil
from scipy import ndimage
B = os.path.expanduser("~/workspace/cape-jones-rig")
ARCH = f"{B}/assets/superseded-do-not-use/purple-square-ib-dec24"
os.makedirs(ARCH, exist_ok=True)

def rect_fill(a):
    m = a > 10; ys, xs = np.where(m)
    return float(m.sum() / ((xs.max()-xs.min()+1) * (ys.max()-ys.min()+1)))

def fix(path):
    im = np.array(Image.open(path).convert("RGBA")).astype(int)
    r, g, b, a = im[...,0], im[...,1], im[...,2], im[...,3]
    before_fill = rect_fill(a)
    cowl_before = int(((a>200)&(r>=65)&(r<=120)&(g>=15)&(g<=50)&(np.abs(r-b)<=25)).sum())
    sig = (a>10) & (np.abs(r-b)<=14) & (
        ((r>=15)&(r<=60)&(g<=r*0.35)) | ((r>=72)&(r<=98)&(g>=18)&(g<=38)))
    lab, nc = ndimage.label(sig)
    ys, xs = np.where(a>10); x0,x1,y0,y1 = xs.min(),xs.max(),ys.min(),ys.max()
    border = set(np.unique(np.concatenate(
        [lab[y0,x0:x1+1], lab[y1,x0:x1+1], lab[y0:y1+1,x0], lab[y0:y1+1,x1]]))) - {0}
    remove = np.isin(lab, list(border))
    # enclosed background pockets: dark-purple sig components (not cowl-bright)
    for k in range(1, nc+1):
        if k in border: continue
        comp = lab == k
        if comp.sum() > 200 and r[comp].mean() < 48 and g[comp].mean() < 10:
            remove |= comp
    # fringe: purple-dominant pixels within 2px of removed region
    near = ndimage.binary_dilation(remove, iterations=2) & ~remove
    fringe = near & (a>0) & (np.abs(r-b)<=20) & (g<=r*0.5) & (r<75)
    remove |= fringe
    out = im.copy(); out[remove] = 0
    cowl_after = int(((out[...,3]>200)&(r>=65)&(r<=120)&(g>=15)&(g<=50)&(np.abs(r-b)<=25)).sum())
    return out.astype(np.uint8), dict(removed=int(remove.sum()),
        fill_before=round(before_fill,4), fill_after=round(rect_fill(out[...,3]),4),
        cowl_before=cowl_before, cowl_after=cowl_after)

bad = []
for f in sorted(glob.glob(f"{B}/assets/inbetween-path/ib-*.png")):
    a = np.array(Image.open(f).convert("RGBA"))[...,3]
    if rect_fill(a) > 0.90:
        bad.append(f)
print("purple-square files:", len(bad))
report = []
for f in bad:
    name = os.path.basename(f)
    shutil.copy2(f, os.path.join(ARCH, name))
    out, stats = fix(f)
    Image.fromarray(out).save(f)
    gj = f + ".gate.json"
    if os.path.exists(gj):
        d = json.load(open(gj))
        d["method"] = d.get("method","") + "; alpha-fix Dec24: dark-purple background rectangle flood-keyed to clean alpha (proof/fix_purple_square_alpha.py), original archived superseded-do-not-use/purple-square-ib-dec24/"
        d["signed"] = "— Muse Cape (alpha fix lane)"
        json.dump(d, open(gj,"w"), indent=1)
    report.append(dict(file=os.path.relpath(f,B), **stats))
    print(name, stats)
json.dump(report, open(f"{B}/proof/purple-square-alpha-fix.json","w"), indent=1)
print("fixed", len(report))
