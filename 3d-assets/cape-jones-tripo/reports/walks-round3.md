# Lane B — Cape Jones Tripo/Spawn rig (Dec 18, 2026)

Scope honoured: work only in `~/workspace/cape-pantera-100-dec18/laneB/`, no repo push,
nothing run from `~/workspace/spawn-pull-2026-12-18`, 3D stays 3D, existing material only
(channel edits on a copy of the rigged GLB; no redraw, no new mesh).

Source pulled via `gh` from `mhvnsnt/cape-jones` `3d-assets/cape-jones-tripo/`:
rigged GLB (9,096,532 B, sha256 `cc3ceeb1…ab595`), clips json, README, gate + thresholds,
reports (gate-result PASS, cloth, retarget, shoulder before/after, verify), proof mp4.

## Audit (measured from the GLB itself)

- Skeleton: 140 skin joints = 52 body (49 Tripo humanoid + Jaw + 2 shoulder helpers) + 88 cape.
  Mixamo names, clavicles, fingers. Asymmetry inherited from Tripo: Left pinky/thumb have
  2 segments, Right thumb has 3, Right pinky 2. No twist bones, no toe2, no eye bones.
  Character faces −Z (glTF), 1.75 m, T-pose rest, shoulder width 0.624 m.
- Meshes: Body 64,584 v / 104,076 tri; Cape 23,559 v; Eyes 684 v; MouthCavity/TeethUpper/
  TeethLower/Tongue 559 v each (distinct geometry). No Icosphere in the GLB (that was in the
  older verify report; README "140 bones" is correct, verify's 138 was stale).
- Weights: all normalised, 0 zero-weight verts, max 4 influences (no JOINTS_1).
  Body mean 2.13 influences >0.01, 41% single-bone. Head carries 33.5% of body weight-mass,
  Jaw 6.5% (chin/lower face rides the jaw — good). Cape: Spine2 + all 88 cape bones used,
  mean 3.38 influences. Eyes 100% Head; lower teeth/tongue 100% Jaw; cavity split Head/Jaw.
- Clips (6): idle, walk, run, wave, talk_gesture, react_laugh — all 140 nodes ×
  translation/rotation/scale = 420 channels each, mostly static 2-key filler.
  Fingers are static (2-key) in every clip. Jaw moves only in talk (10.6°) and laugh (15.9°).
  **Blinks were morph-only: zero `weights` channels in any clip, so nothing ever blinked.**
  Loop gaps (last→first key): walk max 9.78° (RightArm), run max 14.95° (LeftLeg) — a pop
  on loop in engines that wrap at clip duration; gate never checked this.
- Cape/cloth: 88 bones all flat children of Spine2 (not chains), baked cloth via
  translation+rotation+scale per bone. Scale stretch is the distortion tell: walk max 5.9%,
  but idle cape bone Y-scale reaches 1.577 / 0.653 (+58%/−35%). Cape material single-sided
  (backface-culled), no tangents anywhere. Duplicate texture sets embedded (CJ_Body and
  CJ_Tripo each carry colour/normal/ORM 2048/1024 — ~0.5 MB waste).
- Mouth/blinks: blink_L/blink_R sparse morphs on Eyes (313/371 verts moved, max disp
  1.85/2.04 cm, 88% squash per gate). No lip/viseme morphs; mouth = Jaw bone + cavity/teeth/
  tongue meshes. Jaw sign verified by FK: local −X opens (lower teeth drop).
- Walk baseline (FK): torso fwd lean −0.6° mean, spine bend 7.4°, elbow flex L37°/R29°,
  hands 0.94 m high, 0.48 m from chest centre, shoulder protraction 0.032 m, hips 0.995 m,
  stride separation max 0.68 m, min toe-joint height 0.035 m (feet float ~2 cm over rest
  contact; no foot IK).

## Built (in `work/cape-jones-tripo-rigged-walks.glb`, original 6 clips untouched)

Method: world-space additive rotation deltas on the existing walk channels, phase-locked to
the mocap arm swing; shoulder helpers re-set to half the arm world delta (the rig's own
construction rule, so shoulder skin does not tear); seamless loop key appended
(34 keys @30 fps, 1.1 s, loop gap 0.0°); cape channels copied unchanged (cape follows
Spine2 rigidly in back-space — **not re-simulated** for the new torso poses).

| clip | torso lean | spine bend | elbow flex L/R | hand height | shoulder protraction | hips | min toe |
|---|---|---|---|---|---|---|---|
| walk (existing) | −0.6° | 7.4° | 37°/29° | 0.94 m | 0.032 m | 0.995 m | 0.035 m |
| **walk_clean** | −0.6° | 7.4° | 37°/29° | 0.94 m | 0.032 m | 0.995 m | 0.035 m |
| **bended up comedic arms and walk - fixed campy** | 8.7° | 16.8° | 70°/62° | 1.04 m | 0.067 m | 0.983 m | 0.027 m |
| **bended up comedic arms and walk** | 24.8° | 33.9° | 97°/90° | 1.11 m | 0.126 m | 0.965 m | 0.013 m |

- `bended up comedic arms and walk` — the saved funny Spawn walk: torso bended up
  (Hips/Spine/Spine1/Spine2 pitch 8/11/11/9° fwd), shoulders protracted 20° + shrugged,
  elbows bent up (forearm +72°±14 pump), wrist flop, jaw agape 10°, crouch −3 cm with
  knee compensation. Intentionally crunched — this is the named funny version.
- `bended up comedic arms and walk - fixed campy` — crunch fixed, camp kept: lean cut
  24.8°→8.7°, spine bend 33.9°→16.8°, head level (neck/head counter-rotation), elbows
  still bent up but out at 18° abduction and clear of the torso, swagger twist ±7°,
  sway and arm pump kept.
- `walk_clean` — separate clean walk: upper-body jitter smoothed (30% toward neighbour
  average), legs/hips/cape/foot-plant untouched, loop pop removed.
- `blink` — new weights-channel clip driving blink_L/blink_R (0→1 in 90 ms, hold, release
  by 300 ms). Blender 5.3.1 imports all 10 actions including blink.

## Distortion check (skinned edge stretch, all frames; gate tear floor 0.4%)

| clip | body tear frac max | body edges >1.5× | cape tear frac |
|---|---|---|---|
| walk (existing) | 0.189% | 4.04% | 0.059% |
| walk_clean | 0.189% (no worse) | 4.05% | 0.059% |
| fixed campy | 0.228% | 4.39% | 0.059% |
| bended up comedic | 0.294% | 5.09% | 0.059% |

All under the repo gate tear floor. Pre-existing worst single edge stretches 18× (fused
seam/finger area) in every clip including the original — not introduced here.

## Honest scores (user's: rig 92, motion 88, cloth 85, mouth/blinks 85 → 100)

- Skeleton/rig: **92 → 92**. Audited, not restructured (existing-material rule). Gaps:
  finger asymmetry, no twist bones, flat cape bone hierarchy, duplicate textures,
  single-sided cape, no tangents.
- Full-body motion: **88 → 91**. Walk family complete (clean / fixed campy / comedic),
  loop pop fixed on walks, blink clip added. Still missing: finger motion, foot IK /
  ground contact (2 cm float), loop gaps in run/other clips, strafe/backpedal/turn/jump/
  land, transitions.
- Cloth/cape: **85 → 85**. Verified no worse; not re-simulated for new poses, idle scale
  stretch +58% remains, no self-collision guarantee at comedic hunch (cape follows back).
- Mouth/blinks: **85 → 88**. Blinks now actually driven by a clip; jaw used in comedic.
  Still no lip/viseme shapes, blink not baked into idle/talk loops, teeth/tongue simple.

Not 100. Next ranked: (1) bake blink + jaw idle into idle/talk loops and add viseme morphs;
(2) foot IK / ground-contact pass + loop-close run/wave/laugh; (3) re-sim cape cloth for
comedic/campy torso poses and cap bone scale stretch; (4) finger curl animation per clip;
(5) rig tidy (dedupe textures, cape double-sided, tangents) — needs his go since it touches
the shipped GLB, and landing any of this in the repo was out of scope for this lane.

## Files (all under `~/workspace/cape-pantera-100-dec18/laneB/`)

- `work/cape-jones-tripo-rigged-walks.glb` — GLB copy + 4 new clips (10 total)
- `proof/cape-jones-walks-proof.mp4` — mesh (Blender Cycles) + skeleton front/side, 3 walks, 1 loop each, 12 fps, 3.25 s, 720x450
- `proof/still_*.png`, `proof/skeleton_sheet.png` — eye-check stills
- `reports/walk_clips.json` — named clip data + parameters + measurements
- `reports/walk_variant_metrics.json`, `reports/distortion.json`, `reports/baseline_metrics.json`, `reports/audit_raw.txt`
- `work/build_walks.py`, `work/distortion.py`, `work/audit.py`, `work/fk.py`, `work/glb_lib.py`, `work/render_blender.py`, `work/skeleton_video.py`
- `src/` — pulled GLB/clips/reports/gate/proof mp4 (unmodified)

## Gate check on the new GLB (Blender 5.3.1, repo gate script)

Original GLB: GATE PASS. New GLB: GATE FAIL with only
`missing meshes: ['CapeJones_Eyes']` / `eyes have no shape keys`.
Cause is the Blender glTF importer, not missing geometry: because the `blink` clip
animates morph weights, the importer turns the Eyes node into an EMPTY named
`CapeJones_Eyes` with the actual mesh as child `CapeJones_Eyes.001` (shape keys present,
verified by object listing). The gate matches meshes by object name, so it misses it.
Before landing in the repo, either fix the gate to match by mesh-data name / prefix,
or ship `blink` separately. All other gate checks (skeleton, cape, clips, tear, poke,
shoulder, textures) passed on the new GLB. Reports: `reports/gate_new_glb.json`,
`reports/gate_orig_glb.json`.
