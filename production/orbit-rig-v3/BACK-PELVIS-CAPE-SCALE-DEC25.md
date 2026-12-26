# Back pelvis scale — Dec 25

Owner fix on forearm layer `10d4403e`, verdict owed, gate PASS != approval:

- Pelvis scale down **25%** — owner said about 50% or about 25%; chose
  25%, flagged. 50% NOT applied. Box 274x228 -> 205x171, centred x400,
  waist-anchored then up 25px (pelvis_top joint 595 -> 570).
- Thighs + calves/shins up 25px with it (hip 762 -> 737, knee
  983 -> 958, boxes -25y). Legs NOT scaled down — sizes exact.
- Cape scale **EXACT unchanged** per owner follow-up "don't scale
  cape": 419x679 at (190.12,270), cape_top (400,300), hem ~949.
  Earlier +50% cape instruction superseded, not applied.
- Joints rebaked exact connection: pelvis_top (400,570) pivot
  fraction (0.5001,0.0658), hip (335/446,737), knee (300/460,958).
  FK rotations only, no free offsets.

Gate: 13 pieces byte-identical, blocklist 0, clean-alpha corners,
joint gap max 0.0px 101-pose sweep. FLA rebuilt registration at
baked pivots, Animate open owed.

Proof `proof/baked-back-rig/`: neutral, contact sheet, layer diagram,
mirror pair, closeups, movement-mirror 72f/24fps 800x1350.

Honest defects: hip balls now exposed below smaller pelvis (gap read
at pelvis/thigh sides — owner numbers, verdict); primary cape
contact-sheet-scale copy; belt/hand/boot fused pieces, separate
swaps owed.

— Muse Cape (back pelvis cape scale lane)
