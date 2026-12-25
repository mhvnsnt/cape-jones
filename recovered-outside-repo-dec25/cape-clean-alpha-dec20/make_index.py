#!/usr/bin/env python3
import json, os, glob
ROOT = os.path.expanduser("~/workspace/cape-clean-alpha-dec20")
CHARS = ["brotherman", "cape-jones", "velvet", "roxie", "sable",
         "afrobeatz", "jerome", "pantera-2d"]
index = {"status": "NOT APPROVED pending owner verdict",
         "law": "docs/NO-SHORTCUTS-LAW.md (owner Dec20 23:12 CST)",
         "method": "clean-alpha anatomical socket cut, industry Foster's/"
                   "Gumball/Smiling Friends/Giga drawing-substitution",
         "supersedes": "production/universal-rig-8dir/spherical-fla-pieces-dec20 "
                       "triangle-partition pieces",
         "characters": {}}
lines = []
for c in CHARS:
    reg = json.load(open(os.path.join(ROOT, c, "fla-registry.json")))
    cells = reg["cells"]
    pieces = sum(1 for cell in cells for p in cell["pieces"] if "file" in p)
    owed = sum(1 for cell in cells for p in cell["pieces"] if "file" not in p)
    cov = [cell["silhouette_coverage"] for cell in cells
           if "silhouette_coverage" in cell]
    pupil = sum(p.get("pupil_px_removed", 0) for cell in cells
                for p in cell["pieces"])
    index["characters"][c] = {
        "cells": len(cells), "pieces": pieces, "owed_pieces": owed,
        "coverage_min": min(cov) if cov else None,
        "coverage_mean": round(sum(cov)/len(cov), 4) if cov else None,
        "pupil_px_removed": pupil}
    lines.append(f"{c} {len(cells)}/40 cells {pieces} pieces owed {owed} "
                 f"coverage min {min(cov):.3f} mean {sum(cov)/len(cov):.3f}")
summary = "; ".join(lines) + "."
json.dump(index, open(os.path.join(ROOT, "clean-alpha-index.json"), "w"), indent=1)
open(os.path.join(ROOT, "SUMMARY.txt"), "w").write(summary + "\n")
readme = f"""# Clean-alpha FLA rebuild, all characters (owner Dec20 23:12 CST)
NOT APPROVED pending owner verdict.

Owner caught triangle-cut FLA pieces (bone-distance segmentation) on
Cape Jones/BROTHERMAN exploded sheets and banned shortcuts permanently
unless he says "shortcut" verbatim. Law: `docs/NO-SHORTCUTS-LAW.md`.
Gate: `tools/rig/clean_alpha_gate.py` (FAIL on old triangle builder and
old pieces, PASS on this rebuild) + `tools/rig/no_shortcuts_gate.py`.

## Method (industry Foster's/Gumball/Smiling Friends/Giga)
Whole-figure generated cell per spherical angle (8 yaw x 5 pitch = 40),
DWPose landmarks computed, measured anatomical socket cuts: limb capsule
at anatomical radius from torso length, boundary snapped onto ink,
morphological spike removal, largest component only (no foreign
fragments), rounded socket underlap hidden under neighbour by z-order
(arms-front law), head/torso/pelvis joint planes, Cape Jones cape split
as own piece (top layer back angles), Cape default all-white eyes
(pupils expression only, pupils version separate), padded border
alpha 0, permanent pivots/offsets/z in each fla-registry.json.
No Voronoi/triangle partition, no bands/band slices, no square crops,
no procedural/painted/pill art, no duplicate whole-figure layers.

## Counts
{chr(10).join('- ' + l for l in lines)}

## Honest defects / owed
- Reference-grade socket cuts from whole-figure cells, not artist-cleaned
  exploded-sheet FLA caps; generated exploded sheet per cell is the
  next quality wave where a cell reads wrong.
- Source-cell defects ride through: BROTHERMAN bandana missing some
  level cells, Jerome grill visibility, dancers Chowder pattern baked
  in source cells (screen-space separation owed), Roxie/Sable default
  attire rebuild is a parallel lane; rerun extractor on its cells when
  landed. Pantera 3D remains show default, 2D fun swap.
- Coverage <100% is cape/hair/shoulder fringe outside anatomical
  capsules, named per cell in registries; gate floor 90%.

Supersedes spherical-fla-pieces-dec20 triangle pieces. Approved rigs
(BROTHERMAN v16 front, v8 side, dancers golden/outfit, AfroBeatz v7,
Cape measured pupils version) unchanged and remain defaults.
"""
open(os.path.join(ROOT, "README.md"), "w").write(readme)
print(summary)
