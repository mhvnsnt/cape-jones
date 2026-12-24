# Drawn p-60 extreme-low-angle right profile → back-right in-betweens (Dec 23) — COMPLETE 3/3

Gap y90 p-60 (right side profile, extreme low angle) to y135 p-60
(back-right 3/4, extreme low angle). Generated ONE AT A TIME, newly
drawn, identity-locked to both anchors cell-y90_0_p-60 +
cell-y135_0_p-60 plus drawn neighbor y112.5, viewed after each
generation. Purple cowl, tan jaw, white eyes no pupils, white suit,
black cape, solid magenta background. NO warp / composite / transform.

STATUS: COMPLETE 3/3, GATE PASS. y112.5 landed prior lane (untouched,
sha256 0d1d5cd3…); y101.25 (a2de02b9) and y123.75 (3d72a005) generated
this lane after prior-lane service_overloaded, no substitutes.

Process adapted from proof/drawn-pm30-back-right: magenta flood key,
enclosed magenta pockets keyed (y101.25: 3 px, y112.5: 881 px,
y123.75: 1 px), despill, measured palette correction to cowl target
(90,30,90) with 0.25 shading retention, alpha restored 255 on
cowl/emblem, mild unsharp RGB-only radius2 percent60 x3. Raw
1280x1920 resized once (LANCZOS) to 800x1200. Script:
proof/drawn-pm60-back-right/process_pm60_back_right.py.
Scale lock: alpha bbox heights y101.25 h1117 (deviation 0.27%),
y112.5 h1141 (1.88%), y123.75 h1130 (0.89%) vs anchor h1120 — all
within 3%, NO registration (register only if deviation >3%).

Generation read: y101.25 mostly right profile beginning to turn away,
tan jaw/white-eye sliver, cape about one-third of back, near sole
huge, far toe just peeking. y112.5 halfway, tiny cheek sliver, cape
about half the back, both soles. y123.75 mostly back-right, no skin
visible, cape about two-thirds of back, arm sliver at cape edge, both
enormous soles clear. Viewed raws, proofs, and full strip: clean key,
no magenta fringe, monotonic between anchors, no rejects.

- y101.25 p-60 — mostly profile turning away, jaw/eye sliver, cape
  ~1/3 back, far toe peeking, extreme low angle
- y112.5 p-60 — halfway side-to-back-right, tiny cheek sliver at
  cowl edge, cape about half the back, both boot soles, extreme
  low angle
- y123.75 p-60 — mostly back-right, no skin, cape ~2/3 back, arm
  sliver, both boot soles clear, extreme low angle

Presentation this lane per parent direction: separate strip between
anchors + individual proofs. NO sheet / git. Partial strip superseded
and removed.

Cells: assets/cells354-drawn/pm60-back-right/ (800x1200 RGBA, 3/3)
Strip: proof/drawn-pm60-back-right/strip-pm60-right-to-back-right.png
Individual proofs: proof/drawn-pm60-back-right/proof-cell-y*_p-60.png
Audit: proof/drawn-pm60-back-right/audit-pm60-back-right.json
ahash16 neighbor distances 23/57/27/31 — 0 identical.
Palette: after modes y101.25 (90,30,89) delta [0,0,1], y112.5
(83,29,82) delta [7,1,8], y123.75 (90,30,90) delta [0,0,0] vs target
(90,30,90); cowl-alpha-interior 0 semi-transparent px all cells
(proof/drawn-pm60-back-right/palette-correction.json).
GATE PASS all 3 cells + strip + 3 individual proofs (gate.py, exit 0;
cell sharpness lap 2384.2/1476.5/2395.1, floor 400; halo 0).

— Muse Cape
