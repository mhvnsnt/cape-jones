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
