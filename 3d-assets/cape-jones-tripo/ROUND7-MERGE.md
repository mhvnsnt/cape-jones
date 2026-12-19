# Merge round7 Cape GLBs — lane A (76 clips) + lane C (7 cape targets)

**Nothing pushed.** Coordinator lands.

## Deliverable

- `../cape-jones-tripo-rigged-round7-final.glb` — 25,950,492 B,
  sha256 `9f1fa0f63553cfee5dca2df451f18146a6fe6d39ac3a227272344977a9390626`
- Base = lane A `hunch/cape-jones-tripo-rigged-round7.glb`
  (sha `99ff034d…`, 76 clips). Append-only: lane A binary chunk is an exact
  prefix of the final binary chunk.
- Cape mesh (mesh 1) now carries lane C's 7 morph targets, copied byte-exact
  (sparse indices/values; decoded POSITION+NORMAL asserted identical to lane C):
  `cape_drape_collision`, `cape_corr_idle_r7`, `cape_corr_walk_r7`,
  `cape_corr_run_r7`, `cape_corr_talk_r7`, `cape_corr_walk_default_r7`,
  `cape_corr_idle_default_r7`. Mesh default weights `[0]*7`.
- Proof: `proof/cape-jones-round7-final-proof.mp4` (97 frames, 440×508,
  6 fps, 16.2 s; segments in `proof/segments.json`: walk_default_r7 back/side,
  campy walk_r7 back/front, idle_default_r7 back-close, walk_clean clothsim
  back, talk_gesture_r7 back) + `proof/contact_sheet.png`
  (before lane-A / after final, same pose/camera).

## Cape weights channels applied (15 clips)

Every cape weights channel in the final is 7 values/key (asserted). Clips that
shipped in lane A with a 1-wide cape channel (4 clothsim + talk_gesture_r7 +
run_r7) had only that sampler's output rewritten — mandatory, otherwise the
channel would be invalid against 7 targets.

| clip | weights |
|---|---|
| idle_r6_clothsim | shared 1 + corr_idle 1 (lane C exact) |
| walk_clean_r6_clothsim | shared 1 + corr_walk 1 (lane C exact) |
| run_r6_clothsim | shared 1 + corr_run 1 (lane C exact) |
| talk_gesture_r6_clothsim | shared 1 + corr_talk 1 (lane C exact) |
| walk_default_r6 | shared 1 + corr_walk_default 1 (lane C exact) |
| idle_default_r6 | shared 1 + corr_idle_default 1 (lane C exact) |
| walk_default_r6_hunched_option | shared 1 + corr_walk_default 1 (exact-pose copy) |
| idle_default_r6_hunched_option | shared 1 + corr_idle_default 1 (exact-pose copy) |
| talk_gesture_r7 | shared 1 + corr_talk 1 (wrist-only derivative) |
| run_r7 | shared 1 + corr_run 1 (wrist-only derivative) |
| campy walk | shared 1 + corr_walk 1 (measured, below) |
| campy walk_hunched_option | shared 1 + corr_walk 1 (exact-pose copy) |
| walk_default_r7 | shared 1 + corr_talk 1 (measured best, below) |
| campy walk_r7 | shared 1 + corr_idle_default 1 (measured best, below) |
| idle_default_r7 | corr_talk 1 only, shared 0 (measured, below) |

Not applied: stance clips, wave_r7, react_laugh_r7 and all older clips keep
cape weight 0 as shipped — no measured corrective exists for them, and the
shared delta measurably worsens upright-idle-like poses (idle_default_r7).

## Penetration measured (new r7 walk/idle + campy)

Method identical to lane C `metrics_round7.py`: signed distance approx via
nearest body-vertex normal, cape/body subsampled ×2, frames every 2–3,
penetration = signed distance < −5 mm. Attachment zone = cape bind-y ≥ 1.25.
Full candidate tables: `candidates_named.json`, `candidates_idle_extra.json`;
exploratory scaled/combo search (×4 subsample): `weight_search.json`.
Method validated: reproduces lane C walk_default_r6 exactly
(44.16% → 1.32% attachment, collar 50.51% → 0.17%).

Attachment mean % penetrating, before (lane A, cape weight 0) → after (final row):

| clip | before | after | whole-cape after | free-cape after | collar pen after | collar gap>40mm after | max depth after |
|---|---|---|---|---|---|---|---|
| walk_default_r7 | 36.29% | **25.57%** | 9.14% | 4.70% | 49.13% | 9.49% | 143.6 mm |
| campy walk_r7 | 33.95% | **28.27%** | 9.17% | 4.01% | 52.70% | 5.55% | 87.6 mm |
| idle_default_r7 | 40.78% | **36.71%** | 16.83% | 11.46% | 66.94% | 3.42% | 111.2 mm |
| campy walk (hunched, for contrast) | 47.52% | **2.87%** | 0.62% | 0.01% | 2.05% | 11.38% | 55.7 mm |

Candidate detail that drove the choices:

- walk_default_r7: shared alone 33.28%, shared+corr_walk_default 29.17%
  (gap 3.53%), shared+corr_talk 25.57% (gap 9.49%) — best penetration,
  chosen; gap cost named.
- campy walk_r7: shared alone 31.75%, shared+corr_idle_default 28.27% —
  best attachment/whole/collar-pen, chosen.
- idle_default_r7: **every shared+corrective row worsens it**
  (shared 52.26%, shared+corr_idle_default 44.32%, shared+corr_talk 43.99%
  vs 40.78% at zero). corr_talk alone improves to 36.71%, so shared=0 there.
- Scaled rows (exploratory ×4): 1.5×(shared+corr) drops attachment further
  (walk ~18%, campy ~17%) but collar gap>40 mm explodes to 24–36% and
  amplifies the yoke crumple — rejected.

## Defect found by the merge measurement (main result)

**The de-hunched r7 torso broke the cape fit, and lane C's morphs cannot
restore it.** Lane A changed only 10 body channels vs r6 (Hips/Spine/Spine1/
Spine2/Neck/shoulders/uplegs); cape bone channels are identical, cape bones
hang under Spine2, so the drape shape is still the hunched-pose drape while
hips/legs/shoulders/neck moved upright around it. Evidence: free-cape
penetration went from ~0% (r6 clips) to 4.57% walk_default_r7 / 3.65%
campy walk_r7 / 11.28% idle_default_r7 at cape weight 0, and the best
existing weight row still leaves 25–37% attachment penetration vs
1.25–6.60% on lane C's six clips and 2.87% on hunched campy walk.
Fix is a new wave, not done here: re-solve per-clip correctives against the
r7 poses (lane C solver, r7 clip list) or re-sim cape bones on the upright
torso. Do not call the r7 cape fixed.

## Eye-check defects (contact sheet, named plainly)

1. Yoke/collar crumple after weights (ruffled jagged shoulder yoke vs smooth
   lane-A back) — same lane C cost, visible in walk/campy/idle cells.
2. White body specks poke through the upper-back cape in walk_default_r7,
   campy walk_r7 and idle_default_r7 back-close cells — the measured
   residual, visible.
3. Front/side walk_default_r7: upright torso, abs/chest clean, cape hangs
   behind legs correctly; collar ruffle is the only front defect.
4. talk_gesture_r7 back: cape drape clean, no large clip-through.

## Verification (asserted in `build_merge.py`, report `build_report.json`)

- 76 clips, names/order identical to lane A; lane A binary prefix preserved.
- Body (13 viseme/brow targets), eyes (blink_L/R) and all non-cape meshes
  JSON-identical to lane A; nodes identical; cape mesh changed only in
  targets/extras/weights.
- Cape target deltas decoded-identical to lane C (all 7, POSITION+NORMAL).
- Every pre-existing animation channel identical; samplers identical except
  cape-weights sampler outputs; added channels are cape-weights only.
  **Talking/mouth/brow/blink channels are byte-identical** (same sampler/
  accessor indices into the preserved lane-A binary prefix).
- All cape weights channels 7-wide, rows match the assignment table;
  bufferViews in range. No Blender/Godot import claim (software skinning +
  C rasterizer proof only, same as both lanes).

## Files

- Final GLB: `../cape-jones-tripo-rigged-round7-final.glb`
- `merge/build_merge.py`, `merge/assignments_measured.json`,
  `merge/build_report.json`
- `merge/measure_candidates.py`, `merge/candidates_named.json`,
  `merge/candidates_idle_extra.json`, `merge/search_weights.py`,
  `merge/weight_search.json`
- `merge/render_proof_merge.py`, `merge/proof/` (mp4, contact sheet,
  segments, frames)
