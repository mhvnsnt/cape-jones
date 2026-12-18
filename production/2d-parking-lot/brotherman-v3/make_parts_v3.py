#!/usr/bin/env python3
"""BROTHERMAN Rig Jones 3: cut every rig piece straight out of the approved
concept art (brotherman-v3-exact-bald-top.webp, sha256 8879ad70...), so the
rig IS the concept, not a redraw of it.

Method (same rules as the Cape Jones clean-sliced rig, AGENTS.md section 9):
  1. Background off: rembg isnet-anime single-figure matte (rembg is allowed
     for a single figure, never a multi-piece sheet, cape-jones-rig/CLEAN-CUT-NOTES.md),
     alpha thresholded, ghost background between arms and torso removed.
  2. The art is split into "cells" bounded by its own black line work.
     Each cell goes to one body group by a rough polygon (majority vote), so
     every cut between groups follows the art's own drawn contour.
  3. Joints inside one limb are SOCKET CUT: the ball (a circle at the joint)
     belongs entirely to the LOWER piece, the upper piece ends in the concave
     socket of the same circle. No pixel is in two pieces, none in neither
     (checked by check_rig_v3.py).
  4. Hidden underlap only where a piece is covered at rest by another piece
     (torso under the deltoids, under the belt, behind the jaw; belt under the
     fists). It is inpainted from the piece's own neighbouring pixels and is
     listed by name in rig_v3.json "underlap" so nothing added is hidden.

Usage: python3 make_parts_v3.py  (needs numpy, scipy, opencv, pillow, rembg)
Writes parts/*.png and rig_v3.json next to this file.
"""
import json, os, hashlib
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
CONCEPT = os.path.join(HERE, "..", "brotherman", "brotherman-v3-exact-bald-top.webp")
MATTE = os.path.join(HERE, "work", "concept_matte_isnet.png")
PARTS = os.path.join(HERE, "parts")
os.makedirs(PARTS, exist_ok=True)
os.makedirs(os.path.dirname(MATTE), exist_ok=True)

# ------------------------------------------------------------------ landmarks
# All in concept pixels (1120 x 2240), measured on gridded crops of the art.
# R = his right = viewer left (same convention as the Cape Jones rig).
J = {
    "neck":       (542, 548),
    "shoulder_R": (265, 645), "shoulder_L": (850, 640),
    "elbow_R":    (165, 862), "elbow_L":    (960, 858),
    "wrist_R":    (262, 1035), "wrist_L":   (858, 1030),
    "waist":      (545, 1010),
    "hip_R":      (418, 1195), "hip_L":     (660, 1190),
    "knee_R":     (420, 1592), "knee_L":    (718, 1572),
    "ankle_R":    (432, 1975), "ankle_L":   (768, 1995),
}
BALL_R = {"shoulder": 92, "elbow": 84, "hip": 108, "knee": 64, "ankle": 62}

# Rough group polygons; cells snap them to the art's own lines.
POLY = {
    "ArmR": [(300, 545), (338, 600), (322, 690), (298, 760), (280, 830), (262, 862), (300, 985),
             (350, 1008), (362, 1080), (350, 1165), (240, 1165), (160, 1065),
             (40, 950), (40, 790), (120, 620), (205, 555)],
    "ArmL": [(830, 540), (765, 600), (765, 740), (800, 830), (842, 862), (805, 985),
             (745, 1000), (705, 1060), (720, 1165), (835, 1165), (915, 1085),
             (1090, 935), (1090, 790), (1000, 630), (905, 550)],
    "Head": [(380, 175), (720, 175), (765, 430), (742, 482), (650, 522), (562, 550),
             (520, 550), (470, 522), (402, 492), (385, 472), (365, 300)],
    "Belt": [(318, 1000), (780, 1000), (780, 1142), (318, 1142)],
}
SHOULDER_TORSO = {
    "R": [(352, 566), (312, 608), (287, 660), (286, 730), (300, 800), (345, 800), (362, 566)],
    "L": [(766, 562), (808, 604), (834, 660), (834, 730), (808, 800), (765, 800), (756, 562)]}
SIDE_TORSO = {"R": [(300, 940), (350, 940), (350, 1052), (318, 1052)],
              "L": [(740, 940), (795, 940), (782, 1052), (740, 1052)]}
THIGH_TOP = {"R": [(322, 1120), (528, 1120), (528, 1300), (322, 1300)],
             "L": [(528, 1120), (792, 1120), (792, 1300), (528, 1300)]}
CROTCH = [(500, 1188), (556, 1188), (528, 1292)]
# Fist cells: the hand is the ONLY hand (forearm ends at the cuff).
POLY_HAND = {
    "HandR": [(245, 1040), (300, 990), (362, 1030), (365, 1130), (330, 1165),
              (250, 1150), (222, 1080)],
    "HandL": [(845, 1040), (800, 985), (735, 1020), (700, 1080), (725, 1160),
              (810, 1160), (880, 1085)],
}


def load_matte():
    if not os.path.exists(MATTE):
        from rembg import remove, new_session
        im = Image.open(CONCEPT).convert("RGB")
        remove(im, session=new_session("isnet-anime")).save(MATTE)
    return np.array(Image.open(MATTE).convert("RGBA")).astype(np.float32)


def poly_mask(shape, pts):
    m = Image.new("L", (shape[1], shape[0]), 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return np.array(m) > 0


def disk(shape, c, r):
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]]
    return (xx - c[0]) ** 2 + (yy - c[1]) ** 2 <= r * r


def side_of(shape, c, d):
    """Half plane {p : (p - c) . d > 0}."""
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]]
    return (xx - c[0]) * d[0] + (yy - c[1]) * d[1] > 0


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def main():
    src = np.array(Image.open(CONCEPT).convert("RGB")).astype(np.float32)
    # source fix (owner 2026-12-18 11:23 CT): the concept painted the horseshoe
    # mustache as a metal horseshoe; it is repainted as hair before cutting.
    import mustache_v3
    fixed, mus_region, mus_hair = mustache_v3.fix(src, return_hair=True)
    Image.fromarray(mus_hair.astype(np.uint8) * 255).save(os.path.join(HERE, "work", "mustache_hair.png"))
    src = fixed.astype(np.float32)
    Image.fromarray(mus_region.astype(np.uint8) * 255).save(os.path.join(HERE, "work", "mustache_region.png"))
    Image.fromarray(fixed).save(os.path.join(HERE, "work", "concept_fixed.png"))
    im = load_matte()
    a = im[..., 3]
    rgb = src  # colour from the concept (with the mustache fix), matte only decides alpha
    L = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    H, W = a.shape
    fig = a > 128
    # ghost background in the two gaps between arms and torso
    for (x0, y0, x1, y1) in [(235, 815, 340, 1015), (760, 815, 870, 1015)]:
        sub = np.zeros_like(fig); sub[y0:y1, x0:x1] = True
        nondark = fig & (L >= 60) & (a >= 235)
        d = ndi.distance_transform_edt(~nondark)
        fig &= ~(sub & fig & ((a < 235) | ((L < 60) & (d > 7))))
    lab, n = ndi.label(fig)
    fig = lab == (1 + np.argmax(ndi.sum(fig, lab, range(1, n + 1))))
    holes = ndi.binary_fill_holes(fig) & ~fig
    hl, hn = ndi.label(holes)
    hs = ndi.sum(holes, hl, range(1, hn + 1))
    fig |= np.isin(hl, 1 + np.where(hs < 1500)[0])

    lines = (L < 60) & fig
    cells, cn = ndi.label(fig & ~lines)

    # ---- group each cell
    group = np.zeros((H, W), np.int16)  # 0 none
    names = ["Torso", "Head", "ArmR", "ArmL", "HandR", "HandL", "Belt", "Lower"]
    gid = {k: i + 1 for i, k in enumerate(names)}
    pm = {k: poly_mask(a.shape, v) for k, v in {**POLY, **POLY_HAND}.items()}
    idx = ndi.find_objects(cells)
    for c in range(1, cn + 1):
        sl = idx[c - 1]
        cm = cells[sl] == c
        area = cm.sum()
        best, bf = None, 0.0
        for k in ["HandR", "HandL"]:  # the fist wins over the arm polygon
            f = (pm[k][sl] & cm).sum() / area
            if f > 0.5 and f > bf:
                best, bf = k, f
        for k in ([] if best else ["ArmR", "ArmL", "Head", "Belt"]):
            f = (pm[k][sl] & cm).sum() / area
            if f > bf:
                best, bf = k, f
        if bf > 0.5:
            g = best
        else:
            ys = np.nonzero(cm)[0] + sl[0].start
            g = "Lower" if np.median(ys) > 1100 else "Torso"
        group[sl][cm] = gid[g]
    # line pixels -> nearest cell's group
    _, (iy, ix) = ndi.distance_transform_edt(group == 0, return_indices=True)
    group = np.where(fig, group[iy, ix], 0)

    # ---- split groups into pieces
    P = {}
    shape = a.shape
    P["Head"] = group == gid["Head"]
    P["Torso"] = group == gid["Torso"]
    yy, xx = np.mgrid[0:H, 0:W]
    for s in "RL":
        arm = group == gid["Arm" + s]
        hand = group == gid["Hand" + s]
        sh, el, wr = J["shoulder_" + s], J["elbow_" + s], J["wrist_" + s]
        bis = unit(unit(np.subtract(wr, el)) - unit(np.subtract(sh, el)))
        fore_side = side_of(shape, el, bis)
        ball = disk(shape, el, BALL_R["elbow"])
        fore = arm & (fore_side | ball)
        P["UpperArm" + s] = arm & ~fore
        P["Forearm" + s] = fore
        P["Hand" + s] = hand
        # Shoulder socket: the deltoid ball (round, centred on the measured
        # shoulder pivot) rides with the arm; the trapezius slope above it and
        # inboard of the pivot stays on the torso, so a swung arm never drags a
        # pointed trap tip up past the neck.
        inner = (xx > sh[0] + 10) if s == "R" else (xx < sh[0] - 10)
        trap = P["UpperArm" + s] & ~disk(shape, sh, BALL_R["shoulder"]) & inner & (yy < sh[1])
        P["UpperArm" + s] &= ~trap
        P["Torso"] |= trap
    lower = group == gid["Lower"]
    belt = group == gid["Belt"]
    crotch_x = 528
    for s, sgn in (("R", -1), ("L", 1)):
        hp, kn, an = J["hip_" + s], J["knee_" + s], J["ankle_" + s]
        half = (xx < crotch_x) if s == "R" else (xx >= crotch_x)
        crotch = poly_mask(shape, CROTCH) & ~disk(shape, hp, BALL_R["hip"])
        leg = lower & half & ~crotch & ((yy > hp[1]) | disk(shape, hp, BALL_R["hip"]))
        d1 = unit(np.subtract(kn, hp))
        shin = leg & (side_of(shape, kn, d1) | disk(shape, kn, BALL_R["knee"]))
        d2 = unit(np.subtract(an, kn))
        foot = shin & (side_of(shape, an, d2) | disk(shape, an, BALL_R["ankle"]))
        P["Foot" + s] = foot
        P["Shin" + s] = shin & ~foot
        P["Thigh" + s] = leg & ~shin
        lower &= ~leg
    P["Pelvis"] = lower | belt

    # ---- exclusivity proof
    stack = np.zeros(shape, np.int16)
    for k, m in P.items():
        stack += m.astype(np.int16)
    both = int((stack > 1).sum()); neither = int((fig & (stack == 0)).sum())
    outside = int(((stack > 0) & ~fig).sum())
    print("pixels in two pieces:", both, " in none:", neither, " outside figure:", outside)
    assert both == 0 and neither == 0 and outside == 0

    # ---- underlap (hidden at rest, named). Colour comes from the piece's own
    # nearest non-line pixel (no black bleed), softened, with the art's line
    # weight drawn on any new outer edge so a revealed edge still reads inked.
    src8 = src.astype(np.uint8)
    under, fills, patch = {}, {}, {}
    INK = np.array([24, 20, 26], np.uint8)

    def fill_nearest(piece, region, name, outline=True):
        reg = region & ~P[piece] & ~fills.get(piece, np.zeros_like(fig))
        if not reg.any():
            return
        own = P[piece] | fills.get(piece, np.zeros_like(fig))
        img = patch.get(piece, src8).copy()
        okc = own & (L >= 60)
        _, (iy, ix) = ndi.distance_transform_edt(~okc, return_indices=True)
        col = img[iy, ix].astype(np.float32)
        blur = cv2.GaussianBlur(col, (0, 0), 6)
        img[reg] = blur[reg].astype(np.uint8)
        if outline:
            newm = own | reg
            edge = reg & ~ndi.binary_erosion(newm, iterations=4)
            edge &= ndi.binary_dilation(~newm, iterations=4)
            img[edge] = INK
        under.setdefault(piece, []).append({"name": name, "pixels": int(reg.sum())})
        fills[piece] = fills.get(piece, np.zeros_like(fig)) | reg
        patch[piece] = img

    beltcols = [x for x in range(330, 420) if (P["Pelvis"][1040:1080, x] & (group[1040:1080, x] == gid["Belt"])).all()]
    BELT_SRC_R = min(beltcols) + 2
    beltcols = [x for x in range(640, 760) if (P["Pelvis"][1040:1080, x] & (group[1040:1080, x] == gid["Belt"])).all()]
    BELT_SRC_L = max(beltcols) - 2
    print("belt strap source columns", BELT_SRC_R, BELT_SRC_L)

    def belt_end(region_x, src_x, out_x, name):
        col = P["Pelvis"][:, src_x] & (group[:, src_x] == gid["Belt"])
        rows = np.nonzero(col)[0]
        rows = rows[(rows > 990) & (rows < 1150)]
        reg = np.zeros_like(fig)
        img = patch.get("Pelvis", src8).copy()
        xs_ = range(region_x[0], src_x) if src_x < 500 else range(src_x + 1, region_x[1])
        for x in xs_:
            for y in rows:
                if not P["Pelvis"][y, x]:
                    reg[y, x] = True
                    img[y, x] = src8[y, src_x]
        reg[:, out_x - 2:out_x + 3] &= True
        for y in rows:
            for x in range(out_x - 2, out_x + 3):
                if reg[y, x]:
                    img[y, x] = INK
        under.setdefault("Pelvis", []).append({"name": name, "pixels": int(reg.sum())})
        fills["Pelvis"] = fills.get("Pelvis", np.zeros_like(fig)) | reg
        patch["Pelvis"] = img

    for s, sgn in (("R", 1), ("L", -1)):
        r = poly_mask(shape, SHOULDER_TORSO[s]) & (P["UpperArm" + s] | P["Forearm" + s])
        fill_nearest("Torso", r, "torso under deltoid " + s)
        r = poly_mask(shape, SIDE_TORSO[s]) & (P["UpperArm" + s] | P["Forearm" + s] | P["Hand" + s])
        fill_nearest("Torso", r, "tank side under fist " + s)
    belt_end((318, 400), BELT_SRC_R, 320, "belt end under fist R")
    belt_end((660, 781), BELT_SRC_L, 778, "belt end under fist L")
    for s in "RL":
        hipzone = poly_mask(shape, [(322, 1080), (365, 1080), (365, 1172), (326, 1172)] if s == "R"
                            else [(690, 1080), (786, 1080), (782, 1172), (690, 1172)])
        r = (P["Hand" + s] | P["Forearm" + s]) & hipzone
        fill_nearest("Pelvis", r, "hip under fist " + s)
    for s in "RL":
        hp = J["hip_" + s]
        half = (xx < 528) if s == "R" else (xx >= 528)
        col = poly_mask(shape, THIGH_TOP[s]) & ~P["Thigh" + s] & half
        fill_nearest("Thigh" + s, col, "thigh top under pelvis " + s)
    tw = poly_mask(shape, [(330, 995), (765, 995), (765, 1050), (330, 1050)]) & P["Pelvis"]
    fill_nearest("Torso", tw, "tank under belt", outline=False)
    nk = poly_mask(shape, [(472, 455), (614, 455), (620, 560), (467, 560)]) & P["Head"]
    fill_nearest("Torso", nk, "neck behind jaw", outline=False)

    # inner arm contour: where an upper arm meets the torso below the shoulder
    # pivot (the armpit / lat side), the art's line is ink on the torso side
    # only, so a raised arm showed a raw cut. Ink the arm's own edge there,
    # only on pixels that are not already line, so the rest pose barely moves.
    for s in "RL":
        k = "UpperArm" + s
        edge = P[k] & ndi.binary_dilation(P["Torso"], iterations=3) & (yy > J["shoulder_" + s][1] + 20)
        img = patch.get(k, src8).copy()
        add = edge & (L >= 60)
        img[add] = INK
        patch[k] = img
        under.setdefault(k, []).append({"name": "inked inner arm edge " + s, "pixels": int(add.sum())})

    # ---- write pieces
    rig = {"source": os.path.relpath(CONCEPT, HERE),
           "source_sha256": hashlib.sha256(open(CONCEPT, "rb").read()).hexdigest(),
           "source_fixes": [{"name": "horseshoe mustache plate repainted as hair", "module": "mustache_v3.py",
                             "pixels": int(mus_region.sum()), "mask": "work/mustache_region.png",
                             "owner": "2026-12-18 11:23 CT"}],
           "canvas": [W, H], "units": "concept px", "joints": J, "ball_radius": BALL_R,
           "pieces": {}, "underlap": under}
    pivot = {"Torso": J["waist"], "Head": J["neck"], "Pelvis": J["waist"]}
    parent = {"Pelvis": None, "Torso": "Pelvis", "Head": "Torso"}
    for s in "RL":
        pivot.update({"UpperArm" + s: J["shoulder_" + s], "Forearm" + s: J["elbow_" + s],
                      "Hand" + s: J["wrist_" + s], "Thigh" + s: J["hip_" + s],
                      "Shin" + s: J["knee_" + s], "Foot" + s: J["ankle_" + s]})
        parent.update({"UpperArm" + s: "Torso", "Forearm" + s: "UpperArm" + s,
                       "Hand" + s: "Forearm" + s, "Thigh" + s: "Pelvis",
                       "Shin" + s: "Thigh" + s, "Foot" + s: "Shin" + s})
    # back to front (legs under pelvis; belt over tank hem; arms over torso and
    # belt; head on top). See BROTHERMAN-2D-RIG-V3.md.
    order = ["ThighR", "ShinR", "FootR", "ThighL", "ShinL", "FootL", "Torso", "Pelvis",
             "UpperArmR", "ForearmR", "HandR", "UpperArmL", "ForearmL", "HandL", "Head"]
    for z, k in enumerate(order):
        m = P[k] | fills.get(k, np.zeros_like(fig))
        img = patch.get(k, src8)
        ys, xs = np.nonzero(m)
        x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        rgba = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
        rgba[..., :3] = img[y0:y1, x0:x1]
        rgba[..., 3] = np.where(m[y0:y1, x0:x1], 255, 0)
        Image.fromarray(rgba).save(os.path.join(PARTS, k + ".png"))
        rig["pieces"][k] = {"file": "parts/%s.png" % k, "offset": [int(x0), int(y0)],
                            "pivot": list(pivot[k]), "parent": parent[k], "z": z,
                            "own_pixels": int(P[k].sum())}
    old = os.path.join(HERE, "rig_v3.json")
    if os.path.exists(old):                  # keep swap drawings made by make_swaps_v3.py
        rig["swaps"] = json.load(open(old)).get("swaps", {})
    json.dump(rig, open(old, "w"), indent=1)
    print("pieces:", len(order), "underlap:", json.dumps(under))


if __name__ == "__main__":
    main()
