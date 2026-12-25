# Drawn p-60 low-angle front → front-right in-betweens (Dec 23) — 3/3

Gap y0 p-60 (front, camera below looking up 60°) to y45 p-60 (front-right 3/4, low-angle).
Generated ONE AT A TIME, newly drawn, identity-locked to both anchors
passed each call (1280x1920, magenta bg). NO warp/composite/transform.
Purple cowl, tan jaw, all-white eyes no pupils, white suit + purple
diamond emblem, black cape. Magenta flood key, clean alpha,
palette-locked cowl target (90,30,90). Enclosed magenta pockets keyed
(y11.25: 2106 px, y22.5: 3702 px between legs/cape, y33.75: 0 px).

**y11.25 FILLED Dec 23 retry** (first lane call failed
`service_overloaded`). Identity anchors y0 + drawn y22.5 p-60.
5 calls snapped to the y22.5 pose (near-duplicate, far sole diagonal,
far eye sliver) — rejected, archived
`assets/superseded-do-not-use/pm60-y11_25-rejected-y22snap/`, never used.
6th call (front-view phrasing, subtle viewer-right-near asymmetry)
assigned y11.25: nearly front slight turn, both eyes visible, huge
near-equal soles (far sole still diagonal), far knee smaller/higher.
Strip monotonic y0→y11.25→y22.5→y33.75→y45, near side viewer-right
throughout, no side-flip, no near-dup (ahash16 neighbor distances
17 / 15 / 13 / 29, 0 identical). Owner verdict.

y22.5/y33.75 as before: far sole oval→side profile, far eye small→sliver.

Scale lock: anchors y0 bbox h932/top236, y45 h1015/top153, bottom1167
both; drawn y22.5 h973/top194. Interpolated targets y11.25 h953/top215
(midpoint y0/y22.5), y22.5 h974/top194, y33.75 h994/top174.
y11.25 measured at 800x1200 h963/w712/top198/bottom1160 (1.0% off
target, within script 3% threshold → no scale registration, single
resize from raw; narrower than anchors, flagged owner verdict).
y22.5/y33.75 scale-registered single-resample, width-capped 780
(y22.5 scale 1.0645 → h973/top194; y33.75 scale 1.0304 → h974/top194,
short of h994/top174 target — flagged).

- y11.25 p-60 — nearly front slight turn, huge near-equal soles, low-angle
- y22.5 p-60 — eighth-turn halfway front to front-right, low-angle
- y33.75 p-60 — nearly front-right 3/4, low-angle

Cells: assets/cells354-drawn/pm60-front-right/ (800x1200 RGBA, 3 cells)
Strip: proof/drawn-pm60-front-right/strip-pm60-front-to-front-right.png
Individual proofs: proof/drawn-pm60-front-right/proof-cell-y*_p-60.png
Audit: proof/drawn-pm60-front-right/audit-pm60-front-right.json (missing: [])
Palette: cowl modes before (94,30,90)/(112,36,123)/(118,37,142),
measured correction to (90,30,90), after (90,30,90)/(93,33,93)/(90,30,90),
0 semi-transparent purple px (process_pm60_front_right.py; optional CLI
filter processes one cell preserving others byte-identical).
Mild unsharp RGB-only percent 60 x3 documented, same as prior batches.
GATE PASS y11.25 cell (sharpness lap 4411.5, floor 400; cowl delta 0) +
strip + individual proof (gate.py exit 0); y22.5/y33.75 gate PASS prior.
NO clean sheet/manifest/git — parent integrates.

— Muse Cape
