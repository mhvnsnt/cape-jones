"""Head swaps for BROTHERMAN Rig Jones 3, cut from the owner's own sibling
concepts of the same character (same artist, same style):

  Head_fullhair  brotherman-v3-no-bandana-full-hair.webp  (full hair, no bald top)
  Head_bandana   brotherman-v3-pink-bandana.webp          (pink bandana)

The bandana is an ACCESSORY swap: the pink cloth, its ink and the knot are cut
from the bandana concept by colour and laid over the rig's own head (the
approved likeness), so his face, mouth shapes and blinks stay the RJ3 ones.

Each source head is lined up on the rig's Head by a similarity transform
(scale, turn, move) solved from three landmarks found in the art itself: the
two irises (blue blobs) and the centre of the teeth. The swap is drawn by the
same Head piece pivot, so every pose, face shape and the draw order keep
working. Where the new head does not cover what the rig's Head covered (neck,
chest, long hair over the shoulders) the rig's own Head pixels stay, so a swap
never opens a hole in the figure. The full-hair head has the same metal
horseshoe mustache as the bald-top concept, so it gets the same mustache_v3
hair fix. Mouth shapes / blinks work on these heads through face_v3 (same
landmarks after alignment).

Run after make_parts_v3.py:  python3 make_head_swaps_v3.py
"""
import os, json, hashlib
import numpy as np
import cv2
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(HERE, "..", "brotherman")
SRC = {"Head_fullhair": "brotherman-v3-no-bandana-full-hair.webp"}
BANDANA = "brotherman-v3-pink-bandana.webp"
# fit of the bandana cloth onto the rig head, after the irises+teeth similarity:
# extra scale, move (x, y) and turn about the cloth's lower centre. Set by eye
# against the bald dome (covers it, sits just above the brows, knot on his
# right like the concept).
BANDANA_FIT = dict(scale=1.12, dx=42, dy=-18, turn=-8.0)
EYE_BOX = {"Head_fullhair": (430, 300, 640, 380), "Head_bandana": (620, 190, 780, 260)}
TEETH = {"Head_fullhair": (546, 431), "Head_bandana": (705, 307)}     # read off the art (grid)
# bandana head: a 3/4-turned face on a front body, so only the head above the
# jaw comes from the bandana art (source px polygon), the rig keeps its own
# neck, chest and the long hair over the shoulders
HEAD_ONLY = {"Head_bandana": [(465, 170), (540, 165), (600, 95), (700, 80), (790, 110), (830, 215), (815, 300),
                              (780, 360), (735, 392), (690, 398), (650, 380), (612, 345), (590, 300), (520, 300),
                              (465, 300)]}
RIG_EYE_BOX = (430, 300, 640, 380)
RIG_TEETH = (543, 431)


def iris(a, box):
    x0, y0, x1, y1 = box
    s = a[y0:y1, x0:x1].astype(int)
    m = (s[..., 2] > 140) & (s[..., 2] - s[..., 0] > 60) & (s[..., 1] > 80)
    lab, n = ndi.label(m)
    sz = ndi.sum(m, lab, range(1, n + 1))
    big = np.argsort(sz)[::-1][:2] + 1
    c = sorted((x + x0, y + y0) for y, x in (ndi.center_of_mass(lab == i) for i in big))
    return c


def matte(name, im):
    p = os.path.join(HERE, "work", name + "_matte_isnet.png")
    if not os.path.exists(p):
        from rembg import remove, new_session
        remove(im, session=new_session("isnet-anime")).save(p)
    return np.array(Image.open(p).getchannel("A"))


def bandana(spec, rig_src, dst_pts, head, ox, oy):
    path = os.path.join(B, BANDANA)
    a = np.array(Image.open(path).convert("RGB"))
    ai = a.astype(int); r, g, b = ai[..., 0], ai[..., 1], ai[..., 2]
    box = np.zeros(r.shape, bool); box[60:420, 440:880] = True
    pink = (r > 150) & (b > 90) & (r - g > 70) & (b - g > -10) & box
    lab, n = ndi.label(pink)
    sz = ndi.sum(pink, lab, range(1, n + 1))
    band = ndi.binary_fill_holes(ndi.binary_closing(np.isin(lab, 1 + np.where(sz > 400)[0]), iterations=3))
    ink = (ai.sum(-1) < 200) & ndi.binary_dilation(band, iterations=5) & box
    cloth = ndi.binary_fill_holes(band | ink)
    src_pts = np.array(iris(a, EYE_BOX["Head_bandana"]) + [TEETH["Head_bandana"]], np.float32)
    M, _ = cv2.estimateAffinePartial2D(src_pts, dst_pts, method=cv2.LMEDS)
    H, W = rig_src.shape[:2]
    w_m = cv2.warpAffine(cloth.astype(np.uint8) * 255, M, (W, H), flags=cv2.INTER_LINEAR)
    ys, xs = np.nonzero(w_m > 128)
    f = BANDANA_FIT
    S = cv2.getRotationMatrix2D((float(xs.mean()), float(ys.max())), f["turn"], f["scale"])
    S[0, 2] += f["dx"]; S[1, 2] += f["dy"]
    T = np.vstack([S, [0, 0, 1]]) @ np.vstack([M, [0, 0, 1]])
    w_rgb = cv2.warpAffine(a, T[:2], (W, H), flags=cv2.INTER_CUBIC)
    w_m = cv2.warpAffine(cloth.astype(np.uint8) * 255, T[:2], (W, H), flags=cv2.INTER_LINEAR)
    hh, hw = head.shape[:2]
    full = np.zeros((H, W, 4), np.uint8); full[oy:oy + hh, ox:ox + hw] = head
    al = (w_m / 255.0)[..., None]
    full[..., :3] = (full[..., :3] * (1 - al) + w_rgb * al).astype(np.uint8)
    full[..., 3] = np.maximum(full[..., 3], w_m)
    yy, xx = np.nonzero(full[..., 3] > 0)
    x0, x1, y0, y1 = xx.min(), xx.max() + 1, yy.min(), yy.max() + 1
    Image.fromarray(full[y0:y1, x0:x1]).save(os.path.join(HERE, "swaps", "Head_bandana.png"))
    spec["swaps"]["Head_bandana"] = {
        "piece": "Head", "file": "swaps/Head_bandana.png", "offset": [int(x0), int(y0)],
        "kind": "accessory over the rig head",
        "source": os.path.relpath(path, HERE),
        "source_sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(),
        "fit": f, "cloth_px": int((w_m > 128).sum())}
    print("Head_bandana accessory, cloth px", int((w_m > 128).sum()))


def main():
    spec = json.load(open(os.path.join(HERE, "rig_v3.json")))
    hp = spec["pieces"]["Head"]
    ox, oy = hp["offset"]
    head = np.array(Image.open(os.path.join(HERE, hp["file"])).convert("RGBA"))
    hh, hw = head.shape[:2]
    rig_src = np.array(Image.open(os.path.join(HERE, spec["source"])).convert("RGB"))
    dst_pts = np.array(iris(rig_src, RIG_EYE_BOX) + [RIG_TEETH], np.float32)
    head_a = head[..., 3] > 128
    import mustache_v3 as MU
    for name, fn in SRC.items():
        path = os.path.join(B, fn)
        im = Image.open(path).convert("RGB")
        a = np.array(im)
        src_pts = np.array(iris(a, EYE_BOX[name]) + [TEETH[name]], np.float32)
        M, _ = cv2.estimateAffinePartial2D(src_pts, dst_pts, method=cv2.LMEDS)
        s = float(np.hypot(M[0, 0], M[1, 0])); turn = float(np.degrees(np.arctan2(M[1, 0], M[0, 0])))
        # into rig concept space, then into the Head piece's own box (+ margin for new hair)
        pad = 60
        T = M.copy(); T[0, 2] -= ox - pad; T[1, 2] -= oy - pad
        W_, H_ = hw + 2 * pad, hh + 2 * pad
        rgb = cv2.warpAffine(a, T, (W_, H_), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        al = cv2.warpAffine(matte(name, im), T, (W_, H_), flags=cv2.INTER_LINEAR) > 128
        base = np.zeros((H_, W_), bool); base[pad:pad + hh, pad:pad + hw] = head_a
        # the new head: its own figure, above the rig head's lower edge, near the rig head
        ys = np.nonzero(base.any(1))[0]
        zone = ndi.binary_dilation(base, iterations=pad - 4)
        zone[ys.max() + 1:] = False
        new = al & zone
        if name in HEAD_ONLY:
            hm = np.zeros(a.shape[:2], np.uint8)
            cv2.fillPoly(hm, [np.array(HEAD_ONLY[name], np.int32)], 255)
            hm = cv2.warpAffine(hm, T, (W_, H_), flags=cv2.INTER_LINEAR) > 128
            new &= hm
            yb, xb = np.mgrid[0:H_, 0:W_]
            yc, xc = yb + oy - pad, xb + ox - pad          # rig concept coords
            # the bald dome and face column go; the long side hair and jaw-down stay
            keep_base = base & ~((yc < 470) & (np.abs(xc - 543) < 112))
        else:
            keep_base = base
        if name == "Head_fullhair":           # same horseshoe-plate mustache as the bald-top concept
            canvas = rig_src.copy()
            x0c, y0c = ox - pad, oy - pad
            canvas[max(0, y0c):y0c + H_, max(0, x0c):x0c + W_] = rgb[max(0, -y0c):, max(0, -x0c):][:canvas.shape[0] - max(0, y0c), :canvas.shape[1] - max(0, x0c)]
            fixed, _ = MU.fix(canvas)
            rgb = fixed[y0c:y0c + H_, x0c:x0c + W_]
        out = np.zeros((H_, W_, 4), np.uint8)
        # the rig's own head underneath wherever the new one does not reach (no holes)
        out[pad:pad + hh, pad:pad + hw] = head
        out[~keep_base] = 0
        out[new, :3] = rgb[new]; out[new, 3] = 255
        # trim
        yy, xx = np.nonzero(out[..., 3] > 0)
        x0, x1, y0, y1 = xx.min(), xx.max() + 1, yy.min(), yy.max() + 1
        Image.fromarray(out[y0:y1, x0:x1]).save(os.path.join(HERE, "swaps", name + ".png"))
        spec.setdefault("swaps", {})[name] = {
            "piece": "Head", "file": "swaps/%s.png" % name,
            "offset": [int(ox - pad + x0), int(oy - pad + y0)],
            "source": os.path.relpath(path, HERE),
            "source_sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(),
            "scale": round(s, 4), "turn_deg": round(turn, 2),
            "landmarks": {"irises+teeth src": src_pts.round(1).tolist(), "rig": dst_pts.round(1).tolist()}}
        print(name, "scale %.3f turn %.2f" % (s, turn), out[y0:y1, x0:x1].shape)
    bandana(spec, rig_src, dst_pts, head, ox, oy)
    json.dump(spec, open(os.path.join(HERE, "rig_v3.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
