# Approval Registry — Cape Jones (gate, owner Dec 19 2026 00:00 CST)

Owner words: "There should be a gate on things where I approve things and
where I didn't approve things. I never approved for that version of Jerome
to be used anymore I actually have changed what he looks like a lot since
then and his actual canon usable look is nowhere close to that anymore."

## Gate
- Every character / concept / rig version is APPROVED, NOT APPROVED, or
  SUPERSEDED in this registry, with date and owner words.
- Nothing NOT APPROVED or SUPERSEDED may be used as a build base, rigged,
  put in a scene, or shown as canon. Check this registry before building.
- New concept/rig versions enter as NOT APPROVED (pending owner verdict)
  until the owner approves them in words; approval is recorded here with
  date + quote. Silence is not approval.
- When the owner changes a look, the old version is SUPERSEDED the same
  session and every doc/scene using it is named for rework.

## Jerome
- SUPERSEDED / NOT APPROVED: concept v1 purple paisley suit, cream shirt,
  wave fade, goatee, gold J chain
  (characters/jerome/concept/jerome-*-v1.*, c29a4239, 3ca071b4).
  Owner Dec 19 00:00 CST: never approved that version for use anymore,
  changed him a lot, canon look nowhere close. The Chowder HQ proof
  (86b23979) used this superseded Jerome — defect, scene to be redone
  only on canon Jerome after approval.
- CANON DIRECTION (current, pending final owner approval of a locked
  sheet): Concept V2 show-style — Florida wicks, sunglasses, tattoos,
  open leopard jacket, black pants
  (production/cold-open-pensive-window/concepts/jerome-concept-v2-showstyle.webp,
  34f36558). Diamond grill (jerome-grill-concept-v1.webp, f5eb0e0e).
  Pendant is a black-fill gold-outline CROSS on gold chain; letter J
  retired, never make it the J again (JEROME-CROSS-PENDANT-LOCK.md,
  77c9c866, owner Dec 18 22:38 CST). Note: V2 sheet still shows J
  pendant and no grill.
- NOT APPROVED (pending owner verdict, Dec 19 2026): corrected locked
  sheet V3 — front + head close-up + diamond-grill detail + cross-pendant
  detail callouts, cross not J, grill visible
  (production/cold-open-pensive-window/concepts/jerome-locked-sheet-v3.webp
  / .png / .md). Composite of existing canon art only, eye-checked.
  No Jerome rig/scene build from V3 (or any Jerome) until the owner
  approves this sheet in words.

## Velvet
- APPROVED direction: painted concept v2 (velvet-concept-painted-v2.webp,
  086d7060ea) — deep brown skin, big dark curls, bang raised above nose
  (owner Dec 18 21:26 CST), cheetah one-piece, gold hip ring, pink
  platforms. Dancers loop verdict Dec 18 21:58 CST: "perfect", saved as
  Rig Jones V2 (f75b30652a).
- NOT APPROVED: Rig Jones V3/V4 cut-from-sheet rigs (Dec 19) — owner
  verdict "really bad and broken" / slop, superseded by golden rig.
  Pose-panel clip movement is not a rig (owner Dec 19 00:00 CST).
- APPROVED PERFECT: Velvet golden rig (rigs-golden/velvet, c4072011) —
  owner Dec 19 05:00 CST: "way way better... This one is done perfectly",
  Velvet is the standard the other girls are measured against.

## Roxie / Sable
- Owner exploded cutout sheets supplied Dec 19 00:22 CST are the approved
  build base for all three dancers.
- APPROVED PERFECT: Roxie golden rig (rigs-golden/roxie, a61cca17) —
  owner Dec 19 05:01 CST: "Roxie (middle, red hair) perfect too."
- Sable golden rig (rigs-golden/sable): neck/head seated to the
  Velvet/Roxie standard Dec 19 (neck_base 15.4px below shoulder line,
  matching Roxie's 15.0px; was 29.7px above it, head extended) —
  NOT APPROVED yet, pending owner verdict on the fixed proof.
- Design heights: Velvet 1.00, Roxie 1.07 (tallest), Sable 0.94.

## Dances / movements (library: rigs-golden/dance-library/)
- APPROVED: original-party-dance (V1/V2 movement) — owner Dec 19 05:02
  CST: keep V1/V2 dance movements, moving good; scene needed scenery +
  rig upgrade, not movement change. All dances/movements made are saved
  named in the library with approval status; upgrade/add more dances.
- NOT APPROVED yet: golden-keyframe-dance, arms-up-sway,
  hand-on-hip-shimmy, bounce-arm-waves (pending owner verdict).

## BROTHERMAN
- APPROVED: Rig Jones 3 (owner Dec 18 11:23 CT, accepted), locked
  likeness docs/BROTHERMAN.md. Rig Jones 1/2 SUPERSEDED (draft/redrawn,
  reference only, never graft onto v3).
- REJECTED: flex/open/grab swaps v1 (owner Dec 19 12:53 CST: square crops,
  visible stretch/distortion, beneath golden standard).
- NOT APPROVED pending owner verdict: golden rebuild flex/open/grab swaps
  (Dec 19, make_golden_swaps.py, docs/GOLDEN-RIG-GATE.md).

## Cape Jones
- APPROVED: existing clean built rig / clean alphas (owner Dec 18
  22:01-22:04 CST: use the approved rig Duet used, build newer/better on
  top). Square-crop rebuilds NOT APPROVED, banned. Talking/mouth round 5
  approved Dec 18 20:39 CST, do not regress. Campy walk saved as option;
  hunched walks are variations, non-hunched are defaults (Dec 18 21:55).

## Pantera
- APPROVED: Tripo model skeleton/rig perfect, leave untouched (Dec 18
  22:00 CST); finger curl all joints "good, perfect" Dec 18 21:57 CST.
  Tekken attires: Tekken King skeleton/rig on Tekken skins (ordered,
  pending proof). Facing gate: talking/interacting characters face each
  other unless scene direction says otherwise.

## BROTHERMAN FLA rig v1 (Dec 19, 2026)
- NOT APPROVED pending owner verdict: clean FLA exploded-sheet rig
  `production/2d-parking-lot/brotherman-fla/` (owner Dec 19 14:03 CST:
  stop cutting rig from concept art square crops; clean FLA pieces/sheets
  all angles Gumball-level). Concept-cut approach rejected for new rig work.

<!-- APPROVED-DEFAULT-WALK-2026-12-19 -->
## Cape Jones approved default walk/idle (owner Dec 19, 2026 17:22 CST)
- APPROVED PERFECT / NEW DEFAULT: frontfix walk/idle in
  `spawn/quality/walkmasc-capecloth-frontfix/` (landed 69e235a9c1).
  Owner: "Okay perfect make that the approved new default... he should
  never regress or do any other different walk unless I say so. Or unless
  we are planning it for like a scene or something like that or like you
  just author something new or it's in the animation."
- Default clips: `walk_default_masc` / `idle_default_masc` (front-fixed:
  upright unhunched, arms outward never inward, elbows clear of waist,
  hands outside thighs, feet flat floor-tracked heel-strike/flat/toe-off,
  cape bone-collider cloth). Actor speed 1.12 m/s.
- Model: `cape-jones-spawn-walkmasc-capecloth-frontfix.glb`
  48,276,016 B sha256
  1674299887f8eb84dd81cdcac9a885766fc2049ba8d326523d9b6e76e9cf4acd
  (chunks + manifest + reassemble.py in the folder above).
- NEVER REGRESS: no other walk/idle as Cape Jones default in Spawn, 3D
  show, game, or proof renders. Campy hunched bent-arm walk is a labelled
  OPTION only. Exceptions only: owner says so, a planned scene reason, or
  a newly authored animation with a stated reason. Any different default
  is a regression and fails the gate before showing.
- Spawn/Savi: swap this GLB in as the Jones model, default walk/idle clips
  above, speed 1.12 m/s, campy selectable only; play-test front+side.
  Full instructions: docs/APPROVED-DEFAULT-WALK.md.
<!-- /APPROVED-DEFAULT-WALK-2026-12-19 -->

- BROTHERMAN full-GP rig v7 (mesh-skinned trapezius + expanded FLA hands/mouths/eyes/heads): NOT APPROVED pending owner verdict, Dec 19 2026 18:42 CST order. Path production/2d-parking-lot/brotherman-fla/full-gp-v7/

- BROTHERMAN full-GP rig v8 (shoulder-girdle mesh stretch torso-arm, head scale locked perspective-only, back-view fist under wrist tape, square-crop heal border-alpha-0 gate): NOT APPROVED pending owner verdict, Dec 19 2026 19:09+19:11 CST orders. Path production/2d-parking-lot/brotherman-fla/full-gp-v8/

- BROTHERMAN voice (Kokoro am_onyx 0.92 promo processing) + 'this used to be me' photo gag scene: APPROVED Dec 19 2026 22:16 CST. Owner: voice does not sound like Hulk Hogan but is funny, save as his voice permanently, never use a different voice unless owner says so; scene approved, no change needed. Weights chunked 8MiB in voice/weights-chunks/ with sha256 manifest + reassembler; whole files stored once God-Molecule-Show-Studio voice/kokoro/. Path production/2d-parking-lot/brotherman-fla/photo-gag-this-used-to-be-me/

- AfroBeatz concept turnaround + FLA exploded sheet + 'Took All My Hoes' V2 mix: NOT APPROVED pending owner verdict, Dec 19 2026 19:49 CST order. Paths production/characters/afrobeatz/ and production/music/took-all-my-hoes/. Music levels V1/V2/V3+ in docs/MUSIC-PRODUCTION-LEVELS.md, owner chooses.

- AfroBeatz concept/turnaround/FLA sheet: APPROVED visual identity, owner Dec 19 2026 20:04 CST ('yeah that's him ... looks good for him'); owner voices him mixing/mastering/vocal-change. Katana chain scene continuity: present stays, absent never appears, gate checked. Rig v1 dual GP overlays canonical swaps broadcast gates: NOT APPROVED pending verdict. Path production/characters/afrobeatz/rig-v1/

- BROTHERMAN full-GP rig v9 elbow pegs removed hands swapped wrist auto-center trap mesh evaluated: NOT APPROVED pending owner verdict Dec 19 2026 20:02 CST. Path production/2d-parking-lot/brotherman-fla/full-gp-v9/

- BROTHERMAN full-GP rig v10 girdle/pec-deltoid stretch belt black fill chin teal removed elbow stretch: 80-90% close approved direction, NOT APPROVED pending owner verdict Dec 19 2026 20:47 CST. Path production/2d-parking-lot/brotherman-fla/full-gp-v10/

- BROTHERMAN full-GP rig v11 shoulder triangle closed mesh behind torso clavicle blue removed: NOT APPROVED pending owner verdict Dec 19 2026 21:40 CST. Path production/2d-parking-lot/brotherman-fla/full-gp-v11/

- Jerome locked sheet v3 concept: NOT APPROVED, owner verdict pending. Rig v1 (25 shaped clean-alpha pieces, dual GP overlays, canonical swaps, idle/talk/laugh/point/walk): NOT APPROVED pending verdict, built Dec 19 22:18 CST owner order. Path production/characters/jerome/rig-v1/

- AfroBeatz voice: V3 mix DRAFT voice/vocal chain saved (lead 206.6Hz G#3 octave 3); V4 deep official candidate lead -12st about 103Hz G#2 octave 2 Pop Smoke/RZA centre zone + extra-deep -24st variant: NOT APPROVED pending owner ear verdict Dec 19 2026 22:21 CST. Path production/music/took-all-my-hoes/AFROBEATZ-VOICE-REGISTRY.md

- BROTHERMAN full-GP rig v12 interior triangle behind torso straps exact outside fill removed circled regions: NOT APPROVED pending owner verdict Dec 19 2026 22:05 CST. Path production/2d-parking-lot/brotherman-fla/full-gp-v12/

- AfroBeatz rig v1: SUPERSEDED Dec 19 2026 22:19 CST owner ('thrown together trash rig', no overlay/Grease Pencil BROTHERMAN method; facial expressions good keep exact). Rig v2 BROTHERMAN GP method dual overlays skeleton+full landmarks contour-cut body canonical swaps chain continuity gate PASS: NOT APPROVED pending verdict, build base replacing v1. Path production/characters/afrobeatz/rig-v2/

- BROTHERMAN full-GP rig v13 strap patches removed interior triangle kept hip ball-cap no pop: NOT APPROVED pending owner verdict Dec 19 2026 22:38 CST. Path production/2d-parking-lot/brotherman-fla/full-gp-v13/

- AfroBeatz rig v2: SUPERSEDED Dec 19 2026 22:44 CST owner (amateur hand-tooled, alphas not clean, white spaces behind arms, stiff no bones/joints; expressions covering nose). Rig v3 flood-matte clean alpha white fringe 0, FK shoulder-elbow-wrist fluid, feature-only expressions nose ROI diff <=1 all swaps, chain continuity, gate PASS: NOT APPROVED pending verdict, build base replacing v2. Path production/characters/afrobeatz/rig-v3/

- Scene BROTHERMAN introduces AfroBeatz (Dec 19 2026): BROTHERMAN v11 rig, locked approved funny voice Kokoro am_onyx chain new intro lines, AfroBeatz approved identity walks in katana chain ON whole scene, performs rap_point to Took All My Hoes v3 mix snippet, BROTHERMAN laugh react, title card name only no subtitle, no em dash. NOT APPROVED pending owner verdict. Path production/scenes/afrobeatz-intro/

- BROTHERMAN full-GP rig v14 extra straps removed skin strips removed full-res crf12 video matches stills: NOT APPROVED pending owner verdict Dec 20 2026 00:00 CST. Path production/2d-parking-lot/brotherman-fla/full-gp-v14/

- Jerome rig v1: SUPERSEDED owner Dec 20 00:02 CST (arms clipped, hand-tooled cropping). Rig v2 (16 clean-alpha pieces whole-figure flood mask partitioned at joints, full arms, dual GP overlays, gate PASS border 0 arm clip 0 IoU 0.9792): NOT APPROVED pending verdict. Path production/characters/jerome/rig-v2/

- AfroBeatz rig v3: SUPERSEDED Dec 20 2026 00:01 CST owner (eyes/mouth not covering native brows/eyes/mouth cleanly, arm/wrist alphas not clean). Rig v4 computed face placement over diffusion-inpainted clean face base, GP overlay zoom in/out, arm/wrist alpha cleanup + proximal hand anchors, gate PASS: NOT APPROVED pending verdict, build base replacing v3. Path production/characters/afrobeatz/rig-v4/

- Scene BROTHERMAN introduces AfroBeatz v2 remake (Dec 20 2026): BROTHERMAN v14 rig locked approved funny voice exact lines, AfroBeatz v4 fixed rig gate PASS katana chain ON whole scene, owner vocal deep official candidate mix v4 snippet not AI voice, title card name only, no em dash. Supersedes afrobeatz-intro v1 broken-rig scene. NOT APPROVED pending owner verdict. Path production/scenes/afrobeatz-intro-v2/

- AfroBeatz rig v5: APPROVED clean form Dec 20 2026 00:49-00:50 CST owner (v4 approved, eyes lower 1-3 units cover white underneath, mouth white corners wider scale/target). Eyes anchor 685->687 measured native eye-white covered 1.0; mouth widths shout56/o44/grin58/rest56, baked white corner crescents removed from mouth pieces. Rig v4 SUPERSEDED eyes too high. Gate PASS. Path production/characters/afrobeatz/rig-v5/

- Scene BROTHERMAN introduces AfroBeatz v3 NO-CROP remake (Dec 20 2026): owner 00:47 crop window around clean-alpha characters banned from start, 00:48 AfroBeatz v4 clean, BROTHERMAN v14 crop window removed, never crop rig/anything unless owner says. Both full-canvas alpha oversized layers, border-alpha-0 gate gate-nocrop.json, scene frame only bounds. Supersedes v2 crop-window scene. NOT APPROVED pending owner verdict. Path production/scenes/afrobeatz-intro-v3/

- AfroBeatz face rigging form v5: APPROVED PERFECT Dec 20 2026 01:25 CST owner (face perfect, placement saved exact). AfroBeatz rig v6: NOT APPROVED candidate pending verdict (hands canonical length/rotation/limits universal standard, full chain+long blade restored present every frame, face unchanged). Path production/characters/afrobeatz/rig-v6/

- Jerome rig v3 NO CROP WINDOW (owner Dec 20 10:14 CST: wrists good flush cleanest = wrist standard all characters; square/invisible crop window banned forever any character): v2 render SUPERSEDED (y=-70 paste crop), v3 full-canvas alpha border 0 min margin 316px 69 frames gate PASS, NOT APPROVED pending verdict. Path production/characters/jerome/rig-v3/ Law docs/NO-CROP-WINDOW-LAW.md gate tools/rig/no_crop_window_gate.py

- BROTHERMAN full-GP rig v15 wrist sensed-centroid +5 toward center hands centered/scaled per-type length: NOT APPROVED pending owner verdict Dec 20 2026 10:10 CST. Path production/2d-parking-lot/brotherman-fla/full-gp-v15/

- AfroBeatz rig v7: NOT APPROVED candidate pending verdict Dec 20 2026 10:03 CST (wrist attachment sensed centroid standard universal, junction band bg 0 all poses, face v5 approved exact, chain unchanged). Path production/characters/afrobeatz/rig-v7/

- Scene BROTHERMAN introduces AfroBeatz v4 (Dec 20 2026 10:15 CST): baby hands/wrists not flush fixed, BROTHERMAN v15 wrist-centered + AfroBeatz v7 wrist-flush Jerome standard, no crop window, draft song voice kept, permanent lock gate/CI/precommit landed. Supersedes intro v3. NOT APPROVED pending owner verdict. Path production/scenes/afrobeatz-intro-v4/

- Scene BROTHERMAN introduces AfroBeatz intro v4 APPROVED test clip (owner Dec 20 12:06 CST): hands fixed full size flush at tape/wrist (owner: might have fixed them, did not notice messed up), chain/blade present, no crop window. Approved as test clip, move to other work, rigs perfected top-level. Dialogue context flaw noted by owner: BROTHERMAN response line answered something AfroBeatz did not say in song (he says yeah come on, nothing else); fine for test clip, law below prevents random response lines. Path production/scenes/afrobeatz-intro-v4/

- BROTHERMAN full-GP rig v16 point hand scale parity 1.306 canon 188 cuff cropped wrist flush gate all hand types/poses: NOT APPROVED pending owner verdict Dec 20 2026 12:07 CST. Intro v4 APPROVED test clip 12:06, point baby hand fix v16/intro v5. Path production/2d-parking-lot/brotherman-fla/full-gp-v16/

- Scene BROTHERMAN introduces AfroBeatz v5 (Dec 20 2026 12:07 CST): intro v4 APPROVED test clip 12:06; point baby hand fixed BROTHERMAN v16 scale parity 1.306 cuff cropped wrist flush gate all hand types/poses PASS; context rule no random response lines to unsaid things. Supersedes intro v4 point hand. NOT APPROVED pending owner verdict v5. Path production/scenes/afrobeatz-intro-v5/

- Scene Jerome meets AfroBeatz v1 (Dec 20 2026): BROTHERMAN introduces, purple lot, Jerome v3 no-crop wrist standard silent cool pose react/laugh text no invented voice owner voice pending, BROTHERMAN v15 (no v16 landed) locked funny voice exact lines, AfroBeatz v7 face v5 exact chain+blade every frame draft owner vocal mix v3 snippet Pop Smoke/RZA rejected, no crop window border alpha 0 gate, exact subtitles no em dash, title card name only. NOT APPROVED pending owner verdict. Path production/scenes/jerome-meets-afrobeatz-v1/

- BROTHERMAN full-GP rig v17 lock-hole close candidate (approved v16 base + wrist underlap socket, junction bg 0 all poses incl expr_shout/expr_angry/point_both_R/trap_stress/head_turn, no-crop 1440x1600, face/straps/triangle/pieces/point hand unchanged): NOT APPROVED pending owner verdict Dec 20 2026; approved v16 stays default. Path production/2d-parking-lot/brotherman-fla/full-gp-v17/
- Jerome rig v3 sensed hand/wrist gate fields (art unchanged, junction 0, overlap 52, deviation 0%): NOT APPROVED pending owner verdict, concept sheet pending. Path production/characters/jerome/rig-v3/
- CI rig-gate NOT ACTIVE Dec 20: workflow-scope blocker documented docs/CI-RIG-GATE.md; pre-commit gate active (afrobeatz v7 + jerome v3 + brotherman v17). Never claim CI active until .github/workflows/rig-gate.yml lands and a run passes.

- Scene Jerome meets AfroBeatz v1 (Dec 20 2026): BROTHERMAN introduces, purple lot, Jerome v3 no-crop wrist standard silent cool pose react/laugh text no invented voice owner voice pending, BROTHERMAN v15 (no v16 landed) locked funny voice exact lines, AfroBeatz v7 face v5 exact chain+blade every frame draft owner vocal mix v3 snippet Pop Smoke/RZA rejected, no crop window border alpha 0 gate, exact subtitles no em dash, title card name only. NOT APPROVED pending owner verdict. Path production/characters/jerome/voice/

- Jerome rig v3 DISAPPROVED mouth placement only, everything else good (owner Dec21 23:06 CST: mouth floating too much to side/off face, center with computing+zoom, teeth showing). Jerome rig v4 mouth fix: computed face center x294.0, native mouth center (294.0,253.5), teeth-anchored swap, max center error 0.40px, gate PASS, NOT APPROVED pending verdict. Path production/characters/jerome/rig-v4-mouth-fix/

- Jerome rig v4 mouth fix APPROVED by owner thumbs-up reaction Dec22 09:50 CST on proof video renders/jerome-rig-v4-mouth-fix-proof.mp4 (landed main b163d7dd484f). Computed mouth center (294.0,253.5), teeth-anchored grill swap, max center error 0.40px. Jerome rig v3 mouth pivot (285,256) SUPERSEDED/retired for Jerome mouth placement; v3 was DISAPPROVED mouth placement only Dec21 23:06 CST, everything else good. This approval covers the v4 mouth fix only: Jerome sheet v3 and Jerome voice v3 are NOT approved by this reaction and keep their own pending status. Path production/characters/jerome/rig-v4-mouth-fix/

- Roxie clean level row pilot: APPROVED Dec 22 2026 20:56 CST (owner thumbs-up). `production/universal-rig-8dir/roxie-clean-level-dec22/roxie-clean-level-row-approved-dec22.jpg` sha256 9486b8ae131f437e611f6761b182f8bd3d7e2efb033f09a16dc42b92fa57c338. Scope: level row pilot only; caveats center ring small, slightly less tall/shaded. Clean-sheet generation method LOCKED same message (`docs/CLEAN-SHEET-GENERATION-METHOD-LOCKED.md`). Dec 21 jointed Roxie level row superseded as sheet source.

- Clean sheets Dec22 rows: NOT APPROVED pending owner verdict. `production/universal-rig-8dir/clean-sheets-dec22/` Velvet level/+60/+30/-30 redraw/-60 PASS, Sable level PASS, Roxie pitch FAIL reference only. (Roxie clean level APPROVED separately 13a9f2ef.)

- APPROVED Dec22: Roxie clean level, Roxie +60 redraw, Velvet level, Velvet +60 redraw (double-bang fix ordered all Velvet), Sable level kept, Sable +60 detailed 21:59. Quality lock no flat Sable/rig, better rigs/FLA clean alphas no action figure. NOT APPROVED: Roxie +30/-30/-60 redraws pending verdict.

- APPROVED Dec 22 23:33 CST: outfit-swap proof image only (outfit-swap-proof.jpg, sha256 733d5890...22e9) "Okay I approve this". Scope proof only; Dec 21 outfit-swap pack ca487b9014b6 remains NOT APPROVED except separately approved items. <!-- outfit-swap-proof-approved-dec22-2333 -->

- APPROVED Dec22 23:33 CST owner 'I approve all of these': all 34 Dec21 approval-queue top versions (list docs/APPROVAL-QUEUE-APPROVED-DEC22.md): Jerome locked sheet v3, Jerome rig v3 no-crop, Spherical 40-cell cast (other characters), Clean-alpha FLA rebuild, Clean-FLA giga pieces, Cape white-eyes default + Velvet default, Cape Jones no-pupils articulated 8-dir rig, Roxie/Sable catsuit swap + default 1/40, Roxie/Sable Flow/Gemini sheets, BROTHERMAN belt restore (all angles), BROTHERMAN universal 8-dir v2 (new dirs), Cape Jones 8-dir rig v2 + head 360, Multi-project timeline system, All-cuts labeled timeline (18 projects), EP01 V18 timeline + builder, EP01 official working cut V18, Fight upgrade (before/after), Cold-open title-card fade cut, Dancers wardrobe cuts/trope, Tip Jar Case scene (12s), BROTHERMAN vs Pantera rivalry Ep4/5, Sunset Punch improved rigs/cards 90s, BROTHERMAN v8 gated fight, EP01 echo vocal mixed/mastered, EP01 default voice master, Jerome voice v3, Xbox/Steam/Tekken 7 inventory, Pre-render gate, Studio system + Giga internals, Production study Gumball/Foster's/Smiling Friends, Source rig room, Full rig all characters + Giga reverse engineering, Generation model + art style answer, Google Flow route Roxie/Sable. Superseded stay superseded; named defects/incomplete/gate-fail notes remain obligations.


## Jerome grills Dec 22 2026
Black diamond grill variant + cleaner v2 clean-alpha-outside-only landed production/characters/jerome/grill-dec22/; old grill kept, replacement pending owner verdict; grill color per episode/character variant.
