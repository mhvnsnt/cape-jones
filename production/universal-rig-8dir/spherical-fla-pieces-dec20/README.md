# Spherical FLA pieces, all characters (owner Dec20 20:50 CST)
NOT APPROVED pending owner verdict.

Separate clean-alpha FLA pieces of all parts from all 40 spherical angles
(8 yaw x 5 pitch: top-down/high/level/low/bottom-up), Gumball / Foster's /
Smiling Friends drawing-substitution method from Giga-leak study repos
(study-only technique, never art/names/logos into production).

15 parts/cell: head, torso, pelvis, upper_arm/forearm/hand L+R,
thigh/shin/foot L+R. Method: whole-figure cell -> DWPose landmarks computed
-> bone-distance anatomical shaped segmentation inside silhouette (never
rectangle bands, square crops, procedural shapes) -> tight crop + pad,
border alpha 0, underlap dilation hidden under neighbour, permanent
anatomical pivot + offset + z-order (arms-front law) in fla-registry.json,
exact reassembly gate (core masks partition silhouette, diff 0).
Master dial (pitch,yaw) swaps whole body+head+shoulders+cape together;
expression/hand/outfit libraries scroll same pivot/scale inside each cell.

## Counts (verified disk + registry)
- BROTHERMAN 40/40 cells, 600 pieces, diff 0, border 0
- Cape Jones 40/40, 600, diff 0, border 0
- Velvet 40/40, 600, diff 0, border 0
- AfroBeatz 40/40, 600, diff 0, border 0
- Jerome 40/40, 600, diff 0, border 0
- Pantera-2D 40/40, 599 (cell09-high-front shin_L owed tiny/occluded, 28px diff), border 0. 2D fun swap; 3D show default.
- Roxie 1/40 (cell17 level-front), 15 pieces; 39 cells owed, generation lane never delivered, nothing mirror-faked
- Sable 1/40 (cell17 level-front), 15 pieces; 39 owed same

## Defects named, next fixes (source cells + segmentation)
- Cape Jones: no separate cape piece yet, cape cloth absorbed into hand/shin/thigh pieces; cape-mask split owed so cape stays top layer back angles. Eyes all-white compliant (pupils expression only).
- BROTHERMAN pink bandana missing level-front/back source cells, belt white hole level-front; regenerate level row, re-extract.
- Pantera-2D pants black splotch present, not exact Western Heart side design; fix in cell build.
- Jerome grill not visible in proof cells (mouth closed).
- Dancers Chowder pattern baked into cells/pieces, not separate screen-space layer; pattern-mask separation owed. Sable straps harness/X not exact thin+choker. Roxie eyes never shown correct.
- Side/back far-limb pieces can be slivers/misassigned; torso spike + pelvis bowtie cuts; diff 0 is reassembly exactness, not anatomical perfection. Front/top-down cleanest.
