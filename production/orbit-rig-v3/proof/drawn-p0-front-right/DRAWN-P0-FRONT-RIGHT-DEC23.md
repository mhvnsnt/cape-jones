# Drawn p+0 eye-level front → front-right in-betweens (Dec 23)

Gap y0 p+0 (front, eye-level) to y45 p+0 (front-right 3/4, eye-level).
Generated ONE AT A TIME, newly drawn, identity-locked to both anchors
passed each call (1280x1920, magenta bg). NO warp/composite/transform.
Magenta flood key, clean alpha, palette-locked cowl target (90,30,90),
all-white eyes, no pupils. Raw resized once (LANCZOS, declared in gate
sidecars) to 800x1200 before key. Enclosed magenta pockets keyed
(y11.25: 5 px, y22.5: 0 px, y33.75: 16 px).

Honest generation note: call 1 prompted y11.25 read ~y33.75, assigned
y33.75; call 2 prompted near-front y11.25 read y22.5, assigned y22.5;
call 3 prompted dead-front slight turn read y11.25, assigned y11.25.
Strip monotonic, likeness holds, large arm viewer-left throughout,
consistent with y45 anchor. Near-dup redraw: 4th call prompted a
clearer y11 turn, read ~y22+ and was REJECTED (would collide y22.5);
prior interrupted-lane raws in raw/ quantize the same way.
FLAG angle quantization at ends: neighbor ahash16 distances
2 / 13 / 21 / 3 — y11.25 close to y0 anchor, y33.75 close to y45
anchor, large middle steps. 0 identical. Owner verdict.

Scale lock: alpha bbox heights y11.25 1100, y22.5 1108, y33.75 1118
vs anchor 1120 (-1.8%/-1.1%/-0.2%, within 3% — no scale registration).

- y11.25 p+0 — slightly turned right, nearly front, both eyes equal, eye-level
- y22.5 p+0 — eighth-turn halfway front to front-right, far eye smaller, eye-level
- y33.75 p+0 — nearly front-right 3/4, far eye small, eye-level

Cells: assets/cells354-drawn/p0-front-right/ (800x1200 RGBA)
Strip: proof/drawn-p0-front-right/strip-p0-front-to-front-right.png
Individual proofs: proof/drawn-p0-front-right/proof-cell-y*_p+0.png
Audit: proof/drawn-p0-front-right/audit-p0-front-right.json
Palette: generated cowl modes (96,30,114)/(98,35,115)/(101,33,117),
measured correction to (90,30,90), after modes (90,30,90) all three,
0 semi-transparent purple px (process_p0_front_right.py).
Mild unsharp RGB-only percent 60 x3 documented, same as prior batches.
GATE PASS all three cells + strip + individual proofs (gate.py exit 0;
cell sharpness lap 3659.2/2776.3/3704.0, floor 400).
NO clean sheet/manifest/git — parent integrates.

— Muse Cape
