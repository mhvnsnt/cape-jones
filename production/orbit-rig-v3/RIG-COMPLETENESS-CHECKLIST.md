# Cape Jones — Rig Completeness Checklist (Perfect Industry Standard)
Owner directive Dec 22 2026: log everything a perfect industry-standard rig needs — everything Gumball / Foster's Home / Cartoon Network / Adult Swim / Smiling Friends rigs have, and more. Based on gigaleak study, repo research (`cape-jones-rig-research.md`, `PUPPET-SYSTEMS-DEC22.md`, `GAP-STANDARD-DEC22.md`), and Dec 22 build lanes.
Status: **DONE** = built+gate-passed · **OWED** = build work remaining · **VERDICT** = waiting owner call. Laws throughout: default all-white eyes NO PUPILS (pupils expression-only swappable clean FLA pieces, never hand-painted), clean alpha no black halo/extra outline on in-face pieces, measured placement never guessed, approved masters only / no quality rot / gate before shipping, no hostage work (land labeled main), sign work — Muse Cape.

## A. Angles / full turnable (beyond CN — they fake this)
- [x] DONE 144 base grid (16 yaw × 9 pitch −60..+60), per-cell provenance manifest
- [x] DONE 178 standard (+±75 rows, +90 top-down pole, −90 bottom-up pole; poles+front±75 generated-drawn keys)
- [x] DONE 266 tier (24 yaw) + 354 full grid (32 yaw × 11 pitch + 2 poles), individual cell files + FLA sheets per pitch row
- [x] DONE Orbit rig: yaw/pitch drag+sliders, SRC/TRF labels, Godot `cell_id()` pole-aware; orbit GIFs incl. through poles
- [ ] OWED Drawn identity-locked keys replacing ~310 transform-derived cells (diagonal/pitch/pole priority)
- [ ] OWED Drone orbit video MP4 top-to-bottom every angle (lane running Dec 22)
- [ ] VERDICT Per-cell approval: cast 40-sheets (approved default cells 10/1,152); transform cells interim accept vs drawn-only

## B. Face banks / expression depth (Gumball GB200: eyes 37 labels, mouth 133)
- [x] DONE Eyes 37 labels (default-blank approved; pupil variants expression-only) — owner APPROVED fixed sheet
- [x] DONE Mouths 144 labels (13 visemes + expressions/variants; drawn generated, procedural sheet placeholder-only archived)
- [x] DONE Brows 16 labels; OH mouth outer-ring removed; AH/OH procedural replaced drawn
- [x] DONE Lip color standard: pale tan-pink 75% toward tan (233,171,130), means 224–229/152–157/120–126, never pinker/paler; tongue/gums untouched — owner APPROVED, gate-enforced
- [x] DONE Measured placement/expression measurements: sockets, centres (eyes 238,96; brows 238,80; mouth 239,154/52px), per-label bbox/scale/shape, face-units
- [ ] VERDICT Mouth bank final approval (144); flagged variants (lip-ring set superseded by lipfix, pout etc. in targeted-12 fixed)

## C. Body puppet systems (Foster's/Gumball/Smiling Friends method)
- [x] DONE Nested symbol tree spec (CharacterRoot>BodyRig/HeadRoot>FaceMask>swaps) in master/rig.json + puppet.json
- [x] DONE Frame-label swap system (eyes 37/mouths 144/brows 16/hands) + label picker in index.html
- [x] DONE Anatomical pivots/grid: 1000 units=figure height, 15 joints × 8 directions Cape, bones measured, no-float FK rule, cast pivots.json template-derived labeled
- [x] DONE Layering laws: default z-stack, angle rules, pose rules (arm front/behind torso, hand front face/behind head, cape wrap), animator layer keyframes (not permanent locks); wired index+Godot
- [x] DONE Masking: FaceMask clip ellipse wired index+Godot `mask_contains()`
- [x] DONE Skew doctrine: draw every angle AND skew where necessary (Pringle rule); easing curves, never linear
- [ ] OWED Limb-isolated pieces + joint caps (elbow cap owed; slice-masked pieces expose torso chunks on rotation)
- [ ] OWED IK/FK switch + deformers (envelope/asset warp), cape deformer physics wiring
- [ ] OWED Pivots permanent in FLA master, all 354 cells measured (front exact, others derived labeled)

## D. Libraries (Foster's reuse system)
- [x] DONE Hands 28 total (12 source + 16 generated gestures)
- [x] DONE Cape system (unique vs CN): 12-frame cape cycle + parts (shoulder L/R, clasp, hem), billow/sweep/hang/flap/wrap
- [x] DONE Trick/extreme pieces: 76 (fist/foot-to-camera, wide/tele, smear/multiples/squash foreshortening)
- [x] DONE Eye/mouth/body cycle frame lists; idle/walk/fight cycle player 12fps frame-sync + cape player
- [ ] OWED Redraw-extremes library depth (Gumball 80–90% puppet + redraw; Smiling Friends held poses/abrupt swaps)
- [ ] OWED Hand depth all angles; outfit/skin swaps same pivot/scale/z (Sable/Roxie default 39 cells each missing — VERDICT generate?)
- [ ] OWED Shot/scene reuse library + versioning; grounding/contact shadow library

## E. Animation workflow
- [ ] OWED Lip-sync phoneme mapping + audio sync (visemes exist; mapping table/automation owed)
- [ ] OWED Onion-skin/pose-to-pose workflow + timing/spacing charts
- [x] DONE Turn thresholds/angle buckets + interpolation (swap at thresholds, in-betweens documented)
- [ ] OWED Animator controls polish: sliders/dials, orbit dial in Godot, label picker UX
- [ ] OWED Cycles animation-grade polish (idle/walk/fight/cape/blink)

## F. Master file / comp / export (Flash→AE CN pipeline, $0 tools)
- [x] DONE Master layered workspace: master/rig.json single editable source, frozen hashed masters, proofs exports only
- [x] DONE Quality gate gate.py + GATE-STANDARD: masters hash, source-is-master, one-resample, placement diff, sharpness floor, pupil/flat-fill/pink/halo audits, provenance, lane ownership; in repo AGENTS.md/LAWS.md + TOP LAW #6
- [ ] OWED FLA master (JSFL builder, nested symbols permanent registration) + comp template (shadow/rim/grain/DOF, Natron/Blender/Godot free)
- [ ] OWED Export interchange verified: Godot in-engine run, Spine interchange
- [ ] OWED Hires head regeneration identity-locked (native 450×222 ceiling; fake-hires deprecated)
- [ ] OWED Binary landing: cell/bank/pupil PNGs local-committed, batched browser upload to main

## G. Cast rollout (after Cape perfect)
- [ ] VERDICT/OWED BROTHERMAN → AfroBeatz → Sable/Velvet/Roxie → Pantera → Jerome (+Chowder/dancers no 40-sheet yet): 178/354, banks, pivots measured per character, gate, per-cell verdicts. Approved cells now: Cape 1+8 pupils-variant, BROTHERMAN 2, AfroBeatz/Sable/Velvet/Roxie/Pantera/Jerome 1 each.

## H. Adult Swim / Smiling Friends specifics
- [x] DONE Held-pose/abrupt swap capability (frame labels + snap easing); mixed-media comp spec
- [ ] OWED Smear/impact frames depth, live-action/photo background comp integration, deliberate off-model extremes library

— Muse Cape

## I. GOLDEN RIG METHOD LAW (owner, 2026-12-25 — see GOLDEN-RIG-METHOD-LAW.md)
- [x] DONE Law logged: approved master/palette lock; pieces drawn separate complete occluded shapes clean alpha; never partition/square cut/crop/window; nested symbols measured pivots; swap libraries per-angle expressions; pose+skew redraw extremes; 360 angle reference; cycles sync; hand depth + cape deform; lip-sync exposure timing ones/twos/threes; animator controls; FLA/XFL verified in Animate; comp shadow/rim/grain/parallax; raw alpha/no crossfade/UNUSED blocklist; gate+owner verdict; production shot proof
- [x] DONE Square-cut partition piece-out deleted + blocklisted (4,944 files, main f80dc268, blocklist 5,531 hashes)
- [ ] OWED Drawn complete piece set w/ occluded completions (front proof, then rollout)
- [ ] OWED Per-angle expression pieces (banks front-placement only)
- [ ] OWED FLA/XFL opened+verified in Adobe Animate
- [ ] OWED Animator controls/cycles/lip-sync/hand-depth/cape/comp proven in production shot

— Muse Cape (golden method lane)

## J. COMPLETE RIG LANES RECOUNT (2026-12-25, complete rig lane)
Stale OWED closed by evidence: drawn 360 keys replacing transform cells DONE (360+359 owner-approved 48fps); drone orbit DONE; binary landing DONE (no-hostage sweep remainder 0).
Lane B systems DONE main 92d915ad: IK/FK+deformers+cape, lip-sync, onion/timing, controls, cycles polish, shot/shadow library, comp template. Production dialogue-audio proof OWED.
Lane D libraries DONE main 392caf42: drawn extremes/hand-depth candidates VERDICT, photo comp, outfit/skin registry, cast template/audit. Sable/Roxie generation VERDICT (no approved base), cast banks OWED.
Lane C FLA/export DONE: existing FLA nested symbols, JSFL, pivots 360 labelled, Spine export verify, Godot 4.3 master-sprite proof PASS, hires candidate gate. Adobe Animate/Spine editor NOT available: Animate verification OWED, never claimed.
Lane A drawn pieces DONE main d41076e8: existing front reused 0 new, 7 non-front dirs 131 pieces gate PASS, per-angle expressions, occlusion proof, 8 in-between rig spots (drawn in-between pieces OWED). Likeness VERDICT owed, missing pieces flagged in manifest.
Lane E production shot DONE main f6b7fe41: 288f/12s proof existing rig, individual verdict prep. Owner VERDICT owed.
Remaining OWED exact: Animate open; drawn in-between rig-spot pieces; missing 8dir pieces (side cape separate, sideL brows, 3q-back variants); mouthless head base; cast banks/pivots + Sable/Roxie base; alternate outfit art; real dialogue audio lip-sync proof; owner verdicts (5 groups, individual files verdict/individual/).
— Muse Cape (complete rig lane)
