#!/usr/bin/env python3
"""PRE-RENDER GATE (owner Dec 20 2026 23:15 CST, permanent, fail-closed).

Every rule the owner has had to repeat lives in
docs/repeated-rules-registry.json with an executable check here.
The builder MUST call assert_gate(build_dir) BEFORE rendering a single
frame, showing proof, or landing. Missing manifest / declaration /
measurement = FAIL. No proof is shown on FAIL.

Build manifest: <build_dir>/build-manifest.json
{
 "character": "brotherman", "direction": "side-right",
 "base": {"version": "v8-back-fist", "status": "APPROVED"},
 "standard": "v16-method",
 "scope": {"named_defect_only": "...", "dimension": "2D"},
 "identity": {"pupils": false, "attire": "default", ...},
 "pieces": [{"role":"torso","path":"pieces/torso.png",
             "source":"generated-fla-sheet","z":40,
             "place":[x,y], "hand": {"side":"right","surface":"dorsal-back",
             "thumb":"hidden"}}],
 "joints": [{"name":"elbow_near","a":"upper_arm_near","b":"forearm_near"}],
 "measurements": {"hand_scale_deviation_pct":1.2,"wrist_overlap_px":24,
   "junction_background_px":0,"elbow_flexion_deg":[-120,0],
   "wrist_bend_deg":[-20,20],"head_seated":true,
   "canonical_height_deviation_pct":0.0,"facing_dot_velocity":1.0},
 "grease_pencil": {"skeleton":"gp/skeleton.jpg","full":"gp/full.jpg",
   "combined":"gp/combined.jpg","skeleton_inside_body":true},
 "proof": {"eye_check_sheet":"proof/pieces.jpg","zoom_joints":"proof/zoom.jpg",
   "contact_sheet":"proof/poses.jpg","movement_video":"renders/proof.mp4"},
 "cells": {"claimed":40,"present":40}
}
Waiver: shortcut-waiver.txt with owner verbatim words incl. "shortcut"+date.
Usage: pre_render_gate.py <build_dir> [--json out.json]
"""
import os, re, sys, json, glob, hashlib

BANNED_CODE = [
    (re.compile(r"ImageDraw\.Draw\([^)]*\)\.(ellipse|pieslice|chord|polygon|rectangle)\s*\("), "procedural drawn piece art (pill/polygon/rectangle)"),
    (re.compile(r"voronoi|bone[_ -]?distance|distance-to-bone|nearest[_ -]?bone|argmin\(dist", re.I), "segmentation partition cut (bone-distance/voronoi)"),
    (re.compile(r"band[_ -]?slice|rectangle[_ -]?band|polygon[_ -]?band|triangle[_ -]?cut|partition[_ -]?cut", re.I), "band/triangle/rectangle partition cut"),
    (re.compile(r"painted[_ ]?(panel|px)|_tiedye_fill|_skin_fill|belt_fill|own[_ -]?pixel|colou?r[_ -]?extension", re.I), "painted panel / own-pixel cap"),
    (re.compile(r"pupil[_ -]?fill|fill[_ -]?pupils?|remove_pupils|pupil[^.\n]{0,40}filled|paint[_ -]?over[_ -]?eyes?", re.I), "pupil-fill hand-tooling (place no-pupil head/eyes cleanly)"),
    (re.compile(r"scale\s*=\s*\(\s*-|negative[_ -]?x[_ -]?scale|runtime[_ -]?mirror", re.I), "runtime negative-X mirroring (bake vertical-axis flip)"),
    (re.compile(r"quaternion", re.I), "quaternion interpolation (single-axis Euler contract)"),
    (re.compile(r"procedural[_ -]?(piece|shape|pill|arm|torso|pelvis|hand|prototype)", re.I), "procedural piece/prototype"),
    (re.compile(r"crop[_ -]?window|clip[_ -]?rect|invisible[_ -]?window", re.I), "crop/clip window around rig"),
    (re.compile(r"head[_ -]?only[_ -]?turn|static[_ -]?front[_ -]?body", re.I), "head-only turn on static front body"),
]
BANNED_SOURCE = re.compile(r"procedural|painted|pill|hand[_ -]?tooled|placeholder|segmentation|partition|band[_ -]?slice|own[_ -]?pixel|stand[_ -]?in|procedural", re.I)
ALLOWED_SOURCE = re.compile(r"generated|turnaround|source[_ -]?art|approved|owner|held|pulled|shaded[_ -]?clone|derived[_ -]?occluded|exact[_ -]?decal|existing", re.I)
GATE_FILES = {"pre_render_gate.py", "no_shortcuts_gate.py", "permanent_lock_gate.py",
              "universal_rig_gate.py", "no_crop_window_gate.py", "clean_alpha_gate.py"}

def waiver_ok(d):
    p = os.path.join(d, "shortcut-waiver.txt")
    if not os.path.isfile(p):
        return False
    t = open(p, errors="ignore").read()
    return "shortcut" in t.lower() and re.search(r"20\d\d", t) and len(t.strip()) > 40

def alpha_stats(path):
    from PIL import Image
    import numpy as np
    a = np.array(Image.open(path).convert("RGBA"))[:, :, 3]
    border = int(max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max()))
    ys, xs = np.where(a > 8)
    if len(xs) == 0:
        return border, 0, a
    margin = int(min(xs.min(), a.shape[1] - 1 - xs.max(), ys.min(), a.shape[0] - 1 - ys.max()))
    return border, margin, a

def check_build(d, registry=None):
    fails, warns = [], []
    def F(rule, msg): fails.append({"rule": rule, "fail": msg})
    if waiver_ok(d):
        return {"pass": True, "waiver": "owner-verbatim shortcut waiver present", "fails": []}
    # 1. builder method scan (before render means before builder runs art code)
    for f in glob.glob(os.path.join(d, "**/*.py"), recursive=True):
        if os.path.basename(f) in GATE_FILES:
            continue
        text = open(f, errors="ignore").read()
        for rx, label in BANNED_CODE:
            if rx.search(text):
                F("no-shortcuts/no-segmentation-partition", f"{os.path.relpath(f, d)}: banned builder method: {label}")
    # 2. manifest fail-closed
    mp = os.path.join(d, "build-manifest.json")
    if not os.path.isfile(mp):
        F("manifest", "build-manifest.json missing (fail-closed: no declaration, no render)")
        return {"pass": False, "fails": fails, "warns": warns}
    m = json.load(open(mp))
    for key in ("character", "base", "pieces", "measurements", "grease_pencil", "proof"):
        if key not in m:
            F("manifest", f"manifest missing '{key}' (fail-closed)")
    base = m.get("base", {})
    if str(base.get("status", "")).upper() not in ("APPROVED", "APPROVED PERFECT", "NEW-CANDIDATE-ON-APPROVED"):
        F("approval-gate", f"base status {base.get('status')!r} not APPROVED (unapproved/superseded never base)")
    ident = m.get("identity", {})
    char = str(m.get("character", "")).lower()
    if "cape" in char and ident.get("pupils") not in (False, "expression-only"):
        F("cape-eyes-white-default", "Cape Jones pupils must be false (default white eyes) or 'expression-only' variant")
    if char in ("roxie", "sable", "velvet") and ident.get("attire") not in ("default", "default-exact"):
        F("girls-default-attire-40", f"{char} attire {ident.get('attire')!r} != exact default attire (catsuit is separate swap)")
    if char == "sable" and ident.get("straps") not in ("exact-thin+choker", None):
        F("girls-default-attire-40", "Sable straps must be exact thin + choker connector only")
    if "pantera" in char and ident.get("pants_design") not in ("exact-leaping-panther", None):
        F("pantera-design-exact", "Pantera pants design must be exact-leaping-panther, never splotch")
    if "brotherman" in char:
        for k, want in (("tank_top", "strap-armhole-bare-shoulder"), ("wrist_tape", "white-full-width"), ("bandana", "pink")):
            if ident.get(k) not in (want, None):
                F("concept-dress-exact", f"BROTHERMAN {k}={ident.get(k)!r} != {want}")
    cells = m.get("cells")
    if cells and cells.get("claimed", 0) != cells.get("present", -1):
        F("spherical-40-cells", f"cells claimed {cells.get('claimed')} present {cells.get('present')} (missing never faked, finish all)")
    # 3. pieces: source, alpha, roles, duplicates, hands
    pieces = m.get("pieces", [])
    roles = {}
    hashes = {}
    placed = {}
    for p in pieces:
        role = p.get("role", "?")
        roles.setdefault(role, []).append(p)
        src = str(p.get("source", ""))
        if BANNED_SOURCE.search(src):
            F("no-procedural-pieces", f"piece {role}: banned source {src!r}")
        elif not ALLOWED_SOURCE.search(src):
            F("no-procedural-pieces", f"piece {role}: undeclared/unknown source {src!r} (fail-closed)")
        path = os.path.join(d, p.get("path", ""))
        if not os.path.isfile(path):
            F("manifest", f"piece {role}: file missing {p.get('path')}")
            continue
        border, margin, a = alpha_stats(path)
        if border > 0:
            F("clean-alpha-no-square-crop", f"piece {role}: border alpha {border} != 0 (square crop / clipped)")
        if margin < 2:
            F("clean-alpha-no-square-crop", f"piece {role}: margin {margin}px < 2 (crop window / clipped piece)")
        hashes[role] = hashlib.sha256(open(path, "rb").read()).hexdigest()
        placed[role] = (p.get("place", [0, 0]), a > 8)
        hand = p.get("hand")
        if hand:
            if hand.get("thumb") in ("bottom", "pinky-end", "underneath"):
                F("hand-anatomy-surface", f"hand {role}: thumb {hand['thumb']} impossible (top/inside/hidden only)")
            if hand.get("surface") in ("palm", "inner-palm", "curled-finger-fronts") and hand.get("pose") == "fist":
                F("hand-anatomy-surface", f"hand {role}: palm/curled fronts facing camera = left hand, dorsal back required")
    for role, lst in roles.items():
        if len(lst) > 1:
            F("no-duplicate-parts", f"role {role} declared {len(lst)}x (duplicate part)")
    if any(r in roles for r in ("whole_figure", "base_figure", "full_body")) and len(pieces) > 1:
        F("no-duplicate-parts", "whole-figure base layer under pieces (duplicate torso/arms/legs)")
    for a_role, b_role in (("hand_near", "hand_far"), ("hand_L", "hand_R")):
        if a_role in hashes and b_role in hashes and hashes[a_role] == hashes[b_role]:
            F("hand-anatomy-surface", f"{a_role} and {b_role} identical file (two same hands)")
    # 4. joint socket overlap: partition pieces tile with zero overlap
    for j in m.get("joints", []):
        a_role, b_role = j.get("a"), j.get("b")
        if a_role not in placed or b_role not in placed:
            F("manifest", f"joint {j.get('name')}: piece missing")
            continue
        (ax, ay), am = placed[a_role]; (bx, by), bm = placed[b_role]
        x0, y0 = max(ax, bx), max(ay, by)
        x1 = min(ax + am.shape[1], bx + bm.shape[1]); y1 = min(ay + am.shape[0], by + bm.shape[0])
        overlap = 0
        if x1 > x0 and y1 > y0:
            overlap = int((am[y0-ay:y1-ay, x0-ax:x1-ax] & bm[y0-by:y1-by, x0-bx:x1-bx]).sum())
        if overlap < 150:
            F("no-segmentation-partition", f"joint {j.get('name')}: socket overlap {overlap}px < 150 (partition/band cut, no underlap)")
    # 5. layer order
    z = {p.get("role"): p.get("z") for p in pieces if p.get("z") is not None}
    direction = str(m.get("direction", ""))
    if "side" in direction and all(k in z for k in ("upper_arm_near", "head", "upper_arm_far")):
        if not (z["upper_arm_near"] > z["head"] > z["upper_arm_far"]):
            F("arms-front-layer", "side view z must be near arm > head > far arm")
    if any(s in direction for s in ("back",)) and "cape" in z and "torso" in z and z["cape"] < z["torso"]:
        F("cape-top-layer-back", "cape must be top layer over torso in back directions")
    if m.get("arms_behind") and not m.get("arms_behind_reason"):
        F("arms-front-layer", "arms_behind without authored anatomical reason")
    # 6. measurements fail-closed
    meas = m.get("measurements", {})
    def need(key, rule):
        if key not in meas:
            F(rule, f"measurement '{key}' missing (fail-closed, measured not guessed)")
            return None
        return meas[key]
    v = need("hand_scale_deviation_pct", "hand-scale-canonical")
    if v is not None and v > 3.0: F("hand-scale-canonical", f"hand deviation {v}% > 3% (baby hands)")
    v = need("wrist_overlap_px", "wrist-flush-jerome-standard")
    if v is not None and v < 8: F("wrist-flush-jerome-standard", f"wrist overlap {v}px < 8")
    v = need("junction_background_px", "wrist-flush-jerome-standard")
    if v is not None and v > 0: F("wrist-flush-jerome-standard", f"junction background {v}px != 0 (gap at joint)")
    v = need("elbow_flexion_deg", "elbow-forward")
    if v is not None and (min(v) < -145 or max(v) > 10): F("elbow-forward", f"elbow flexion {v} outside -145..+10 (backwards bend)")
    v = need("wrist_bend_deg", "elbow-forward")
    if v is not None and (min(v) < -35 or max(v) > 35): F("elbow-forward", f"wrist bend {v} outside +-35")
    if need("head_seated", "head-seated") is not True and "head_seated" in meas:
        F("head-seated", "head not seated on neck/shoulders")
    v = need("canonical_height_deviation_pct", "measured-not-guessed")
    if v is not None and v > 1.0: F("measured-not-guessed", f"height deviation {v}% > 1%")
    # 7. GP overlays + proof files exist
    gp = m.get("grease_pencil", {})
    for k in ("skeleton", "full", "combined"):
        if not gp.get(k) or not os.path.isfile(os.path.join(d, gp[k])):
            F("grease-pencil-dual-overlay", f"GP {k} overlay missing")
    if gp.get("skeleton_inside_body") is not True:
        F("grease-pencil-dual-overlay", "skeleton_inside_body not asserted true (skeleton shifted outside body)")
    proof = m.get("proof", {})
    for k in ("eye_check_sheet", "zoom_joints", "contact_sheet"):
        if not proof.get(k) or not os.path.isfile(os.path.join(d, proof[k])):
            F("proof-assembled-performing", f"proof {k} missing (eye-check before showing)")
    if m.get("movement") and not (proof.get("movement_video") and os.path.isfile(os.path.join(d, proof["movement_video"]))):
        F("proof-assembled-performing", "movement claimed but no movement video proof")
    # 8. show text em dash scan
    for f in glob.glob(os.path.join(d, "**/*.srt"), recursive=True) + glob.glob(os.path.join(d, "**/subtitles*.txt"), recursive=True):
        if "\u2014" in open(f, errors="ignore").read():
            F("no-em-dash-show-text", f"{os.path.relpath(f, d)} contains em dash")
    return {"pass": not fails, "fails": fails, "warns": warns,
            "character": m.get("character"), "pieces": len(pieces)}

def assert_gate(build_dir):
    """Call FIRST in every builder, before rendering a single frame."""
    r = check_build(build_dir)
    if not r["pass"]:
        lines = "\n".join(f"FAIL [{f['rule']}] {f['fail']}" for f in r["fails"])
        raise SystemExit(f"PRE-RENDER GATE FAIL - no render, no proof, no landing:\n{lines}")
    print(f"PRE-RENDER GATE PASS {build_dir} ({r.get('pieces')} pieces, every repeated rule checked)")
    return r

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print("usage: pre_render_gate.py <build_dir> [--json out.json]"); return 2
    r = check_build(args[0])
    if "--json" in sys.argv:
        json.dump(r, open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=1)
    for f in r["fails"]:
        print(f"FAIL [{f['rule']}] {f['fail']}")
    print("PRE-RENDER GATE", "PASS" if r["pass"] else f"FAIL ({len(r['fails'])} failures, fail-closed)")
    return 0 if r["pass"] else 1

if __name__ == "__main__":
    sys.exit(main())
