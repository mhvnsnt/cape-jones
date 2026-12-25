# Drawn p-15 slight-low-angle back-right y101.25 / y112.5 / y123.75 (Dec 23)

Generated ONE AT A TIME, newly drawn, identity-locked to same-yaw
p0 + p-30 anchors passed each call, viewed after each.
NO warp / composite / transform. Magenta flood key, clean alpha,
palette-locked cowl target (90,30,90), all-white eye no pupils.
Raw 1280x1920 resized once (LANCZOS) to 800x1200.
Enclosed magenta pockets keyed 212 / 148 / 14 px.
Process: proof/drawn-pm15-back-right/process_pm15_back_right.py
(adapted pm30-back-right; despill, measured palette correction,
alpha restore, unsharp RGB-only percent60 x3).

FLAG anchor mirror: p0 anchors cape image-LEFT / arm image-RIGHT,
p-30 anchors cape image-RIGHT / arm image-LEFT (matching p-60/p-75
rows). Kept p-30 orientation for negative-pitch continuity, so
p0 -> p-15 flips side in the strip, p-15 -> p-30 does not.
Owner verdict on which side the negative rows should carry.

Takes: y101.25 429e5db0 kept; y112.5 edc31e18 kept; y123.75
329846c3 REJECTED (ahash16 vs p-30 = 0, head too small, raw/rejected/),
redraw 01379a28 kept (larger head) — ahash16 vs p-30 still 0
(silhouette identical at 16x16; file/sha distinct, head visibly
larger, cape/arm detail differs in strip). FLAG pitch quantization:
p-15 reads closer to p-30 than midpoint at y101.25/y123.75
(ahash16 vs p-30 = 8 / 33 / 0; vs mirrored p0 = 55 / 49 / 61);
y112.5 reads true slight-low. Yaw neighbors p-15: 10 / 43.
Owner verdict before counting y123.75 clean unique.

Scale lock: alpha bbox h 1130 / 1103 / 1118 vs same-yaw anchor avg
h 1108 / 1106 / 1110 (deviation 1.99% / 0.27% / 0.72%, all <3%,
no registration). Bbox w 491 / 465 / 578.

- y101.25 p-15 — just past side profile toward back-right, narrow
  profile face/all-white eye, cape wider image-right, far-leg
  sliver, slight low angle
- y112.5 p-15 — halfway side-to-back-right, cheek/eye sliver at
  cowl edge, cape beginning to cover back, both legs, slight low
- y123.75 p-15 — nearly back-right three-quarter, tiny cheek
  sliver, cape covering most of back, both legs/boots, slight low

Cells: assets/cells354-drawn/pm15-back-right/ (800x1200 RGBA)
Strip: proof/drawn-pm15-back-right/strip-pm15-back-right-pitch.png
(rows=yaw, cols=p0 anchor / p-15 NEW yellow / p-30 anchor)
Individual proofs: proof/drawn-pm15-back-right/proof-cell-*.png
Audit: proof/drawn-pm15-back-right/audit-pm15-back-right.json
Palette: before modes (91,34,87)/(91,29,89)/(91,32,88), after
(90,30,90) all three, semi-transparent purple 0 px
(palette-correction.json).
GATE PASS all 3 cells + strip + 3 proofs (gate.py exit 0; cell
sharpness lap 3000.5 / 3525.5 / 2449.7, floor 400; cowl delta
[0,0,0]; halo 0).
NO clean sheet/manifest, NO git (parent integrates).

— Muse Cape
