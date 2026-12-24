# Drawn p+0 front-right → right in-betweens (Dec 23)

Gap y45 p+0 (front-right 3/4, eye-level) to y90 p+0 (right side profile,
eye-level). Generated ONE AT A TIME, newly drawn, identity-locked to both
anchors passed each call. NO warp / composite / transform of anchors.
Magenta flood key, clean alpha, palette-locked PALETTE-LOCK-DEC22
(cowl target (90,30,90)). All-white eyes, no pupils.
Raw 1280x1920, resized once (LANCZOS, declared in gate sidecars) to
800x1200 before key. Enclosed bright-magenta pockets keyed
(y56.25: 30 px, y67.5: 36 px, y78.75: 35 px).
Scale lock vs anchors (both alpha bbox h=1120, top=48): height deviation
y56.25 -1.7%, y67.5 -0.36%, y78.75 -0.8% — all within 3%, no registration
applied (recorded in palette-correction.json).

Honest generation note: call 1 prompted y56.25 overshot (far-eye tiny
sliver, narrow torso), assigned y67.5; call 2 prompted/read y56.25
(far eye small but visible, broad chest); call 3 y78.75 REJECTED as
near-duplicate of y90 anchor (ahash16 dist 0, raw 2565fe3d unused in
raw/) and redrawn with far fist/knee peeking + emblem wedge, read
y78.75. Two pre-existing raw gens in raw/ (6085f061, 74a6eed3, earlier
lane) unused. Strip monotonic narrowing (alpha widths 438 anchor /
411 / 320 / 302 / 278 anchor). Neighbor ahash16 distances 10 / 24 / 5 / 8
— 0 identical. Owner verdict on angle reads.

- y56.25 p+0 — just past 3/4 toward side, far eye small but visible, eye-level
- y67.5 p+0 — halfway 3/4-to-side, narrower torso, far eye tiny sliver, emblem foreshortened, eye-level
- y78.75 p+0 — nearly side profile, one eye, emblem wedge, far fist/knee peeking, eye-level

Cells: assets/cells354-drawn/p0-right/ (800x1200 RGBA)
Strip: proof/drawn-p0-right/strip-p0-front-right-to-right.png
Individual proofs: proof/drawn-p0-right/proof-cell-y*_p+0.png
Audit: proof/drawn-p0-right/audit-p0-right.json
Palette: generated cowl modes (106,30,119)/(104,31,119)/(104,30,121),
measured correction to (90,30,90), after modes (90,30,90) all three,
cowl-alpha-interior 0 semi-transparent px
(proof/drawn-p0-right/process_p0_right.py).
Mild unsharp finishing RGB-only percent 60 x3 documented, same as prior batches.
GATE PASS all three cells + strip + individual proofs (gate.py exit 0;
cell sharpness lap 2627.2/2202.4/2065.0, floor 400).
NO clean sheet/manifest/push — parent integrates.

— Muse Cape
