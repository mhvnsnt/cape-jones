# Drawn p+60 front-left → front in-betweens (Dec 23)

Gap y315 p+60 (front-left 3/4 high-angle) to y0/360 p+60 (straight front
high-angle). Generated ONE AT A TIME, newly drawn, identity-locked to both
anchors passed each call. NO warp / composite / transform of anchors.
Magenta flood key, clean alpha, palette-locked PALETTE-LOCK-DEC22
(cowl target (90,30,90) as prior batches).
Raw generations were 1280x1920, resized once (LANCZOS, one resample declared
in gate sidecars) to 800x1200 before key.
Pocket-key fix vs p60-back template: enclosed pockets keyed on magenta-bg
signature (mean r>120, mean g<12); enclosed pocket px keyed 0/0/0 here.

Honest generation note: two rejects, each redrawn once, rejects kept in
proof/drawn-p60-front/raw/rejected/ and NOT used:
- first y337.5 read as front-left 3/4, not halfway
  (rejected-y337_5-reads-3q-e5fb5ea0.webp); redraw with stronger frontal
  cues read halfway. Flag: redrawn y337.5 scale ~10% smaller than neighbors
  (alpha bbox height 982 vs ~1,090 px).
- first y326.25 was a near-duplicate of the y315 anchor (neighbor ahash16
  distance 2; rejected-y326_25-near-duplicate-y315-fdf99cc9.webp); redraw
  read between 3/4 and halfway (distance to anchor 29).
y348.75 prompted/read at assigned angle. Strip reads monotonic
front-left 3/4 → front. Owner verdict on angle reads.

- y326.25 p+60 — front-left 3/4 turned toward front, both eyes wider,
  emblem closer to center, near arm still dominant, high angle
- y337.5 p+60 — halfway 3/4 to front, both eyes wide, emblem near center
  left, right arm somewhat bigger, high angle
- y348.75 p+60 — nearly straight front, slight left turn, emblem almost
  centered, arms near equal, high angle

Cells: assets/cells354-drawn/p60-front/ (800x1200 RGBA)
Strip: proof/drawn-p60-front/strip-p60-front-left-to-front.png
Individual proofs: proof/drawn-p60-front/proof-cell-*.png
Audit: proof/drawn-p60-front/audit-p60-front.json
Neighbor ahash16 distances: 29 / 19 / 20 / 53 — 0 identical.
Palette: generated cowl modes (106,30,119)/(102,34,118)/(104,31,119),
measured correction to (90,30,90), after modes (90,30,90) all three,
cowl-alpha-interior 0 semi-transparent px
(proof/drawn-p60-front/process_p60_front.py, palette-correction.json).
Mild unsharp finishing RGB-only percent 60 x3 documented, same as prior batches.
GATE PASS all three cells + strip + individual proofs
(gate.py, exit 0; cell sharpness lap 2819.5/2373.7/2000.8, floor 400).
Clean sheet / manifest / git push left to parent integration.

— Muse Cape
