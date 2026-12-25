# Drawn p+60 left profile → front-left in-betweens (Dec 23)

Gap y270 p+60 (left profile high-angle) to y315 p+60 (front-left 3/4
high-angle). Generated ONE AT A TIME (3 separate sequential generations),
newly drawn, identity-locked to both anchors passed each call.
NO warp / composite / transform of anchors.
Magenta flood key, clean alpha, palette-locked PALETTE-LOCK-DEC22
(cowl target (90,30,90) as prior batches).
Raw generations were 1280x1920, resized once (LANCZOS, one resample declared
in gate sidecars) to 800x1200 before key.
Pocket-key fix vs p60-back template: enclosed pockets keyed on magenta-bg
signature (mean r>120, mean g<12) instead of mean r>140 alone — the
dark-magenta bg (135,0,118) leg-gap pocket in y303.75 (4,230 px) was missed
by the old threshold and showed as a purple patch; cowl purple (g~30) is
not keyed. Enclosed pocket px keyed: y281.25 0, y292.5 0, y303.75 4,230.

Honest generation note: each call was prompted at its assigned angle and read
at that angle; no redraw, no overshoot reassignment. Strip reads monotonic
left profile → front-left 3/4. Owner verdict on angle reads.
Flag: y281.25 is close to the y270 anchor (neighbor ahash16 distance 7) —
near-profile step, small silhouette change, larger step to y292.5.

- y281.25 p+60 — near left profile, just beginning to turn toward viewer,
  one all-white eye, emblem sliver, near arm dominant, high angle
- y292.5 p+60 — halfway profile to front-left 3/4, one eye, far arm
  emerging smaller on the left, foreshortened emblem, high angle
- y303.75 p+60 — nearly front-left 3/4, both eyes with far eye narrow,
  near arm dominant, high angle

Cells: assets/cells354-drawn/p60-front-left/ (800x1200 RGBA)
Strip: proof/drawn-p60-front-left/strip-p60-left-to-front-left.png
Individual proofs: proof/drawn-p60-front-left/proof-cell-*.png
Audit: proof/drawn-p60-front-left/audit-p60-front-left.json
Neighbor ahash16 distances: 7 / 27 / 24 / 33 — 0 identical.
Palette: generated cowl modes (107,26,119)/(105,29,118)/(103,29,120),
measured correction to (90,30,90), after modes (89,30,90)/(90,30,90)/(90,30,90),
cowl-alpha-interior 0 semi-transparent px
(proof/drawn-p60-front-left/process_p60_front_left.py,
palette-correction.json).
Mild unsharp finishing RGB-only percent 60 x3 documented, same as prior batches.
GATE PASS all three cells + strip + individual proofs
(gate.py, exit 0; cell sharpness lap 761.8/2839.4/2770.1, floor 400).
Clean sheet / manifest / git push left to parent integration.

— Muse Cape
