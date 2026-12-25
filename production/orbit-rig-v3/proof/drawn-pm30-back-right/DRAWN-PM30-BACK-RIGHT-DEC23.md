# Drawn p-30 low-angle right profile → back-right in-betweens (Dec 23)

Gap y90 p-30 (right side profile, low angle) to y135 p-30
(back-right 3/4, low angle). Generated ONE AT A TIME, newly drawn,
identity-locked to both anchors cell-y90_0_p-30 + cell-y135_0_p-30,
viewed after each generation. Purple cowl, tan jaw, white eyes no
pupils, white suit, black cape, solid magenta background.
NO warp / composite / transform.
Process adapted from proof/drawn-p0-back-right exactly: magenta flood
key, enclosed magenta pockets keyed (y101.25: 15 px, y112.5: 0 px,
y123.75: 0 px), despill, measured palette correction to cowl
target (90,30,90), alpha restored 255 on cowl/emblem, mild unsharp
RGB-only radius2 percent60 x3. Raw 1280x1920 resized once (LANCZOS)
to 800x1200. Script: proof/drawn-pm30-back-right/process_pm30_back_right.py.
Scale lock: alpha bbox heights 1108 / 1109 / 1107 vs anchor h1120
(deviation 1.07% / 0.98% / 1.16%) — all within 3%, NO registration
(register only if deviation >3%).

Generation reads (no rejects needed): y101.25 (a355f98f) just past
profile, cape wider, far-leg sliver; y112.5 (cc835141) halfway,
cheek/eye sliver at cowl edge, cape beginning to cover back, both
legs visible; y123.75 (dddc0089) nearly back-right, tiny cheek
sliver, cape covering most of back, both legs/boots visible, not a
near-duplicate of the y135 anchor. Monotonic turn, no angle
quantization flag.

- y101.25 p-30 — just past side profile toward back-right, narrow
  profile face with all-white eye, cape wider, far-leg sliver, low angle
- y112.5 p-30 — halfway side-to-back-right, cheek/eye sliver at
  cowl edge, cape beginning to cover back, both legs visible, low angle
- y123.75 p-30 — nearly back-right 3/4, tiny cheek sliver at cowl
  edge, cape covering most of back, both legs/boots visible, low angle

Presentation this lane per parent direction: separate strip between
anchors + individual proofs. NO sheet / git.

Cells: assets/cells354-drawn/pm30-back-right/ (800x1200 RGBA)
Strip: proof/drawn-pm30-back-right/strip-pm30-right-to-back-right.png
Individual proofs: proof/drawn-pm30-back-right/proof-cell-y*_p-30.png
Audit: proof/drawn-pm30-back-right/audit-pm30-back-right.json
Neighbor ahash16 distances: 8 / 37 / 28 / 18 — 0 identical.
Palette: generated cowl modes (102,36,122)/(107,41,122)/(101,38,121),
measured correction to (90,30,90), after modes (90,30,90) all three,
cowl-alpha-interior 0 semi-transparent px
(proof/drawn-pm30-back-right/palette-correction.json).
GATE PASS all three cells + strip + individual proofs
(gate.py, exit 0; cell sharpness lap 1289.9/1273.6/1184.1, floor 400).
Strip viewed: monotonic turn y90→y135, no identity/palette drift,
no near-duplicates shipped.

— Muse Cape
