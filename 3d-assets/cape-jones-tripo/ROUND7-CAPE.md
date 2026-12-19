# Lane C round7 — Cape drape penetration + Leopard single-file prep

Date: 2026-12-19 (resumed after prior agent error; build/solve/metrics were
partially done, proof was empty — finished here). **Nothing pushed.**
Coordinator lands; user yes already authorized for the Leopard push route.

## Deliverable

- `cape-jones-tripo-rigged-round7.glb` — 24,972,208 B,
  sha256 `e6e0459734487055991a2a8ec1f91c0324fb4963dc6ff801f443ca83e500c02a`
  (verified on disk, matches `reports/build_report.json`).
- Base: round6 final GLB (`cape-jones-tripo-rigged-round6-final.glb`,
  23,691,556 B). 61 animations preserved. Cape mesh now has 7 morph targets:
  shared `cape_drape_collision` (re-solved stronger) + 6 per-clip
  correctives (`cape_corr_{idle,walk,run,talk,walk_default,idle_default}_r7`).
- Each of the 6 measured clips drives weights = shared 1.0 + its own
  corrective 1.0, all other correctives 0 (verified in metrics output).
  `walk_default_r6` / `idle_default_r6` shipped in round6 with cape morph
  weight 0 / no channel — that was the 44–49% attachment penetration; they
  now have a weights channel. All other channels (walk pose, mouth, brow)
  untouched per build report; original binary chunk is a prefix of the new one.
- Proof: `proof/cape-jones-round7-cape-proof.mp4` (100 frames, 440×508,
  5 fps, 20 s; segments in `proof/segments.json`: walk_default back/side/front,
  idle clothsim back-close, talk back, run back) +
  `proof/contact_sheet.png` (before/after same pose/camera).
  Rendered with `scripts/render_proof_fast_r7.py` (C z-buffer rasterizer from
  the hunch lane, same skinning/morph weights; the original painter script
  `render_proof_r7.py` was too slow under current CPU sharing and was stopped).

## Penetration measured per clip (round6-final → round7)

Method identical to round6: signed distance approx via nearest body-vertex
normal, cape/body subsampled ×2, frames every 2–3, penetration = signed
distance < −5 mm. Full data: `reports/metrics.json`.

Attachment zone (cape bind-y ≥ 1.25, 5,013 verts), mean % penetrating:

| clip | before | after | worst frame after | max depth after |
|---|---|---|---|---|
| idle_r6_clothsim | 15.15% | **1.25%** | 1.96% | 35.7 mm |
| walk_clean_r6_clothsim | 13.28% | **2.92%** | 6.23% | 50.2 mm |
| run_r6_clothsim | 15.31% | **1.48%** | 2.71% | 43.0 mm |
| talk_gesture_r6_clothsim | 18.98% | **6.60%** | 14.05% | 65.0 mm |
| walk_default_r6 | 44.16% | **1.32%** | 3.71% | 39.3 mm |
| idle_default_r6 | 49.13% | **1.44%** | 2.40% | 39.3 mm |

Whole cape mean % penetrating: idle 3.23→0.27, walk_clean 2.85→0.63,
run 3.27→0.31, talk 4.17→1.75, walk_default 9.43→0.29, idle_default
10.57→0.36. Free cape (bind-y < 1.25) stays ~0 except talk, which got
worse: 0.17→0.44% (max depth 60.1 mm).

Collar zone (bind-y > 1.42): penetration % idle 15.53→1.55,
walk_clean 18.67→2.05, run 28.03→2.54, talk 18.26→3.18,
walk_default 50.51→0.17, idle_default 52.90→1.49.
But collar float (gap > 40 mm) got worse on 4 clips: walk_clean
7.91→11.38%, run 1.27→10.59%, talk 6.60→20.98%, idle_default 2.54→8.63%
(idle clothsim improved 10.99→2.05, walk_default 2.62→1.74).

### Residual diagnosis (measured this session)

Remaining penetration is concentrated at the shoulders, not the drape:
nearest-body dominant joints are RightShoulderHelper / LeftShoulder /
shoulder helpers (≈95% of penetrating samples); ever-penetrating cape verts
sit at bind |x| ≈ 0.28, y ≈ 1.35, z ≈ 0.07 (back of shoulder). Talk is the
worst (1,334 of 5,013 attachment verts penetrate in some frame, mean depth
12.8 mm, max 62.3 mm at frame 57) because the gesturing shoulders move
under a static per-clip morph — a constant corrective cannot follow them.
Walk_clean has plateaued (corrective passes 8→12: 2.82→2.74% solver-side).
Near-zero is reached on idle/run/walk_default/idle_default attachment
(1.25–1.48%, whole-cape ≤0.36%); talk (6.60%) and walk_clean (2.92%) are not.

## Eye-check defects (contact sheet + frame crops, named plainly)

1. **Collar/yoke crumple (main visual cost).** After frames show a ruffled,
   jagged shoulder yoke vs the smoother round6 collar — worst in idle
   back-close and talk. Cause is in the numbers: morph edge-stretch p95
   2.34–2.52×, p99 6.4–8.3× (build report), delta max 150 mm shared +
   up to 118.9 mm corrective. The push-out solved penetration by crumpling
   the yoke, not by clean drape.
2. **Body specks poke through the cape at the shoulder line** (grey flecks
   visible in idle-close and talk crops) — the measured residual above,
   visible, not just numeric.
3. **Collar float** on talk/run/walk_clean matches the gap>40 mm numbers;
   cape sits visibly off the shoulders in talk after-frame.
4. Main cape drape itself is clean: back/side/front walk, run and talk show
   no large clip-through, hem and front chest drape sit correctly, side
   profile hangs straight with a plausible neck gap.

Verdict for coordinator/user: penetration goal largely met except talk;
do not call the collar fixed — it traded penetration for crumple/float.
Next fix should be a smoothing/edge-stretch-constrained re-solve of the
yoke (cap edge ratio, shoulder-helper-aware target surface) and, for talk,
per-frame corrective weights or cloth on the shoulder zone instead of a
static morph. That is a new wave, not done here.

## Leopard King single-file prep (verified, NOT pushed)

- Reassembled this session from the 8 chunks in
  `leopard/repo-land/characters/pantera/show-rig/glb/leopard_king.glb.chunks/`:
  every chunk sha256/size matches `MANIFEST.json`; full file
  **49,260,072 B, sha256
  `f76fdbbce88555b6589493c122707aceadc84710defd55b00c0acd57d0097c59`** —
  exact match to the required hash/size.
- Local single file already in `leopard/repo-land/.../glb/leopard_king.glb`
  is byte-identical to the reassembly. Local commit `26cf08d` on top of
  `f75b306` (dry run, `leopard/dryrun.log`): replaces the pre-round3 single
  file (48,102,908 B). **Not pushed, per instructions.**
- Landing script ready: `leopard/land_leopard_single.py`. Coordinator runs
  `python3 ~/workspace/cape-pantera-round7/cape/leopard/land_leopard_single.py --push`
  — it resets the clone to fresh `origin/main`, reassembles from the repo
  chunks, asserts chunk + full-file hashes, commits the single file and
  pushes main (49 MB < GitHub 100 MB per-file limit; earlier failure was the
  blob API route). Chunks dir is left in place; removing it is a separate
  coordinator decision. After push, verify contents API size/sha and that
  no other attire GLBs were touched.

## Files

- GLB: `cape-jones-tripo-rigged-round7.glb`
- Proof: `proof/cape-jones-round7-cape-proof.mp4`, `proof/contact_sheet.png`,
  `proof/frames/` (100 PNGs), `proof/segments.json`
- Data: `reports/metrics.json`, `reports/build_report.json`,
  `reports/corrective_history.json`, `reports/solve.log`,
  `reports/correctives.log`
- Scripts: `scripts/` (solve, solve_correctives, build_round7,
  metrics_round7, render_proof_fast_r7)
- Leopard: `leopard/land_leopard_single.py`, `leopard/dryrun.log`,
  `leopard/repo-land/` (local commit only)
