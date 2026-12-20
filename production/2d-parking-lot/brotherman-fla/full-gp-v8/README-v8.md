# BROTHERMAN rig v8 (Dec 19, 2026 19:09 + 19:11 CST owner defects)

## Audit findings (measured)
- Head scale: FLA heads ~250px tall incl. neck below chin; v7 width-lock
  188px rendered ~240px tall vs contour head 191px = ~25% scale pop.
- Fist view: fist_R source art is palm/inside view, fist_L is back/outside.
  v7 used both, so one fist showed inside of hand.
- Fist layer: hand drawn OVER forearm, wrist seam/tape double, lineup off.
- Mesh stretch: v7 trap mesh covered neck/shoulder only; torso-to-arm
  junction (deltoid/armpit/lat) had no stretch, arm pivoting opened wedge.
- Square crops: base contour pieces tight-cropped, border alpha touching
  (torso 234px run, pelvis 238, neck 134, thigh ~90), straight partition
  cuts + interior cap-arc ink (hand-tooled skin circle at joints).

## Fixes
- Shoulder-girdle mesh skinning: trapezius + deltoid + armpit + lat one
  triangulated mesh sampled from rest art, vertices weighted head/arm/
  torso, drawn over torso junction under upper arm. Torso-arm attachment
  stretches cleanly, zero background wedge in sweep gate.
- Head canonical: FLA heads cropped at chin, chin-to-crown locked 191px
  every swap. Scale changes ONLY via uniform perspective factor (whole
  body + head together, e.g. lean-in), documented per pose. Head alone
  never scales.
- Fist: back/outside view source both sides, R mirrored baked, thumb
  medial. Hand layer UNDER forearm/wrist tape, tape covers seam, wrist
  angle authored +-35deg limit, rotates with forearm.
- Square crops healed: every base piece padded (border alpha 0),
  pixel-stretch tapered underlap beyond interior partition cuts hidden
  under overlapping piece, cap-arc ink inpainted. Shaped clean alpha only.

## Permanent gate (gate_v8.py, PASS)
Border alpha 0 all pieces (square crop FAIL), head height 191 all swaps,
fist back-source both sides, hand under forearm, girdle wedge zero bg
samples sweep upper -150..150 / shrug / tilt, pose joint limits.
Status NOT APPROVED pending owner verdict.
