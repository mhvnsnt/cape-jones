#!/usr/bin/env python3
"""Layer-order gate for the 2D rig (Purple Lot clean-rig cut).

Fails (exit 1) if the cape collar is ever drawn over the torso, or if the
renderer's draw order drifts from the 2D rig's layer order:

  cape back -> legs (thigh, shin) -> upper arms -> pelvis -> CAPE COLLAR
  -> TORSO -> belt -> forearms + hands -> neck -> head

Source of the order: the owner's own correction of 2026-10-31
(cape-jones-rig/CAPE-LAYER-CORRECTION-20261031.md, "Cape_Collar OVER
Cape_Back_Main. Torso_Chest OVER Cape_Collar."), the compositing template
(cape-jones-rig/compositing-templates.md) and the Nov 1 rig of record
(cape-jones-rig/dance-arm-snap-20261031/build_arm_snap.py). Written up in
cape-jones-rig/2D-RIG-LAYER-ORDER.md.

Two checks, on poses across the whole cut:
1. Order: the layers are drawn in LAYER_ORDER. The only allowed move is
   ARM-FRONT-SNAP (an upper arm drawn after the belt when its forearm
   crosses the chest).
2. Pixels: the collar is painted pure red and the torso pure green; no red
   pixel may survive anywhere inside the torso's silhouette.

Usage:
  python3 check_layer_order.py          run the gate
  python3 check_layer_order.py --fit    re-measure the elbow/knee balls
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render_clean_rig_cut as R  # noqa: E402

POSES = [1, 100, 112, 130, 146, 206, 250, 330, 352, 400, 440]
RED, GREEN = (255, 0, 0), (0, 255, 0)


def check_order(log, pose=None):
    order = R.LAYER_ORDER
    errors = []
    # cowl pass (docs/2D-RIG-LAYER-ORDER.md): an arm raised past the shoulder
    # (>90 deg) must draw its upper piece above the collar, or the shoulder
    # ball shows loose beside the collar pad
    if pose is not None:
        raised = sum(abs(pose["upper_" + s]) > 90 for s in ("L", "R"))
        ci0 = log.index("Cape_Collar")
        above = sum(1 for n in log[ci0:] if n == "arm_upper")
        if above < raised:
            errors.append("raised arm's upper piece drawn under the collar (cowl pass missing)")
    ci, ti = log.index("Cape_Collar"), log.index("Torso_Chest")
    if ci > ti:
        errors.append("cape collar drawn AFTER the torso")
    rank = {name: i for i, name in enumerate(order)}
    # each leg is drawn whole (thigh, shin) before the next, and each forearm
    # with its hand: those pairs share one slot in the stack
    rank["leg_lower"] = rank["leg_upper"]
    rank["hand"] = rank["arm_lower"]
    belt = log.index("Belt_Overlay")
    prev = -1
    for i, name in enumerate(log):
        if name not in rank:
            errors.append("unknown layer %r" % name)
            continue
        if name == "arm_upper" and i > belt:
            continue                 # ARM-FRONT-SNAP: whole arm above the chest
        if rank[name] < prev:
            errors.append("%s drawn after a layer that belongs above it" % name)
        prev = max(prev, rank[name])
    return errors


def check_pixels(pose):
    fig = R.figure(pose, tint={"Cape_Collar": RED, "Torso_Chest": GREEN})
    a = np.array(fig)
    torso = np.array(Image.new("RGBA", (R.CW, R.CH), (0, 0, 0, 0)))
    t = R.sl("Torso_Chest")
    bx, by = pose.get("root_x", 0), pose.get("breath", 0)
    layer = Image.new("RGBA", (R.CW, R.CH), (0, 0, 0, 0))
    layer.alpha_composite(t, (round(550 + bx - t.size[0] / 2), round(400 + by)))
    torso = np.array(layer)[..., 3] > 200
    red = (a[..., 0] > 240) & (a[..., 1] < 15) & (a[..., 2] < 15) & (a[..., 3] > 200)
    collar_seen = int(red.sum())
    over = int((red & torso).sum())
    return over, collar_seen


def main():
    bad = 0
    for f in POSES:
        pose = R.pose_at(f)
        log = []
        R.figure(pose, order_log=log)
        errs = check_order(log, pose)
        over, seen = check_pixels(pose)
        if over:
            errs.append("%d collar pixels on top of the torso" % over)
        status = "FAIL" if errs else "PASS"
        print("f%04d %s  collar px visible beside the torso: %d  %s" % (f, status, seen, "; ".join(errs)))
        bad += bool(errs)
    if bad:
        print("LAYER GATE FAILED on %d pose(s)" % bad)
        sys.exit(1)
    print("LAYER GATE PASS: cape collar is on the back layer, under the torso, on every pose")


def fit():
    """Re-measure the joint balls (RANSAC + Kasa circle fit on the dark outline)."""
    def kasa(x, y):
        A = np.c_[2 * x, 2 * y, np.ones_like(x)]
        c, *_ = np.linalg.lstsq(A, x * x + y * y, rcond=None)
        return c[0], c[1], np.sqrt(c[2] + c[0] ** 2 + c[1] ** 2)

    guesses = {"Arm_Front": (58.9, 223.1, 31.8), "Arm_Back": (97, 222, 32),
               "Leg_Front": (92.5, 299.1, 37.5), "Leg_Back": (101.7, 297.2, 38.9)}
    for name, (gx, gy, gr) in guesses.items():
        a = np.array(Image.open(os.path.join(R.SL, name + ".png")).convert("RGBA")).astype(float)
        dark = (a[..., 3] > 200) & (a[..., :3].mean(-1) < 70)
        ys, xs = np.nonzero(dark)
        d = np.sqrt((xs - gx) ** 2 + (ys - gy) ** 2)
        m = np.abs(d - gr) < 14
        x, y = xs[m].astype(float), ys[m].astype(float)
        rng = np.random.default_rng(0)
        best = None
        for _ in range(3000):
            i = rng.choice(len(x), 3, replace=False)
            cx, cy, r = kasa(x[i], y[i])
            if not 20 < r < 50:
                continue
            inl = np.abs(np.sqrt((x - cx) ** 2 + (y - cy) ** 2) - r) < 1.5
            if best is None or inl.sum() > best.sum():
                best = inl
        cx, cy, r = kasa(x[best], y[best])
        rms = np.sqrt(np.mean((np.sqrt((x[best] - cx) ** 2 + (y[best] - cy) ** 2) - r) ** 2))
        print("%-10s ball (%.1f, %.1f) r=%.1f  rms %.2f px" % (name, cx, cy, r, rms))


if __name__ == "__main__":
    if "--fit" in sys.argv:
        fit()
    else:
        main()
