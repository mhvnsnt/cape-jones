# BROTHERMAN rig v4 — full-linework Grease Pencil overlay (Dec 19, 2026)
Owner 17:25 CST: v3 bad/squashed, hands backward, shoulders floating, feet/boot
ankle pivots wrong. Root cause: GP overlay was skeleton-only. Cape Jones GP had
full linework — outlines, inner lines, shadows. Belt/waist + layering were right.

## Full GP overlay
- `grease-pencil/full-linework-overlay-front.png` + `-all-angles.png`:
  outline (cyan), inner ink (magenta), shadow (orange) extracted from the
  turnaround linework itself. Front: ink 68,309px, shadow 110,050px,
  outline 13,711px. All angles: ink 230,462px, shadow 415,805px.
- `grease-pencil/brotherman-full-linework-grease-pencil.blend`: GP outline+ink
  stroke layers (177 + 995 chains, 13,905 points) over turnaround reference.
- `grease-pencil/gp-strokes-front.json`, `overlay-stats.json`.

## Rig fitted to full overlay contours
- Pieces cut along the ink contours (armhole, elbow crease, wristband, belt,
  hip crease, knee, boot top) with painted rounded underlap caps hidden under
  the layer above. Rest idle recomposites the concept: silhouette IoU and
  mean diff in `proof/gate-v4.json`.
- Shoulders brought in: pivots (125,272)/(472,272) vs v3 landmarks (118/478),
  height unchanged. Arms/forearms/fists are contour pieces, not scaled FLA
  balls. Belt/waist piece and layering kept from v3 direction.
- Hands: contour fists default (thumb toward body). FLA open/grab/point/fist
  swaps mirrored before flip so thumbs stay anatomical — v3 rotated them
  backward. Swap size fitted to contour hand width.
- Feet/boots: boot piece includes shaft, ankle pivot inside boot
  (198,1032)/(399,1032), shin underlap into shaft, toes opposite at idle,
  knees+feet same direction walking.
- Pivots in rig data only, never on pieces. Status NOT APPROVED pending verdict.
