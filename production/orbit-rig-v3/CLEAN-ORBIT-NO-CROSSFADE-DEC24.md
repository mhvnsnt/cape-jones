# Clean Orbit — NO CROSSFADE Law + Locked Sequence (Dec 24, owner)

## NO CROSSFADE LAW (owner, 2026-12-24)
Cape orbit/video frames must NEVER crossfade/blend drawings. Ghost /
afterimage / double-contour frames are rejected. Every shown frame is one
exact clean drawn image (original cell, drawn in-between, or a hold of one).
Warp/composite/blend frames are never counted or shown as frames.
Renderer: `proof/render_orbit_clean.py` — zero blend calls (grep-verifiable),
manifest distinguishes original / inbetween / hold per frame.

Why the previous smooth cut ghosted: ~90% of its frames were
registration-warped blends between 11.25°-spaced keys. Smoothness bought
with blends is banned; smoothness now comes from drawn in-betweens.

## Locked sequence (owner, 2026-12-24)
1. **Clean no-ghost 360 orbit video** via drawn path in-betweens
   (one drawn midpoint between each consecutive pair of the 360 spiral-path
   keyframes = 359 in-betweens, identity/palette/scale locked, gate PASS),
   rendered 16/24/48 fps exact-frames-only. **Owner verdict gate.**
2. **After verdict only:** piece out all 360 keys into separate FLA pieces
   (limbs, mouth, head, eyes, hands, everything) building the full clean
   puppet rig — one image, no ghost/second image, Gumball/Foster's method.
   Do NOT start piece-out before step 1 verdict.

## Step 2 piece-out plan / counts (plan only, not started)
Per key, target piece set (~20): head+cowl, eyes, mouth, brows, neck,
torso, pelvis, emblem, upper-arm L/R, forearm L/R, hand L/R, thigh L/R,
shin L/R, foot L/R, cape-back, cape-front.
- 360 keys × ~20 pieces ≈ **7,200 piece instances**, organised as nested
  FLA symbols with permanent registration/pivots per angle, frame labels
  per yaw/pitch, layering laws per pose/angle (LAYERING-LAWS.md).
- Existing banks plug in: eyes 37 labels, mouths 144, brows 16, hands,
  cape cycle/parts (assets/banks/bank.json) — swappable, measured placement.
- Method: segment each approved key (never re-render proofs as sources),
  clean alpha no black halo, joint caps so rotation exposes no torso chunks
  (checklist owed item), FK/IK on pivots, gate per piece + assembled diff
  vs key (placement diff vs manifest).
- Rollout order after Cape verdict: front row proof → full sphere → cast.

## Honest status
- Exact-cells-only proof: rendered 16/24/48 fps (360 originals + holds, 0 blended).
- Drawn in-betweens: 350/359 generated; audit 339 ok, 11 ahash-identical-to-anchor
  (dropped from render, exact key held instead), 9 missing (indices 12–20,
  image service overloaded — redraw owed). Render uses 339 drawn in-betweens.
  Palette correction applied 251 cells; gate sample PASS.
- Gate PASS ≠ owner approval. — Muse Cape (clean in-betweens lane)
