# Side Rig — Far Limbs Behind Cape + Cape Closer/Lower + Natural Walk (Dec 25, verdict owed, NOT baked)

Owner: far arm + far leg behind cape on furthest back layer; cape brought
in closer to body, a little lower, aligned shoulders/neck; walk less weird.

## Layer order (back -> front)
1. far arm + hand (furthest back)
2. far leg + hip_far
3. cape
4. pelvis
5. near leg + hip_near
6. torso
7. head
8. near arm (front)

Previously cape rendered first, far limbs over it. Now far arm/leg render
before cape, so cape occludes them where they overlap.

## Cape placement
- cape_top (392,248) -> **(412,272)**: 20px closer to body, 24px lower,
  curve following back/shoulders/neck.

## Walk (natural swing/bob)
- Leg swing 24 -> 17, arm swing 20 -> 13 (counter-swing kept)
- Knee bend 20 -> 16, phase lag 0.6 -> 0.9 (bend after lift)
- Body bob added: -5*|cos t|+2 (two bobs per cycle)
- Cape lag sway 2.5*sin(t-0.8); head/torso counter reduced
- 72f, exact frames, no crossfade

## Kept exact (hash-verified unchanged)
- Belts: torso/pelvis belt match 134.7 vs 135.0px, flush placement
- Head: all-white eye, no pupils default
- Forearms: original pieces byte-identical
  (near 988d05e1…, far b6da8298…); alternate unused skinny forearm
  remains alternate, not in assembly

## Proof
- proof/side-rig-aligned/neutral-pose.jpg
- proof/side-rig-aligned/walk.mp4 (72f)
- proof/side-rig-aligned/layer-diagram.jpg (production sheet, labels
  not on show cut)
- proof/side-rig-aligned/assembled-mirror-posed.jpg

Gate: band-slice-ban PASS, unused-blocklist PASS (5,705),
clean-alpha PASS; source-is-master declaration-format FAIL on side
pieces (no .gate.json sidecars — not falsified) and cape sharpness
floor FAIL lap=206 vs 400, both pre-existing, unchanged by this lane.
Gate PASS ≠ owner approval. Verdict owed, not baked.

— Muse Cape (side layer cape lane)
