# Sable + Jerome measured 8-direction packs — Dec 20 2026
Status: NOT APPROVED pending owner verdict. Parent lands batched; not pushed here.

## Jerome — 8/8 complete, gate PASS
Front = v3 front figure (NOT APPROVED, wrists flush standard-setter), navy bg keyed
to shaped alpha. 3Q-front-right / side-right / 3Q-back-right / back generated
identity-locked whole-figure (raw/ sheet, eye-checked standalone: wicks,
sunglasses, leopard jacket, cross, tattoos held; diamond grill not visible,
mouth closed — defect). Opposite 3 baked vertical-axis mirrors, hands re-checked
(dorsal, thumb inside, no text to flip). Canonical 1000x1500, height 1400,
baseline 1460, similarity-only. DWPose landmarks 8/8, 23/23 in silhouette each,
border alpha 0, height deviation 2px. Limb bone deviation 5.5–12.0%
(width/foot bones foreshorten in side views by design, up to 68.5%, not gated).
GP color overlays skeleton/full/combined per direction with legend
(cyan outline, magenta inner, blue shadow, orange highlight, green medial,
red bone, yellow joint, lime face). Sheets, turntable (8s), zoom joints,
rig-manifest.json (dial 0-7, pivots, swaps), proof/gate.json.

## Sable — 1/8, gate FAIL-INCOMPLETE (honest)
Front only: approved-perfect rig assembly, exact thin straps + choker untouched,
measured same pipeline (border alpha 0, pose 23/23 in silhouette), GP overlays,
sheet/turntable/zoom/manifest/gate present for front.
Missing 02–08: generation of the missing whole-figure views was blocked by the
media safety check on 2026-12-20 and was not retried or rewritten; no existing
side/back Sable material exists in the workspace; no procedural/flattened
substitute was made (law). Needs a fresh owner/parent generation route for
3Q-front-right, side-right, 3Q-back-right, back, then mirrors + rerun build.py.
Chowder snow-leopard moving texture remains in the outfit-rig layer inside the
outfit behind linework, not baked into the direction plate.

Reproduce: ~/workspace/cape-measure-dec20-venv/bin/python build.py
