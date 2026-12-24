# Drawn p-15 back y135 / y146.25 / y157.5 (Dec 23)

Generated ONE AT A TIME serially (3 separate sequential generations,
viewed after each, no rejects), newly drawn, identity-locked to
same-yaw p0/p-30 anchors passed each call (y135: spherical anchors,
no drawn p0/p-30 at that yaw; y146.25/y157.5: drawn p0-back /
pm30-back cells). NO warp / composite / transform.
Magenta flood key, clean alpha, palette-locked PALETTE-LOCK-DEC22,
cowl target (90,30,90). Raw 1280x1920 resized once (LANCZOS) to
800x1200. Enclosed magenta pockets keyed 0 / 11 / 10 px.

Scale lock (alpha bbox h vs mean of same-yaw p0/p-30, register
only if deviation >3% — none registered):
y135 h1112 vs 1120 (-0.71%), y146.25 h1118 vs 1110 (+0.72%),
y157.5 h1109 vs 1107.5 (+0.14%).

Strip viewed: NEW cells read slight-low-angle between eye-level p0
and low p-30 (head shrinking, cape flaring image-right, boots
enlarging down each row), yaw monotonic back-right diagonal ->
mostly back -> nearly straight back. Honest flag: p0 anchors are
MIRRORED vs p-30 (near arm image-right / cape image-left vs near
arm image-left / cape image-right, same as pm15-back-right);
NEW cells follow p-30 orientation for negative-pitch continuity,
so p0->p-15 flips side while p-15->p-30 does not, and p-15-vs-p0
ahash distances run large. Owner verdict.

- y135 p-15 — back-right diagonal, near arm prominent image-left,
  cape flaring image-right diagonal hem, tiny cheek sliver, slight
  low angle
- y146.25 p-15 — mostly back, slight diagonal, near arm image-left,
  cape wide flaring image-right, far-arm sliver right, slight low
- y157.5 p-15 — nearly straight back, near arm image-left, cape
  covering back flaring image-right, far-arm sliver right, slight low

Cells: assets/cells354-drawn/pm15-back/ (800x1200 RGBA)
Strip: proof/drawn-pm15-back/strip-pm15-back-pitch.png
(per yaw: p0 | p-15 NEW yellow | p-30)
Individual proofs: proof/drawn-pm15-back/proof-cell-y*_p-15.png
Audit: proof/drawn-pm15-back/audit-pm15-back.json
Palette: before modes (102,31,116)/(92,25,87)/(91,25,91),
after (90,30,90) all three, semi-transparent purple 0 px
(proof/drawn-pm15-back/process_pm15_back.py,
palette-correction.json). Mild unsharp RGB-only percent 60 x3.
ahash16 pitch-neighbor distances (p-15 vs p0 / p-15 vs p-30):
y135 67/29, y146.25 56/30, y157.5 45/11 — 0 identical.
p-15 yaw-neighbor distances: 24 / 29.
GATE PASS all 3 cells + strip + 3 proofs (gate.py exit 0,
--lane drawn-pm15-back; cell sharpness lap 1479.8/1896.8/1643.6,
floor 400).
NO clean sheet/manifest, NO git (parent integrates).

— Muse Cape
