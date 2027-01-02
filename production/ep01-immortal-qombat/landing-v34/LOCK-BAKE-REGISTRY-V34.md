# Cape Jones lock / bake registry — V34 — Muse Fringe

Jan 1, 2027. Owner law: lock approved, bake what should be baked,
don't bake what shouldn't, lock what should, don't lock what
shouldn't. No regress walk/movement. Pull Tekken 8 King fixed material
for broken Pantera, swap out, stop hand-tooling untouched stuff.

## LOCKED — exact, never modify, transitions/placement around only
- Cape model `cape-jones-spawn-walkmasc-capecloth-frontfix.glb`
  (V22/V27/V28 perfect), cape cloth physics (owner liked, locked).
- Pantera model `classic_V6_warpfix.glb` (V22 perfect warpfix).
- Cape `walk_default_masc` / `idle_default_masc` (approved walk).
- Pantera King `walk` clip exact as authored (no hips lock, no
  overlay, no ground clamp — V33 modifications removed).
- Pantera King `neutral` idle exact (swapped in, see BROKEN below).
- Pantera `intro_a/intro_b/intro_c` cutscene gestures exact.
- Fight segment exact V31 frames (Lars Cape left, King Pantera right,
  King chain, Pantera wins) — composited over V34 arena, not re-posed.
- Verbatim dialogue lines only. No combo counter. HUD health/timer
  pops at fight marks only. Flat temple card reference only.

## BROKEN — swapped out, never use
- Pantera GLB `Idle`: feet -0.10..+0.47m, hips y 0.77..1.33,
  knee/elbow flexion sign opposite all King clips. Root cause of
  backward limbs with V33 hips-lock. Replaced by King `neutral`.
- Pantera GLB `Walk` (capital): literal T-pose. Never use.
- V33 temple arena: LOW QUALITY version, saved labeled
  `temple-arena-3d-LOW-QUALITY-v33.glb`, superseded by V34 arena.
- Hand-built flat procedural effects (V29): banned, removed V30.

## BAKED — should be baked (static, correct to bake)
- Arena AO at column bases / floor edges, stair edge pink light,
  lamp reflection streaks, slab seams, stepping stones: baked into
  V34 arena geometry/vertex color (static stage, Tekken 8 baked-GI
  stage standard).
- Plate texture crops on arena geometry (approved card look).

## NOT BAKED / NOT LOCKED — dynamic, keep live
- Cape cloth simulation (live, owner locked the look not a bake).
- Lighting: key/rim/pink point lights/specular/fog/bloom computed
  per frame in render_v34 (camera moves, reflections must move).
- Contact shadows follow fighters. Camera, HUD, subtitles live.
- Joint-limit gate runs every frame (not baked verdicts).

## Tekken 8 King material state, exact
- Held/wired: King/Lars decoded clip banks used in V31 fight
  (stance, moves, reactions, Rolling Death Cradle pair chain),
  King `neutral/walk/intro_*` in Pantera GLB, frame data 43/43,
  pre-done toolchain registry (retoc/FModel/mappings) Dec 30.
- NOT held: Tekken 8 content bytes 0/7 classes (meshes, AnimSequence
  clips, arenas, audio, PhysicsAsset limits, IK rigs, Niagara).
  Owner owns T8 Xbox, no PC; readable PC copy is owner money word.
  No pirated packs, no AES keys, no fake claim. Joint limits applied
  are anatomical King-standard flexion-sign/angle gates measured on
  held King clips, named as such, not claimed as extracted T8
  PhysicsAsset values. Extraction day = drop-in via registry route.

— Muse Fringe
