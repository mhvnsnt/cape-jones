# Cape Jones Tripo — Round 4 animation upgrades (Dec 18, 2026)

Built on the round-3 GLB (`laneB/work/cape-jones-tripo-rigged-walks.glb`, cape-jones main
5dc8fef4). Existing material only: channel edits on a copy, no new mesh, no redraw, no paid
generation, nothing pushed (coordinator lands). **All 10 existing clips are preserved
byte-identical** (verified: first 10 animation objects, meshes, nodes, skins unchanged;
original binary chunk is a prefix of the new one). Upgrades ship as new `*_r4` clips plus a
procedural viseme set, so nothing from round 3 can regress.

Output GLB: `cape-jones-tripo-rigged-round4.glb` (13.9 MB, sha256
`c4634dea90339655451063675b3e4f16656cc4ac7f5c848d911126fe193ebdf9`, 27 animations).
Proof: `proof/cape-jones-round4-proof.mp4` (labeled segments), `proof/contact_sheet.png`.
Numbers: `reports/metrics.json` (before/after), `reports/build_report.json`.
Scripts: `scripts/build_round4.py`, `scripts/metrics_round4.py`, `scripts/render_proof.py`,
`scripts/label_frames.py` (+ copied `fk.py`/`glb_lib.py` from laneB).

## What exists to work with (measured)

- Only morphs in the whole GLB: `blink_L`/`blink_R` on `CapeJones_Eyes`. **No lip/viseme
  morphs, no eye bones.** Mouth = Jaw bone + MouthCavity/TeethUpper/TeethLower/Tongue meshes.
  So visemes here are procedural jaw-only and labeled as such in clip names/extras.
- Jaw was static (2-key) in idle/walk/run/wave and both round-3 walks. **Round-3 finding:
  the comedic/campy jaw edit never landed** — `build_walks.py` only wrote edited values into
  full-length channels, and Jaw was 2-key, so the shipped comedic walk had a closed jaw
  (measured 0.0°). Round 4 bakes jaw as full keys: comedic_r4 agape 10°±2, campy_r4 3.5°±1.
- Cape: 88 bones (`cape_{00..10}_{0..7}`, second index = down-cape), flat children of Spine2,
  baked cloth via translation+rotation+scale. Scale stretch was the distortion tell.

## 1) Blink + jaw baked, visemes

| clip | blinks baked | jaw open max before → after |
|---|---|---|
| idle_r4 | 3 (0.7/2.0/3.2 s) | 0.0° → 2.2° procedural micro-motion |
| talk_gesture_r4 | 3 (0.5/1.7/2.9 s) | 10.6° → 12.4° (existing flaps ×1.25, cap 13°) |
| wave_r4 | 2 | 0.0° → 2.3° |
| react_laugh_r4 | 2 at 0.75 strength (squeeze) | 15.9° kept |
| campy_r4 / comedic_r4 | — (1.1 s loop, blink would repeat too often) | 0.0° → 4.5° / 12.0° |

Blink profile: close 90 ms, hold, release by 300 ms, weight 0 at both loop ends.
Visemes: `viseme_{A,E,I,O,U,MBP,FV,S}_procedural_jawonly` (0.7 s jaw clips, A=14° E=6° I=4°
O=10° U=7° MBP=0° FV=2° S=3°) + `viseme_sequence_procedural` (A E I O U MBP FV S at 0.45 s
each on the idle_r4 body, with blinks). Honest limit: without lip morphs, O/U/FV/S differ
only in jaw opening — they are timing/amplitude placeholders for a future lip-morph pass,
not real mouth shapes.

## 2) Foot planting (baked hips + two-bone leg IK) and loop-close

Method: per-frame hips-height share + analytic two-bone IK extending the stance leg toward
toe-joint target 0.016 m (rest ToeBase joint is 0.014 m, sole at 0), gated by each foot's
height above its own stance minimum (flight/swing preserved), authored foot orientation
restored after IK. This is baked into the clips; it is not a runtime IK rig.

Toe-joint minimum height before → after (m): idle L 0.043→0.015 R 0.036→0.019;
talk L 0.043→0.015 R 0.035→0.018; wave L 0.049→0.016 R 0.034→0.016;
laugh L −0.000→0.013 (3 penetration frames → 0) R 0.034→0.013;
run L 0.028→0.014 R 0.038→0.014 (flight peak unchanged, min-toe max 0.158→0.157);
walk_clean L 0.044→0.017 R 0.035→0.015; campy L 0.027→0.014 R 0.031→0.013;
comedic L 0.013→0.013 R 0.022→0.014.
Stance error (mean |toe−target| over toe<55 mm frames, includes heel-strike/toe-off so it
is not zero even when planted): idle L 2.84→0.06 cm, talk L 2.92→0.08, walk_clean L
3.26→1.06, run L 2.08→1.23. Full table in `reports/metrics.json`.
IK reach shortfall (leg cannot fully extend to target, hips share covers the rest) max
1.1 cm on walk_clean_r4, ≤0.9 cm elsewhere.

Loop-close: last K frames smoothstep-blended toward frame 0, then frame 0 appended as the
loop key (cycle duration becomes N/30 s). Max rotation loop gap before → after:
run 14.95°→0.0°, wave 5.02°→0.0°, react_laugh 3.23°→0.0°, talk 3.09°→0.0°, idle 0.52°→0.0°
(translation gap run 20.0 cm→0). Walks were already loop-closed in round 3 and were not
re-blended. Honest cost: the blend redistributes the discontinuity over the last
5 frames (run) / 12 frames (4 s clips), slightly easing the end of those clips; run mean
torso lean moves 6.2°→6.9° for this reason.

## 3) Cape scale cap + secondary motion (not a re-simulation)

Scale soft-cap on every r4 clip: untouched within ±12%, asymptote ±18%.
Max cape bone scale deviation: idle 57.7%→18.0%, talk 57.6%→18.0%, laugh 53.1%→18.0%,
wave 30.8%→18.0%, run 18.9%→16.9%, walks 5.9% unchanged. Fraction of cape scale values
beyond ±20%: 0.57–0.68% → 0 in the 4 s clips.
Distortion check (skinned edge stretch, sampled frames): cape tear fraction idle
0.00000→0.00000, walk_clean 0.00059→0.00059, comedic 0.00059→0.00078, run 0.00080→0.00027;
body tear fraction essentially unchanged (idle 0.00179→0.00179, comedic 0.00294→0.00292).
All far under the repo gate tear floor 0.4%.

Secondary motion on walks/run (procedural): gravity counter-pitch growing down the cape
(comedic 17° at the bottom row, campy 6.5°, run 2°, walk_clean 0°) + lag behind Spine2
pitch + phase-locked sway/bounce. Cape bottom-row mean position before → after:
comedic y 1.032→0.732 m, z 0.893→0.793 m (cape was rotated up behind the hunched back by
the copied walk channels; it now hangs down/back); campy y 0.651→0.549, z 0.773→0.700;
run y 0.657→0.622; walk_clean y 0.479→0.465 (hips drop only). This is a bone-space
approximation — no cloth solver, no self-collision, cape can still intersect the body at
extreme hunch, and the top row is only lightly moved (attached at shoulders).

## Honest defects / remaining gaps

- Visemes are jaw-only (no lip morphs exist); blink is the only facial morph. A real
  mouth pass needs authored lip/cheek morphs on the Body mesh.
- Foot planting is baked per clip, not runtime IK; stance error ~1 cm remains on
  walk/run by the toe<55 mm definition (heel-strike/toe-off frames), and wave/laugh
  weight-shift feet are only partially planted by design.
- Cape secondary is procedural bone motion, not a cloth re-sim; no collision guarantee.
  Cape material still single-sided, no tangents, duplicate texture sets (round-3 list).
- Loop-close blend eases the last frames of run/wave/laugh/talk/idle_r4; originals kept
  if the unblended endings are preferred.
- Fingers still static in every clip (Pantera lane owns ring/pinky; Cape fingers untouched
  this round). No strafe/backpedal/turn/jump/land, no transitions.
- File grew 9.7 MB → 13.9 MB (17 added clips, mostly full-length channels). Coordinator
  may want channel sharing/pruning before repo landing.
- Blender 4.0.2 import verified (all 27 actions, blink shape-key actions attach to
  `CapeJones_Eyes.001`); the round-3 gate name-match issue (`CapeJones_Eyes` EMPTY vs
  `.001` mesh) still applies to any weights-channel clip and needs the gate fix noted in
  laneB's report before landing.
- Proof render is Cycles 1-sample (Eevee headless EGL fails on this VM): grainy, but
  movement, blinks, jaw, foot contact and cape hang are readable. Eye-checked contact sheet: blink closes the white eye slits, viseme A opens the jaw/mouth cavity vs MBP closed, feet contact the ground in walk/campy/run stills, cape intact with no visible tearing; comedic cape still trails high behind (inherited walk cape sim) though its bottom row hangs 30 cm lower, and idle head stays down-turned per source mocap.
