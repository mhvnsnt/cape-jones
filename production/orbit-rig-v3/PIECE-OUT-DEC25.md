# Cape Jones STEP 2 piece-out — Dec 25

Owner 👍 verdict on 48fps raw orbit unlocked piece-out.

## Method (raw alpha law)
Each of 360 keys partitioned by color/anatomy bands into up to 14 pieces:
cape, head_cowl, face, eyes, mouth, torso, arm_L/R, hand_L/R, pelvis,
leg_L/R, boots. Every opaque pixel belongs to exactly one piece; pixel
values and alpha untouched, no recolor/resample/smoothing/crossfade.
Union recomposites pixel-identical to the key (gate-verified).
UNUSED blocklist (712 hashes) enforced: 0 blocklisted sources.

## Counts
- Keys: 360/360
- Piece files: 4,819 (avg 13.39/key, max 14)
- Empty instances: eyes 8, arm_L 3, arm_R 4, hand_L 2, hand_R 4,
  pelvis 59, torso 60, mouth 81 (back/pole angles where piece is occluded/absent)
- Banks plugged: eyes 37, mouths 144, brows 16 (front-ish swap in proof;
  per-angle expression pieces owed)
- Pivots per key in puppet-rig/rig.json: neck, shoulders, elbows, wrists,
  waist, hips, knees, ankles (measured from piece bboxes)
- Layer order per LAYERING-LAWS in rig.json

## Deliverables
- assets/pieces-360/<key>/<piece>.png (4,819)
- puppet-rig/rig.json, puppet-rig/index.html (orbit + arm/head move + eye/mouth swap)
- puppet-rig/xfl/ + cape-jones-puppet.fla (107 bitmaps: front + 7 directions embedded;
  full 360 in rig.json/pieces — Animate open verification owed)
- proof/piece-out/piece-out-sheet.png, piece-out-proof.mp4 (orbit + limb wave + swaps, no crossfade)
- puppet-rig/piece_out.py, build_proof_xfl.py, gate_piece_out.py

## Honest owed
- Pieces are visible-pixel partitions: occluded parts behind other pieces are
  not drawn completions. Rotating a limb reveals partition edges, not hidden art.
  Drawn occluded-completion pieces owed for full Gumball-grade articulation.
- Face piece includes collar/shoulder black on front; mouth includes jaw outline.
  Semantic refinement owed, owner verdict pending.
- Per-angle eyes/mouth/brows expression pieces owed (banks are front placement).
- FLA not yet opened in Adobe Animate; XFL structure generated, verification owed.
- Gate PASS is not owner approval.

— Muse Cape (piece-out lane)
