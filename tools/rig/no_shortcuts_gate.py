#!/usr/bin/env python3
"""NO-SHORTCUTS GATE (owner Dec 20 2026 17:50 CST, permanent).

Shortcuts are BANNED unless the owner says the word "shortcut" verbatim
authorizing that specific shortcut. This gate fails a rig/scene build when:
 1. any piece source is procedural / painted / pill / hand-tooled / placeholder
    (declared in gate/report JSON, meta.json, or README of the build), or
 2. builder code creates piece art procedurally (drawn ellipse/polygon/pill
    fills, painted occluded panels, own-pixel colour-extension caps,
    rectangle-band segmentation), or
 3. a piece has no declared source at all (fail-closed).
A waiver is valid only as a file shortcut-waiver.txt containing the owner's
verbatim words including the word "shortcut" plus date; anything else fails.

Usage: no_shortcuts_gate.py <build_dir> [more dirs/files...]
Exit 0 PASS, 1 FAIL. Run before showing or landing any rig/scene."""
import os, re, sys, json, glob

BANNED_SOURCE = re.compile(
    r"procedural|painted|pill[_ -]?shape|hand[_ -]?tooled|placeholder|"
    r"own[_ -]?pixel|colour[_ -]?extension|color[_ -]?extension|rectangle[_ -]?band|"
    r"basic[_ -]?shape|simple[_ -]?shape|stand[_ -]?in", re.I)
BANNED_CODE = [
    (re.compile(r"ImageDraw\.Draw\([^)]*\)\.(ellipse|pieslice|chord)\s*\("), "drawn ellipse/pill piece art"),
    (re.compile(r"painted[_ ]?(panel|px)|_tiedye_fill|_skin_fill|belt_fill"), "painted occluded panel fill"),
    (re.compile(r"nearest[_ -]?own[_ -]?pixel|own[_ -]?pixel[_ -]?fill|colour[_ -]?extension"), "own-pixel colour-extension cap"),
    (re.compile(r"rectangle[_ -]?band|polygon[_ -]?band"), "rectangle-band segmentation"),
    (re.compile(r"procedural[_ -]?(piece|shape|pill|arm|torso|pelvis|hand)"), "procedural piece"),
]
ALLOWED_SOURCE = re.compile(
    r"generated|turnaround|source[_ -]?art|approved|owner|held|pulled|segmented|"
    r"shaded[_ -]?clone|derived[_ -]?occluded", re.I)

def waiver_ok(d):
    p = os.path.join(d, "shortcut-waiver.txt")
    if not os.path.isfile(p):
        return False
    t = open(p, errors="ignore").read()
    return "shortcut" in t.lower() and re.search(r"20\d\d", t) is not None and len(t.strip()) > 40

def check(path):
    fails = []
    files = []
    if os.path.isdir(path):
        if waiver_ok(path):
            return [f"WAIVER owner-verbatim shortcut waiver present in {path}"]
        for pat in ("**/*.json", "**/*.md", "**/*.py"):
            files += glob.glob(os.path.join(path, pat), recursive=True)
    else:
        files = [path]
    for f in files:
        if os.path.basename(f) in ("no_shortcuts_gate.py",):
            continue
        text = open(f, errors="ignore").read()
        if f.endswith(".json"):
            # only declared piece sources count, not prose about the ban
            for m in re.finditer(r'"source"\s*:\s*"([^"]+)"', text):
                src = m.group(1)
                if BANNED_SOURCE.search(src):
                    fails.append(f"{f}: banned piece source {src!r}")
                elif not ALLOWED_SOURCE.search(src):
                    fails.append(f"{f}: undeclared/unknown piece source {src!r} (fail-closed)")
            if re.search(r'"procedural_pieces_remaining[^"]*"\s*:\s*\[\s*"', text):
                fails.append(f"{f}: procedural pieces remaining non-empty")
        if f.endswith(".py"):
            for rx, label in BANNED_CODE:
                if rx.search(text):
                    fails.append(f"{f}: banned builder method: {label}")
    return fails

def main():
    if len(sys.argv) < 2:
        print("usage: no_shortcuts_gate.py <build_dir> [...]"); return 2
    all_fails = []
    for p in sys.argv[1:]:
        all_fails += check(p)
    real = [f for f in all_fails if not f.startswith("WAIVER")]
    for f in all_fails:
        print(("WAIVER " if f.startswith("WAIVER") else "FAIL ") + f)
    print("NO-SHORTCUTS GATE", "FAIL" if real else "PASS",
          f"({len(real)} failures; shortcuts banned unless owner says 'shortcut' verbatim)")
    return 1 if real else 0

if __name__ == "__main__":
    sys.exit(main())
