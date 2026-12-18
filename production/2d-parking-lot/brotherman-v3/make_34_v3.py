#!/usr/bin/env python3
"""BROTHERMAN Rig Jones 3, 3/4 view kit (round 3, 2026-12-18).

Owner 2026-12-18 11:23 CT: "different angled rig and different size, doing
different things, how the Rig Jones has all the different pieces ... and the
gumball way of doing it." Gumball way = one rig per view. This is the 3/4 view
(facing screen right), cut from his own v4 concept
`../brotherman/brotherman-v4-bald-top-long-hair.webp` (3/4, pointing at Cape),
where the mustache is already drawn as hair.

How it is cut (same rules as the front rig):
1. Brotherman's matte (rembg isnet-anime, cached in work/v4bald_matte_isnet.png),
   Cape Jones and the lot left out.
2. A rough region per piece (hand-measured polygons below), then every
   ink-bounded cell of the art is given whole to the piece that holds most of
   it, so the cuts land on his own ink lines, not across them. Cells too big
   to be one part (an arm from shoulder to wrist) keep the measured cut.
3. Outline ink goes to the piece in FRONT at that edge (the near arm owns
   the line between it and the tank; the tank owns the line in front of the
   far arm).
4. Underlap: at every joint the piece BEHIND gets painted on under the piece
   in front (inpainted from its own pixels, a disc round the pivot), so a bend
   never opens a hole. Named and counted in rig_34.json.
5. Pivots are measured on the art.

The legs stay in the Body piece in this first 3/4 kit (talking / pointing
shots); thighs, shins and boots are the next cut.
"""
import json, os, hashlib
import numpy as np
import cv2
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "brotherman", "brotherman-v4-bald-top-long-hair.webp")
MATTE = os.path.join(HERE, "work", "v4bald_matte_isnet.png")
OUT = os.path.join(HERE, "view34")

# rough piece regions, full-res concept px (x, y), measured on the art
POLY = {
    "Head": [(230, 30), (840, 30), (840, 240), (812, 240), (792, 318), (765, 322), (730, 306),
             (680, 296), (625, 302), (575, 306), (520, 296), (470, 268), (440, 240), (230, 240)],
    "HandNear": [(250, 772), (380, 752), (432, 768), (448, 800), (442, 862), (402, 884), (300, 884), (262, 832)],
    "ForearmNear": [(225, 560), (432, 578), (420, 640), (410, 700), (392, 758), (250, 790), (225, 790)],
    "UpperArmNear": [(225, 240), (440, 240), (470, 268), (470, 300), (462, 330), (455, 400),
                     (448, 470), (440, 530), (432, 578), (225, 560)],
    "HandFar": [(1052, 300), (1200, 300), (1200, 560), (1090, 560), (1066, 470)],
    "ForearmFar": [(953, 440), (975, 440), (1000, 415), (1052, 420), (1066, 470), (1090, 560), (1000, 625), (905, 625),
                   (893, 565), (910, 530), (925, 500), (940, 470)],
    # the far deltoid (the cap rising beside the tank) stays with the Body; the upper arm
    # starts at the deltoid's lower edge and runs to the elbow crease, biceps included
    "UpperArmFar": [(846, 402), (872, 396), (900, 398), (935, 418), (953, 440), (940, 470), (925, 500),
                    (910, 530), (893, 565), (905, 625), (862, 640), (856, 540), (859, 480), (856, 430)],
}
PRIORITY = ["Head", "HandNear", "ForearmNear", "UpperArmNear", "HandFar", "ForearmFar", "UpperArmFar"]
# back to front
ORDER = ["UpperArmFar", "ForearmFar", "HandFar", "Body", "Head", "UpperArmNear", "ForearmNear", "HandNear"]
JOINTS = {"waist": (600, 680), "neck": (655, 300),
          "shoulder_near": (400, 400), "elbow_near": (300, 572), "wrist_near": (318, 772),
          "shoulder_far": (866, 412),
          # where the long hair lies on the shoulders (underlap only, not pivots)
          "hair_end_far": (778, 300), "hair_end_near": (525, 285), "elbow_far": (915, 575), "wrist_far": (1066, 480)}
PARENT = {"Body": (None, "waist"), "Head": ("Body", "neck"),
          "UpperArmNear": ("Body", "shoulder_near"), "ForearmNear": ("UpperArmNear", "elbow_near"),
          "HandNear": ("ForearmNear", "wrist_near"),
          "UpperArmFar": ("Body", "shoulder_far"), "ForearmFar": ("UpperArmFar", "elbow_far"),
          "HandFar": ("ForearmFar", "wrist_far")}
# (back piece, front piece, joint, disc radius): the back piece is painted on under the front one
UNDERLAP = [("Body", "Head", "neck", 70), ("Body", "Head", "hair_end_far", 55), ("Body", "Head", "hair_end_near", 50), ("Body", "UpperArmNear", "shoulder_near", 140),
            ("UpperArmNear", "ForearmNear", "elbow_near", 55), ("ForearmNear", "HandNear", "wrist_near", 40),
            ("UpperArmFar", "Body", "shoulder_far", 55), ("UpperArmFar", "ForearmFar", "elbow_far", 55),
            ("ForearmFar", "HandFar", "wrist_far", 40)]
BIG_CELL = 6000
FRAGMENT_PX = 400
# range of motion this cut is gated for (deg, + = clockwise on screen). Past these the
# Gumball way applies: swap in a drawing (flex arm, arm down, open hand), don't bend further.
ROM = {"Head": [-9, 6], "UpperArmNear": [-30, 20], "ForearmNear": [-95, 10], "HandNear": [-10, 10],
       "UpperArmFar": [-10, 25], "ForearmFar": [0, 45], "HandFar": [-10, 10]}
SHOULDER_BALL_NEAR = 150   # px, measured: deltoid outline vs a circle round shoulder_near          # cells bigger than this keep the measured cut


def poly_mask(pts, H, W):
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.array(pts, np.int32)], 1)
    return m > 0


def build():
    src = np.array(Image.open(SRC).convert("RGB"))
    H, W = src.shape[:2]
    matte = np.array(Image.open(MATTE).convert("L")).astype(np.float32) / 255.0
    fig = matte > 0.5
    fig[:, 1200:] = False
    lab, _ = ndi.label(fig)
    fig = lab == lab[500, 600]
    # drop thin strays the matte picked up from the lot (a car edge left of the belt):
    # anything thinner than ~10 px that is not part of the figure's mass
    fig &= ndi.binary_dilation(ndi.binary_opening(fig, iterations=5), iterations=3)
    lab, _ = ndi.label(fig)
    fig = lab == lab[500, 600]
    alpha = np.where(fig, matte, 0)
    alpha = np.where(ndi.binary_dilation(fig, iterations=2), matte, 0) * (ndi.binary_dilation(fig, iterations=2))

    # 1. rough region map (0 = Body)
    names = ["Body"] + PRIORITY
    rough = np.zeros((H, W), np.int32)
    for i, k in reversed(list(enumerate(PRIORITY, 1))):
        rough[poly_mask(POLY[k], H, W)] = i
    # 2. snap to ink cells
    lum = src.astype(np.float32) @ [0.299, 0.587, 0.114]
    ink = (lum < 80) & fig
    cells, n = ndi.label(fig & ~ink)
    region = rough.copy()
    for i, sl in enumerate(ndi.find_objects(cells), 1):
        if sl is None:
            continue
        c = cells[sl] == i
        sz = c.sum()
        if sz > BIG_CELL:
            continue
        votes = np.bincount(rough[sl][c], minlength=len(names))
        region[sl][c] = votes.argmax()
    # 2b. the tank is Body: tank-teal never rides on an arm, hand or the head
    # (otherwise a strap or armhole sliver swings away with the limb)
    sf = src.astype(np.int32)
    teal = (sf[..., 2] > sf[..., 0] + 40) & (sf[..., 1] > sf[..., 0] + 40) & (sf[..., 0] < 140) & fig & ~ink   # not the pale-blue eyes
    teal &= (np.arange(H)[:, None] > 270)        # the tank starts below the chin; the eyes are blue too
    teal = ndi.binary_opening(teal, iterations=1)
    region[teal] = 0
    # dark night-sky gaps the matte kept (between hair and strap, armpit shadow) are
    # background, not character: thick dark blobs near the neck and on the arms go clear
    yy0, xx0 = np.ogrid[:H, :W]
    darkthick = ndi.binary_opening((lum < 70) & fig, iterations=4)
    near_neck = (xx0 - JOINTS["neck"][0]) ** 2 + (yy0 - JOINTS["neck"][1]) ** 2 <= 150 ** 2
    arms = np.zeros((H, W), bool)
    for k in ("UpperArmNear", "UpperArmFar"):
        arms |= poly_mask(POLY[k], H, W)
    # night sky is blue-dark; the open mouth and shadows are red-brown dark and stay
    sky = src[..., 2].astype(np.int32) > src[..., 0].astype(np.int32) + 10
    gap = darkthick & sky & (near_neck | arms) & (yy0 < 560)
    # only gaps open to the night outside count (the pupils are blue-dark too, but enclosed)
    lab_g, ng = ndi.label(gap)
    outside_touch = np.unique(lab_g[ndi.binary_dilation(~fig, iterations=3) & gap])
    gap = np.isin(lab_g, outside_touch[outside_touch > 0])
    gapd = ndi.binary_dilation(gap, iterations=1)
    fig = fig & ~gapd
    alpha = np.where(gapd, 0, alpha)
    ink &= fig
    # blond hair is Head: the long hair at the sides falls below the head's measured cut,
    # and must turn with the head, not stay behind on the shoulders
    blond = (sf[..., 0] > 200) & (sf[..., 1] > 150) & (sf[..., 1] - sf[..., 2] > 50) & fig & ~ink
    hairzone = ((xx0 - JOINTS["neck"][0]) ** 2 + (yy0 - JOINTS["neck"][1]) ** 2 <= 190 ** 2) & (yy0 < 380)
    hair = ndi.binary_opening(blond & hairzone, iterations=1)
    lab_h, _ = ndi.label(hair)
    headish = np.unique(lab_h[(region == 1) & hair])
    region[np.isin(lab_h, headish[headish > 0])] = names.index("Head")
    # a limb owns every enclosed pocket inside it (no see-through holes when it moves)
    for i, k in enumerate(names):
        if k == "Body":
            continue
        filled = ndi.binary_fill_holes(region == i) & ~teal
        region[filled & fig] = i
    # 2c. near shoulder = a ball: the deltoid outline is close to a circle round the
    # shoulder pivot (r ~150 px). Arm pixels above the pivot and outside that circle (the
    # stub beside the strap) belong to the Body, so the arm's top turns on its own arc.
    sx, sy = JOINTS["shoulder_near"]
    ia = names.index("UpperArmNear")
    stub = (region == ia) & (yy0 < sy) & ((xx0 - sx) ** 2 + (yy0 - sy) ** 2 > SHOULDER_BALL_NEAR ** 2)
    region[stub] = 0
    # 3. ink goes to the front piece among its neighbours
    z = {k: ORDER.index(k) for k in names}
    front = np.full((H, W), -1, np.int32)
    best = np.full((H, W), -1, np.int32)
    for i, k in enumerate(names):
        m = (region == i) & fig & ~ink
        near = ndi.binary_dilation(m, iterations=4) & ink
        upd = near & (z[k] > best)
        front[upd] = i; best[upd] = z[k]
    reg2 = region.copy()
    reg2[ink & (front >= 0)] = front[ink & (front >= 0)]
    # 3b. no crumbs: a piece is one solid shape. Bits under FRAGMENT_PX cut off from their
    # piece go to the Body (or, for Body crumbs, to the nearest limb), so nothing is left
    # floating in the air when a limb moves
    solid = fig | (alpha > 0.15)
    limbs = (reg2 > 0) & solid
    _, (ly, lx) = ndi.distance_transform_edt(~limbs, return_indices=True)
    for i, k in enumerate(names):
        lab_c, nc = ndi.label((reg2 == i) & solid)
        if nc < 2:
            continue
        sz = np.bincount(lab_c.ravel())
        sz[0] = 0
        keep = sz.argmax()
        crumbs = (lab_c > 0) & (lab_c != keep) & (sz[lab_c] < FRAGMENT_PX)
        reg2[crumbs] = 0 if i else reg2[ly[crumbs], lx[crumbs]]

    os.makedirs(os.path.join(OUT, "parts"), exist_ok=True)
    rgba = np.dstack([src, (alpha * 255).astype(np.uint8)])
    pieces, under = {}, []
    masks = {k: (reg2 == i) & (alpha > 0.02) for i, k in enumerate(names)}
    # alpha fringe pixels outside fig go to their nearest piece
    _, (iy, ix) = ndi.distance_transform_edt(~fig, return_indices=True)
    fringe = (alpha > 0.02) & ~fig
    for i, k in enumerate(names):
        masks[k] |= fringe & (reg2[iy, ix] == i)
    paint = {k: src.copy() for k in names}
    for back, frontp, j, rad in UNDERLAP:
        yy, xx = np.ogrid[:H, :W]
        disc = (xx - JOINTS[j][0]) ** 2 + (yy - JOINTS[j][1]) ** 2 <= rad ** 2
        add = disc & masks[frontp] & ~masks[back]
        if j == "shoulder_near":
            # the ball's lower-outer quarter would show as a skin blob when the arm swings
            # forward; keep the top half and the torso side only
            add &= (yy < JOINTS[j][1] + 30) | (xx > JOINTS[j][0])
        if not add.any():
            continue
        # paint the back piece on from its own pixels only
        img = paint[back].copy()
        if back == "Body" and frontp.startswith("UpperArm"):
            # the torso under a shoulder is skin: carry the arm's own colour on, ink lifted out
            sk = cv2.inpaint(src.copy(), (ndi.binary_dilation(ink, iterations=2) & add).astype(np.uint8) * 255, 7, cv2.INPAINT_TELEA)
            paint[back][add] = cv2.GaussianBlur(sk, (0, 0), 3)[add]
            masks[back] = masks[back] | add
            under.append({"name": "%s under %s" % (back, frontp), "joint": j, "pixels": int(add.sum()), "fill": "limb skin"})
            continue
        hole = (add | ~masks[back]).astype(np.uint8) * 255
        # fill from the back piece's own colour only: its outline ink is left out of the
        # source so a bend never smears a dark streak into the underlap
        known = masks[back] & (alpha > 0.9) & (lum > 110) & ~ndi.binary_dilation(ink, iterations=2) & ndi.binary_dilation(add, iterations=30)
        hole = (~known & ndi.binary_dilation(add, iterations=30)) | add
        # nearest-colour fill from the back piece's own clean pixels, softened: never
        # reaches out to the night sky or an outline, so it cannot go dark
        _, (ny, nx) = ndi.distance_transform_edt(~known, return_indices=True)
        filled = cv2.GaussianBlur(img[ny, nx], (0, 0), 3)
        paint[back][add] = filled[add]
        masks[back] = masks[back] | add
        under.append({"name": "%s under %s" % (back, frontp), "joint": j, "pixels": int(add.sum())})
    # seam bleed: wherever a back piece meets a piece in front of it, the back piece runs
    # 4 px on under the front one in its own nearest colour, so resampled edges never
    # show a hairline of background between two pieces
    bleed = {}
    for k in names:
        mk = masks[k] & (alpha > 0.5)
        over = np.zeros((H, W), bool)
        for f in names:
            if z[f] > z[k]:
                over |= masks[f]
        band = ndi.binary_dilation(mk, iterations=4) & over & ~masks[k] & fig
        if band.any():
            _, (by, bx) = ndi.distance_transform_edt(~mk, return_indices=True)
            paint[k][band] = paint[k][by[band], bx[band]]
            masks[k] = masks[k] | band
        bleed[k] = int(band.sum())
    # final crumb sweep (alpha fringe and bleeds can leave a few loose pixels)
    for k in names:
        lab_c, nc = ndi.label(masks[k] & (np.maximum(alpha, (masks[k] & ~(reg2 == names.index(k))).astype(np.float32)) > 0.15))
        if nc < 2:
            continue
        sz = np.bincount(lab_c.ravel()); sz[0] = 0
        crumbs = (lab_c > 0) & (lab_c != sz.argmax()) & (sz[lab_c] < FRAGMENT_PX)
        masks[k] &= ~crumbs
        if k != "Body":
            orphan = crumbs & ~np.any([masks[f] for f in names if f != k], axis=0)
            masks["Body"] |= orphan
            paint["Body"][orphan] = src[orphan]
    for k in names:
        m = masks[k]
        ys, xs = np.nonzero(m)
        x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        a = np.where(m, rgba[..., 3], 0)
        a = np.where(m & ~(reg2 == names.index(k)) & ~fringe, 255, a)       # underlap is solid
        # feathered cut: where this piece is cut against a piece BEHIND it (not along an
        # ink outline) the edge fades over 4 px, so a turn never shows a hard seam line
        own = reg2 == names.index(k)
        behind = np.zeros((H, W), bool)
        for f in names:
            if z[f] < z[k]:
                behind |= reg2 == names.index(f)
        contact = own & ndi.binary_dilation(behind, iterations=1) & ~ndi.binary_dilation(ink, iterations=1)
        if contact.any():
            dd = ndi.distance_transform_edt(~contact)
            a = np.where(own, a * np.clip((dd + 1) / 4.0, 0, 1), a).astype(np.float32)
        lab_c, nc = ndi.label(a > 40)
        if nc > 1:                           # feathering can cut a sliver loose: drop it
            sz = np.bincount(lab_c.ravel()); sz[0] = 0
            a = np.where((lab_c > 0) & (lab_c != sz.argmax()) & (sz[lab_c] < FRAGMENT_PX), 0, a)
        im = np.dstack([paint[k], a])[y0:y1, x0:x1]
        f = "parts/%s.png" % k
        Image.fromarray(im.astype(np.uint8), "RGBA").save(os.path.join(OUT, f))
        par, j = PARENT[k]
        pieces[k] = {"file": f, "offset": [int(x0), int(y0)], "pivot": list(JOINTS[j]), "parent": par,
                     "z": ORDER.index(k), "own_pixels": int(((reg2 == names.index(k)) & fig).sum())}
    spec = {"what": "BROTHERMAN Rig Jones 3, 3/4 view kit (facing screen right)",
            "source": "../../brotherman/brotherman-v4-bald-top-long-hair.webp",
            "source_sha256": hashlib.sha256(open(SRC, "rb").read()).hexdigest(),
            "canvas": [W, H], "joints": {k: list(v) for k, v in JOINTS.items()},
            "pieces": pieces, "underlap": under, "seam_bleed_px": bleed, "rom_deg": ROM,
            "not_yet": ["legs are in Body (thigh/shin/boot cut next)", "face set for the 3/4 head"]}
    json.dump(spec, open(os.path.join(OUT, "rig_34.json"), "w"), indent=1)
    return spec


if __name__ == "__main__":
    s = build()
    print({k: v["own_pixels"] for k, v in s["pieces"].items()})
    print(s["underlap"])
