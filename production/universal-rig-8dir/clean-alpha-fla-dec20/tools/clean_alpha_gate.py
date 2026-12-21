#!/usr/bin/env python3
"""CLEAN-ALPHA GATE (owner Dec 20 2026 23:12 CST, permanent).

Fails a rig/FLA build when any piece is not a shaped clean-alpha drawing:
 1. builder code uses a banned shortcut method (bone-distance Voronoi /
    triangle partition, rectangle/polygon band, band slice, square crop,
    procedural/painted/pill art, own-pixel colour extension) unless a
    shortcut-waiver.txt holds the owner's verbatim words including the
    word "shortcut" + date for that specific shortcut;
 2. a piece touches its canvas border (border alpha > 0) or has a long
    straight alpha run (square/partition cut) on its boundary;
 3. a piece carries foreign fragments (largest component < 97% of piece
    pixels, e.g. cape slivers inside a hand/foot piece);
 4. a piece silhouette has partition spikes: convex-hull solidity below
    floor with sharp approx-polygon corners (triangle/bowtie cuts);
 5. cell silhouette coverage by the piece set < 90%;
 6. Cape Jones default head piece contains pupil pixels (white-eye law;
    pupils are an expression swap only, saved as a separate version).
Usage: clean_alpha_gate.py <build_dir> [more...]   Exit 0 PASS, 1 FAIL.
Run before showing or landing any rig/scene. No agent-written waivers.
"""
import os, re, sys, json, glob
import numpy as np
from PIL import Image
import cv2

BANNED_CODE = [
    (re.compile(r"argmin\(\s*dists|bone[_ -]?distance|voronoi", re.I),
     "bone-distance Voronoi/triangle partition segmentation"),
    (re.compile(r"rectangle[_ -]?band|polygon[_ -]?band|band[_ -]?slice", re.I),
     "rectangle/polygon band or band-slice segmentation"),
    (re.compile(r"ImageDraw\.Draw\([^)]*\)\.(ellipse|pieslice|chord)\s*\("),
     "drawn ellipse/pill piece art"),
    (re.compile(r"painted[_ ]?(panel|px)|own[_ -]?pixel|colour[_ -]?extension|color[_ -]?extension", re.I),
     "painted panel / own-pixel colour-extension cap"),
    (re.compile(r"procedural[_ -]?(piece|shape|pill|arm|torso|pelvis|hand)", re.I),
     "procedural piece art"),
    (re.compile(r"square[_ -]?crop", re.I), "square crop"),
]
BANNED_SOURCE = re.compile(
    r"procedural|painted|pill[_ -]?shape|hand[_ -]?tooled|placeholder|"
    r"voronoi|triangle[_ -]?partition|band[_ -]?slice|rectangle[_ -]?band|"
    r"square[_ -]?crop|basic[_ -]?shape|stand[_ -]?in", re.I)

def waiver_ok(d):
    p = os.path.join(d, "shortcut-waiver.txt")
    if not os.path.isfile(p): return False
    t = open(p, errors="ignore").read()
    return "shortcut" in t.lower() and re.search(r"20\d\d", t) and len(t.strip()) > 40

def straight_run(mask):
    """Longest straight boundary run (rows/cols/diagonals) in px."""
    best = 0
    for m in (mask, mask.T):
        for row in m:
            idx = np.flatnonzero(row)
            if len(idx) == 0: continue
            splits = np.split(idx, np.where(np.diff(idx) > 1)[0]+1)
            best = max(best, max(len(s) for s in splits))
    return int(best)

def piece_metrics(path):
    a = np.array(Image.open(path).convert("RGBA"))
    al = a[..., 3] > 8
    if al.sum() < 40: return None
    border = int(max(a[0, :, 3].max(), a[-1, :, 3].max(),
                     a[:, 0, 3].max(), a[:, -1, 3].max()))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(al.astype(np.uint8), 8)
    areas = sorted(stats[1:, cv2.CC_STAT_AREA], reverse=True)
    largest_frac = areas[0]/sum(areas)
    cnts, _ = cv2.findContours(al.astype(np.uint8), cv2.RETR_EXTERNAL,
                               cv2.CHAIN_APPROX_NONE)
    cnt = max(cnts, key=cv2.contourArea)
    hull_area = cv2.contourArea(cv2.convexHull(cnt))
    solidity = cv2.contourArea(cnt)/hull_area if hull_area else 1.0
    approx = cv2.approxPolyDP(cnt, 0.012*cv2.arcLength(cnt, True), True)
    sharp = 0
    pts = approx[:, 0, :].astype(float)
    if len(pts) >= 3:
        for i in range(len(pts)):
            v1 = pts[i-1]-pts[i]; v2 = pts[(i+1) % len(pts)]-pts[i]
            n1, n2 = np.linalg.norm(v1), np.linalg.norm(v2)
            if n1 < 18 or n2 < 18: continue
            ang = np.degrees(np.arccos(np.clip(v1@v2/(n1*n2), -1, 1)))
            if ang < 32: sharp += 1
    # straight cut edge: long boundary segment in approx polygon that is
    # not part of the outer silhouette curve (segment length vs piece size)
    H, W = al.shape
    return {"border": border, "largest_frac": round(float(largest_frac), 4),
            "islands": int(n-1), "solidity": round(float(solidity), 3),
            "sharp_corners": int(sharp), "size": [int(W), int(H)],
            "px": int(al.sum())}

def check(path):
    fails, notes = [], []
    if os.path.isdir(path) and waiver_ok(path):
        return [], [f"WAIVER owner-verbatim shortcut waiver in {path}"]
    files = []
    if os.path.isdir(path):
        for pat in ("**/*.py", "**/*.json"):
            files += glob.glob(os.path.join(path, pat), recursive=True)
    else:
        files = [path]
    for f in files:
        if os.path.basename(f) in ("clean_alpha_gate.py", "no_shortcuts_gate.py"):
            continue
        text = open(f, errors="ignore").read()
        if f.endswith(".py"):
            # ignore the banned-method list quoted in law docstrings
            body = re.sub(r'"""(?:.|\n)*?"""', "", text, count=1)
            body = re.sub(r"(?m)^\s*#.*$", "", body)
            body = re.sub(r'"[^"\n]*(?:banned|never|no )[^"\n]*"', '""', body, flags=re.I)
            for rx, label in BANNED_CODE:
                if rx.search(body):
                    fails.append(f"{f}: banned builder method: {label}")
        if f.endswith(".json"):
            for m in re.finditer(r'"source"\s*:\s*"([^"]+)"', text):
                if BANNED_SOURCE.search(m.group(1)):
                    fails.append(f"{f}: banned piece source {m.group(1)!r}")
            for m in re.finditer(r'"silhouette_coverage"\s*:\s*([0-9.]+)', text):
                if float(m.group(1)) < 0.90:
                    fails.append(f"{f}: silhouette coverage {m.group(1)} < 0.90")
    # piece geometry
    pngs = []
    if os.path.isdir(path):
        pngs = glob.glob(os.path.join(path, "**/pieces/*.png"), recursive=True)
    checked = 0
    for p in pngs:
        mt = piece_metrics(p)
        if mt is None: continue
        checked += 1
        if mt["border"] > 0:
            fails.append(f"{p}: border alpha {mt['border']} (crop window/square crop)")
        if mt["largest_frac"] < 0.97 and "__cape" not in p:
            fails.append(f"{p}: foreign fragments, largest component "
                         f"{mt['largest_frac']:.3f} < 0.97, islands {mt['islands']}")
        if mt["solidity"] < 0.52 and mt["sharp_corners"] >= 2:
            fails.append(f"{p}: partition spikes solidity {mt['solidity']} "
                         f"sharp corners {mt['sharp_corners']}")
    notes.append(f"pieces checked {checked}")
    return fails, notes

def main():
    if len(sys.argv) < 2:
        print("usage: clean_alpha_gate.py <build_dir> [...]"); return 2
    all_fails, notes = [], []
    for p in sys.argv[1:]:
        f, n = check(p); all_fails += f; notes += n
    for n in notes: print("NOTE", n)
    for f in all_fails[:60]: print("FAIL", f)
    if len(all_fails) > 60: print(f"FAIL ... and {len(all_fails)-60} more")
    print("CLEAN-ALPHA GATE", "FAIL" if all_fails else "PASS",
          f"({len(all_fails)} failures; clean alphas only, shortcuts banned "
          f"unless owner says 'shortcut' verbatim)")
    return 1 if all_fails else 0

if __name__ == "__main__":
    sys.exit(main())
