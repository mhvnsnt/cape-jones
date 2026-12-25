# Lane A — Cape Jones walk: where it came from, masculine fix, floor tracking

Owner verdict Dec 19 13:28 CST: dojo walk ankles bent up standing on heels,
no floor-tracking foot IK, walk feminine, where did it come from, fix masculine.

## 1. Audit — named source of the current walk (measured, audit_current.json)

Chain proven from clip `extras` in `cape-jones-spawn-walkfix.glb`:
`walk` = **CMU Graphics Lab mocap 02_01 frames 104–236 @120fps** (extras on
`walk_legacy_hunched_option`, cj_speed 1.216) → `walk_clean` (channel edit of
that CMU walk) → `walk_clean_r4` → `walk_default_r7` (extras: derived_from
walk_clean_r4, cape shoulder-push only) → `walk_default_ik` (foot_ik.py bake).
Idle likewise CMU 18_08 → idle_r4 → idle_default_r7 → idle_default_ik.
So the default walk was never a Jones/Tekken walk: it is retargeted CMU mocap
with channel edits, and its gait traits measured feminine:

| metric (240 samples) | walk_default_r7 | walk_default_ik (shipped default) |
|---|---|---|
| ankle X separation mean / min | 0.078 / 0.051 m (feet on centerline; hip joints are 0.196 apart, rest ankles 0.274) | same |
| pelvis roll peak-to-peak | 15.4° | 15.4° |
| pelvis yaw pp / shoulder yaw pp | 11.0° / 3.4° | same |
| hip X sway pp | 0.024 m | 0.032 m (foot_ik weight shift added sway) |
| hand swing pp | 0.27–0.29 m, elbows near-straight 146–165° | same |
| stance sole pitch (toe-up +) | mean +15–16°, heel sunk to −0.069 m | **mean +32–34° toe-up, stance tip 0.135 m above floor, heel −0.064 m — standing on heels** |
| idle_default_ik sole pitch | — | **+41° toe-up, tip 0.132–0.139 m up, heel below floor** |

Root cause of heel-standing: foot_ik.py flattened heel→toe pitch about world X
with the wrong sign/magnitude and grounded the lowest TOE joint to 0.012 m,
rotating the foot toe-up instead of flat. The r7 source already had ~+16°
stance pitch and sunk heels; the IK bake made it worse, not better.

## 2. Masculine source — Tekken bank check (tekken_audit.json)

Preferred route was a Tekken male (kin/King) walk source-exact retarget.
Evidence it is not usable from held material: held banks are kinrotsm.arc
(King), dncrotsm.arc, common.arc. Every named walk clip in the only held move
table (dnc, 22 walk rows incl. common-bank kmwg_kyon_walk) is **0x64
compressed**. The 0x64→pose path (t7_anim64_to_c8.py) requires the game's own
sampler (tools/exe_re/emulate_sampler.py + TekkenGame-Win64-Shipping.exe),
neither held here; per TEKKEN-SHOW-WAVES.md 0x64 clips pose crumpled without
it and no guessed rotation ships (correct-first-time gate). The only decoded
King clip held is the 0xC8 kamae fighting stance — not a walk/idle.
Therefore: **parametric masculine rebuild, clearly labelled** in clip extras,
built on Jones's own skeleton (upper-body base = idle_default_r7 mean pose,
fingers/jaw/cape/morph channels phase-resampled from r7 clips, legs two-bone
IK). If the exe sampler lands later, a King fwalk retarget can replace it
through the same gate.

Masculine gait parameters: ankle X ±0.115 m (separation 0.23–0.24 vs 0.078),
pelvis roll 7.0° pp (was 15.4), pelvis yaw 8.0° pp, hip sway 0.028 m pp,
arm swing ±26° opposite legs (hand swing 0.356 m pp, elbows 133–151°),
upright spine 5° lean, chest counter-yaw, head level, toe-out 6°,
cycle 0.933 s, speed 1.12 m/s (cj_speed_mps in extras), stance 62%.
Idle: wide stance ankles ±0.160 m, toe-out 8°, feet flat planted, arms down
slightly out, elbows ~148°, breathing/weight-shift only.

## 3. True floor-tracking bake (gate_results.json, PASS)

Ankle trajectory is defined by the **planted sole pivot**, not ankle keys:
heel strike (pitch +16° toe-up, heel planted) → loading to flat (0–10% cycle)
→ flat foot whole-sole planted (10–42%) → heel rise rotating about planted
ball with toe segment solved flat on floor (42–62%) → toe-off pitch −38° →
swing dorsiflexion, toe clearance, strike pitch restored. Planted pivot
moves backward relative to root at exactly ground speed (1.12 m/s) through
contact; swing ankle end-slope equals ground speed so strike does not skate.

Measured gate (480 samples walk / 240 idle, both feet):
- sole contact |y| max: loading heel 0.0003 m, flat heel/ball/tip ≤0.0004 m,
  heel-rise ball ≤0.0017 m, heel-rise tip ≤0.0018 m (tolerance 0.010)
- flat-phase sole pitch ≤0.012° (no heel-standing); pitch range −38.1°..+16.1°
- planted-pivot skate error max 0.013 m/s (tolerance 0.08)
- swing toe clearance min 0.032 m; sole sink min −0.0004 m (no floor penetration)
- knee stance 129–169° (no hyperextension), swing min 114°
- idle: heel/tip |y| ≤0.0004 m, pitch ~0°, ankle movement ≤0.000014 m (planted)
- loop gap 0.0 m; aliases walk/idle repointed to masc clips (channel-identical);
  campy_hunched_walk / campy_walk untouched; old walk_default_ik/idle_default_ik kept

## Output (not landed to GitHub — parent integrates)
- `cape-jones-spawn-walkmasc.glb` (47,357,248 B, sha256
  aad6064e575fb0f5a827be30482c7a7adcbc227738fadcc7871376b009e981f5)
  = walkfix GLB + `walk_default_masc` (120fps) + `idle_default_masc`,
  `walk`/`idle` aliases repointed, campy hunched option kept, cape morphs 80.
- Scripts: audit_current.py, tekken_audit.py, build_masc.py, gate_masc.py,
  glb_lib.py, render_contact.py (+render_lib_masc.py adapted from render_lib3)
- Evidence: audit_current.json, tekken_audit.json, gate_results.json,
  contact_sheet.png (front/side, new vs old walk+idle; eye-checked: new feet
  flat/wide, arm swing opposite legs; old idle toes visibly up on heels)

## Ranked next
1. Parent: land GLB + swap Spawn/dojo default model, play-test walk speed
   1.12 m/s against actor move speed (root-motion match is baked at 1.12).
2. If owner wants a real Tekken King walk instead of parametric: pull the
   exe sampler route (GRE t7-shipping-exe) and retarget kin fwalk through
   dnc_source_exact_retarget gate + this floor gate.
3. Run clip still CMU 02_03-derived; same audit/treatment if owner flags it.
