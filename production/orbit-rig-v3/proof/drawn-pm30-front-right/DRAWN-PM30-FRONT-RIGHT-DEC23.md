# Drawn p-30 low-angle front → front-right in-betweens (Dec 23)

Gap y0 p-30 (front, camera below looking up 30°) to y45 p-30 (front-right 3/4, low-angle).
Generated ONE AT A TIME, newly drawn, identity-locked to both anchors
passed each call (1280x1920, magenta bg). NO warp/composite/transform.
Purple cowl, tan jaw, all-white eyes no pupils, white suit + purple
diamond emblem, black cape. Magenta flood key, clean alpha,
palette-locked cowl target (90,30,90). Raw resized once (LANCZOS,
declared in gate sidecars) to 800x1200 before key. Enclosed magenta
pockets keyed (y11.25: 3 px, y22.5: 0 px, y33.75: 0 px).

Honest generation note: 5 calls. Call 1 prompted y11.25 read
~y22.5–33.75, strip-checked and assigned y22.5 (far arm/eye larger
than call 3). Call 2 prompted near-front y11.25 REJECTED — pitch
drift, boot soles visible, oversized, pitch too extreme vs anchors.
Call 3 prompted y22.5 read more turned than call 1 on strip (far arm
smaller, far eye tiny), assigned y33.75. Call 4 prompted dead-front
slight turn read ~y40, REJECTED quantized near y45 anchor. Call 5
explicit-symmetry near-front read y11.25, assigned y11.25. Rejects
retained in raw/. Strip monotonic, likeness holds, near arm
viewer-right throughout consistent with y45 anchor, no side-flip.
FLAG angle quantization at ends: neighbor ahash16 distances
1 / 26 / 18 / 1 — y11.25 silhouette close to y0 anchor, y33.75 close
to y45 anchor, large middle steps. 0 identical. Owner verdict.

Scale lock: alpha bbox heights y11.25 1110, y22.5 1105, y33.75 1116
vs anchor 1120. y22.5 measured 1165 (+4.0%, >3%) so scale-registered
as a single resample from raw (uniform 0.9485, target h1105 top52);
others within 3%, no registration.

- y11.25 p-30 — nearly front, slight turn, both eyes near-equal, low-angle
- y22.5 p-30 — eighth-turn halfway front to front-right, far eye smaller, low-angle
- y33.75 p-30 — nearly front-right 3/4, far eye small, low-angle

Cells: assets/cells354-drawn/pm30-front-right/ (800x1200 RGBA)
Strip: proof/drawn-pm30-front-right/strip-pm30-front-to-front-right.png
Individual proofs: proof/drawn-pm30-front-right/proof-cell-y*_p-30.png
Audit: proof/drawn-pm30-front-right/audit-pm30-front-right.json
Palette: generated cowl modes (108,35,119)/(74,28,89)/(110,39,122),
measured correction to (90,30,90), after modes
(90,30,90)/(90,30,90)/(90,31,90), 0 semi-transparent purple px
(process_pm30_front_right.py).
Mild unsharp RGB-only percent 60 x3 documented, same as prior batches.
GATE PASS all three cells + strip + individual proofs (gate.py exit 0;
cell sharpness lap 2390.4/3237.2/2341.4, floor 400).
NO clean sheet/manifest/git — parent integrates.

— Muse Cape
