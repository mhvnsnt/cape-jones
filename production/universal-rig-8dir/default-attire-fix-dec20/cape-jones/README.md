# Cape Jones — NO PUPILS default eyes (Dec 20 2026)

**NOT APPROVED pending owner verdict.** Not landed to GitHub; parent lands combined.

Owner Dec 20 23:10 CST: "why are you still giving Cape Jones pupils don't give
him pupils unless I say to that's a thing that you only give him pupils during
a scene he has all white eyes like a comic book hero like Batman or Robin from
Teen Titans. Stop making me repeat that"

Default = solid white mask eyes, no pupils/irises, 90% of the time. Pupils
only when the owner says so / a scene expression beat (the approved-perfect
pupils version stays an expression variant only, not the default).

## What was actually wrong

Eye-checked all 40 spherical cells zoomed
(`~/workspace/cape-spherical-all-dec20/leads/cells/cape-jones/`). Only the
**5 p0-level front-facing cells** (yaw000-front, yaw045-3q-front-right,
yaw090-side-right, yaw270-side-left, yaw315-3q-front-left) had pupils.
The other 35 already had solid white eyes (back / 3q-back cells have no
eyes) and are copied **pixel-identical** — same outfit, cape top layer on
back/3q-back, clean alpha untouched.

## Fix (no rejected methods)

- Fresh identity-locked generated head sheet (`generated/*.webp`, media.image_gen
  referencing the p0 front/3q/side cells, explicit solid white Batman/Robin
  eyes, no pupils/irises): front + 3q + side heads, all solid white.
- Clean white-eye pieces extracted from that sheet (`generated/eye-piece-*.png`,
  white slit + its black outline, eye-shaped alpha feathered 1px, tone-matched
  to source eye white), scaled to each cell's measured eye-outline box and
  composited only there. Left-side cells use the mirrored piece/box.
- **No pupil-fill paint, no band slices, no square crops, no procedural/pill
  pieces.** The rejected `cape-jones-nopupils-rig-dec20` method was not reused.
- Changed-pixel audit (proof/gate.json): edits touch only the eye boxes
  (front 655px bbox x371-449 y112-129; 3q 550px; side 323px). Everything
  else in all 40 cells is pixel-identical to source.

## Gate (measured, proof/gate.json)

Eye whites detected as white components ringed by purple cowl, fragments
grouped per eye; interior = convex hull of white px eroded 2px;
pupil_dark = px with max(RGB) < 80 inside that interior.

- Cells: **40/40** (5 pitch x 8 yaw), all 800x1200 PNG, border alpha max **0**.
- Eyes detected after: **36** across the 25 front-facing cells (back/3q-back: 0).
- Pupil-dark total: **29 before -> 0 after**. Per pitch after: p60 0, p30 0,
  p0 0, m30 0, m60 0. Per yaw after: all 8 yaws 0.
- Edited cells: p0 front 11->0, 3q-right 9->0, 3q-left 9->0, side-right/left
  0->0 by this count (see defect note), all eye-checked zoomed solid white.

## Proof

- `proof/cape-jones-white-eyes-40cell-chart.jpg` — all 40 cells labeled pitch+yaw.
- `proof/zoom-eyes-white.jpg` — head zoom, 5 pitches x front/3q/side, pupil_dark=0 each.
- `proof/gate.json` — per-cell/per-pitch/per-yaw counts, eye bboxes, changed px, sha256.
- `cells/` — 40 PNG, clean alpha. `build.py` reproduces everything.

## Defects / honest limits

- Side-cell pupils sat at the eye corner merged into the black outline, so the
  hull-interior count read 0 before as well as after; the side fix is proven by
  the zoom (solid white slit, no corner dot) and the changed-pixel bbox, not
  by that count alone.
- m30/m60 3q far eye and m60 side eye are tiny slivers at extreme pitch
  (far eye hidden by the cowl turn in m30/m60 3q, detected as 1 eye there);
  zoom shows no pupil in the visible sliver, pupil_dark=0.
- Edited p0 eye slits are the full almond shape (like p30/p60 rows), slightly
  fuller than the old pupil-crescent white; outline position/size unchanged.
- This pack fixes the 40 cells only; FLA/rig pieces built from the pupils
  cells elsewhere still need the same default-eye swap before use.
