# Drawn p+0 eye-level right profile → back-right in-betweens (Dec 23)

Gap y90 p+0 (right side profile, eye-level) to y135 p+0
(back-right 3/4, eye-level). Generated ONE AT A TIME, newly drawn,
identity-locked to both anchors cell-y90_0_p+0 + cell-y135_0_p+0.
Purple cowl, tan jaw, white eyes no pupils, white suit + emblem,
black cape, solid magenta background. NO warp / composite / transform.
Process adapted from proof/drawn-p30-back-right: magenta flood key,
enclosed magenta pockets keyed (y101.25: 643 px, y112.5: 1,358 px,
y123.75: 5,166 px), despill, measured palette correction to cowl
target (90,30,90), alpha restored 255 on cowl/emblem, mild unsharp
RGB-only radius2 percent60 x3. Raw 1280x1920 resized once (LANCZOS)
to 800x1200. Script: proof/drawn-p0-back-right/process_p0_back_right.py.
Scale lock: alpha bbox heights 1108 / 1103 / 1112 vs anchor h1120
(deviation 1.07% / 1.52% / 0.71%) — all within 3%, NO registration
(register only if deviation >3%).

Honest generation note: 3 sequential generations in raw/ assigned by
read angle — call1 (99a9182b) read y101.25; call3 (1cbbe338) read
intermediate profile-leaning, assigned y112.5. y123.75 call2
(69771ad4) REJECTED as near-duplicate of the y135 anchor (ahash16
neighbor distance 2, face hidden); redraw a (ab82e289,
raw-redraw12375/) REJECTED undershot ~y112–118 (chest visible, cape
narrow); redraw b (3a9835c8, raw-redraw12375b/, swapped anchor order)
read y123.75 and was used. Rejects retained, not shipped.
FLAG — angle quantization: y101.25/y112.5 stay profile-leaning, so
y112.5 → y123.75 is the largest step (neighbor distances below).
Owner verdict on angle reads / whether y112.5 needs a redraw.

- y101.25 p+0 — just past side profile toward back-right, narrow
  profile face with all-white eye, cape wider on the left, eye-level
- y112.5 p+0 — halfway side-to-back-right but profile-leaning,
  cheek/eye sliver at cowl edge, cape wider not yet covering back,
  far arm sliver, eye-level
- y123.75 p+0 — nearly back-right 3/4, tiny cheek/eye sliver at cowl
  edge, cape covering most of back, both legs visible, eye-level

Presentation this lane per parent direction: separate strip between
anchors + individual proofs. NO sheet / git.

Cells: assets/cells354-drawn/p0-back-right/ (800x1200 RGBA)
Strip: proof/drawn-p0-back-right/strip-p0-right-to-back-right.png
Individual proofs: proof/drawn-p0-back-right/proof-cell-y*_p+0.png
Audit: proof/drawn-p0-back-right/audit-p0-back-right.json
Neighbor ahash16 distances: 10 / 10 / 35 / 15 — 0 identical.
Palette: generated cowl modes (106,30,121)/(103,29,120)/(102,30,118),
measured correction to (90,30,90), after modes (90,30,90) all three,
cowl-alpha-interior 0 semi-transparent px
(proof/drawn-p0-back-right/palette-correction.json).
GATE PASS all three cells + strip + individual proofs
(gate.py, exit 0; cell sharpness lap 1860.0/2065.6/1906.6, floor 400).
Strip viewed: monotonic turn y90→y135, no identity/palette drift,
no near-duplicates shipped.

— Muse Cape
