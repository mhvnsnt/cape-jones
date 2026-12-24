# Drawn p+15 back pitch in-betweens (Dec 23)

Pitch halfway between p+0 (eye-level) and p+30 (slightly high) at
y135 / y146.25 / y157.5. Generated ONE AT A TIME (3 sequential
calls, no redraws, no reassignment), newly drawn, identity-locked
each call to the same-yaw p+0 + p+30 anchors (y135 anchors in
assets/cells354/cells/, y146.25/y157.5 anchors in
assets/cells354-drawn/p0-back/ + p30-back/). NO warp / composite /
transform. Magenta flood key, enclosed magenta pockets keyed
(y135: 694 px, y146.25: 28 px, y157.5: 111 px), despill,
measured palette correction to cowl target (90,30,90), alpha restored
255 on cowl/emblem, mild unsharp RGB-only radius2 percent60 x3.
Raw 1280x1920 resized once (LANCZOS) to 800x1200.
Script: proof/drawn-p15-back/process_p15_back.py.
Scale lock: alpha bbox heights 1098 / 1108 / 1095 vs anchor means
1120 / 1107 / 1100.5 (deviation 1.96% / 0.09% / 0.50%) — within 3%,
NO registration.

- y135 p+15 — back-right three-quarter, cape covering left of back
  with right arm/leg exposed, tiny tan cheek sliver at cowl edge,
  very slightly high angle
- y146.25 p+15 — between back-right and back, very small tan cheek
  sliver, near arm prominent, far arm peeking, cape slightly
  asymmetric, very slightly high angle
- y157.5 p+15 — halfway back-right to back, tiny cheek sliver, both
  arms visible with left larger, cape near-symmetric, very slightly
  high angle

FLAG — pitch quantization / anchor inconsistency: y135 anchors
disagree on cape side (p+0 cape left / right arm exposed vs p+30
cape center / left arm prominent); p+15 follows p+0, so the
p+15 → p+30 step there is large (ahash16 72). y146.25 silhouette
sits at ahash16 0 vs its p+30 anchor and y157.5 at 3 vs p+30;
interiors are newly drawn (opaque-union pixel diff 7.14% / 6.89%
vs p+30, alpha IoU 0.9922 / 0.971), not copies, but the 15-degree
pitch step reads subtle there. Owner verdict on pitch reads.

Presentation this lane per parent direction: separate pitch strip
(per yaw p+0 / p+15 / p+30) + individual proofs. NO sheet / git.

Cells: assets/cells354-drawn/p15-back/ (800x1200 RGBA)
Strip: proof/drawn-p15-back/strip-p15-back-pitch.png
Individual proofs: proof/drawn-p15-back/proof-cell-y*_p+15.png
Audit: proof/drawn-p15-back/audit-p15-back.json
Yaw neighbor ahash16 distances at p+15: 61 / 28.
Pitch neighbor ahash16 per yaw: y135 20/72, y146.25 52/0,
y157.5 36/3.
Palette: generated cowl modes (104,27,119)/(89,29,86)/(87,30,88),
measured correction to (90,30,90), after modes (90,30,90) all three,
cowl-alpha-interior 0 semi-transparent px
(proof/drawn-p15-back/palette-correction.json).
GATE PASS all three cells + strip + individual proofs
(gate.py, exit 0; cell sharpness lap 1444.3/1864.9/1351.0, floor 400;
cowl mode delta [0,0,0]; halo 0 px).
Strip viewed: identity/palette consistent, monotonic yaw turn at
p+15, pitch step subtle / anchor-side flag above.

— Muse Cape
