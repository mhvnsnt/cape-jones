# Drawn p-75 worm's-eye front → front-right in-betweens (Dec 23) — 3/3 COMPLETE

Gap y0 p-75 (front, camera below looking up 75°) to y45 p-75 (front-right
3/4, worm's-eye). Generated ONE AT A TIME, newly drawn, identity-locked to
both anchors passed each call (1280x1920, magenta bg). NO
warp/composite/transform. Purple cowl, tan jaw, all-white eyes no pupils,
white suit + belt, black cape, huge pale grey-blue soles. Magenta flood
key, clean alpha, palette-locked cowl target (90,30,90). Enclosed magenta
pockets keyed (y11.25: 0 px, y22.5: 424 px, y33.75: 850 px).

**y11.25 LANDED on retry Dec 23** (was missing, service_overloaded).
Retry call 1 (edit y0 toward drawn y22.5, y45 identity ref) overshot:
far sole more diagonal than y22.5, h870 equal to y22.5 — rejected,
archived `assets/superseded-do-not-use/pm75-front-right-rejected/`,
never used. Retry call 2 (edit drawn y22.5 back halfway toward y0,
y45 identity ref) assigned y11.25: barely turned from front, both eyes
nearly equal, both soles broad ovals, viewer-right sole slightly
nearer/larger. Strip rebuilt and viewed: monotonic
y0→y11.25→y22.5→y33.75→y45, near side viewer-right throughout, no
side-flip, no near-dup (ahash16 neighbor distances 13 / 21 / 15 / 35,
0 identical; FLAG y22.5→y33.75 step smaller than y33.75→y45).
Owner verdict.

y22.5: 3 draw calls snapped to the y45 pose and/or off-scale
(h927 +9.2%, h766 −9.8%, h781 −8.0% vs interp h849) — rejected, archived
`assets/superseded-do-not-use/pm75-front-right-rejected/`, never used.
4th call (edit-first-image y0 phrasing, y45 identity ref) assigned y22.5:
halfway eighth-turn, far sole broad oval slight diagonal, both eyes
visible. y33.75: edit drawn y22.5 toward y45 (y0+y45 identity refs), far
sole diagonal toward side profile, far eye sliver.

Scale lock: anchors y0 bbox h790/top205/bottom994/w655, y45
h908/top226/bottom1133/w760. Interpolated targets y11.25 h820/top210,
y22.5 h849/top216, y33.75 h879/top221. Drawn y11.25 h819/top199/w687
(−0.1% h, within 3% → no scale registration, single resize from raw);
y22.5 h870/top182/w718 (+2.5% h, within 3%, no registration);
y33.75 h859/top187/w723 (−2.3% h, within 3%, no registration).
FLAG: drawn heights non-monotonic at y22.5/y33.75 (870 then 859 vs
interp 849 then 879), their tops ~34 px above interp; y11.25 on interp.

- y11.25 p-75 — barely turned from front, worm's-eye
- y22.5 p-75 — eighth-turn halfway front to front-right, worm's-eye
- y33.75 p-75 — nearly front-right 3/4, worm's-eye

Cells: assets/cells354-drawn/pm75-front-right/ (800x1200 RGBA, 3 cells)
Strip: proof/drawn-pm75-front-right/strip-pm75-front-to-front-right.png
Individual proofs: proof/drawn-pm75-front-right/proof-cell-y*_p-75.png
Audit: proof/drawn-pm75-front-right/audit-pm75-front-right.json
(missing: [])
Palette: cowl modes before (103,32,104)/(98,28,111)/(98,30,110),
measured correction to (90,30,90), after (90,30,90) all three in process
report (gate measured (90,30,90) on y11.25), 0 semi-transparent purple px
(process_pm75_front_right.py, adapted from drawn-pm60-front-right).
Mild unsharp RGB-only percent 60 x3 documented, same as prior batches.
GATE PASS y11.25 cell (sharpness lap 4734.6, floor 400) + strip +
individual proof (gate.py exit 0); y22.5/y33.75 cells byte-identical to
prior gated versions.
NO clean sheet/manifest/git — parent integrates.

— Muse Cape
