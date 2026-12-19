# Cape Jones lane A — collider rig + XPBD cape + idle fix (Dec 19)

Nothing pushed. Parent lands. Source: round8 GLB
`~/workspace/cape-pantera-round8/cape/cape-jones-tripo-rigged-round8.glb`
(3D/Spawn context only; 2D cut untouched).

## Deliverables (this dir)
- `cape-jones-tripo-rigged-idlefix-collider-dec19.glb` — 46,908,280 B,
  sha256 `611448913a79753e4aab05871f6f08446ff51578c524593d61f22c146a599d60`,
  79 animations (76 + 3 new, originals untouched):
  `idle_default_fixed_dec19`, `walk_default_fixed_dec19`,
  `walk_campy_bent_arms_OPTION_dec19` (campy = labelled option only).
- `proof/cape-collider-idlefix-proof.mp4` — 440x508, 246 frames, 10 fps,
  24.6 s, 9 segments (`proof/segments.json`): idle fixed front/back/back-close,
  walk fixed back/side, talk back, wave back, run back, campy OPTION back.
- `proof/contact_sheet.png` — 12 cells incl. shipped-vs-fixed idle/walk, eye-checked.
- `collider_rig_spec.json` — 18 colliders, radii measured from body mesh.
- `metrics.json` — full before/guide/after numbers.
- `scripts/` — cape_core.py (colliders, XPBD, idle fix), run_lane.py,
  render_proof.py, fast.py (morph-weights parse fix), glb_lib.py, raster.c.

## Root cause found (bigger than bent arms)
r7 "upright" clips pitch Spine1/Spine2 ~35° vs r6 (hunch). Cape bones hang
off Spine2, so idle_default_r7 cape is flipped forward through the body
(cape z-mean −0.15 vs +0.14 correct) and walk_default_r7 cape hangs through
the legs (z-mean +0.02 vs +0.34). Round-8 metrics only measured the
attachment row (bind y≥1.25), so whole-cape penetration was missed:
shipped free-cape collider penetration idle 24.3%, walk 22.0%.
Also: round-8 render9/fast.py mis-parsed morph weights (SCALAR flattened,
only 1 of 116 weights applied in proof renders); fixed in scripts/fast.py.

## Idle fix (law: bent arms ONLY campy, default upright)
Whole upper body (spine chain, neck/head, shoulders/arms, cape bones +
cape morph weights) transplanted from upright r6 donor
(idle_default_r6 / walk_default_r6), hips/legs/timing keep r7; then arms
aligned natural down with slight guard, hands in line with forearm.
Baked into GLB as local TRS keys for all Spine descendants.

Idle pose mean before → after: spine lean 7.8° → 4.0°, head_y 1.46 → 1.50,
elbow interior 162° → 171.6°, upper arm from down 8.1° → 7.2°,
forearm from down 18.0° → 10.7°. Round-8-shown idle_r6 (bent-up hand):
elbow 151°, forearm 25° from down — that pose now exists only as the
labelled campy option clip. Walk fixed: lean 6.6° → 1.5°, head_y 1.44 → 1.48.

## Collider rig (collider_rig_spec.json)
18 colliders: head/neck spheres+capsule, chest/abdomen/pelvis elliptical
capsules (rx≠rz; round capsule at chest width would float cape off back),
pelvis bar, shoulder spheres, upperarm/forearm/hand/thigh/shin capsules L/R.
Radii measured: dominantly-weighted body verts, mid-segment, p92 distance
to bone segment + 4 mm, capped, fitted inside costume surface
(torso rx×0.88/rz×0.84, pelvis rz×0.72, limbs ×0.86) because capsule
approximation overestimates a flat back. Examples (rx/rz m): head .099,
neck .056, chest .167/.113, abdomen .160/.113, pelvis .146/.097,
shoulder .077, upperarm .065, forearm .056, hand .045, thigh .090, shin .077.

## XPBD cloth (scripts/cape_core.py CapeCloth)
23,559 cape particles, 48,867 distance edges + 39,447 bending pairs
(rest lengths from authored drape), 2 substeps × 4 iterations @30 fps,
gravity −9.8, velocity clamp, attachment row pinned (2,389 verts,
bind y≥1.42 smoothstep from 1.30) to authored skinned+morph drape,
height-weighted kinematic guide to drape, elliptical-capsule pushout
(6 mm thickness, push capped 35 mm/pass, guide pre-projected out of
colliders), contact friction 0.55 (tangential velocity kill),
self-collision approx: spatial hash, bind-neighbour exempt, 12 mm min dist.

## Metrics: free-cape collider penetration % shipped → guide → XPBD
| Clip | Shipped | Guide | After | Att body-SD pen % guide→after | Edge p95 |
|---|---|---|---|---|---|
| idle_default_fixed | 24.318 | 1.182 | **0.000** | 1.90 → 2.75 | 1.107 |
| walk_default_fixed | 21.966 | 5.285 | **0.014** | 2.36 → 4.70 | 1.181 |
| talk_gesture_r7 | 5.790 | 5.790 | **0.046** | 1.37 → 4.04 | 1.344 |
| wave_r7 | 6.372 | 6.372 | **0.050** | 0.95 → 4.92 | 1.588 |
| run_r7 | 6.012 | 6.012 | **0.002** | 1.15 → 2.30 | 1.681 |
| walk_campy_OPTION | 3.211 | 3.211 | **0.003** | 1.08 → 2.85 | 1.222 |

All-cape collider pen after ≈4.6–6.3% is the pinned attachment row sitting
inside shoulder/head colliders by design (exempt from pushout).
Honest residual: attachment body-SD pen worsens after sim (pushout near
shoulders vs authored collar); wave/run edge p95 1.59/1.68 (stretch under
raised-arm/run drape). Self-collision pairs pushed 21k–52k per clip;
contact verts mean 1,074–1,639/frame (cape sensing body, not floating).

## Eye-check (contact_sheet.png)
Idle fixed front: upright, arms natural down, hands relaxed. Back: cape
full cover, buttocks poke-through hole from shipped drape gone. Back-close
collar seated. Walk fixed back/side: cape behind legs, no clip. Talk/wave/
run back: cape colliding around arms/shoulders, no large specks (small
left-shoulder speck talk/wave). Campy cell labelled OPTION, bent hand only
there. Idle side: arm down, cape behind, head slightly bowed in hood.
