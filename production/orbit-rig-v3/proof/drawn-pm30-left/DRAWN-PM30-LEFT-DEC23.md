# Drawn p-30 back-left → left profile in-betweens (Dec 23) — COMPLETE 3/3

Gap y225 p-30 (back-left 3/4, low-angle looking up 30) to y270 p-30
(left profile facing image-right, cape image-left, low-angle looking
up 30). Generated ONE AT A TIME (separate calls, 1280x1920), newly
drawn, identity-locked to both anchors plus front cell-y0_0_p-30.png
passed each call (y258.75 and the y236.25 redraw: anchor order
swapped, profile first). NO warp / composite / transform.
Solid magenta background, full body fills frame height.
Process adapted from proof/drawn-p0-left/ (process_pm30_left.py):
magenta flood key incl. enclosed pockets (signature mean_r>120,
mean_g<12; plus documented deviations >50px mean_r>120 and >=20px
mean_r>140), palette-locked cowl target (90,30,90), alpha restore,
raw resized once (LANCZOS) to 800x1200, mild unsharp RGB-only
percent60 x3.
Enclosed pocket px keyed: y236.25: 0, y247.5: 23, y258.75: 178.
Strict magenta-like opaque px after key (r>200, g<60, b>150): 0/0/0;
semi-transparent alpha px 0 all three; halo 0.

REJECT: first y236.25 generation (429c6a14, retained in raw/) read at
angle, but its black-cape inner fold was a large flat dark-plum
component (mode (46,36,51), 17254px) that out-counted the cowl —
gate palette-lock-cowl FAIL delta [44,6,39]. Redrawn once with
swapped anchor order + pure-neutral-black cape prompt (e9362e71,
used). Documented process deviation found on strip view before that:
inherited top-2 purple-component selection brightened that cape fold
to bright purple; selection now keeps only purple components with
ymin<200 and size>=500 (cowl/emblem), reprocessed from raw.

Honest generation notes: y247.5 torso reads somewhat profile-ward
but cheek/jaw band stays narrow with no eye, so the turn still reads
halfway; y258.75 is close to the y270 anchor (neighbor ahash16 dist
3) but visibly distinct — broader cape, far fist and far boot
peeking, emblem sliver. Likeness lock: strip viewed, identity/
costume/proportions hold, monotonic back-left → profile facing
image-right, cape narrowing on image-left, eye all-white NO pupil
(y258.75 clear; y236.25/y247.5 none). Owner verdict on angle reads.

- y236.25 p-30 — just past back-left toward left profile, broad black
  cape image-left, near arm image-right, narrow tan cheek sliver,
  no eye, low-angle looking up 30
- y247.5 p-30 — halfway back-left to left profile, cape narrower
  image-left, tan cheek/jaw band, no eye, torso side visible,
  low-angle looking up 30
- y258.75 p-30 — nearly left profile facing image-right, clear
  all-white eye no pupil, tan jaw profile, emblem sliver, far
  fist/leg peeking, cape broader than profile anchor, low-angle
  looking up 30

Scale lock: alpha bbox heights 1105 / 1105 / 1114 (tops 52 / 55 / 53)
vs anchors h1120 top48 — all within 3%, no scale registration
(single resample from raw; registration path implemented, unused).
Palette: generated cowl modes (105,33,126) / (111,30,126) /
(104,31,119), measured correction to (90,30,90), after modes
(90,30,90) all three, semi-transparent purple px 0, halo 0.

Cells: assets/cells354-drawn/pm30-left/cell-y236_25_p-30.png
(9bf824f23e03), cell-y247_5_p-30.png (c19b1fe5d75e),
cell-y258_75_p-30.png (29f30b8352b0) (+ .gate.json sidecars: sources
both anchors + front, resamples 1, palette cape-current,
cowl_target [90,30,90], signed)
Strip: proof/drawn-pm30-left/strip-pm30-back-left-to-left.png (+ sidecar)
Proofs: proof/drawn-pm30-left/proof-cell-y236_25_p-30.png,
proof-cell-y247_5_p-30.png, proof-cell-y258_75_p-30.png
Audit: proof/drawn-pm30-left/audit-pm30-left.json (missing: [])
Neighbor ahash16 distances: 25 / 31 / 40 / 3 — 0 identical.
GATE PASS all three cells + strip + individual proofs (gate.py exit 0;
cell sharpness lap 1306.6 / 2086.5 / 1263.3, floor 400; cowl mode
delta [0,0,0] all three).
Clean sheet: NOT built in this lane per parent instruction (parent
integrates). No git push.

— Muse Cape
