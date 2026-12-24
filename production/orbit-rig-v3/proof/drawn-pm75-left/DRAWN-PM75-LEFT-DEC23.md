# Drawn p-75 back-left → left profile in-betweens (Dec 23) — 3/3 COMPLETE

Gap y225 p-75 (back-left 3/4, extreme worm's-eye looking up 75) to
y270 p-75 (left profile facing image-left, cape image-right, extreme
worm's-eye looking up 75 — mirror of p-60 left). Generated ONE AT A
TIME (3 separate sequential calls, 1280x1920), newly drawn,
identity-locked to both anchors cell-y225_0_p-75 + cell-y270_0_p-75
(assets/cells354-spherical/cells/) each call; y258.75 anchor order
swapped, profile first. NO warp / composite / transform. 3 used,
0 rejects, all read at assigned angle on view.
Solid magenta background, full body fills ~84% frame height.

ANCHOR FLAG: y225 anchor reads near-symmetric straight-back (same
flaw flagged in drawn-pm75-back), so the first strip step gains turn;
fills are drawn to true decreasing angle to y270 and are monotonic
among themselves. Owner verdict on angle reads.

Process adapted from proof/drawn-pm60-left/ ->
proof/drawn-pm75-left/process_pm75_left.py + build_proofs.py:
magenta flood key incl. enclosed pockets (signature mean_r>120,
mean_g<12; plus documented deviations >50px mean_r>120 and >=20px
mean_r>140), p-75 adaptations from drawn-pm75-back (gate-driven):
despill cap g+30 dilation-3, unsharp RGB-only percent60 x3 BEFORE
palette correction (first pass unsharp-after shifted cowl mode to
(106,43,117)/(105,43,104), would FAIL palette; rerun from raw),
cowl component bounded rows<220/tops<190, palette-locked cowl target
(90,30,90), alpha restore, non-cowl purple spill neutralized
(1263/1820/652 px), raw resized once (LANCZOS) to 800x1200.
Enclosed pocket px keyed: 21 / 0 / 0. Strict magenta-like opaque px
after key (r>200, g<60, b>150): 0/0/0; semi-transparent alpha px 0
all; halo 0.

- y236.25 p-75 — just past back-left toward left profile facing
  image-left, broad black cape center/image-right, near arm
  image-left, narrow tan cheek sliver + tiny all-white eye edge no
  pupil, near sole elongating image-left, extreme worm's-eye up 75
- y247.5 p-75 — halfway back-left to left profile facing image-left,
  cape narrowing image-right, near arm/fist + torso side image-left,
  tan cheek sliver + small all-white eye no pupil, near boot sole
  elongating image-left, far sole smaller image-right, up 75
- y258.75 p-75 — nearly left profile facing image-left, clear
  all-white eye no pupil, tan jaw profile, far fist peeking, cape
  broader than profile anchor image-right, huge near boot sole, far
  sole stacking below, extreme worm's-eye up 75

Scale lock: alpha bbox heights 1001 / 1006 / 995 (tops 132/132/128)
vs anchors h1008/h1009 top129 — within 1.3%, no scale registration
(single resample from raw; registration path implemented, unused).
Widths 656 / 660 / 719 vs anchors 693 / 589 — FLAG: y258.75 wider
than both anchors (cape flare broader than profile anchor + huge
near sole span); height/top scale consistent.
Palette: generated cowl modes (93,26,114) / (92,27,90) / (89,26,93),
measured correction to (90,30,90), after modes (90,30,90) all three,
delta [0,0,0], semi-transparent purple px 0, halo 0.

Cells: assets/cells354-drawn/pm75-left/cell-y236_25_p-75.png
(74d346c95d8b), cell-y247_5_p-75.png (32f906991b5b),
cell-y258_75_p-75.png (2b561e343f2f)
(+ .gate.json sidecars: sources both anchors, resamples 1,
palette cape-current, cowl_target [90,30,90], signed)
Strip: proof/drawn-pm75-left/strip-pm75-back-left-to-left.png
(+ sidecar), viewed: monotonic back-left → profile facing
image-left, cape narrowing/shifting image-right, near arm/torso
emerging image-left, soles side-by-side → elongating → stacking,
identity/costume/proportions hold, no magenta fringe.
Proofs: proof/drawn-pm75-left/proof-cell-y*_p-75.png
Audit: proof/drawn-pm75-left/audit-pm75-left.json (missing: [])
Neighbor ahash16 distances 35 / 41 / 39 / 33 — 0 identical.
GATE PASS all 3 cells + strip + individual proofs (gate.py exit 0;
cell sharpness lap 1563.5 / 1860.9 / 3287.0, floor 400; strip lap
3301.0; cowl mode delta [0,0,0] all).
Clean sheet: NOT built in this lane per parent instruction (parent
integrates). No git push.

— Muse Cape
