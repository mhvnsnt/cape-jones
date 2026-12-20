# BROTHERMAN rig v9 (Dec 19, 2026 20:02 CST owner defects)

## Elbow pegs/circles removed
Root cause measured: v8 heal extension replicated an 8px-wide top row
of the forearm piece 30px, making a wooden peg above the elbow, plus
cap-dome ink reading as a hand-tooled circle. Owner never asked for
hand-tooled skin pegs/circles. v9 strips peg+dome (32 rows each side),
replaces with a feathered ball-socket skin cap centered on the elbow
pivot, radius = half forearm width at pivot row (46.5/46.0px), sampled
skin shade, no ink outline. Gate: forearm peg rows (<20px wide) = 0.

## Hands swapped + wrist auto-center/scale
Owner: right hand to left, left hand to right. Contour hands swapped
mirrored-baked; swap registry mirror flags inverted; FLA hand mirror
side inverted. Wrist auto-detected from rest art: forearm tape centroid,
contour hand ink width 96px = canonical swap width (was 86, too small),
hand proximal centroid = wrist anchor/pivot (contour pivot x 79/112,
swap anchor = proximal centroid of last 12 ink rows, not width//2).

## Trap/armpit/neck-shoulder evaluation
v8 girdle mesh DID close the background gap (wedge sweep 0 bg samples)
but warped tank-teal pixels into the neck/trap region as teal smears.
Industry fix applied: mesh skinning kept (owner-specified BROTHERMAN),
teal tank pixels excluded from mesh source (replaced skin shade),
feathered seam. v9 gate re-sweeps upper -150..150 / shrug / tilt:
zero background in neck-shoulder-chest/armpit wedge.
Status NOT APPROVED pending owner verdict.
