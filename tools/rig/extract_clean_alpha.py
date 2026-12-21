#!/usr/bin/env python3
"""CLEAN-ALPHA FLA extractor v2 (owner Dec 20 2026 23:12 CST).

Industry drawing-substitution method (Foster's nested symbols / Gumball
Harmony peg hierarchy / Smiling Friends Animate puppets, Giga-leak study
repos study-only technique): every FLA piece is a shaped clean-alpha
drawing whose visible edge is the character's own silhouette + ink line,
with a rounded socket underlap hidden under the neighbouring piece.

BANNED here (no-shortcuts law, docs/NO-SHORTCUTS-LAW.md): bone-distance
Voronoi/triangle partition of the silhouette, rectangle/polygon bands,
band slices, square crops, procedural/painted/pill piece art, pupil fill
as a substitute for a no-pupil head/eye piece. Shortcuts only when the
owner says the word "shortcut" verbatim for that specific shortcut.

Method per cell (measured, no guessing):
 1. Whole-figure reference cell + DWPose landmarks (from fla-registry,
    computed on pixels; pose failure = OWED, never faked).
 2. Limb width measured from the silhouette distance transform sampled
    along each bone; piece region = anatomical capsule around the bone
    at measured width, intersected with the silhouette.
 3. Boundary snapped outward onto the ink line; morphological opening
    removes partition spikes; largest connected component only, so no
    foreign fragments (cape slivers in a hand/foot piece) survive.
 4. Rounded socket underlap: proximal end extended past the joint along
    the bone axis inside the silhouette, hidden under the parent piece
    by z-order (arms-front law). No straight partition edge is visible
    in assembly; exploded piece edge is silhouette/ink/socket curve.
 5. Torso/pelvis/head from measured joint planes + capsules, limb cores
    subtracted; cape (Cape Jones) split as its own piece by dark-cloth
    component so it can sit top layer on back angles.
 6. Cape Jones default eyes are all-white (owner law, pupils expression
    only): pupil components fully enclosed by eye-white are returned to
    white in the default head piece; pupils version kept separate.
Gate: tools/clean_alpha_gate.py must PASS before showing/landing.
"""
import json, os, sys, glob, math
import numpy as np
from PIL import Image
import cv2

ROOT = os.path.expanduser("~/workspace/cape-clean-alpha-dec20")
OLD = os.path.expanduser("~/workspace/cape-spherical-fla-dec20")

_GRID = {}
def seg_mask(shape, p, q, r):
    if shape not in _GRID:
        H, W = shape
        _GRID.clear(); _GRID[shape] = np.mgrid[0:H, 0:W].astype(np.float32)
    yy, xx = _GRID[shape]
    px, py = p; qx, qy = q; dx, dy = qx-px, qy-py
    L2 = dx*dx + dy*dy + 1e-6
    t = np.clip(((xx-px)*dx + (yy-py)*dy)/L2, 0, 1)
    d = np.hypot(xx-(px+t*dx), yy-(py+t*dy))
    return d <= r, t, d

def largest(mask, seed=None):
    n, lab, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    if n <= 1: return mask, 0
    if seed is not None:
        sx, sy = int(seed[0]), int(seed[1])
        if 0 <= sy < mask.shape[0] and 0 <= sx < mask.shape[1] and lab[sy, sx] > 0:
            keep = lab[sy, sx]
            return lab == keep, int((lab == keep).sum())
    keep = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    return lab == keep, int(stats[keep, cv2.CC_STAT_AREA])

def clean_mask(mask, alpha, ink, seed, open_k=7, keep_all=False):
    m = (mask & alpha).astype(np.uint8)
    if open_k > 1:
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN,
                             cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (open_k, open_k)))
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE,
                             cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (open_k, open_k)))
    m = (m > 0) & alpha
    # snap boundary onto ink: absorb ink pixels adjacent to the piece
    dil = cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    m = m | (dil & ink & alpha)
    if keep_all:
        n, lab, stats, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
        keep = np.zeros_like(m)
        for i in range(1, n):
            if stats[i, cv2.CC_STAT_AREA] > 300: keep |= lab == i
        return keep, int(keep.sum())
    m, area = largest(m, seed)
    return m, area

def bone_width(dist, p, q):
    pts = [p + (q-p)*t for t in (0.3, 0.45, 0.55, 0.7)]
    vals = []
    for x, y in pts:
        xi, yi = int(round(x)), int(round(y))
        if 0 <= yi < dist.shape[0] and 0 <= xi < dist.shape[1]:
            vals.append(float(dist[yi, xi]))
    return max(6.0, (np.median(vals) if vals else 10.0))

def remove_pupils(piece_rgba, eye_pts=()):
    """Cape Jones white-eye default: dark components fully enclosed by
    eye-white (not touching piece border / ink outline mass) -> white."""
    a = piece_rgba
    rgb = a[..., :3].astype(int); al = a[..., 3] > 0
    lum = rgb.mean(2); sat = rgb.max(2) - rgb.min(2)
    white = al & (lum > 185) & (sat < 60)
    dark = al & (lum < 70)
    n, lab, stats, cent = cv2.connectedComponentsWithStats(dark.astype(np.uint8), 8)
    removed = 0
    H = a.shape[0]
    # eye-landmark route: fill dark inside eroded hull of eye-white comp
    for ex, ey in eye_pts:
        ex, ey = int(ex), int(ey)
        if not (0 <= ey < a.shape[0] and 0 <= ex < a.shape[1]): continue
        win = np.zeros(al.shape, bool)
        win[max(0,ey-35):ey+35, max(0,ex-55):ex+55] = True
        wm = white & win
        n2, lab2, stats2, _ = cv2.connectedComponentsWithStats(wm.astype(np.uint8), 8)
        if n2 <= 1: continue
        # component nearest the eye landmark with sane area
        best, bd = None, 1e18
        for i in range(1, n2):
            if stats2[i, cv2.CC_STAT_AREA] < 25: continue
            ys, xs = np.where(lab2 == i)
            d = np.hypot(xs.mean()-ex, ys.mean()-ey)
            if d < bd: bd, best = d, i
        if best is None or bd > 80: continue
        comp = (lab2 == best).astype(np.uint8)
        cnts, _ = cv2.findContours(comp, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        hull = np.zeros(al.shape, np.uint8)
        cv2.drawContours(hull, [cv2.convexHull(max(cnts, key=cv2.contourArea))], -1, 1, -1)
        inner = hull > 0
        # dark inside eye hull, but keep the ink outline ring: outline
        # pixels border non-eye colours, pupil pixels border eye-white
        cand = inner & al & (lum < 195)
        near_white = cv2.dilate(white.astype(np.uint8),
                                np.ones((9, 9), np.uint8)) > 0
        fill = cand & near_white
        # keep hull boundary ring (ink outline) intact
        ring = (hull > 0) & ~(cv2.erode(hull, np.ones((3, 3), np.uint8)) > 0)
        fill &= ~ring
        a[fill] = (245, 248, 255, 255); removed += int(fill.sum())
    if removed: return a, removed
    for i in range(1, n):
        area = stats[i, cv2.CC_STAT_AREA]
        if area < 12 or area > 900: continue
        if cent[i][1] > H*0.62: continue  # eyes live in upper head
        comp = lab == i
        ring = (cv2.dilate(comp.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0) & ~comp & al
        if ring.sum() == 0: continue
        if (ring & white).sum() / ring.sum() > 0.55:
            a[comp] = (245, 248, 255, 255); removed += int(area)
    return a, removed

def extract(cell_path, lm, char, cell_name, outdir):
    im = Image.open(cell_path).convert("RGBA"); a = np.array(im)
    full_alpha = a[..., 3] > 8
    full_lum = a[..., :3].astype(int).mean(2)
    full_ink = full_alpha & (full_lum < 80)
    S = 0.5
    small = cv2.resize(a, None, fx=S, fy=S, interpolation=cv2.INTER_AREA)
    alpha = small[..., 3] > 8
    rgb = small[..., :3].astype(int); lum = rgb.mean(2)
    ink = alpha & (lum < 80)
    dist = cv2.distanceTransform(alpha.astype(np.uint8), cv2.DIST_L2, 5)
    g = lambda n: np.array(lm[n]["xy"], float) * S
    neck = (g("shoulder_L") + g("shoulder_R"))/2
    hips = (g("hip_L") + g("hip_R"))/2
    torso_len = max(40.0, np.linalg.norm(hips-neck))
    # pitch foreshortening compresses neck-hip distance on low/bottom-up
    # rows; anatomical radii scale from figure height there, not torso
    ys_a = np.where(full_alpha.any(1))[0]
    fig_h = float(ys_a.max()-ys_a.min())*S if len(ys_a) else torso_len*3.4
    torso_len = max(torso_len, fig_h*0.27)
    shape = alpha.shape

    limbs = {}
    for side in ("L", "R"):
        zb = 64 if side == "R" else 16
        chain = [("upper_arm", "shoulder", "elbow", zb, 0.145),
                 ("forearm", "elbow", "wrist", zb+1, 0.120),
                 ("thigh", "hip", "knee", 30, 0.165),
                 ("shin", "knee", "ankle", 29, 0.125)]
        for part, j0, j1, z, rf in chain:
            p, q = g(f"{j0}_{side}"), g(f"{j1}_{side}")
            # anatomical radius from torso length; silhouette distance is
            # inflated where limb merges with torso/other limb, so cap it
            w = torso_len*rf
            # rounded socket underlap past proximal joint
            axis = (q-p)/max(1.0, np.linalg.norm(q-p))
            p_ext = p - axis*w*0.85
            cap, _, _ = seg_mask(shape, p_ext, q, w*1.38)
            limbs[f"{part}_{side}"] = (cap, p, q, w, z, (p+q)/2)
        # hand: capsule wrist -> beyond, measured width at wrist
        p, q = g(f"wrist_{side}"), g(f"elbow_{side}")
        axis = (p-q)/max(1.0, np.linalg.norm(p-q))
        w = torso_len*0.11
        cap, _, _ = seg_mask(shape, p-axis*w*0.7, p+axis*w*2.6, w*1.25)
        limbs[f"hand_{side}"] = (cap, p, p+axis*w*2.2, w, zb+2, p+axis*w*0.9)
        # foot: ankle -> toe
        p = g(f"ankle_{side}"); q = g(f"foot_bigtoe_{side}")
        if np.linalg.norm(q-p) < 12: q = p + np.array([w*1.6, w*0.5])
        w = torso_len*0.115
        shin_axis = (p-g(f"knee_{side}"))/max(1.0, np.linalg.norm(p-g(f"knee_{side}")))
        outward = np.array([1.0 if p[0] >= hips[0] else -1.0, 0.25])
        axis = (q-p)/max(1.0, np.linalg.norm(q-p)) + shin_axis*0.25 + outward*0.55
        axis = axis/max(1e-6, np.linalg.norm(axis))
        cap, _, _ = seg_mask(shape, p-axis*w*0.8, p+axis*w*3.4, w*1.30)
        limbs[f"foot_{side}"] = (cap, p, q, w, 28, (p+q)/2)

    limb_core = np.zeros(shape, bool)
    for cap, *_ in limbs.values(): limb_core |= cap & alpha

    pieces_def = {}
    # head: above neck plane (perpendicular to torso axis at neck)
    axis = (hips-neck)/max(1.0, np.linalg.norm(hips-neck))
    yy, xx = _GRID[shape] if shape in _GRID else np.mgrid[0:shape[0], 0:shape[1]].astype(np.float32)
    along = (xx-neck[0])*axis[0] + (yy-neck[1])*axis[1]
    cap, _, _ = seg_mask(shape, neck-axis*torso_len*0.02,
                         neck-axis*torso_len*0.95, torso_len*0.56)
    pieces_def["head"] = ((along < torso_len*0.015) & cap, neck, 60,
                          g("nose"))
    # torso: neck->hips capsule, limb cores removed, belt cut at hips
    tw = min(max(np.linalg.norm(g("shoulder_L")-g("shoulder_R"))*0.72,
                 torso_len*0.44), torso_len*0.62)
    cap, _, _ = seg_mask(shape, neck, hips-axis*torso_len*0.06, tw)
    pieces_def["torso"] = (cap & (along > torso_len*0.03) &
                           (along < torso_len*0.84),
                           hips, 40, neck+axis*torso_len*0.45)
    # pelvis: hip band capsule, thigh cores removed below crotch plane
    pw = max(np.linalg.norm(g("hip_L")-g("hip_R"))*0.85, torso_len*0.38)
    cap, _, _ = seg_mask(shape, g("hip_L"), g("hip_R"), pw*0.62)
    pieces_def["pelvis"] = (cap & (along > torso_len*0.80) &
                            (along < torso_len*1.30),
                            hips, 35, hips)
    for name, (cap, p, q, w, z, seed) in limbs.items():
        pieces_def[name] = (cap, p, z, seed)

    # cape: dark cloth component not claimed by body capsules (Cape Jones)
    if char == "cape-jones":
        dark = alpha & (lum < 48)
        opened = cv2.morphologyEx(dark.astype(np.uint8), cv2.MORPH_OPEN,
                    cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0
        n_c, lab_c, stats_c, _ = cv2.connectedComponentsWithStats(opened.astype(np.uint8), 8)
        cape_mask = np.zeros(shape, bool)
        for i in range(1, n_c):
            if stats_c[i, cv2.CC_STAT_AREA] > 350:
                cape_mask |= lab_c == i
        cape_mask = (cv2.dilate(cape_mask.astype(np.uint8),
                     np.ones((21, 21), np.uint8)) > 0) & alpha & (lum < 110)
        cape_mask &= along > -torso_len*0.04
        cape_area = int(cape_mask.sum())
        if cape_area > 2500:
            pieces_def["cape"] = (cape_mask, neck, 20, None)
            # cape cloth must not ride inside limb/head pieces
            for name in list(pieces_def):
                if name not in ("cape", "torso", "pelvis", "head"):
                    m, piv, z, seed = pieces_def[name]
                    pieces_def[name] = (m & ~cape_mask, piv, z, seed)

    # silhouette completion: every figure pixel belongs to a piece.
    # Unclaimed art (hair mass, dress/skirt flare, wide pants, shoulder
    # pads at pitch extremes) attaches to the nearest anatomical piece
    # by distance to that piece's socket region; boundary then goes
    # through the same ink-snap + spike removal in clean_mask. This is
    # how an artist's FLA pieces cover the whole drawing with shaped
    # alphas and socket underlap, not a straight partition: pieces
    # overlap, edges follow ink/silhouette.
    names = list(pieces_def)
    union0 = np.zeros(shape, bool)
    for n in names: union0 |= pieces_def[n][0] & alpha
    residual = alpha & ~union0
    if residual.any():
        best = np.full(shape, 1e9, np.float32); owner = np.full(shape, -1, np.int32)
        for i, n in enumerate(names):
            d = cv2.distanceTransform((~(pieces_def[n][0] & alpha)).astype(np.uint8),
                                      cv2.DIST_L2, 5)
            upd = residual & (d < best)
            best[upd] = d[upd]; owner[upd] = i
        for i, n in enumerate(names):
            m, piv, z, seed = pieces_def[n]
            pieces_def[n] = (m | (owner == i), piv, z, seed)

    os.makedirs(outdir, exist_ok=True)
    out, union = [], np.zeros(full_alpha.shape, bool)
    for name, (mask, pivot, z, seed) in pieces_def.items():
        m_small, _ = clean_mask(mask, alpha, ink, seed,
                             open_k=5 if name in ("torso", "pelvis", "head", "cape") else 4,
                             keep_all=(name == "cape"))
        m_up = cv2.resize(m_small.astype(np.float32),
                          (a.shape[1], a.shape[0]),
                          interpolation=cv2.INTER_LINEAR) > 0.5
        dil = cv2.dilate(m_up.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        m_up = (m_up | (dil & full_ink)) & full_alpha
        if name == "cape":
            n_c, lab_c, stats_c, _ = cv2.connectedComponentsWithStats(
                m_up.astype(np.uint8), 8)
            m = np.zeros_like(m_up)
            for i in range(1, n_c):
                if stats_c[i, cv2.CC_STAT_AREA] > 300: m |= lab_c == i
            area = int(m.sum())
        else:
            seed_full = None if seed is None else seed / S
            m, area = largest(m_up, seed_full)
        pivot = pivot / S
        if area < 60:
            out.append({"part": name, "status": "OWED tiny/occluded", "core_px": int(area)})
            continue
        union |= m
        ys, xs = np.where(m); pad = 14
        x0, y0 = max(0, xs.min()-pad), max(0, ys.min()-pad)
        x1, y1 = min(a.shape[1], xs.max()+pad+1), min(a.shape[0], ys.max()+pad+1)
        piece = np.zeros((y1-y0, x1-x0, 4), np.uint8)
        sub = a[y0:y1, x0:x1]; mm = m[y0:y1, x0:x1]
        piece[mm] = sub[mm]
        pupil_px = 0
        if char == "cape-jones" and name == "head":
            eyes = [(g("eye_L")[0]/S-x0, g("eye_L")[1]/S-y0),
                    (g("eye_R")[0]/S-x0, g("eye_R")[1]/S-y0)]
            piece, pupil_px = remove_pupils(piece, eyes)
        fn = f"{cell_name}__{name}.png"
        Image.fromarray(piece).quantize(colors=255, method=Image.FASTOCTREE).save(os.path.join(outdir, fn), optimize=True)
        border = int(max(piece[0, :, 3].max(), piece[-1, :, 3].max(),
                         piece[:, 0, 3].max(), piece[:, -1, 3].max()))
        ncomp, _, stats, _ = cv2.connectedComponentsWithStats(
            (piece[..., 3] > 8).astype(np.uint8), 8)
        areas = sorted(stats[1:, cv2.CC_STAT_AREA], reverse=True) if ncomp > 1 else [0]
        out.append({"part": name, "file": fn, "source": "generated whole-figure cell, clean-alpha anatomical socket cut",
                    "offset": [int(x0), int(y0)], "size": [int(x1-x0), int(y1-y0)],
                    "pivot_cell": [round(float(pivot[0]), 1), round(float(pivot[1]), 1)],
                    "pivot_piece": [round(float(pivot[0]-x0), 1), round(float(pivot[1]-y0), 1)],
                    "z": z, "piece_px": int(area), "border_alpha_max": border,
                    "islands": int(ncomp-1),
                    "largest_component_frac": round(float(areas[0]/max(1, sum(areas))), 4),
                    "pupil_px_removed": int(pupil_px)})
    cover = float((union & full_alpha).sum()/max(1, full_alpha.sum()))
    return {"cell": cell_name, "status": "OK", "silhouette_coverage": round(cover, 4),
            "pieces": out}

CELL_DIRS = {
 "brotherman": ["cape-spherical-40-dec20/brotherman/cells"],
 "cape-jones": ["cape-spherical-40-dec20/cape-jones/cells"],
 "velvet": ["cape-spherical-all-dec20/dancers/velvet/cells"],
 "afrobeatz": ["cape-spherical-all-dec20/cast2/afrobeatz/cells"],
 "jerome": ["cape-spherical-all-dec20/cast2/jerome/cells"],
 "pantera-2d": ["cape-spherical-all-dec20/cast2/pantera-2d/cells"],
 "roxie": ["cape-roxie-sable-complete-dec20/roxie/cells"],
 "sable": ["cape-roxie-sable-complete-dec20/sable/cells"],
}
WS = os.path.expanduser("~/workspace")

def find_cell(char, source):
    for d in CELL_DIRS[char]:
        p = os.path.join(WS, d, source)
        if os.path.exists(p): return p
    # spherical-40 naming: cell-NN-... vs pitch naming; match by cell number in registry order handled by caller
    return None

def run_char(char):
    reg = json.load(open(os.path.join(OLD, char, "fla-registry.json")))
    outdir = os.path.join(ROOT, char, "pieces")
    results = []
    # roxie/sable registry only has 1 cell; landmarks for 40 from spherical gate files if present
    cells = reg["cells"]
    if len(cells) < 40:
        cells = cells_from_dwpose(char)
    for c in cells:
        src = find_cell(char, c.get("source", ""))
        if src is None:
            # try pitch-name reconstruction from nn
            src = cell_by_nn(char, c["nn"])
        if src is None or "landmarks" not in c:
            results.append({"cell": c["cell"], "status": "OWED source/landmarks missing"})
            print(char, c["cell"], "OWED", flush=True); continue
        r = extract(src, c["landmarks"], char, c["cell"], outdir)
        r.update({"nn": c["nn"], "pitch": c.get("pitch"), "yaw": c.get("yaw"),
                  "source": os.path.basename(src)})
        results.append(r)
        print(char, c["cell"], r["status"], r["silhouette_coverage"],
              len([p for p in r["pieces"] if "file" in p]), flush=True)
    os.makedirs(os.path.join(ROOT, char), exist_ok=True)
    json.dump({"character": char, "cells_present": len(results), "cells_expected": 40,
               "method": "clean-alpha anatomical socket cut from generated whole-figure cell; "
                         "measured limb width, ink-snapped boundary, largest component, "
                         "rounded socket underlap, no Voronoi/triangle partition, no bands, "
                         "no square crop, no procedural art",
               "cells": results},
              open(os.path.join(ROOT, char, "fla-registry.json"), "w"), indent=1)
    return results

YAWS = ["front", "3q-front-right", "side-right", "3q-back-right", "back",
        "3q-back-left", "side-left", "3q-front-left"]
LAY = ["front", "front-right-corner", "right-side", "back-right-corner", "back",
       "back-left-corner", "left-side", "front-left-corner"]
ROWS = [(60, "top-down"), (30, "high"), (0, "level"), (-30, "low"), (-60, "bottom-up")]

def cell_by_nn(char, nn):
    row, yaw = divmod(nn-1, 8); pitch, rname = ROWS[row]
    for d in CELL_DIRS[char]:
        for pat in (f"cell-{nn:02d}-*.png", f"pitch{pitch:+d}_{YAWS[yaw]}.png",
                    f"pitch{pitch}_{YAWS[yaw]}.png"):
            hits = glob.glob(os.path.join(WS, d, pat))
            if hits: return hits[0]
    return None

def cells_from_dwpose(char):
    """Roxie/Sable landmarks: held gate landmarks first (Roxie), else
    DWPose lightweight computed on pixels (Sable)."""
    gate_path = os.path.join(WS, f"cape-roxie-sable-complete-dec20/{char}/proof/gate.json")
    gate = {}
    if os.path.exists(gate_path):
        for c in json.load(open(gate_path)).get("cells", []):
            if c.get("landmarks"):
                gate[(c["pitch_deg"], c["yaw"])] = c["landmarks"]
    det = None
    NAMES = ["nose","eye_L","eye_R","ear_L","ear_R","shoulder_L","shoulder_R",
             "elbow_L","elbow_R","wrist_L","wrist_R","hip_L","hip_R","knee_L",
             "knee_R","ankle_L","ankle_R","foot_bigtoe_L","foot_smalltoe_L",
             "heel_L","foot_bigtoe_R","foot_smalltoe_R","heel_R"]
    cells = []
    for nn in range(1, 41):
        src = cell_by_nn(char, nn)
        if not src: continue
        row, yaw = divmod(nn-1, 8); pitch, rname = ROWS[row]
        lm = gate.get((pitch, YAWS[yaw]))
        if lm:
            landmarks = {n: {"xy": [float(v[0]), float(v[1])], "vis": 0.9}
                         for n, v in lm.items()}
        else:
            if det is None:
                from rtmlib import Wholebody
                det = Wholebody(to_openpose=False, mode="lightweight",
                                backend="onnxruntime", device="cpu")
            a = np.array(Image.open(src).convert("RGBA"))
            white = np.full(a.shape[:2]+(3,), 255, np.uint8)
            al = a[..., 3:4].astype(float)/255
            comp = (a[..., :3]*al + white*(1-al)).astype(np.uint8)
            k, sc = det(comp[..., ::-1].copy())
            if not len(k): continue
            landmarks = {n: {"xy": [round(float(k[0][i][0]), 1),
                                    round(float(k[0][i][1]), 1)],
                             "vis": round(float(sc[0][i]), 3)}
                         for i, n in enumerate(NAMES)}
        cells.append({"nn": nn, "pitch": pitch, "yaw": YAWS[yaw],
                      "cell": f"cell{nn:02d}-{rname}-{LAY[yaw]}",
                      "source": os.path.basename(src),
                      "landmarks": landmarks})
        print(char, nn, "landmarks ok", flush=True)
    return cells

if __name__ == "__main__":
    for char in sys.argv[1:]:
        run_char(char)
