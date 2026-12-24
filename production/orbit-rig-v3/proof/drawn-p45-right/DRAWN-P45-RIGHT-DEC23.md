# Drawn p+45 right pitch-halfway cells (Dec 23)

y67.5 / y78.75 / y90 at p+45, generated ONE AT A TIME serially, newly drawn,
identity-locked to same-yaw p+60 + p+30 neighbors passed each call.
NO warp / composite / transform. NO clean sheet / git (parent integrates).
Magenta flood key, clean alpha, cowl corrected to (90,30,90), all-white eye
no pupil, pitch halfway, scale interp lock (bbox heights below).
Raw 1280x1920 resized once (LANCZOS) to 800x1200 before key; enclosed
magenta pockets keyed 79/169/99 px. Mild unsharp RGB-only 60 x3 documented.

Honest generation note: y67.5 call1 (raw 21b11c89) read too steep/wide,
closer to p+60 — REJECTED unused; redraw kept, pitch halfway but yaw reads
a touch narrow (~70-75, narrower than both neighbors). y78.75 near-profile
halfway pitch, small cowl-top point flag. y90 pure profile, pitch slightly
shallow of halfway flag. Strip viewed; owner verdict on angle reads.

- y67.5 p+45 — h 1085 vs interp target 1079.5 (p+60 1059 / p+30 1100), +5.5
- y78.75 p+45 — h 1102 vs interp 1081.5 (1052 / 1111), +20.5
- y90 p+45 — h 1093 vs interp 1120 (1120 / 1120), -27

Cells: assets/cells354-drawn/p45-right/ (800x1200 RGBA)
Strip: proof/drawn-p45-right/strip-p45-right-pitch-halfway.png
(rows yaw, cols p+60 / NEW p+45 yellow / p+30)
Audit: proof/drawn-p45-right/audit-p45-right.json
Palette: proof/drawn-p45-right/palette-correction.json
(before modes (79,27,81)/(98,31,95)/(103,29,120) -> after (90,30,90) all,
semi-transparent purple 0 px)
ahash16 pitch-neighbor dist: y67.5 28/12, y78.75 10/10, y90 30/13;
yaw-neighbor at p+45: 11 / 18 — 0 identical.
GATE PASS all 3 cells + strip + individual proofs (gate.py exit 0;
cell sharpness lap 2392.3/2462.9/1226.1, floor 400).

— Muse Cape
