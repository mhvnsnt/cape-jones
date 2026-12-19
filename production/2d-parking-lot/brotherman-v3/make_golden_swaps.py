#!/usr/bin/env python3
"""BROTHERMAN flex/open/grab swaps, GOLDEN method (owner verdict 2026-12-19:
square crops / visible stretch rejected, never regress beneath golden).

Golden rules enforced here:
* Approved-art pixels are NEVER warped or stretched. Similarity transforms
  only (rotate / translate / uniform scale). The flex swaps are the accepted
  cut pieces themselves; the only new pixels are (a) rounded socket underlap
  healed behind each joint so rotation never exposes a straight cut, filled
  with the piece's own nearest edge colours, ink-outlined on its boundary,
  and (b) a bicep/forearm ink separation line. No muscle warp: he is already
  drawn flexed-muscular in the approved concept.
* Every swap is one shaped clean-alpha silhouette with a clear transparent
  border: no square crop, no invisible window, no straight cut edge.
* Open/grab hands: no source drawing exists in the concepts, so the shaped
  silhouette is authored and filled with the fist piece's own skin/ink
  (uniform scale only). Labelled as such in rig_v3.json.

Gate: golden_gate.py (border/fringe/straight-run/crumbs/pixel-identity).
"""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rig_v3 import seg_angle
import make_flex_swaps_v3 as OLD   # hand silhouettes + ink helpers only (no warp)

INK = (43, 26, 22)
CANVAS = (1120, 2240)
FLEX = {"UpperArmL": -82, "ForearmL": 165, "UpperArmR": 82, "ForearmR": -165}


def place(piece_img, offset):
    c = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
    c.alpha_composite(piece_img, tuple(offset))
    return c


def socket_heal(im, pivot, distal, radius, darken=0.94):
    """Rounded socket underlap behind the proximal joint.

    Disc centred on the pivot, kept on the proximal side of the joint axis
    (plus a wedge overlap under the piece), filled by nearest piece colour,
    ink outline drawn on the exposed boundary. Original pixels untouched:
    the socket is composited UNDER the piece."""
    a = np.array(im).astype(np.float32)
    # fill source: opaque, bright piece pixels only (never dark background
    # remnants or ink, which made black socket blobs in v1)
    alpha = (a[..., 3] > 200) & (a[..., 0] > 120) & (a[..., 0] > a[..., 1]) & (a[..., 1] > a[..., 2])  # skin only
    H, W = alpha.shape
    px, py = pivot
    x0, x1 = max(0, int(px - radius - 4)), min(W, int(px + radius + 4))
    y0, y1 = max(0, int(py - radius - 4)), min(H, int(py + radius + 4))
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    d = np.array(distal, float) - np.array(pivot, float)
    d = d / np.hypot(*d)
    rel_x, rel_y = xx - px, yy - py
    along = rel_x * d[0] + rel_y * d[1]          # + toward distal joint
    dist = np.hypot(rel_x, rel_y)
    # socket: disc, proximal hemisphere + tapering wedge under the piece
    wedge = radius * np.clip(1.0 - np.maximum(along, 0) / (radius * 1.15), 0, 1)
    sock = (dist <= radius) & (along <= wedge)
    # nearest piece colour for every socket pixel
    _, inds = ndi.distance_transform_edt(~alpha, return_indices=True)
    med = np.median(a[alpha][:, :3], axis=0)
    fill = (a[inds[0][y0:y1, x0:x1], inds[1][y0:y1, x0:x1], :3] * 0.45 + med * 0.55) * darken
    # soft form shade: darker toward the socket rim
    shade = 1.0 - 0.16 * np.clip(dist / radius, 0, 1) ** 2
    fill = fill * shade[..., None]
    sock_a = ndi.gaussian_filter(sock.astype(np.float32), 1.4)
    sock_a = np.clip((sock_a - 0.32) / 0.36, 0, 1)
    # ink outline on the socket boundary (band just inside the edge)
    edge = sock & ~ndi.binary_erosion(sock, iterations=3)
    edge_s = ndi.gaussian_filter(edge.astype(np.float32), 1.1)
    fill = fill * (1 - edge_s[..., None]) + np.array(INK, np.float32) * edge_s[..., None]
    under = np.zeros((H, W, 4), np.float32)
    under[y0:y1, x0:x1, :3] = fill
    under[y0:y1, x0:x1, 3] = sock_a * 255
    out = Image.fromarray(np.clip(under, 0, 255).astype(np.uint8), "RGBA")
    out.alpha_composite(im)
    return out


def ink_curve(im, pts, width=4.5, alpha=150):
    return OLD.ink_stroke(im, pts, width=width, alpha=alpha)


def flex_piece(spec, piece, side, joint_key, distal_key, radius, ink_side):
    p, J = spec["pieces"][piece], spec["joints"]
    img = Image.open(os.path.join(HERE, p["file"])).convert("RGBA")
    canvas = place(img, p["offset"])
    pivot, distal = J[joint_key], J[distal_key]
    healed = socket_heal(canvas, pivot, distal, radius)
    # muscle separation ink line, authored in the flex pose, mapped back.
    # Follows the piece's own silhouette at 55% of the top-side half-width.
    rest = seg_angle(pivot, distal)
    rot = FLEX[piece] - rest
    flexed = OLD.rotate_about(healed, rot, pivot)
    th = math.radians(rot); c, s = math.cos(th), math.sin(th)
    def rp(pt):
        x, y = pt[0] - pivot[0], pt[1] - pivot[1]
        return (pivot[0] + c * x - s * y, pivot[1] + s * x + c * y)
    a_, b_ = rp(pivot), rp(distal)
    d = np.array(b_) - np.array(a_); L = np.hypot(*d); d = d / L
    perp = np.array([-d[1], d[0]])
    top_sign = ink_side * -np.sign(d[0]) if d[0] != 0 else ink_side
    hw = OLD.halfwidths(flexed, a_, d, perp, L)
    pts = []
    for uu in np.linspace(0.18, 0.80, 20):
        lo, hi = hw.get(round(uu * 20) / 20, (0, 0))
        top = hi if top_sign > 0 else lo
        pts.append(OLD.axis_point(a_, d, perp, L, uu, top * 0.55))
    flexed = ink_curve(flexed, pts)
    return OLD.rotate_about(flexed, -rot, pivot)


def hand_swap(spec, side, kind):
    fist = Image.open(os.path.join(HERE, spec["pieces"]["Hand" + side]["file"])).convert("RGBA")
    fn = OLD.open_hand if kind == "open" else OLD.grab_hand
    im, rot, scale = OLD.hand_to_rest(fn(fist), spec, side)
    # rounded wrist socket underlap so the wristband joint never shows a cut
    J = spec["joints"]
    wrist, elbow = J["wrist_" + side], J["elbow_" + side]
    im = socket_heal(im, wrist, elbow, radius=52, darken=0.96)
    return im, rot, scale


def clean(im):
    """Keep largest component; defringe semi edge to nearest opaque colour."""
    a = np.array(im).astype(np.float32)
    m = a[..., 3] > 40
    lab, n = ndi.label(m)
    if n > 1:
        sizes = np.bincount(lab.ravel()); sizes[0] = 0
        keep = (lab == sizes.argmax()) | (sizes[lab] >= 200)
        a[..., 3] = np.where(keep, a[..., 3], 0)
    opaque = a[..., 3] > 200
    _, inds = ndi.distance_transform_edt(~opaque, return_indices=True)
    semi = (a[..., 3] > 8) & (a[..., 3] <= 200)
    a[semi, :3] = a[inds[0][semi], inds[1][semi], :3]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def crop_alpha(im, pad=6):
    im = clean(im)
    bb = im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
    bb = (max(0, bb[0] - pad), max(0, bb[1] - pad),
          min(im.size[0], bb[2] + pad), min(im.size[1], bb[3] + pad))
    return im.crop(bb), [bb[0], bb[1]]


def main():
    spec = json.load(open(os.path.join(HERE, "rig_v3.json")))
    os.makedirs(os.path.join(HERE, "swaps"), exist_ok=True)
    made = {}
    jobs = [("UpperArm", "shoulder_", "elbow_", {"L": 92, "R": 62}), ("Forearm", "elbow_", "wrist_", {"L": 84, "R": 62})]
    for side in "LR":
        for kind, jk, dk, radius in jobs:
            piece = kind + side
            name = piece + "_flex"
            im = flex_piece(spec, piece, side, jk + side, dk + side, radius[side], ink_side=1)
            crop, off = crop_alpha(im)
            crop.save(os.path.join(HERE, "swaps", name + ".png"))
            made[name] = {"piece": piece, "file": f"swaps/{name}.png", "offset": off,
                          "source": f"parts/{piece}.png golden rebuild: approved pixels untouched, "
                                    "rounded socket underlap + ink separation only, NO warp/stretch "
                                    "(make_golden_swaps.py, owner verdict 2026-12-19)",
                          "flex_pose_deg": FLEX[piece], "method": "golden"}
            print(name, crop.size, off)
        for kind in ("open", "grab"):
            name = f"Hand{side}_{kind}"
            im, rot, scale = hand_swap(spec, side, kind)
            crop, off = crop_alpha(im)
            crop.save(os.path.join(HERE, "swaps", name + ".png"))
            made[name] = {"piece": "Hand" + side, "file": f"swaps/{name}.png", "offset": off,
                          "source": "no open/grab drawing in concepts; shaped silhouette filled with "
                                    f"parts/Hand{side}.png skin/ink, uniform scale, wrist socket underlap "
                                    "(make_golden_swaps.py)",
                          "turn_deg": round(rot, 1), "scale": scale, "method": "golden"}
            print(name, crop.size, off)
    spec.setdefault("swaps", {}).update(made)
    json.dump(spec, open(os.path.join(HERE, "rig_v3.json"), "w"), indent=1)
    print("swaps:", sorted(spec["swaps"]))


if __name__ == "__main__":
    main()
