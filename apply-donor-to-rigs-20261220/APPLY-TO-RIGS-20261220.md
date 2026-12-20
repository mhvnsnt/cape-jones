# Apply donor-file learnings to Cape Jones highest rigs — 2026-12-20

Approval 0/1. Donor = placeholder/structure/timing only. No donor art shipped
as-is, no donor audio/dialogue. Originals untouched.

## Inventory verified on disc (2026-12-20)
- `animate-unblocker-2-20261102/` 134M: decoded Frankie 511 files on disc
  (reported 509/599 symbols), Berry 154 (152/177), Bloo 247 (245/301),
  Cheese 240 incl. results log (239/613). Resume script exists.
- `real-gumball-clips-20261102/` 692K: Sc057 dance schematic render
  198f/25fps, Sc059 twist 105f/25fps, Sc155/Sc159 pose-only blocked.
  Original show playback: 0.
- `spongebob-and-full-rigs-20261101/` 35M: 9 .blend rigs imported,
  static/unskinned/untextured, plus Rick/Morty structure sheets and
  XFL full-rig sheets. Assembled SpongeBob rebuild still owed (/tmp wipe).
- `showcase-all-donor-videos-20261102/` 2.8M: 25 MP4 surviving.
  Mistake file now written (see below); landing in this PR.
- Highest rigs: V6 sitting 3/4 default
  (`rig-34-locked-neck-v6-cape-collar-20261101/`, 55M), v7c front
  (`joint_locked_rig_v7c.py` + `cut-limbs-v7c/` 12 pieces + `sliced/` 31 PNG),
  Blender legs-fixed + snap-early locked (recorded, not rebuilt here).

## Mapping: donor system -> Cape Jones slot -> HAVE / NEED
| Donor system | Cape Jones rig slot | HAVE / NEED |
|---|---|---|
| Frankie/Foster OLE symbol library (599 symbols, substitution sets) | `sliced/` symbol library: mouth 5, hand 7, eye/face 4, body 6, cape 2, limb-whole 7 = 31 | HAVE library JSON + mouth swap wired in test clip. NEED hand swaps at wrist in v7c (lower arm is fused gauntlet+fist; swap whole lower piece, never cut wrist), eye swaps on Head_Front |
| Gumball XFL timeline Sc057/Sc059 (holds, spacing, layer order) | Dance/twist movement preset for v7c + V6 idle | HAVE timing preset JSON + test clip (24f beat, held accent last 2/12, mouth swap /12). NEED preset applied to V6 sitting dance and walk cycle; Flash set still not pulled |
| SpongeBob .ma hierarchy (live vs deformer targets, CTRL hands/feet, noodle arms) | Blender Cape Jones rig parenting | HAVE lesson recorded in peg template: separate live meshes from targets, explicit hand/foot control parenting. NEED assembled rebuild + skinned/IK rig; noodle stretch as cape deformation reference only |
| Charlie XFL 9 layers + Rick 66 elements / 120 pegs | Tahoma2D/OpenToonz peg tree | HAVE 15-node peg tree JSON, used as layer order in test clip (cape < legs < upper arms < torso < lower arms snap slot < head < mouth). NEED Tahoma2D scene built from it (coordinate with Tahoma test) |
| Showcase/quota lesson | Honest-labelling gate + push-then-clean | HAVE mistake file + this PR, workspace-only deliverables, no /tmp-only files. NEED showcase 25 MP4 landing decision (they are schematic, not requested clips) |

## Applied test clip (built, eye-checked)
- `cape-jones-applied-donor-systems-test-20261220.mp4`
  1100x1500, 24fps, 96f, 4.0s, 1,414,490 B,
  md5 b5cf9a7853f5d556f93834dc2036c0c4
- Systems wired together: (1) mouth substitution set swapping every
  12 frames, (2) Gumball timing-description dance preset,
  (3) peg layer order with legs/shins in front of cape-back and
  lower arms in the snap slot above torso.
- Cape Jones v7c pieces only. Label: timing description from audit,
  Cape Jones pieces only. Dance amplitude is small — this is a wiring
  test, not a finished dance. Approval 0/1.

## Rules carried into every workflow
- Knee direction == toe direction; elbow hinge stays connected;
  cape collar moves with torso, cape-back behind legs knees-down.
- Arm snap: arms crossing torso go above torso, head above snapped arm.
- Swap whole symbols/layers, never erase pixels, never square-crop.
- Label schematic vs real render vs blocked, every time.
- Push PR-only, verify size+SHA on main, then clean disc. No /tmp-only work.
