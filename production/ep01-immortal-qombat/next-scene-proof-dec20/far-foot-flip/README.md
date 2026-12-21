# Ep01 far-foot flip APPROVED PERFECT (owner Dec20 18:11 CST)

# Ep01 Cape Jones fight pose APPROVED (owner Dec20 18:11 CST)

Owner verdict on far-foot-flipped arena-arrival proof: "anatomically
correct... perfect... save this as the way he should fight with his rig
and how his limbs and stuff should be posed... approved ones and the
other ones as the not approved ones... log why it's done right, what had
to be changed, what's corrected, defects and what we fixed."

## APPROVED (use only this)
- `far-foot-flip/proof/ep01-arena-arrival-far-foot-flipped.mp4`
  (main 396449573599) = approved fight-pose/limb standard.
- Companion near-foot clean piece
  `nearfoot-clean-fix/` (main 810c044fc8e5) applies going forward so
  the approved pose never reintroduces the square-cut toe.

## NOT APPROVED / SUPERSEDED (do not use as pose base)
- Arena-arrival proof before far-foot flip (far foot facing wrong way).
- Any render using cropped Leg_Back.png near toe.
- Ep01 v4 DISAPPROVED (prior audit).

## Why it is right
- Far foot (furthest from Pantera, leg_L) toe faces anatomically correct
  direction for stance/fight facing; knees/feet/facing agree.
- Nothing else moved: shin pixels above ankle cut identical (gate),
  hip_L (470,740) and knee joint unchanged, poses/placement/timing
  unchanged all 192 frames (fight-v2 f48-239).
- Clean shaped alpha, border alpha 0, no square crop/invisible window.

## Defects found and fixed
1. Far foot facing wrong direction. Fix: mirror ONLY foot below ankle
   cut y524 piece px around ankle centreline axis x89.8; foot band
   x0-119 -> x60-179. Shin/hip/upper leg exact same angle and place.
2. Near foot square crop cutting toe (Leg_Back.png 168x637, toe x166,
   1px margin, 37-row straight alpha run). Fix: grafted full-toe piece
   padded 234x647, margins 20/10, border alpha 0, straight run 4 rows,
   anchor/pose/scale unchanged.

## Going forward (no regression)
Every Ep01 fight render: far-foot orientation as approved, near-foot
clean piece, arms-front layer law, clean alpha gate (border 0, straight
run check incl. toes) before showing. Gate files beside each proof.
Next: living-room/through-screen scenes on approved rigs/pose, owner VO.
