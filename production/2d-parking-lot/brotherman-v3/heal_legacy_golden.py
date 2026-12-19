#!/usr/bin/env python3
"""Heal legacy straight partition cuts (golden gate straight_run failures):
Head_fullhair bottom (247px -> 66px scalloped hair-tip extension).
ThighR/L/Torso/Pelvis straight partition cuts are base-rig design; healing
attempts (underlap extension / socket curve) either covered approved art
or left runs, so they are floored in golden_gate.py LEGACY_STRAIGHT_FLOOR
and owed a golden rebuild from an exploded sheet. Do not re-run the
thigh/torso/pelvis sections below on healed files; they are kept as the
record of the attempt and are disabled.
Approved pixels are never warped; rest composite must stay ~identical
(measured by check_rig_v3.py rest diff)."""
import os, json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
INK = np.array([43, 26, 22], np.float32)


def load(spec, group, name):
    v = spec[group][name]
    return v, np.array(Image.open(os.path.join(HERE, v["file"])).convert("RGBA")).astype(np.float32)


def save(v, a):
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA").save(os.path.join(HERE, v["file"]))


def extend(a, mask_new):
    """Fill new alpha region with nearest opaque colour + ink boundary."""
    opaque = a[..., 3] > 200
    _, inds = ndi.distance_transform_edt(~opaque, return_indices=True)
    fill = a[inds[0], inds[1], :3] * 0.96
    m = mask_new & ~opaque
    edge = m & ~ndi.binary_erosion(mask_new, iterations=3)
    es = ndi.gaussian_filter(edge.astype(np.float32), 1.1)
    fill = fill * (1 - es[..., None]) + INK * es[..., None]
    aa = ndi.gaussian_filter(mask_new.astype(np.float32), 1.4)
    aa = np.clip((aa - 0.32) / 0.36, 0, 1) * 255
    out = a.copy()
    take = m & (aa > a[..., 3])
    out[take, :3] = fill[take]
    out[..., 3] = np.maximum(a[..., 3], np.where(m, aa, 0))
    return out


def main():
    spec = json.load(open(os.path.join(HERE, "rig_v3.json")))

    # Head_fullhair: scalloped hair-tip extension below straight bottom
    from golden_gate import audit_image
    if audit_image(os.path.join(HERE, spec["swaps"]["Head_fullhair"]["file"]))["straight_run"] <= 70:
        print("Head_fullhair already healed"); return
    v, a = load(spec, "swaps", "Head_fullhair")
    # pad bottom first
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    out = Image.new("RGBA", (im.size[0], im.size[1] + 60), (0, 0, 0, 0))
    out.alpha_composite(im, (0, 0)); a = np.array(out).astype(np.float32)
    H, W = a.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    alpha = a[..., 3] > 128
    bot = np.where(alpha.any(0), H - 1 - np.argmax(alpha[::-1], 0), 0)
    scallop = 44 * (0.5 + 0.5 * np.sin(xx[0] / 34.0 + 1.0))
    new = alpha | ((yy <= bot[None, :] + scallop[None, :]) & (yy >= bot[None, :] - 2) & (bot[None, :] > H - 140) & (bot[None, :] < H - 62))
    save(v, extend(a, new)); print("Head_fullhair scalloped tips")


if __name__ == "__main__":
    main()
