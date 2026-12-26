# Side Rig — Pelvis Pivot Lowered to Belt/Pelvis Connection (Dec 25, verdict owed, NOT baked)

Owner: pelvis pivot locked a little lower, at where the belt connects
to the pelvis on the waist. Keep all else exact.

## Change
- Pelvis pivot fraction (0.50, 0.08) -> **(0.50, 0.24)**
- Pelvis pivot canvas (428, 549) -> **(428, 579.4)**: 30.4px lower
- Old pivot sat near belt top; new pivot sits in lower belt at the
  belt/pelvis connection (pelvis belt src y~5-90/321, frac 0.02-0.28)
- Waist skeleton shifted the same +30.4px, so rendered pelvis
  placement and belt match are unchanged exact — only the rotation
  centre moves lower. Neutral pose diff vs previous: max 0, mean 0.0.

## Kept exact
- All 16 pieces byte-identical (no piece files touched)
- Belts matched flush (134.7 vs 135.0px), head all-white no pupils,
  original forearms, alternate unused skinny forearm stays alternate
- Layering: far arm/leg behind cape furthest back; cape closer/lower
- Walk: 72f exact frames, no crossfade

## Proof
- proof/side-rig-aligned/neutral-pose.jpg
- proof/side-rig-aligned/walk.mp4 (72f, 800x1200)
- proof/side-rig-aligned/closeup-pelvis-pivot.jpg (red = new pivot
  y579, blue = old pivot y549; production sheet, marker not on show cut)

## Gate
- band-slice-ban PASS, unused-blocklist PASS (5,705),
  clean-alpha PASS on pelvis/torso
- Pre-existing source-is-master declaration FAIL on side pieces
  unchanged, not falsified

Verdict owed — gate PASS is not owner approval. Not baked.

— Muse Cape (pelvis pivot lane)
