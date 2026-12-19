"""BROTHERMAN v4: full-character Grease Pencil overlay (outline + inner ink +
shadow) extracted from turnaround linework, rig pieces cut along those ink
contours with painted hidden underlaps. Rest recomposite = concept art.
Owner Dec19 17:25 CST: skeleton-only overlay was wrong; Cape Jones GP had
full linework. Shoulders in, hands not backward, boots on ankles."""
import json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

ROOT = os.path.expanduser("~/workspace/cape-brotherman-gp-full-dec19")
SRC = os.path.expanduser("~/workspace/cape-brotherman-gp-dec19/sheets/turnaround-front.png")
ALL = os.path.expanduser("~/workspace/cape-brotherman-gp-dec19/sheets/turnaround-all-angles.webp")
FLA = os.path.expanduser("~/workspace/cape-brotherman-gp-solved-dec19/pieces")
os.makedirs(f"{ROOT}/pieces", exist_ok=True); os.makedirs(f"{ROOT}/proof", exist_ok=True)
os.makedirs(f"{ROOT}/grease-pencil", exist_ok=True); os.makedirs(f"{ROOT}/sheets", exist_ok=True)

img = Image.open(SRC).convert("RGB"); W, H = img.size
a = np.array(img).astype(int); lum = a.mean(2); sat = a.max(2) - a.min(2)
bgmask = (sat < 25) & (lum >= 235)
lab, n = ndimage.label(bgmask)
border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
sil = ~np.isin(lab, list(border)) & ~((lum >= 252) & (sat < 10))
ink = sil & (lum < 100)
shadow = sil & (lum >= 100) & (lum < 160) & (sat > 35)
outline = sil & ~ndimage.binary_erosion(sil, np.ones((5, 5)))

# ---------- full GP overlay image (front + all angles) ----------
def overlay(rgb):
    arr = np.array(rgb).astype(int); l = arr.mean(2); s = arr.max(2) - arr.min(2)
    m = (s > 25) | (l < 235); m = ndimage.binary_closing(m, np.ones((3, 3)))
    lb, nn = ndimage.label(m); sz = ndimage.sum(m, lb, range(1, nn + 1))
    keep = np.isin(lb, [i + 1 for i in range(nn) if sz[i] > 2000]); m = keep
    ik = m & (l < 100); sh = m & (l >= 100) & (l < 160) & (s > 35)
    ol = m & ~ndimage.binary_erosion(m, np.ones((5, 5)))
    base = (arr * 0.35 + 255 * 0.65).astype(np.uint8)
    base[sh] = (255, 140, 0); base[ik] = (255, 0, 200); base[ol] = (0, 200, 255)
    return Image.fromarray(base), {"ink_px": int(ik.sum()), "shadow_px": int(sh.sum()),
                                   "outline_px": int(ol.sum()), "silhouette_px": int(m.sum())}
ov, stats = overlay(img); ov.save(f"{ROOT}/grease-pencil/full-linework-overlay-front.png")
allimg = Image.open(ALL).convert("RGB"); ovall, statsall = overlay(allimg)
ovall.save(f"{ROOT}/grease-pencil/full-linework-overlay-all-angles.png")
json.dump({"front": stats, "all_angles": statsall,
           "layers": {"outline": "cyan", "inner_ink": "magenta", "shadow": "orange"}},
          open(f"{ROOT}/grease-pencil/overlay-stats.json", "w"), indent=1)
print("overlay", stats, statsall)

# contour polylines for Blender GP: trace ink+outline mask boundaries by
# marching-squares-lite: collect boundary pixel chains via thinning sample
def chains(mask, step=3):
    er = ndimage.binary_erosion(mask, np.ones((3, 3)))
    bnd = mask & ~er
    ys, xs = np.where(bnd)
    pts = set(zip(xs.tolist(), ys.tolist())); out = []
    while pts:
        p = pts.pop(); chain = [p]; cur = p
        while True:
            nxt = None
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    q = (cur[0] + dx, cur[1] + dy)
                    if q in pts: nxt = q; break
                if nxt: break
            if not nxt: break
            pts.discard(nxt); chain.append(nxt); cur = nxt
        if len(chain) >= 8: out.append(chain[::step])
    return out
gp = {"outline": chains(outline), "ink": chains(ink & ~outline)}
json.dump(gp, open(f"{ROOT}/grease-pencil/gp-strokes-front.json", "w"))
print("gp chains outline", len(gp["outline"]), "ink", len(gp["ink"]),
      "points", sum(len(c) for v in gp.values() for c in v))

# ---------- contour-cut pieces ----------
# polygons in turnaround coords, following ink lines (armhole, elbow crease,
# wristband, belt, hip crease, knee, boot top). Extension = underlap cap.
def P(*pts): return list(pts)
PIECES = {
 # name: (main polygon, underlap polygon or None, underlap colour, pivot)
 "head": (P((205,10),(392,10),(392,205),(360,220),(332,208),(266,208),(238,220),(205,205)), None, None, (298,215)),
 "neck": (P((232,195),(365,195),(392,268),(350,240),(298,252),(248,240),(205,268)), None, None, (298,215)),
 "torso": (P((185,205),(412,205),(445,300),(438,480),(160,480),(152,300)), None, None, (298,515)),
 "pelvis": (P((150,462),(448,462),(455,575),(420,665),(350,640),(298,660),(248,640),(178,665),(143,575)), None, None, (298,515)),
 "upper_arm_R": (P((170,228),(128,240),(62,262),(38,340),(34,470),(52,505),(128,500),(148,430),(160,320),(178,240)),
                 (152,288,38,58), (232,150,105), (125,272)),
 "upper_arm_L": (P((427,228),(469,240),(535,262),(559,340),(563,470),(545,505),(469,500),(449,430),(437,320),(419,240)),
                 (445,288,38,58), (232,150,105), (472,272)),
 "forearm_R": (P((36,462),(140,458),(142,600),(30,600)),
               (88,455,32,34), (235,155,110), (86,488)),
 "forearm_L": (P((561,462),(457,458),(455,600),(567,600)),
               (509,455,32,34), (235,155,110), (511,488)),
 "hand_R": (P((28,588),(142,588),(140,712),(34,712)), None, None, (80,592)),
 "hand_L": (P((569,588),(455,588),(457,712),(563,712)), None, None, (517,592)),
 "thigh_R": (P((138,548),(300,548),(302,700),(292,828),(150,828),(132,700)),
             (222,535,42,32), (215,90,160), (222,602)),
 "thigh_L": (P((459,548),(297,548),(295,700),(305,828),(447,828),(465,700)),
             (375,535,42,32), (215,90,160), (375,602)),
 "shin_R": (P((142,792),(300,792),(292,912),(150,912)),
            (220,780,40,40), (200,90,170), (220,812)),
 "shin_L": (P((455,792),(297,792),(305,912),(447,912)),
            (377,780,40,40), (200,90,170), (377,812)),
 "boot_R": (P((140,888),(298,888),(298,1030),(285,1115),(70,1128),(72,1075),(150,1010)),
            (218,864,37,40), (35,165,195), (198,1032)),
 "boot_L": (P((457,888),(299,888),(299,1030),(312,1115),(527,1128),(525,1075),(447,1010)),
            (379,864,37,40), (35,165,195), (399,1032)),
}
meta = {}
for name, (poly, under, col, pivot) in PIECES.items():
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(poly, fill=255)
    main = (np.array(m) > 0) & sil
    rgba = np.zeros((H, W, 4), np.uint8); rgba[..., :3] = a; rgba[..., 3] = main * 255
    if under:
        um = Image.new("L", (W, H), 0); cx, cy, rx, ry = under
        ImageDraw.Draw(um).ellipse([cx-rx, cy-ry, cx+rx, cy+ry], fill=255)
        umask = (np.array(um) > 0) & ~main
        # underlap: flat local colour, darker toward cap, ink edge
        yy, xx = np.where(umask)
        shade = 0.82 + 0.18 * (yy - yy.min()) / max(1, yy.max() - yy.min())
        for c in range(3): rgba[yy, xx, c] = int(col[c]) * shade
        rgba[umask, 3] = 255
        edge = umask & ~ndimage.binary_erosion(umask, np.ones((3, 3)))
        # only outer cap edge (not where it meets main piece)
        near_main = ndimage.binary_dilation(main, np.ones((5, 5)))
        rgba[edge & ~near_main, :3] = (30, 20, 25)
    ys, xs = np.where(rgba[..., 3] > 0)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    crop = Image.fromarray(rgba[y0:y1, x0:x1])
    crop.save(f"{ROOT}/pieces/{name}.png")
    meta[name] = {"origin": [int(x0), int(y0)], "size": [int(x1 - x0), int(y1 - y0)],
                  "pivot": [pivot[0] - int(x0), pivot[1] - int(y0)],
                  "pivot_canvas": list(pivot)}
json.dump(meta, open(f"{ROOT}/pieces/meta.json", "w"), indent=1)
print("pieces", {k: v["size"] for k, v in meta.items()})
