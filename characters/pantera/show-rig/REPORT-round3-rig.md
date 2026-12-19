# Lane A — Pantera rig / weights / motion (Dec 18)

Source: mhvnsnt/cape-jones main e08be55b, characters/pantera/show-rig/ (6 GLBs +
reports + manifest) and tools/show/pantera/ scripts, pulled via gh api raw
(leopard_king 48,102,908 B via git blob; sizes match tree exactly).
Work only in this lane folder; nothing pushed. Blender was present at first
check (/usr/bin/blender 4.0.2) then gone; proof rendered with own numpy+PIL
skinning renderer (tools/render.py) which skins the actual GLB files.
pygltflib/trimesh not installed; pure-numpy GLB parser/editor written
(tools/glb.py, tools/fix.py). Existing material only, no substitutes.

## Audit findings (before, measured on the shipped GLBs, not just reports)

| attire | verts | tris | joints | height | dead bones | clips in file |
|---|---|---|---|---|---|---|
| classic | 11,380 | 16,683 | 49 | 1.750 | 29 | 33 (29 show + Idle/Run/Walk/TPose) |
| leo_man | 34,275 | 47,963 | 22 (incl dead Root, no fingers, no Spine1) | 1.850 | 1 | 54 (29 show + 25 own) |
| leopard_king | 549,871 | 375,604 | 53 (incl Tail1-4) | 1.751 | 0 | 29 |
| snow_leopard | 11,378 | 16,683 | 49 | 1.750 | 29 | 33 |
| crimson_rage | 11,855 | 17,547 | 49 | 1.750 | 29 | 33 |
| bronze | 11,855 | 17,547 | 49 | 1.750 | 29 | 33 |

- Weight sums were already exact (min=max=1.0, 0 verts off by >1%, 0 zero-weight
  verts, max 4 influences) in all 6. The defect was weight *mass placement*:
  Classic family (identical skeleton/topology x4): Hips dominant on 0 verts,
  weight-sum 25.6 over 1,310 verts (dust); Spine1 sum 48.7, Spine2 74.9,
  Neck 69.4, clavicles 15.5/23.2, upper-arm Arm sum 106.6 vs ForeArm-dominant
  1,770 verts; 4,429 dust influences <0.01. The earlier repair made bones
  non-zero but not load-bearing, so chest/clavicle/hip motion barely moved mesh.
  That plus 11k verts vs Leo 34k / Leopard 550k is the "crushed Classic".
- Dead: Classic family all 27 finger bones + both ToeBase (toe joint at heel,
  z=-0.131 behind ankle z=0.028). Leo ToeBase alive but token (34/43 verts,
  sum 5.0/8.6). Leopard no dead bones, fingers/tail/toes weighted.
- Motion (local joint range, 29 show clips, identical retarget all attires):
  Spine1 and Spine2 local range 0.0 deg in every clip (Leo Chest 0.0): all
  spine+chest bend was dumped into Spine alone (max 98.3, median 49.1).
  Report "Chest world turn" was inherited, chest itself never bent.
  ToeBase 0.0 everywhere; fingers 0.0 in show clips; Leopard Tail1-4 0.0;
  Leo/crimson/bronze tail mesh rigid-weighted to Hips (Leo 847 verts sum 834,
  crimson/bronze 481-vert BezierCurve tail sum ~363) with no tail bones.
  Wrist (Hand) median local range 1.5 deg, >5 deg in only 74/174 clip-attires.
  Core full-body motion otherwise real: intro/win/neutral hips/spine/neck/arms/
  legs all turn (medians 15-76 deg); t3_crouch_hold is a near-static hold
  (median 3.9) by source design.
- Posture: Leo skeleton is NOT hunched (spine chain exactly vertical, 0.0 deg);
  the hunch read is mane/head mesh + low shoulder joints (y1.385 vs neck
  y1.554) + simpler 21-joint skeleton (no Spine1, no fingers). Leopard IS
  hunched in skeleton: Spine2->Neck 29.4 deg forward, Neck->Head 33.6 deg,
  head 10 cm ahead of hips. Classic family uniform 8.3 deg forward lean
  (authored stance, left alone).
- Stray weights (>0.45 m from bone segment, w>0.05): classic 167 (sum 13.3),
  leo 889 (844.4, mostly tail-to-Hips), crimson/bronze 517 (363.3, tail),
  leopard 0. Leo L/R asymmetry: RightArm dominant 1,894 vs LeftArm 913.

## Fixes applied (out/glb/*.glb, tools/fix.py, all 6 attires)

1. Chain proximity reweight (torso/arm/leg, segment-distance gaussian) +
   30% blend back to authored + 10 rounds topology (Laplacian) weight
   smoothing + dust prune <0.01 + renormalize. Classic weight-sums:
   Hips 25.6->204, Spine2 74.9->221, Neck 69->284, LeftArm 107->258,
   clavicle 15.5->40; dust influences 4,429->0 (Leo 712->0, Leopard 40,696->0).
   Leo Hips sum 3,249->2,082, LeftArm 884->1,362, ToeBase 5->257.
   Leopard weights untouched except dust prune (already balanced).
2. Classic toe joints relocated heel->forefoot (z -0.131 -> +0.188, y 0.02),
   IBM + anim translation updated, forefoot weight transferred (ToeBase sum
   0->20.8/side classic, Leo 5->257 with boost). Rest pose unchanged exactly.
3. Finger weights assigned from Hand by proximity: dead bones classic family
   29->12 (ring/pinky remain dead: glove is effectively a mitten, those
   segments sit inside glove mass that nearest-segment assigns to index/middle).
4. Spine bend split across Spine/Spine1/Spine2 (Leo Spine/Chest) by
   telescoping delta transport: chest world orientation preserved
   (max error 0.53 deg over sampled intro/heavy/neutral/walk, interp only).
   Spine1/Spine2 local median 0->16.4 deg, >5 deg in 130/145 clip-attires;
   Leo Chest median 0->24.6. Wrist split 15% of forearm delta into Hand
   (median 1.5->11.5 deg); toe split 20% of foot delta (median 0->9.7,
   max 25.2). All splits applied to every clip in file (incl Leo's 25 own
   and classic Idle/Run/Walk).
5. Tail bones Tail1-3 added to Leo/crimson/bronze fitted to existing tail
   mesh (Leo 1,446 tail verts, crimson/bronze 481), tail weight transferred
   off Hips (stray weight Leo 844->429, crimson 363->128); tail sway channels
   on all tail attires incl Leopard Tail1-4: lagged hips delta + 0.45 Hz sine,
   clamped 32 deg/joint. Tail1 median range 0->10.3 deg.
6. Finger curl channels (classic+leopard): fist in heavy/medium/light/block/
   win (26-38 deg envelope), slight in intro; index range median 7.7 deg.
   Procedural secondary, labeled as such.
7. Leopard neck pitch correction -17 deg (rest + all clips, IBM kept):
   Neck->Head 33.6->16.6 deg, head lifts/back; rest max vert move 6.96 cm
   (intended, only attire whose rest changes; others rest diff 0.0 m exact).

Validation: weight sums still exact, 0 off >1%; edge-stretch in t3_heavy
(edges >5 mm): classic p99 2.16->1.86, Leo p99 1.84->1.70, frac>1.5 classic
2.9%->3.4%, Leo 1.65%->1.65% (first unsmoothed reweight was worse, p99 2.83;
smoothing fixed it). All 29 show clips present in all 6 attires with identical
names/durations; heights 1.75 x5 + Leo 1.85 (swap-compatible, Leo 10 cm taller
with mane).

## Proof
- out/pantera_laneA_all6.mp4 — all 6 attires synced grid, intro_a + walk x4 +
  t3_heavy x2 + win_a, 12 fps (on twos), labels on frame.
- frames/before_sheet_*.png, frames/after_sheet_*.png (rest front/side,
  intro, neutral, heavy) eye-checked: poses intact, no explosions, Leopard
  head lifted in side view, tails present.
- out/audit.json (before), out/audit_after.json, out/validate.json,
  out/fix_log.json; fixed GLBs in out/glb/ (classic 10.0 MB, leo 5.7,
  leopard 49.3, snow 9.5, crimson 17.6, bronze 17.5).

## Remaining defects / honest %
- Classic family still low-poly (11k verts, mitten gloves): ring/pinky finger
  bones dead (12 dead total), finger curl is procedural, not source mocap.
- Leo still simpler skeleton (no Spine1/fingers; Root dead), mane-driven
  hunch read remains (mesh, not skeleton), 10 cm taller than other attires.
- Tail sway + finger curl are procedural secondary motion, not source clips;
  crimson/bronze/Leo tail chain is 3 fitted bones, not authored rig.
- Leopard still 550k verts/48 MB show file (decimate was 0.2 of 1.38M);
  Spine2/Neck dominant counts low (379/19) though weight-sums healthy.
- No Blender verification (binary vanished); GLBs validated by own parser/
  renderer + audit, not yet re-imported in Blender/Godot by coordinator.
- Percentages: rig/weights 90 -> ~94 (core bones load-bearing, toes/tails/
  most fingers alive; mitten fingers + Leo simplicity cap it). Full-body
  motion 85 -> ~92 (spine/chest/wrist/toe/tail/fingers now move in all clips;
  secondary motion procedural). Attire swaps 85 -> ~90 (same 29 clips/durations
  all 6, heights matched except Leo; not yet proven in show composite).
  Not 100: no in-engine/show proof, ring/pinky dead, Leo skeleton simpler.
