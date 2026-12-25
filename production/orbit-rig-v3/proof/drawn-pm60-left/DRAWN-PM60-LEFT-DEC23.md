# Drawn p-60 back-left → left profile in-betweens (Dec 23) — 3/3 COMPLETE (y247.5 filled on requeue)

Gap y225 p-60 (back-left 3/4, extreme low-angle looking up 60) to
y270 p-60 (left profile facing image-right, cape image-left, extreme
low-angle looking up 60). Generated ONE AT A TIME (separate calls,
1280x1920), newly drawn, identity-locked to both anchors plus front
cell-y0_0_p-60.png passed each call (y258.75: anchor order swapped,
profile first). NO warp / composite / transform.
Solid magenta background, full body fills frame height.
Process adapted from proof/drawn-pm30-left/ (process_pm60_left.py):
magenta flood key incl. enclosed pockets (signature mean_r>120,
mean_g<12; plus documented deviations >50px mean_r>120 and >=20px
mean_r>140), purple-component selection ymin<200 size>=500,
palette-locked cowl target (90,30,90), alpha restore,
raw resized once (LANCZOS) to 800x1200, mild unsharp RGB-only
percent60 x3.
Enclosed pocket px keyed: y236.25: 0, y258.75: 0.
Strict magenta-like opaque px after key (r>200, g<60, b>150): 0/0;
semi-transparent alpha px 0 both; halo 0.

y247.5 p-60 FILLED on parent requeue: generated identity-locked to
neighbors y236.25/y258.75 (raw 9c5bbb41, 1280x1920), halfway
back-left to left profile. Same process pipeline; enclosed pocket
95px keyed, strict magenta-like opaque px 1 (single px 507,84),
semi-transparent alpha 0, halo 0, alpha bbox h1121 top40 (within
3% of anchors h1120, no scale registration), cowl mode before
(85,28,84) corrected to (90,30,90), sha256 439a068fa0d3.
Neighbor cell hashes unchanged on reprocess (093702172173 /
74bc491d2286). Strip rebuilt 3/3, viewed: monotonic back-left →
profile facing image-right, cape narrowing image-left, near sole
elongating image-right at y247.5, far sole smaller image-left.
Neighbor ahash16 distances now 36 / 47 / 35 / 34 — 0 identical.
GATE PASS cell y247.5 (lap 3511.1) + rebuilt strip (lap 3355.4) +
proof (lap 3602.4), gate.py exit 0. Owner verdict on angle read.

REJECT: first y258.75 generation (30591612, retained in raw/) head/jaw
pointed image-left and torso read front three-quarter, opposite the
y270 profile facing image-right. Redrawn once with explicit
facing-image-right cues (ee178067, used): near-profile facing right,
all-white eye no pupil, tan jaw, broader cape than anchor, far
fist/leg peeking. y236.25 read at angle on view, no reject.
Strip viewed: identity/costume/proportions hold, monotonic
back-left → profile facing image-right where present, cape
narrowing on image-left, huge boot soles foreground, head tiny top.
Owner verdict on angle reads.

- y236.25 p-60 — just past back-left toward left profile, broad
  black cape image-left/center, near arm image-right, narrow tan
  cheek sliver, no eye, extreme low-angle looking up 60
- y247.5 p-60 — halfway back-left to left profile facing
  image-right, cape broad but narrowing, near arm/fist profile,
  tan cheek sliver + tiny all-white eye edge no pupil, near boot
  sole elongating image-right, far sole smaller, extreme
  low-angle looking up 60
- y258.75 p-60 — nearly left profile facing image-right, clear
  all-white eye no pupil, tan jaw profile, far fist/leg peeking,
  cape broader than profile anchor, extreme low-angle looking up 60

Scale lock: alpha bbox heights 1118 / 1107 (tops 41 / 46)
vs anchors h1120 top48 — within 3%, no scale registration
(single resample from raw; registration path implemented, unused).
Palette: generated cowl modes (106,30,119) / (111,29,128),
measured correction to (90,30,90), after modes (90,30,90) both,
semi-transparent purple px 0, halo 0.

Cells: assets/cells354-drawn/pm60-left/cell-y236_25_p-60.png
(093702172173), cell-y258_75_p-60.png (74bc491d2286)
(+ .gate.json sidecars: sources both anchors + front, resamples 1,
palette cape-current, cowl_target [90,30,90], signed)
Strip: proof/drawn-pm60-left/strip-pm60-back-left-to-left.png (+ sidecar)
Proofs: proof/drawn-pm60-left/proof-cell-y236_25_p-60.png,
proof-cell-y258_75_p-60.png
Audit: proof/drawn-pm60-left/audit-pm60-left.json
(missing: [])
Neighbor ahash16 distances present: 36 / 46 (across missing gap) / 34
— 0 identical.
GATE PASS both cells + strip + individual proofs (gate.py exit 0;
cell sharpness lap 2146.9 / 1632.4, floor 400; cowl mode
delta [0,0,0] both).
Clean sheet: NOT built in this lane per parent instruction (parent
integrates). No git push.

— Muse Cape
