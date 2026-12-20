# Universal wrist attachment standard (all characters/models, owner Dec 20 2026 10:03 CST)

Owner: wrist/forearm/hand junction must attach perfectly aligned, scaled
flush, no clipping, every time, every model; perfect rig method first time.

Sensing, never guessed fractions:
1. Forearm distal cross-section centroid + width auto-detected from alpha
   rows around the wrist landmark. Wrist pivot = sensed centroid. (AfroBeatz
   landmark was 11 src px off the art centerline: root cause of offset,
   peeking stub, clipping hands in v6 and earlier.)
2. Hand proximal anchor = centroid of alpha in first 4% (cut-end tip) along authored
   prox->dist axis, iterated to convergence; proximal width sensed
   perpendicular to axis. Authored prox fractions are only a seed.
3. Anchor sensed hand centroid ON forearm centerline at sensed wrist
   centroid, pulled back overlap max(8, 0.45*forearm width) src px under
   forearm (hand under forearm). Hand axis collinear with forearm axis +
   clamped wrist bend; canonical per-type length scale (hand standard).
4. Native hands pivot at sensed wrist centroid too (rest placement exact).
Gate (FAIL blocks showing/landing):
- Junction band along forearm axis t=-18..+14 src px, width 0.7*forearm
  width: background samples = 0 in every pose, both sides.
- Overlap >= 8 src px; centerline offset 0 by construction, verified by
  band sampling; hand proximal width / forearm width recorded per pose
  (fist naturally wider at knuckle flare, recorded not hidden).
- Proof: zoom-wrists sheet, every pose both wrists cropped on the sensed
  pivot, eye-checked flush before showing.
Applies to every character rig and model hand swap; no regressing to
landmark/fraction anchoring.
5. Hand pivot at its cut-end tip, never palm centroid: centroid pivot pinwheels and swings wrist stub out (owner Dec 20 10:13 CST).
