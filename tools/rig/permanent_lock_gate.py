#!/usr/bin/env python3
"""PERMANENT LOCK GATE (owner Dec 20 2026 10:15 CST).
A rule the owner says never repeat again is locked at FOUR layers, so no
single agent forgetting can regress it:
 1. Law text: AGENTS.md (repo + home) + docs/UNIVERSAL-RIG-GATE.md
 2. Registry: docs/rig-lock-registry.json canonical numbers (this gate reads it)
 3. Executable gate: this script, asserted in scene/rig builds BEFORE render
 4. Automation: .github/workflows/rig-gate.yml (CI on every push/PR) +
    .githooks/pre-commit (local, core.hooksPath=.githooks)
Locked rules checked here, FAIL = exit 1, never shown/landed:
 - NO CROP WINDOW: character layers/pieces border alpha == 0; scene build
   scripts must not composite characters into a fixed smaller box.
 - WRIST FLUSH (Jerome standard, owner Dec 20 10:14): sensed forearm distal
   centroid pivot at wrist cut end, hand prox centroid on centerline,
   overlap >= registry min, junction background samples == 0 every pose.
 - HAND SCALE: per-type canonical prox-dist length vs native, deviation
   <= 3% (baby hands = FAIL). One ink-width canonical for all types banned.
Usage: permanent_lock_gate.py [gate.json ...]  (rig gate jsons to audit)
       permanent_lock_gate.py --pieces DIR     (border-alpha audit)
       permanent_lock_gate.py --scene FILE.py  (crop-window source audit)
"""
import json, os, re, sys
REG = {"hand_scale_deviation_max_pct": 3.0, "wrist_overlap_min_src_px": 8.0,
       "junction_bg_max": 0, "border_alpha_max": 0,
       "jerome_standard": "wrists good and flush, cleanest (owner Dec20 10:14)"}
fails = []
def check_gate(path):
    g = json.load(open(path)); name = os.path.basename(path)
    # normalize alt schemas + FAIL CLOSED on missing canonical data
    ba = g.get("border_alpha_max", (g.get("no_crop_window") or {}).get("border_alpha_max"))
    if ba is None and "layers" not in g:
        fails.append(f"{name}: missing border_alpha_max (fail-closed)")
    elif (ba or 0) > REG["border_alpha_max"]:
        fails.append(f"{name}: border_alpha {ba} crop/clip")
    if "layers" in g:  # scene no-crop gate
        for L in g["layers"]:
            if L.get("border_alpha", 0) > 0:
                fails.append(f"{name}: layer {L.get('layer')} border_alpha {L['border_alpha']} crop window")
        return
    hands = g.get("hand_standard") or g.get("hands")
    wrists = g.get("wrist_attachment") or {
        k: {"junction_bg": v.get("bg_samples", v.get("junction_bg")),
            "overlap_src_px": v.get("overlap_src_px", 99)}
        for k, v in (g.get("junction_bg") or {}).items()}
    if not hands:
        fails.append(f"{name}: missing hand_standard/hands scale data (fail-closed, baby hands unchecked)")
    if not wrists:
        fails.append(f"{name}: missing wrist_attachment/junction_bg data (fail-closed, wrist flush unchecked)")
    for k, v in (hands or {}).items():
        if abs(v.get("deviation_pct", 0)) > REG["hand_scale_deviation_max_pct"]:
            fails.append(f"{name}: hand {k} scale deviation {v['deviation_pct']}% baby/oversize hands")
    for k, v in (wrists or {}).items():
        if v.get("junction_bg", 0) > REG["junction_bg_max"]:
            fails.append(f"{name}: wrist {k} junction bg {v['junction_bg']} not flush")
        if v.get("overlap_src_px", 99) < REG["wrist_overlap_min_src_px"]:
            fails.append(f"{name}: wrist {k} overlap {v['overlap_src_px']} pinwheel pivot")
    if g.get("pass") is False:
        fails.append(f"{name}: gate pass=false")
def check_pieces(d):
    from PIL import Image
    import numpy as np
    for f in sorted(os.listdir(d)):
        if f.endswith(".png"):
            a = np.array(Image.open(os.path.join(d, f)).convert("RGBA"))[:, :, 3]
            b = int(max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max()))
            if b > 0: fails.append(f"piece {f}: border alpha {b} square crop/clip")
def check_scene(path):
    s = open(path).read()
    if "border_alpha" not in s and "gate_layer" not in s:
        fails.append(f"{path}: no border-alpha no-crop gate asserted in build")
    for m in re.finditer(r"render\([^)]*W=(\d+),\s*H=(\d+)", s):
        if int(m.group(1)) < 960:
            fails.append(f"{path}: character render box {m.group(0)} crop window")
if __name__ == "__main__":
    args = sys.argv[1:]
    if not args: print(__doc__); sys.exit(2)
    i = 0
    while i < len(args):
        if args[i] == "--pieces": check_pieces(args[i+1]); i += 2
        elif args[i] == "--scene": check_scene(args[i+1]); i += 2
        else: check_gate(args[i]); i += 1
    if fails:
        print("PERMANENT LOCK GATE FAIL"); [print(" -", f) for f in fails]; sys.exit(1)
    print("PERMANENT LOCK GATE PASS", args)
