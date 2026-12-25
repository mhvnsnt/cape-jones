# Drawn p-45 back y135 / y146.25 / y157.5 (Dec 23) — 3/3

Generated ONE AT A TIME serially, viewed after each, newly drawn,
identity-locked to same-yaw p-30/p-60 anchors passed each call
(y135: spherical anchors, no drawn p-30/p-60 at that yaw;
y146.25/y157.5: drawn pm30-back/pm60-back cells). Pitch halfway (-45).
NO warp / composite / transform / clean sheet / git.
Magenta flood key, clean alpha (0 strict-magenta opaque px,
0 semi-transparent px), palette-locked PALETTE-LOCK-DEC22,
cowl target (90,30,90). Raw 1280x1920 resized once (LANCZOS)
to 800x1200. Enclosed magenta pockets keyed y135 1083 px,
y146.25 246 px, y157.5 1 px.

Generation: y135 first draw 1ba38328 read too steep (~p-60
soles/cape), REJECTED, archived
`assets/superseded-do-not-use/drawn-pm45-back-rejects/y135-p-45-too-steep-1ba38328.webp`;
redraw d686500b accepted. y146.25 first attempt failed
`service_overloaded`; retry2 8ffa4f84 accepted, 0 rejects.
y157.5 9224b17f accepted, 0 rejects.

Scale lock (alpha bbox h vs mean of same-yaw p-30/p-60, register
only if deviation >3% — none registered):
y135 h1104 vs 1120 (-1.43%, top48, w717),
y146.25 h1127 vs 1115 = (1114+1116)/2 (+1.08%, top45, w727),
y157.5 h1086 vs 1113 (-2.43%, top71, w745).

Strip viewed: all three NEW cells read pitch-halfway (medium soles
between flat p-30 boots and huge p-60 soles, cowl cap between),
yaw diagonal -> nearly straight back. Honest flags: y135 cape
width w717 equals the p-60 anchor (p-30 w603); y146.25 cape
w727 equals its p-60 anchor (w726; p-30 w601) and its soles are
on the larger side vs the y135/y157.5 p-45 neighbors, though
clearly smaller than its p-60 anchor's; y157.5 cape w745 is
wider than both anchors (p-30 w662 / p-60 w729) with long hem
points; soles/head still read halfway. Owner verdict.

- y135 p-45 — back-right diagonal, near arm+hand image-left,
  cape flaring image-right, medium diagonal soles, -45 low angle
- y146.25 p-45 — back diagonal, near arm+hand image-left,
  far-arm sliver right, cape wide diagonal hem, medium-large
  soles, -45 low angle
- y157.5 p-45 — nearly straight back, near arm image-left,
  far-arm sliver right, cape wide, medium soles, -45 low angle

Cells: assets/cells354-drawn/pm45-back/ (800x1200 RGBA, 3 cells)
Strip: proof/drawn-pm45-back/strip-pm45-back-pitch.png
(per yaw: p-60 | p-45 NEW yellow | p-30)
Individual proofs: proof/drawn-pm45-back/proof-cell-y*_p-45.png
Audit: proof/drawn-pm45-back/audit-pm45-back.json
Palette: before cowl modes (72,25,89)/(85,11,118)/(82,31,94),
after (90,30,90) all (gate mode y146.25 (91,29,90), delta [1,1,0]),
semi-transparent purple 0 px. Cowl correction restricted to
top-region components (a dark cape component must never be
corrected — first y146.25 process left a purple cape blotch,
fixed); dark purple-grey cape highlight band (y>=180, max 35..80)
neutralized to black-cape grey (3234/8115/2475 px) — y146.25's
flat band mode (46,37,47) x1501 had outvoted its small cowl in
the gate palette mode (FAIL), now PASS
(proof/drawn-pm45-back/process_pm45_back.py,
palette-correction.json). Mild unsharp RGB-only percent 60 x3.
ahash16 pitch-neighbor distances (p-45 vs p-60 / p-45 vs p-30):
y135 42/28, y146.25 39/28, y157.5 48/41; yaw neighbors 21/31
— 0 identical.
GATE PASS all 3 cells + strip + 3 proofs (gate.py exit 0,
--lane drawn-pm45-back; cell sharpness lap 1252.1/1964.7/1864.8,
floor 400; strip lap 2368.9).
NO clean sheet/manifest, NO git (parent integrates).

— Muse Cape
