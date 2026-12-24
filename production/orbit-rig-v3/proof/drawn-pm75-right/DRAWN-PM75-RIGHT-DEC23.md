# Drawn p-75 front-right → right in-betweens (Dec 23)

Gap y45 p-75 (front-right 3/4, extreme worm's-eye looking up 75) to
y90 p-75 (right side profile facing image-left, extreme worm's-eye).
Generated ONE AT A TIME, newly drawn, identity-locked to both anchors
passed each call. NO warp / composite / transform of anchors.
Magenta flood key, clean alpha, palette-locked PALETTE-LOCK-DEC22
(cowl target (90,30,90)). All-white eyes, no pupils.
Raw 1280x1920, resized once (LANCZOS, declared in gate sidecars) to
800x1200 before key. Enclosed bright-magenta pockets keyed:
50 / 56 / 149 px.
Scale lock interpolated between anchors (y45 h=908 top=226 w=760;
y90 h=1009 top=129 w=449): targets h933/959/984, band ±35.
Heights after: 933 / 971 / 992 (monotonic 908→933→971→992→1009),
tops 202 / 145 / 134. y56.25 was h=889 (-4.72% vs target, below
band) — uniform registration scale 1.0495 to h933/top202, documented
in palette-correction.json; y67.5/y78.75 inside band, unregistered.
FLAG: alpha widths 760 anchor / 784 / 657 / 608 / 449 anchor —
y56.25 wider than y45 anchor (boot/cape span + registration upscale);
width narrowing monotonic from y56.25 on. Top step y56.25→y67.5
(202→145) larger than other top steps.
Scripts adapted from proof/drawn-pm60-right/ into
proof/drawn-pm75-right/ (process_pm75_right.py, build_proofs.py).
Palette mode is measured on the eroded cowl interior: despill-capped
edge px (60,0,60) otherwise dominate the component mode and mis-shift
an already-correct cowl (first gate run FAILed palette on
y56.25/y78.75 for exactly this; fixed in script, rerun from raw).

Honest generation note: 4 generations, 1 reject. First y67.5 read too
close to profile (chest sliver, boots already stacked) and would have
crushed the y78.75 step — archived raw/rejected/, regenerated halfway.
y56.25 prompted/read just past 3/4 (both eyes/arms/legs, huge soles
side by side); y67.5 halfway (chest compressed, far eye/arm slivers,
soles overlapping not stacked); y78.75 nearly profile (one eye,
chest/belt sliver, far fist/knee peeking, soles stacking, not a pure
profile / not a y90 near-copy). Strip viewed: monotonic turn —
torso narrows, far arm shrinks to a peek, soles side-by-side →
overlapping → stacking → stacked profile, cape mass grows.
Neighbor ahash16 distances 23 / 36 / 26 / 28 — 0 identical.
FLAG: ahash distance from y45 anchor 23→49→61→55 (y90 anchor dips
below y78.75; ahash artifact, strip read is monotonic).
Owner verdict on angle reads.

- y56.25 p-75 — just past 3/4 toward side, both eyes, both arms/legs, huge boot soles, extreme worm's-eye looking up 75
- y67.5 p-75 — halfway 3/4-to-side, chest compressed, far eye/arm slivers, soles overlapping not stacked, extreme worm's-eye looking up 75
- y78.75 p-75 — nearly side profile, one eye, chest/belt sliver, far fist/knee peeking, soles stacking, extreme worm's-eye looking up 75

Cells: assets/cells354-drawn/pm75-right/ (800x1200 RGBA)
Strip: proof/drawn-pm75-right/strip-pm75-front-right-to-right.png
Individual proofs: proof/drawn-pm75-right/proof-cell-y*_p-75.png
Audit: proof/drawn-pm75-right/audit-pm75-right.json
Palette: generated cowl modes (93,30,92)/(93,33,99)/(101,31,98),
measured correction to (90,30,90), after modes (90,30,90) all three,
delta [0,0,0] (proof/drawn-pm75-right/process_pm75_right.py).
Mild unsharp finishing RGB-only percent 60 x3 documented, same as
prior batches.
GATE PASS all three cells + strip + individual proofs (gate.py exit 0;
cell sharpness lap 2723.3/3836.7/2140.8, floor 400;
cowl-alpha-interior semi-transparent purple 1351/0/0 px, limit 5000).
NO clean sheet/manifest/push — parent integrates.

— Muse Cape
