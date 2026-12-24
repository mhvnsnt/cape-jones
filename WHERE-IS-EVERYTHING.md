# WHERE IS EVERYTHING — Cape Jones repo index (verified 2026-12-20)

Owner Dec 20 12:43 CST: agents keep saying the work is not in the repo.
It IS in the repo, on `main` of `mhvnsnt/cape-jones`. Verified path by path
via the GitHub contents/commits API on 2026-12-20 ~18:45 UTC, main head at
verification `c4cde47d416b` (head moves as lanes land; paths below are stable).

## Why agents could not find it
1. The repo tree is huge: a recursive tree listing truncates at 53,973
   entries, so "list everything and grep" silently misses paths.
   Use the exact paths below with the contents API, not a full-tree scan.
2. Big videos are chunked: `*.mp4.part-aa`, `*.mp4.part-ab`.
   Reassemble: `cat file.mp4.part-* > file.mp4` then play. Searching for
   `.mp4` alone misses the cold open.
3. Naming: the episode is **Immortal Qombat** (Q), not Mortal Kombat.
   BROTHERMAN rig lives under `production/2d-parking-lot/`, dancers under
   the cold-open folder, AfroBeatz/Jerome under `production/characters/`.

## Cuts and scenes (exact paths on main)
| Work | Path | Status | Last-touch commit |
|---|---|---|---|
| Cold open approved base v6 (chunked mp4 + PROCESS/README/SHA256) | `production/cold-open-pensive-window/scene-upgraded-v6/` | APPROVED base | `802c514e314f` |
| Cold open title-card fade cut (chunked mp4) | `production/cold-open-pensive-window/scene-titlecard-fade/` | pending verdict | `860dda38a29c` |
| Cold open scene/rigs/tools root | `production/cold-open-pensive-window/` (SCENE.md, tools/render_cold_open.py, tools/cj_sit_rig.py) | — | — |
| Ep1 Immortal Qombat shooting script | `docs/story/EP01-IMMORTAL-QOMBAT-SHOOTING-SCRIPT.md` | — | `16b8188d3b50` |
| Ep1 title card (4k png + anim mp4 + maker) | `docs/story/ep01-title-card/` | — | `16b8188d3b50` |
| Immortal Kombat correct-cuts inventory + disapproved v4 label | `production/immortal-kombat-correct-cuts-20261220/` | inventory | `2dbd839db916` |
| Ep1 2D rough cut v1 + report | `production/ep01-2d/` | rough | — |
| Sunset Punch improved rigs/cards (90s mp4, CJ-01..30 cards) | `sunset-punch-improved-20261220/` | pending verdict | `d78ab1d2754e` |
| Sunset Punch Dialogue (owner wav 107.52s + manifest/ASR transcript, attach pending) | `sunset-punch-improved-20261220/dialogue/` | landed for attach | see dialogue/manifest.json |
| BROTHERMAN introduces AfroBeatz v5 (mp4) | `production/scenes/afrobeatz-intro-v5/` | APPROVED Dec 20 12:56 CST | `f5cae500a6d2` |
| BROTHERMAN introduces AfroBeatz v4 (mp4, test clip) | `production/scenes/afrobeatz-intro-v4/` | SUPERSEDED by v5 | `f52fbf6d5980` |
| BROTHERMAN "this used to be me" scene + locked voice weights chunks | `production/2d-parking-lot/brotherman-fla/photo-gag-this-used-to-be-me/` | APPROVED scene+voice | `c985eb60d7e7` |

## Rigs (exact paths on main)
| Character | Path | Status | Last-touch commit |
|---|---|---|---|
| BROTHERMAN v16 | `production/2d-parking-lot/brotherman-fla/full-gp-v16/` | APPROVED Dec 20 12:56 CST, use only | `bae5cf2aa5c8` |
| BROTHERMAN v15 | `production/2d-parking-lot/brotherman-fla/full-gp-v15/` | SUPERSEDED by v16 | `d4977f54a1e4` |
| AfroBeatz v7 (wrist-flush; face v5 form exact) | `production/characters/afrobeatz/rig-v7/` | APPROVED Dec 20 12:56 CST, use only | `1a48af312270` |
| AfroBeatz v5 (approved clean form, face APPROVED PERFECT) | `production/characters/afrobeatz/rig-v5/` | APPROVED face/form | `4e5bb3c1e39d` |
| Jerome v3 no-crop (wrist standard) | `production/characters/jerome/rig-v3/` | pending verdict | `9a22561a62ee` |
| Sable (eye fix + elbow/forearm-behind-bicep at rig source) | `production/cold-open-pensive-window/rigs-golden/sable/rig.py` | APPROVED only rig Dec 20 12:44 CST | `c4cde47d416b` |
| Velvet golden | `production/cold-open-pensive-window/rigs-golden/velvet/` | APPROVED PERFECT | `c4072011a6c6` |
| Roxie golden | `production/cold-open-pensive-window/rigs-golden/roxie/` | APPROVED PERFECT | `ef41a98a03eb` |
| Jones 2D sitting rig | `production/cold-open-pensive-window/tools/cj_sit_rig.py` | APPROVED rig | — |
| Pantera 3D show rig rounds | `characters/pantera/show-rig/` | round8 | — |

## Music / voice
| Work | Path | Status | Last-touch commit |
|---|---|---|---|
| Took All My Hoes mixes + voice registry (draft kept; Pop Smoke/RZA zones REJECTED) | `production/music/took-all-my-hoes/` | draft kept | `35cb0145f5ad` |
| Three Girls Dancing (cold-open track) | `production/music/three-girls-dancing/` | saved | `b67240dbaa45` |

## Standards, gates, handoffs
- `AGENT-PING.md` (last-touch `bcc4736ba4e5`), `docs/HANDOFF-PICKUP-DEC20.md`
  (`c4cde47d416b`): pick up existing work, no new-direction drafts.
- `docs/RIG-APPROVAL-STATUS-DEC20.md`, `docs/UNIVERSAL-RIG-GATE.md`,
  `docs/PERMANENT-LOCK-METHOD.md`, `tools/rig/permanent_lock_gate.py`,
  `docs/NO-CROP-WINDOW-LAW.md`, `docs/PERFECT-FIRST-VERSION-RIG-STANDARD.md`
  (also inside BROTHERMAN v15/v16 folders).

## Genuinely missing / in flight at verification (honest list)
- `build_scene_v6.py` / `build_scene_v8.py`: referenced in
  `scene-upgraded-v6/PROCESS.md` and `scene-upgraded-v8/` docs but NOT in
  repo. Cold-open v6 frames cannot regenerate exact until the builder is
  landed or rebuilt. The v6 video itself IS in repo (chunked, above).
- Everything else named by the owner Dec 20 12:43 CST — cold open, Mortal/
  Immortal Kombat episode material, Jerome, BROTHERMAN, AfroBeatz rigs,
  cuts and little scenes — verified present on `main` at the paths above.

Rule: before saying work is missing, check the exact path above via the
contents API. A truncated tree listing is not proof of absence.

## Verbatim log (owner law Dec 20 13:13 CST, every turn)
- `docs/verbatim-log/README.md`: law + mechanism. `tools/verbatim_log.py`:
  append exact owner/agent turn + check gate (chars/sha256/secret scan).
- Backfill: `docs/verbatim-log/cape-jones-spawn-games-and-repos-part-*.md`
  (chat 2026-12-14..20, user+assistant visible text from chat record).
  New turns append to `docs/verbatim-log/cape-jones-spawn-games-and-repos.md`.
| BROTHERMAN vs Pantera rivalry Ep4/5 canon+proof | `production/scenes/brotherman-vs-pantera-rivalry/` + `docs/story/BROTHERMAN-PANTERA-RIVALRY-CANON.md` | NOT APPROVED pending verdict | Dec20 13:12 CST |

- BROTHERMAN angle/fighting FLA pack (side/3-4/back, Hogan moves proof vs Pantera King): `production/2d-parking-lot/brotherman-fla/angles-fighting/` NOT APPROVED pending verdict Dec 20 2026.
| Dancers wardrobe cuts/trope | `production/dancers-side-stories/wardrobe/` | NOT APPROVED pending verdict |

- BROTHERMAN angle/fighting FLA pack v2 CLEAN (exclusive segmentation, no duplicate cropped arms, supersedes angles-fighting v1): `production/2d-parking-lot/brotherman-fla/angles-clean-v2/` NOT APPROVED pending verdict Dec 20 2026.
| Dancer outfit rigs Chowder inside | `production/dancers-side-stories/outfit-rigs/` | APPROVED Dec20 16:55 CST |

- BROTHERMAN side lower-body clean FLA (pelvis/pants/thigh/forearm/hand complete, no pants hole when arm moves): `production/2d-parking-lot/brotherman-fla/angles-clean-v2/` proof `renders/brotherman-side-lower-clean-proof.mp4` NOT APPROVED pending verdict Dec 20 2026.

- BROTHERMAN side GENERATED FLA pieces (no procedural pills/painted panels): `production/2d-parking-lot/brotherman-fla/angles-generated-v3/` proof `renders/brotherman-side-generated-fla-proof.mp4` NOT APPROVED pending verdict Dec 20 2026. NO-SHORTCUTS LAW `docs/NO-SHORTCUTS-LAW.md`, gate `tools/rig/no_shortcuts_gate.py`.

- Ep01 approved fight pose: `production/ep01-immortal-qombat/next-scene-proof-dec20/APPROVED-FIGHT-POSE.md` (far-foot-flip/ approved, nearfoot-clean-fix/ companion)

- BROTHERMAN side MEASURED rig v4 (elbow forward gated, flush joints, head seated, GP overlays, zoom gate PASS): `production/2d-parking-lot/brotherman-fla/angles-measured-v4/` proof `renders/brotherman-side-measured-proof.mp4` NOT APPROVED pending verdict Dec 20 2026. V3 generated side superseded.

- BROTHERMAN side TANK+TAPE rig v5 (tank strap/armhole bare shoulder, white wrist tape flush, head seated, zoom gate PASS): `production/2d-parking-lot/brotherman-fla/angles-tank-tape-v5/` proof `renders/brotherman-side-v5-tank-tape-proof.mp4` NOT APPROVED pending verdict Dec 20 2026. V4 measured side superseded (tank covered shoulder, tape shard).

- BROTHERMAN side KNEE+HAND rig v6 (connected thigh-knee-shin both legs, near RIGHT back-of-fist thumb under, far LEFT hand, zoom gate PASS): `production/2d-parking-lot/brotherman-fla/angles-knee-hand-v6/` proof `renders/brotherman-side-v6-knee-hand-proof.mp4` NOT APPROVED pending verdict Dec 20 2026. V5 superseded (knee gap, two left hands).

- BROTHERMAN side RIGHT-HAND rig v7 (near RIGHT back-of-fist thumb TOP pinky BOTTOM, far LEFT hand, near arm above head far arm beneath head, zoom gate PASS): `production/2d-parking-lot/brotherman-fla/angles-right-hand-v7/` proof `renders/brotherman-side-v7-right-hand-proof.mp4` NOT APPROVED pending verdict Dec 20 2026. V6 superseded (left hand thumb underneath, head over near arm).

- BROTHERMAN side BACK-OF-FIST rig v8 (near RIGHT dorsal back fist no palm/no curled fingers/thumb hidden, eye-checked before attach, near arm above head far beneath, zoom gate PASS): `production/2d-parking-lot/brotherman-fla/angles-back-fist-v8/` proof `renders/brotherman-side-v8-back-fist-proof.mp4` NOT APPROVED pending verdict Dec 20 2026. V7 superseded (palm-side left hand).

## Dec 20 2026 19:25 CST — universal 8-direction rig (cast lane)
Owner verbatim (relayed): BROTHERMAN side v8 perfect approved; wants same rig
facing other direction (mirror across vertical axis), back rig, approved front,
both sides, 3/4 front/back both directions = 8 directions on ONE universal rig
like Gumball/Foster's, for BROTHERMAN, Cape Jones and all other characters,
industry mapping/targeting, automatic computing, Grease Pencil, accurate first
time, push approved.
Landed: docs/UNIVERSAL-8-DIRECTION-RIG.md + docs/universal-8dir-registry.json +
production/universal-rig-8dir/cape-jones/ (8 directions, GP skeleton/full/
combined overlays, contact sheet, turntable, gate). Status NOT APPROVED pending
verdict; approved source rigs unchanged. Defects named in spec: Jones 3q-back
angle/cape tucked (regenerate), generated cowl near-black vs approved purple,
back belt-plate cleanup. Velvet/Roxie/Sable/AfroBeatz front-only approved,
7 directions missing each; Jerome front pending verdict, 7 missing.
BROTHERMAN directions are parent lane, untouched here.

- BROTHERMAN universal 8-direction rig (front v16 APPROVED, side R v8 APPROVED perfect, 3Q/back generated FLA, left dirs baked vertical-axis mirrors, GP overlays, turntable proof, gate PASS): `production/2d-parking-lot/brotherman-fla/universal-8dir/` proof `renders/brotherman-8dir-turntable-proof.mp4` new dirs NOT APPROVED pending verdict Dec 20 2026.

## Dec 20 2026 19:41 CST — Cape Jones 8-direction rig v2 (previous SUPERSEDED)
Owner direction (relayed verbatim intent): rebuild Cape Jones 8-direction rig
CORRECTLY v16-level; previous rejected as slop/guessing (cowl/cape near-black
instead of approved purple cowl, design drift, 3Q-back straight back ~15deg
not 45, cape tucked, back fists grey, proportions/style drift). Use exact
approved reference colors/design, whole-figure identity-locked references per
missing angle eye-checked before cutting, dual GP overlays, exploded FLA
pieces clean alpha border 0, canonical height/baseline within 1%, arms-front
law, cape behind front/side, full cape back. Additional: 3Q-back cape on TOP
layer (covers back/body, only arms/legs/head edges peek, never tucked);
head 360 TURNABLE separate unit (front/3Q/side/3Q-back/back on neck pivot);
Gumball/Foster's method from repo files (turnaround sheet, head turn chart,
layered symbols, peg/pivot hierarchy); proof 3Q-back cape-top zoom + head
360 strip/video. No actual Gumball/Foster production files held (searched;
only repo standard docs naming the method) — documented method applied,
not claimed as held files.
Landed: production/universal-rig-8dir/cape-jones-v2/ (8 directions canonical
1400px <0.4% dev border alpha 0, cowl purple sampled ~(95,35,113) vs approved
(86,40,105), cape black per approved ref, 88 FLA pieces border 0, head-360
units+pivots, 24 GP GUIDE overlays, contact/zoom/GP/head-strip proof,
turntable+head-turn video, gate JSON). Back v1 knee-pads-on-cape rejected
and regenerated before landing. Status NOT APPROVED pending owner verdict;
previous cape-jones 8dir pack SUPERSEDED, approved front rig unchanged.

- BROTHERMAN 8-direction rig v2 CORRECTED (whole-figure refs, v1 superseded, front v16 + side R v8 APPROVED unchanged, new dirs NOT APPROVED pending verdict Dec20 19:41): `production/2d-parking-lot/brotherman-fla/universal-8dir-v2/` proof `proof/brotherman-8dir-v2-sheet.jpg` + `renders/brotherman-8dir-v2-turntable.mp4`.

- Industry measured rig pipeline (DWPose landmarks, computed GP overlays, corrected normalized 8-dir BROTHERMAN+Cape, gate, Cape white-eyes law): `production/universal-rig-8dir/measured-pipeline-dec20/`

- GP color standard + Gumball/Foster swap registry: `production/universal-rig-8dir/gp-color-standard-dec20/`

- BROTHERMAN turnable rig manifest+proof (where rig is, honest movable state): `production/2d-parking-lot/brotherman-fla/turnable-rig-dec20/`

- Full spherical turnaround rig standard (40-cell grid, registry, pitch sheets+GP color BROTHERMAN/Cape): `production/universal-rig-8dir/spherical-turnaround-dec20/`

- Cast 8-direction rig packs (Sable/Roxie/Velvet/Jerome/AfroBeatz/Pantera-2D): `production/universal-rig-8dir/cast-8dir-dec20/`

- Spherical 40 labeled cells per character (names verbatim, 320 slots, chart, Giga study correction): `production/universal-rig-8dir/spherical-40-labels-dec20/`

- Cape Jones pupils APPROVED + no-pupils default articulated 8-dir rig (walk/fight proof, pivots, pieces): `production/universal-rig-8dir/cape-jones-nopupils-rig-dec20/`

- Cape Jones 3D attires made 2D FLA 40 cells (Attire1 Tripo 40/40, Attire2 staged 0/40): `production/universal-rig-8dir/cape-jones-attires-2d-dec20/`

- Spherical 40-cell cast packs (8 yaw x 5 pitch, 242/320): `production/universal-rig-8dir/spherical-40-dec20/`

- Full spherical all characters (40-cell counts/gates/charts/videos/registries): `production/universal-rig-8dir/spherical-all-characters-dec20/`

- Pantera exact pants design + all Western Heart attire 8-angle sheets: `production/universal-rig-8dir/pantera-attires-dec20/`

- Spherical FLA pieces all characters 40 cells x15 parts clean alpha: `production/universal-rig-8dir/spherical-fla-pieces-dec20/` BROTHERMAN/Cape/Velvet/AfroBeatz/Jerome 40/40 cells 600 pieces each diff0 border0; Pantera-2D 40/40 599 (1 owed shin); Roxie/Sable 1/40 15 each, 39 cells owed generation. Defects: cape piece split, BROTHERMAN bandana level row, Pantera pants design, Chowder baked, side far-limb slivers.

- Roxie+Sable 40/40 spherical complete: `production/universal-rig-8dir/roxie-sable-complete-dec20/`

- PRE-RENDER GATE (every repeated rule blocks builder before render): law `docs/PRE-RENDER-GATE-LAW.md`, registry `docs/repeated-rules-registry.json`, gate `tools/rig/pre_render_gate.py`, fixtures/proof `production/universal-rig-8dir/pre-render-gate-dec20/` Dec 20 2026.

- No-shortcuts/clean-alpha law + gate: `docs/NO-SHORTCUTS-LAW.md`, `tools/rig/clean_alpha_gate.py`, extractor `tools/rig/extract_clean_alpha.py`.

- Default attire fix + Cape white eyes (charts/gates/cells): `production/universal-rig-8dir/default-attire-fix-dec20/`; law `docs/DEFAULT-ATTIRE-WHITE-EYES-LAW.md`

- BROTHERMAN V8 GATED FIGHT (first build gated before render, guard/jab/flex): `production/universal-rig-8dir/brotherman-v8-gated-fight-dec20/` builder build_gated_fight.py, builds/<key>/ manifests+pieces, renders/brotherman-v8-gated-fight-proof.mp4 Dec 20 2026.

- Roxie/Sable default-attire route audit (1/40 each, blocker/gate/charts): `production/universal-rig-8dir/roxie-sable-default-route-dec20/`

- BROTHERMAN belt front fix + other direction + back + all angles (full championship belt front plate side both directions, clean tank hem, gate PASS): `production/2d-parking-lot/brotherman-fla/belt-angles-dec20/` proof `renders/brotherman-all-angles-turntable.mp4` NOT APPROVED pending verdict Dec 20 2026.

- BROTHERMAN belt front fix + other direction + back + all angles (full championship belt front plate side both directions, clean tank hem, gate PASS): `production/2d-parking-lot/brotherman-fla/belt-restore-dec20/` proof `renders/brotherman-all-angles-turntable.mp4` NOT APPROVED pending verdict Dec 20 2026.

## EP01 VOCAL + V18 — SAME PAGE PING (Dec 21 02:09 CST)
Owner vocal DID land: Dec 20 master + raw chunked in
`production/ep01-immortal-qombat/owner-vocal-dec20/` (a3200608eef7).
Default Cape Jones voice master (Space Ghost/Batman chain, NOT
internal monologue, sha256 f5a01669...03cbb, 107.84s) + attach
script + cue README now in
`production/ep01-immortal-qombat/owner-vocal-v18-dec21/`.
Cue: title card fade 27.0s = vocal t=0, no trim/re-time, duck 0.35.
V17 landed `landing-v17/` (125s, no VO, beats removed).
V18 landed `landing-v18/` (134.88s, VO attached at 27s using
Dec 20 master sha 25cee50e, sha256 file 1727162d...e3d3 verified
read-back + reassembled Dec 21). For V19/V20 swap in the default
voice master from owner-vocal-v18-dec21. Wrong 69s assembly proof
superseded. NOT APPROVED pending owner verdict.

- Xbox/Steam inventory + Tekken 7 held material Dec 21: `docs/XBOX-STEAM-TEKKEN7-INVENTORY-DEC21.md`, pack `production/tekken7-xbox-steam-dec21/` (manifest.json, proof stills + dnc-on-Pantera video). Banks: `production/animation/banks/` kinrotsm.arc/common.arc/dncrotsm.arc.

## EP01 ECHO VOCAL LANDED (Dec 21 09:50 CST owner order)
Echo vocal + mixing/mastering IS in the repo now:
`production/ep01-immortal-qombat/owner-vocal-echo-dec21/`
Single-file mp3 `EP01-Cape-Jones-ECHO-VOICE-MIXED-MASTERED-echo-from-2m02s-starts-at-title-card.mp3`
sha256 415f27ff...e6b830, wav chunked .part-00..02 sha256
84ef5165...b1836, 110.84s (107.84s speech + 3s echo tail).
Dry default voice until episode 2:02 = vocal t=95.0s, echo send
ramps in there and runs to the end. Vocal t=0 = title card fade
27.0s, no trim/re-time. Attach: `attach_echo_vocal.py` in the
pack, pre-VO picture/audio only, duck 0.35. For V19/V20 this
replaces the dry default master in owner-vocal-v18-dec21.
NOT APPROVED pending owner ear verdict.

## EP01 TIMELINE + BUILDER LANDED (Dec 21 10:51 CST owner yes)
Openable Blender Video Sequencer timeline for Episode 1 is in the repo:
`production/ep01-immortal-qombat/timeline-dec21/`
- `EP01-V18-timeline.blend` (24fps, 1280x720, sha256 fa05c2b4013b...)
  Picture split at measured cuts 0 / 17.04 / 19.04 / 81.04 / 130.04 /
  134.88s: cold open house, mask close-up, purple room, BOTH-3D temple
  fight with health bars, IMMORTAL QOMBAT title. Echo vocal strip at
  27.0s (dry to 2:02, echo to end), V18 baked audio muted reference so
  nothing stacks. Markers: vocal in, fight in, echo in, title card.
- `build_ep01_timeline.py` rebuilds it; `contact.jpg` eye-check frames;
  `SHA256.txt` hashes; `land.py` re-lands/verifies.
- The 2D-rig Cape vs Pantera cut is NOT in here and is NOT Episode 1
  (owner correction Dec 21 09:49 CST). Before/both-3D cut is the episode.
- Media referenced not packed; relink from landing-v18/ and
  owner-vocal-echo-dec21/ (see README in the pack).
- Still owed: v18/v19/v20 builder scripts and the saved .blend of the
  3D arena fight scene itself. This timeline is the edit, not the scene.
NOT APPROVED pending owner verdict.

## TIMELINE PROJECTS LANDED (Dec 21 11:11 CST owner order)
Multiple saved timeline projects, CapCut/FL style, now live at repo root:
`timeline-projects/` — read `timeline-projects/projects.json` first.
- 4 saved projects: `ep01-immortal-qombat` (both-3D episode, working),
  `ep01-v19-working` (save-as copy, draft), `cold-open-pensive-window`
  (approved base), `brotherman-introduces-afrobeatz` (approved).
- Each project: `project.json` (source of truth: name/strips/markers/
  rig references) + `timeline.blend` (EDIT scene VSE timeline +
  RIG-LINKS scene) + README.
- `tools/timeline_projects.py`: list / info / new / save-as / validate /
  build. Validate gate fails channel overlaps and any strip/rig without
  a repo_path reference — media and rigs are referenced, never
  copy-pasted or hand-tooled into a project.
- Any agent: pick the named project, edit project.json, validate, build,
  land. Do not mix projects; save-as for a new version.
NOT APPROVED pending owner verdict (approved projects keep their status).

## TIMELINE PROJECTS ALL CUTS LABELED (Dec 21 13:14 CST owner order)
18 saved projects in `timeline-projects/`, read `projects.json` first.
OFFICIAL WORKING CUT Episode 1: `EP01-PARTIAL-scenes-V18-full.mp4`
(both 3D Cape Jones vs Pantera, temple arena, health bars) at
`timeline-projects/projects/ep01-immortal-qombat/`. V17/V19/V20 same
episode versions. 2D fight-v2 = REFERENCE ONLY not Episode 1.
Every project: actual_filename + role + 5 layers (picture/rigs/
production/post/audio) + editors EDIT/RIG-LINKS/PRODUCTION-LAYERS/
POST-PRODUCTION in timeline.blend + project.json source of truth.
Validate gate fails missing filename/role/layers/editors or copy-paste.
NOT APPROVED pending owner verdict (approved keep status).

## PRODUCTION STUDY GUMBALL/FOSTER'S/SMILING FRIENDS (Dec 21 13:27 CST owner order)
Full list landed `docs/production-study-dec21/PRODUCTION-STUDY-GUMBALL-FOSTERS-SMILING-FRIENDS.md`.
All three: Flash/Animate symbol core, not Harmony. Rig=library (drawn views,
joint parts, comps, numbered hand/mouth/pose libraries), stock vs scene hard
split, naming carries episode/scene/stage/version, voice/timing lock before
boards/animation, layout pack = contract, backgrounds = department + plate/
card library sourced at breakdown, final color before animation, AE comp gate
(exposure halfway, ambient tint, hard rim, ambient shadows), reuse indexed.
Missing parts filled: Gumball S2 rigs zip 132 files listing + puppet/scene FLA
internal structure studied (names/structure only, study-only, local swept);
gap-fill manifest variant discipline. Still unstudied: 43.52GB full pull,
Foster's other releases/FLA geometry, Smiling Friends no material held
(internet only). NOT APPROVED pending owner verdict.

## STUDIO SYSTEM + ACTUAL GIGA INTERNALS (Dec 21 13:43 CST owner order)
Actual rigs/backgrounds parsed: Gumball stock puppet + 2 scene FLAs + Foster's
OLE rig, measured numbers in `docs/studio-dec21/GIGA-ACTUAL-RIG-BG-INTERNALS-DEC21.md`
(almost no tweens, 100% graphic pose banks, 15-layer sandwich puppet, joint-origin
pivots, scene rack, single-plate BG, label-indexed banks). Internet gaps filled
`docs/studio-dec21/RESEARCH-ADDITIONS.md`. Combined list
`docs/studio-dec21/STUDIO-LIST-AND-BUILD-DEC21.md`.
Built `studio/` at repo root: library/ stock index 28 entries (17 APPROVED),
episodes/ep01-immortal-qombat/ layout pack v018 for official V18 both-3D cut,
tools/studio_naming_gate.py PASS studio / FAIL fixture, STUDIO-PIPELINE.md.
Study-only, references only, no media copied. NOT APPROVED pending owner verdict.

## SOURCE RIGS + SETTINGS FROM PICTURES (Dec 21 13:56 CST owner order)
Report `docs/source-rig-room-dec21/REPORT-SOURCE-RIGS-SETTINGS-DEC21.md`: what opens
FLA/XFL/SWF/AI/PSD/AEP/BLEND/TNZ assembled (Animate+FFDec free, Blender GP,
Tahoma2D levels/Xsheet), 360 turn = drawing substitution dial, swap banks
eyes/mouth/hands/outfit/headcomp, room from pictures = plate stack + camera
projection + shadow catcher + comp lighting recipe. Built `studio/rig-room/`:
rig-360-manifest.json, build_blender_rig_room.py, cape-rig-room-dec21.blend
(RIG_360/SWAP_BANKS/ROOM_PLATES/LIGHTING, reopen-verified), proof sheet.
Sweep inventory `docs/source-rig-room-dec21/SWEEP-INVENTORY-DEC21.md`.
NOT APPROVED pending owner verdict.

- Repo audit Dec21 13:59 nothing hostage: `docs/REPO-AUDIT-DEC21-1359.md` (clean-alpha landing state, clean-fla-giga resume command, verbatim docs/verbatim-log/cape-jones-repo-audit-dec21-1359.md)

## FULL RIG ALL CHARACTERS + GIGA REVERSE ENGINEERING (Dec 21 15:06 CST owner order)
Pack `production/universal-rig-8dir/full-rig-dec21/`: research-videos-tools.md
(native Animate Graphic Symbol pose banks + Frame Picker, flop opposite side,
no auto-360 dial, turning = drawing substitution; Harmony/Tahoma/GP rebuild
equivalents, FFDec SWF only; sourced/inferred labeled), giga-reverse-engineering.md
(measured internals, study-only), character inventory, full-rig-manifest
(8 characters 320/320 cells 5,108 labeled pieces), dial proof sheet all
characters level row eye-checked. Defects named: Roxie/Sable default 39/40 owed,
per-piece offset registry owed, clean-FLA pack landing rate windows.
NOT APPROVED pending owner verdict.

- Roxie/Sable full-40 default outfit (1/40 each, blocker/spec/gate/charts): `production/universal-rig-8dir/roxie-sable-default40-dec21/`

- Generation model + art style answer: `docs/generation-model-answer-dec21/GENERATION-MODEL-AND-ART-STYLE-ANSWER-DEC21.md`

- Clean-alpha FLA pieces all 8 characters 40 spherical cells + no-shortcuts law/gate: `production/universal-rig-8dir/clean-alpha-fla-dec20/` brotherman 40/40 cells 600 pieces owed 0 coverage min 0.981 mean 0.991; cape-jones 40/40 cells 625 pieces owed 15 coverage min 0.978 mean 0.988; velvet 40/40 cells 593 pieces owed 7 coverage min 0.994 mean 0.996; roxie 40/40 cells 599 pieces owed 1 coverage min 0.992 mean 0.995; sable 40/40 cells 600 pieces owed 0 coverage min 0.984 mean 0.992; afrobeatz 40/40 cells 600 pieces owed 0 coverage min 0.995 mean 0.999; jerome 40/40 cells 600 pieces owed 0 coverage min 0.988 mean 0.998; pantera-2d 40/40 cells 600 pieces owed 0 coverage min 0.954 mean 0.994.

- Google Flow route Roxie/Sable: `docs/google-flow-route-dec21/GOOGLE-FLOW-ROUTE-DEC21.md` + `flow-prompts.json`

- Roxie/Sable Flow default40 batch+slice/gate: `production/universal-rig-8dir/roxie-sable-flow-dec21/README.md`

- Roxie/Sable Flow downloaded sheets sliced+gate FAIL+report+v2 prompts: `production/universal-rig-8dir/roxie-sable-flow-dec21/downloaded-sliced-dec21/`

- Roxie/Sable Flow/Gemini v2 sheets sliced+eye gate FAIL+report: `production/universal-rig-8dir/roxie-sable-flow-dec21/v2-eye-gate-dec21/`

## OUTFIT SWAP + APPROVAL QUEUE + DIAGONAL 160 (Dec 21 23:04-23:09 CST owner orders)
Pack `production/universal-rig-8dir/outfit-swap-dec21/`: 8-character inventory
(AfroBeatz done APPROVED rig v7 40/40 default; Jerome chart APPROVED Dec21
23:06 CST chart only, sheet/rig/voice v3 pending, grill only in close-up;
only Roxie/Sable default 39/40 owed each, cast default 242/320), outfit-swap
research (same master rig, outfit part banks per touched slot, sourced/
inferred labeled), Roxie/Sable/Velvet other-outfit sheets+manifest+gate
(defects labeled, catsuit swap-only), 34-item approval queue top versions
only, diagonal 80 + 160 specs (32 yaw x5 pitch=160/char, 1280 slots, 960
owed, smoother turn steps not FPS). NOT APPROVED pending owner verdict
except Jerome chart.

- Jerome rig v4 mouth fix (NOT APPROVED): production/characters/jerome/rig-v4-mouth-fix/ README, mouth-registry.json, before/after face proof, renders/jerome-rig-v4-mouth-fix-proof.mp4. v3 DISAPPROVED mouth placement only Dec21 23:06 CST.

- Roxie default Flow reference-attached rows + level cells + proof: `production/universal-rig-8dir/roxie-flow-ref-dec21/`

- Jerome rig v4 mouth fix APPROVED Dec22 09:50 CST by owner thumbs-up on proof video: production/characters/jerome/rig-v4-mouth-fix/ (README, mouth-registry.json, renders/jerome-rig-v4-mouth-fix-proof.mp4, landed b163d7dd484f). v3 mouth pivot superseded for mouth placement. Jerome sheet v3 / voice v3 still own pending status, not approved by this reaction.

- Locked clean-sheet generation method (Flow Nano Banana reference-attached, no exploded sheet, no joints): `docs/CLEAN-SHEET-GENERATION-METHOD-LOCKED.md`; Roxie clean level row APPROVED Dec22: `production/universal-rig-8dir/roxie-clean-level-dec22/`

- Dec22 clean sheet rows (Velvet/Sable PASS rows, Roxie pitch FAIL reference): `production/universal-rig-8dir/clean-sheets-dec22/REPORT-CLEAN-SHEETS-DEC22.md`

- Outfit-swap proof APPROVED Dec22 23:33 CST (proof image only): verbatim `docs/verbatim-log/cape-jones-outfit-swap-proof-approval-dec22-2333.md`; pack ca487b9014b6 otherwise NOT APPROVED. <!-- outfit-swap-proof-approved-dec22-2333 -->

- Diagonal 354 tier addendum + proof: production/universal-rig-8dir/outfit-swap-dec21/diagonal160/DIAGONAL-354-TIER-ADDENDUM-DEC22.md


## Jerome grills Dec 22 2026
Black diamond grill variant + cleaner v2 clean-alpha-outside-only landed production/characters/jerome/grill-dec22/; old grill kept, replacement pending owner verdict; grill color per episode/character variant.


## Sable alternate catsuit rows Dec 23 2026
4 detailed clean rows (high+30/low-30/bottom-up-60/level) landed production/universal-rig-8dir/clean-sheets-dec22/sable/alternate-catsuit-dec23/ as ALTERNATE outfit sheets, NOT default; default-outfit detailed rows still owed.

## SMILING FRIENDS + GUMBALL DESIGN-RULES WIRING (Dec 24, 2026)
- `docs/SMILING-FRIENDS-GUMBALL-DESIGN-RULES-WIRING-DEC24.md` — 16 Smiling Friends rules + 7 Gumball techniques mapped apply/adapt/do-not-apply vs Cape canon; DEADPAN/ACTION/TRIP registers; trippy playbook. Correction: Smiling Friends material IS held (Charlie/Pim rigs + 18p design-rules PDF in cn-gigaleak-cartoon-vault, inventoried there smiling-friends/INVENTORY.md); no scene/episode files. Muse Fringe.
