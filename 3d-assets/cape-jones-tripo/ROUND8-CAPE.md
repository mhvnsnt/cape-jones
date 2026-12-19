# Cape Jones round 8 — cape defect fix

Nothing pushed. Coordinator lands this.

## Deliverables

- GLB: `cape-jones-tripo-rigged-round8.glb` — 38,108,916 B, sha256 `fbdd2064d9959f50b3b8aab52472332c78cb5e0f3b5873e92293ca3ba1d85d41`, 76 animations (same count as source)
- Proof video: `proof/cape-jones-round8-cape-proof.mp4` — h264 440x508, 223 frames, 6 fps, 37.2 s, 9 segments (walk_default_r7 back/side/front, idle back-close, talk back + back-close, run back, wave back, idle_default_r7 back)
- Contact sheet: `proof/contact_sheet.png` (before/after, eye-checked)
- Metrics: `reports/metrics.json` + `reports/metrics.log`; build: `reports/build_report.json`; solve: `reports/solution_meta.json`

Source: `~/workspace/cape-pantera-round7/cape-jones-tripo-rigged-round7-final.glb` (local final; parent cited repo `3d-assets/cape-jones-tripo/cape-jones-tripo-rigged-round7-final.glb` at bac68f8b42 — hashes not assumed equal). Original binary chunk preserved as prefix; body/eyes meshes unchanged; only cape morph targets, cape JOINTS_0/WEIGHTS_0, and cape weights channels on 22 clips changed.

## What was wrong

- Yoke crumple: shipped morph edge-stretch p95 2.34–2.52; delta gradient was unsmoothed, transition band bind y 1.15–1.25 worst.
- Body specks through shoulders + collar float: collar 100% Spine2-skinned, static morph cannot follow gesturing shoulders (helper moves ~90 mm relative to Spine2 in talk).
- Talk attachment penetration 6.6%, collar gap40 20.98%.
- Upright r7 clips had wrong/absent cape weights in final GLB: walk_default_r7 25.6%, campy walk_r7 28.3%, idle_default_r7 36.7%, wave_r7 49.8%, react_laugh_r7 50.4%, stances 39.5–48.9% attachment penetration. Hunched delta direction also hurts upright poses (mean cosine hunched vs upright required directions ~0.51).

## Method

1. Shoulder-aware reskin: cape Spine2 weight → Left/RightShoulderHelper, fmax 0.5, |x| smoothstep 0.10–0.30, y smoothstep 1.12–1.30.
2. Edge-stretch-constrained re-solve (L-BFGS-B, linearized signed distance, penetration hinge target +4–5 mm, collar float hinge >32 mm, edge-gradient energy, anchor/proximal, solve zone bind y ≥0.95, focal per-vertex weights in refinement).
3. Per-clip/per-phase correctives: shared morph = mean of solved totals (edge p95 1.391); corrective = total − shared. Phases: talk/laugh 4, wave 8, walk_clean/run/walk_default_r6/campy/campy_r7 3, others 1.
4. Hybrid basis: 18 hunched + 18 upright smooth RBF morphs, per-frame weights solved on top of phase delta (bounds −0.5…1.3, temporal regularization).
5. 77 morph targets total (1 shared + 40 correctives + 36 basis), sparse POSITION/NORMAL. Engine morph-count limit unknown — flag for coordinator.
6. Reuse: talk_gesture_r7←talk clothsim, run_r7←run clothsim, hunched options←their base clips.

## Metrics (round-6 method: body/cape ×2 subsample, signed distance to nearest body vertex)

Attachment penetration % before → after | collar gap40 % before → after (round-6 baseline) | morph edge p95 max after

| Clip | Att pen | Collar gap40 | Edge p95 |
|---|---|---|---|
| idle_r6_clothsim | 1.25 → 1.20 | 2.05 → 2.34 (r6 10.99) | 1.499 |
| walk_clean_r6_clothsim | 2.92 → 2.74 | 11.38 → 0.95 (r6 7.91) | 1.574 |
| run_r6_clothsim | 1.48 → 2.26 | 10.59 → 1.79 (r6 1.27) | 1.592 |
| talk_gesture_r6_clothsim | 6.60 → 2.71 | 20.98 → 1.97 (r6 6.60) | 1.621 |
| walk_default_r6 | 1.32 → 1.80 | 1.74 → 1.42 (r6 2.62) | 1.566 |
| idle_default_r6 | 1.44 → 1.30 | 8.63 → 0.26 (r6 2.54) | 1.529 |
| walk_default_r7 | 25.57 → 1.68 | 9.49 → 1.15 | 1.623 |
| campy walk_r7 | 28.27 → 2.11 | 5.55 → 1.05 | 1.608 |
| idle_default_r7 | 36.71 → 1.87 | 3.42 → 0.84 | 1.597 |
| talk_gesture_r7 | 6.60 → 2.71 | 20.98 → 1.97 | 1.621 |
| run_r7 | 1.48 → 2.26 | 10.59 → 1.79 | 1.592 |
| wave_r7 | 49.84 → 2.17 | 1.29 → 3.46 | 1.815 |
| react_laugh_r7 | 50.35 → 1.89 | 1.21 → 3.78 | 1.591 |
| stance_jojo_leanback_armsfolded_r7 | 45.85 → 1.29 | 4.83 → 0.47 | 1.632 |
| stance_hunchforward_armsfolded_r7 | 45.51 → 1.02 | 3.32 → 0.54 | 1.577 |
| stance_hand_on_hip_r7 | 41.24 → 1.50 | 1.84 → 0.09 | 1.553 |
| stance_heroic_hands_on_hips_r7 | 39.54 → 2.30 | 2.27 → 0.65 | 1.559 |
| stance_jojo_point_r7 | 48.90 → 1.48 | 4.21 → 0.21 | 1.592 |
| campy walk (+hunched option) | 2.87 → 2.95 | 11.38 → 0.89 | 1.564 |
| walk_default_r6_hunched_option | 1.32 → 1.80 | 1.74 → 1.42 | 1.566 |
| idle_default_r6_hunched_option | 1.44 → 1.30 | 8.63 → 0.26 | 1.529 |

## Eye-check (contact_sheet.png)

Before: ruffled/jagged yoke, large white body specks through shoulder line (walk_r7, idle_r7), talk collar floating.
After: yoke smooth, shoulder specks gone in walk/idle/idle_r7/run/front; talk collar seated with one small residual speck at left shoulder in the sampled frame; wave shoulder bunches with raised arm but no large specks; front drape clean, no reskin drag.

## Honest residuals vs goals

- Attachment penetration <2% all clips: NOT fully met. Met on idle, walk_default/idle_default (r6+r7), laugh, 4/5 stances. Above: walk_clean 2.74, talk 2.71, campy 2.95, run 2.26, wave 2.17, campy_r7 2.11, heroic stance 2.30. All far below shipped talk 6.6 / upright 25–50.
- Edge p95 <1.6: met on most; above on talk 1.621, walk_r7 1.623, leanback stance 1.632, wave 1.815. Shared morph 1.391 vs shipped 2.34–2.52.
- Collar float not worse than round 6: met on 5/6 baseline clips; run 1.79 vs r6 1.27 (shipped r7 was 10.59). Wave/laugh gap40 rose vs shipped (3.46/3.78 vs 1.29/1.21) because shipped had no cape morph at all (pen ~50%).
- GLB grew 25 MB → 38.1 MB; 77 morph targets may exceed some engine limits.
- Basis weights keyed at cached frames (step 2–3); metrics sample includes between-key frames, no separate step-1 audit run.

Scripts in `scripts/` (core8, solver3, basis, plan8, solve_all, refine, refine_phase, build8, metrics8, render8). Frame caches swept after verification; solution.npz/meta kept for rebuild.

## Residual pass (Dec 19, same paths, nothing pushed)

All residual targets now met in the round-6 metrics method (22 clips):
max attachment penetration 1.88% (<2), max morph edge p95 1.592 (<1.6),
run collar gap40 0.37% (r6 baseline 1.27, pre-residual 1.79).

- GLB: `cape-jones-tripo-rigged-round8.glb` — 46,112,968 B, sha256
  `50271e7655b09fb690c4ab9ad4ee7cf1e958d5ec917fd6376e40872acc9f32ce`,
  76 animations, **116 morph targets** (was 77; more phases — engine
  morph-count limit still unknown, flag stands).
- Proof: `proof/cape-jones-round8-cape-proof.mp4` — 440x508, 270 frames,
  6 fps, 45 s, 11 segments (adds campy walk + heroic back);
  `proof/contact_sheet.png` 16 cells before(pre-residual r8)/after,
  `proof/talk_shoulder_crop.png` zoom. Eye-checked: talk collar seated,
  no left-shoulder speck visible in sampled frame; wave shoulder bunch
  smooth, no specks; campy/heroic/run/front clean, yoke smooth.
- Metrics: `reports/metrics.json`/`metrics.log` (before_r7final preserved
  from pre-residual metrics; after = current GLB).

| Clip | Att pen pre→now | Collar gap40 pre→now | Edge p95 pre→now |
|---|---|---|---|
| walk_clean_r6_clothsim | 2.74 → 1.74 | 0.95 → 0.29 | 1.574 → 1.491 |
| talk_gesture_r6/r7 | 2.71 → 1.67 | 1.97 → 0.82 | 1.621 → 1.490 |
| campy walk (+hunched) | 2.95 → 1.88 | 0.89 → 0.28 | 1.564 → 1.490 |
| run_r6/run_r7 | 2.26 → 1.19 | 1.79 → 0.37 | 1.592 → 1.547 |
| wave_r7 | 2.17 → 1.14 | 3.46 → 1.77 | 1.815 → 1.525 |
| campy walk_r7 | 2.11 → 1.07 | 1.05 → 0.17 | 1.608 → 1.511 |
| stance_heroic | 2.30 → 0.97 | 0.65 → 0.08 | 1.559 → 1.484 |
| walk_default_r7 | 1.68 → 0.67 | 1.15 → 0.07 | 1.623 → 1.440 |
| stance_leanback | 1.29 → 1.03 | 0.47 → 0.03 | 1.632 → 1.446 |
| react_laugh_r7 | 1.89 → 1.06 | 3.78 → 0.74 | 1.591 → 1.448 |
| idle_default_r7 | 1.87 → 0.96 | 0.84 → 0.19 | 1.597 → 1.432 |
| all other clips | unchanged (≤1.80) | unchanged | unchanged (≤1.592) |

Method: diagnosis showed pen concentrated in collar |x|0.10–0.20
(double-shell cape, median depth ~14 mm) and solver had penalized only
every 2nd attachment vert. Re-solve (`scripts/refine9.py`) warm from
current totals: sub=1, focal weights capped 8 (penfreq+depth+shoulder
zone), worst-frame duplication, target +8 mm, more phases
(walk/campy/run 3→6, talk/laugh 4→8, wave 8→16, heroic 1→4,
walk_r7 1→3, leanback/idle_r7 1→4), best-round tracking, sparse edge
gradient; edge pass (`basis9.py` + alpha-up re-solves run 7 / talk 13 /
wave 35 / laugh 15) and temporally smoothed basis weights
(lam_t 5, mu 0.25, hi 0.9; wave bw jump 1.53→0.56). Shared morph edge
p95 1.319. Keep-if-better per clip; all 11 refined clips kept.

Sweep incident: `~/workspace/cape-pantera-round7/` (r7 source GLB +
fast/glb_lib/skin/raster tooling) was deleted by the storage sweep
mid-pass. Tooling rebuilt locally (`scripts/fast.py`, `glb_lib.py`,
`skin.py`, `raster.c`) and validated exact against pre-residual metrics
(walk 2.74 / talk 2.71 / wave 2.17 / run 2.26, edges/gaps/frames all
identical). GLB rebuilt from pre-residual r8 GLB
(`reports/backup_pre_residual/`, incl. solution/metrics backups):
cape targets + weights channels replaced, binary compacted
(accessors 14205→13950), body/other meshes + cape bind/JOINTS/WEIGHTS
hash-verified identical; original-binary-prefix property no longer
holds. Frame caches + proof frames swept after verification.
