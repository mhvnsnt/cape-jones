#!/usr/bin/env python3
"""NO-CROP GATE (Mars 2026-12-20 17:01 CST, permanent, all agents).

Fail a build if a character layer's clean-alpha content touches/crosses the
frame edge (hands/arms cropped by a square window, placement, or camera
drift), or if builder source uses a fixed character crop box.
Usage: check_no_crop_gate.py FRAME.png... | --source builder.py
Margin: content bbox must sit >=24px inside left/right edges.
"""
import re, sys
from PIL import Image
MARGIN = 24
def check_frame(path):
    im = Image.open(path).convert("RGBA")
    bb = im.getchannel("A").getbbox()
    if not bb: return f"FAIL {path}: empty alpha"
    if bb[0] < MARGIN or bb[2] > im.width - MARGIN:
        return f"FAIL {path}: alpha bbox {bb} crosses {MARGIN}px edge margin (cropped limb/hand)"
    return f"PASS {path}: bbox {bb}"
def check_source(path):
    src = open(path).read(); bad = []
    for m in re.finditer(r"\.crop\(\(\s*\d+\s*,\s*\d+\s*,\s*\d+\s*,\s*\d+\s*\)\)", src):
        bad.append(m.group(0))
    return (f"FAIL {path}: fixed crop box(es) {bad} — render oversized canvas, trim empty alpha only"
            if bad else f"PASS {path}: no fixed crop boxes")
if __name__ == "__main__":
    args = sys.argv[1:]
    if not args: print(__doc__); sys.exit(2)
    if args[0] == "--source": results = [check_source(a) for a in args[1:]]
    else: results = [check_frame(a) for a in args]
    print("\n".join(results))
    sys.exit(1 if any(r.startswith("FAIL") for r in results) else 0)
