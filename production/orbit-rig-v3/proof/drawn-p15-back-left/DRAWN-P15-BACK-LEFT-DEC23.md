# Drawn p+15 back-left pitch in-betweens (Dec 23)

Pitch halfway between p+0 (eye-level) and p+30 (slightly high) at
y168.75 / y180 / y191.25. Generated ONE AT A TIME (3 sequential
calls, no redraws, no reassignment), newly drawn, identity-locked
each call to the same-yaw p+0 + p+30 anchors (y168.75: p0-back /
p30-back; y180: cells354 base p+0/p+30; y191.25: p0-back-left /
p30-back-left). NO warp / composite / transform. Magenta flood key,
enclosed magenta pockets keyed (y168.75: 84 px, y180: 0, y191.25: 0),
despill, measured palette correction to cowl target (90,30,90),
alpha restored 255 on cowl/emblem, mild unsharp RGB-only radius2
percent60 x3. Raw 1280x1920 resized once (LANCZOS) to 800x1200.
Script: proof/drawn-p15-back-left/process_p15_back_left.py.
Scale lock: alpha bbox heights 1106 / 1095 / 1104 vs anchor means
1107.5 / 1120 / 1102.5 (deviation 0.14% / 2.23% / 0.14%) — within
3%, NO registration.

- y168.75 p+15 — nearly straight back, tiny tan cheek sliver at
  cowl edge, left arm a touch more prominent, cape near symmetric,
  very slightly high angle
- y180 p+15 — straight back, symmetric, no face, both arms equal,
  cape symmetric, very slightly high angle
- y191.25 p+15 — nearly straight back turned slightly to his left,
  no face, frame-left arm more prominent, cape hem asymmetric,
  very slightly high angle

Pitch step reads subtle (15 degrees, back view) but no silhouette
quantization to an anchor this lane: ahash16 pitch-neighbor
distances y168.75 12/16, y180 5/7, y191.25 9/21 — 0 zero pairs;
opaque-union pixel diff vs anchors 18.0–30.5%. Owner verdict on
pitch reads.

Presentation this lane per parent direction: separate pitch strip
(per yaw p+0 / p+15 / p+30) + individual proofs. NO sheet / git.

Cells: assets/cells354-drawn/p15-back-left/ (800x1200 RGBA)
Strip: proof/drawn-p15-back-left/strip-p15-back-left-pitch.png
Individual proofs: proof/drawn-p15-back-left/proof-cell-y*_p+15.png
Audit: proof/drawn-p15-back-left/audit-p15-back-left.json
Yaw neighbor ahash16 distances at p+15: 22 / 10.
Palette: generated cowl modes (92,27,90)/(102,26,116)/(89,27,89),
measured correction to (90,30,90), after modes (90,30,90) all three,
cowl-alpha-interior 0 semi-transparent px
(proof/drawn-p15-back-left/palette-correction.json).
GATE PASS all three cells + strip + individual proofs
(gate.py, exit 0; cell sharpness lap 1951.5/890.1/2050.0, floor 400;
cowl mode delta [0,0,0]; halo 0 px).
Strip viewed: identity/palette consistent, monotonic yaw turn at
p+15, pitch step subtle per note above.

— Muse Cape
