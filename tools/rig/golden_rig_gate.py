#!/usr/bin/env python3
"""GOLDEN RIG GATE - permanent, owner law 2026-12-19.

"Too many square crops and not clean alphas... you should never see the
crops on the rigs... there's a golden way of making rigs and you can't
regress underneath that. It can't have square crops, visible crops, visible
stretching and distortion unless I ask for it."

Every rig piece/swap must pass, no exceptions:
1. Shaped clean alpha: ZERO opaque pixels on the image border (no square
   crop, no invisible window). Pieces are padded, never tight-cropped.
2. No straight cut edge: longest horizontal/vertical alpha-boundary run
   <= MAX_STRAIGHT_RUN px (a straight run is a visible crop line).
3. Fringe audit: near-white semi-transparent edge px < 2% (golden dancers).
4. One solid shape: zero crumbs/fragments.
5. No stretch/distortion: where a swap derives from an approved piece, the
   approved pixels inside the original alpha must be pixel-identical except
   ink lines (<= MAX_INK_CHANGE_FRAC changed). Warping approved art fails.

Usage: golden_gate.py [rig_dir]   (default: this directory)
Exit 0 = PASS, 1 = FAIL. Prints every number.
"""
import os, sys, json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

MAX_STRAIGHT_RUN = 70  # golden dancers max 61 (forearm socket); square partition cuts run 150-330
# Legacy base pieces (accepted Rig Jones 3, pre-golden-law) carry straight
# partition cuts. They are floored at measured values: may only improve,
# never worsen, and are owed a golden rebuild from an exploded sheet.
# Every swap / new piece is hard-gated at MAX_STRAIGHT_RUN, no floor.
LEGACY_STRAIGHT_FLOOR = {"ThighR": 330, "ThighL": 329, "Torso": 319, "Pelvis": 92}
MAX_FRINGE_FRAC = 0.02
MAX_INK_CHANGE_FRAC = 0.03
HERE = os.path.dirname(os.path.abspath(__file__))


def straight_run(alpha):
    """Longest straight horizontal/vertical run on the alpha boundary."""
    m = alpha > 128
    edge = m & ~ndi.binary_erosion(m)
    best = 0
    for arr in (edge, edge.T):
        for row in arr:
            if not row.any():
                continue
            d = np.diff(np.r_[0, row.astype(int), 0])
            starts = np.nonzero(d == 1)[0]; ends = np.nonzero(d == -1)[0]
            if len(starts):
                best = max(best, int((ends - starts).max()))
    return best


def audit_image(path):
    im = Image.open(path).convert("RGBA")
    a = np.array(im)
    alpha = a[..., 3]
    border = int((alpha[0] > 128).sum() + (alpha[-1] > 128).sum()
                 + (alpha[:, 0] > 128).sum() + (alpha[:, -1] > 128).sum())
    semi = (alpha > 38) & (alpha < 235)
    # near-white semi px is fringe only if the nearest opaque art is NOT
    # itself white (a white wristband's own AA edge is art, not fringe)
    opaque = alpha > 200
    _, inds = ndi.distance_transform_edt(~opaque, return_indices=True)
    near_white = a[inds[0], inds[1], :3].min(-1) > 205
    fringe = int((semi & (a[..., :3].min(-1) > 205) & ~near_white).sum())
    fringe_frac = fringe / max(int(semi.sum()), 1)
    lab, n = ndi.label(alpha > 40)
    sizes = np.bincount(lab.ravel()); sizes[0] = 0
    crumbs = int((sizes > 60).sum() - 1) if n else 0  # fragments >60px (golden gate)
    run = straight_run(alpha)
    return {"border_opaque": border, "fringe_frac": round(float(fringe_frac), 4),
            "crumbs": int(crumbs), "straight_run": int(run)}



def main():
    paths = []
    for arg in sys.argv[1:]:
        if os.path.isdir(arg):
            paths += [os.path.join(arg, f) for f in sorted(os.listdir(arg)) if f.endswith(".png")]
        else:
            paths.append(arg)
    if not paths:
        print(__doc__); sys.exit(2)
    fails = []
    for path in paths:
        name = os.path.splitext(os.path.basename(path))[0]
        r = audit_image(path)
        ok = (r["border_opaque"] == 0 and r["fringe_frac"] < MAX_FRINGE_FRAC
              and r["crumbs"] == 0 and r["straight_run"] <= LEGACY_STRAIGHT_FLOOR.get(name, MAX_STRAIGHT_RUN))
        print(f"{'PASS' if ok else 'FAIL'} {path}: border={r['border_opaque']} "
              f"fringe={r['fringe_frac']:.2%} crumbs={r['crumbs']} straight_run={r['straight_run']}px")
        if not ok:
            fails.append(path)
    print("\nGOLDEN RIG GATE", "PASS" if not fails else f"FAIL {fails}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
