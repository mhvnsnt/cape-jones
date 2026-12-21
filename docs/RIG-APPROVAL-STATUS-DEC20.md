# Rig approval status Dec 20 2026 (updated 12:56 CST)

Owner rule Dec 20 10:06 CST: if owner says good / this is the good one /
this is the one we go with, that is the most recent approved highest-level
version. No waiting for approvals on old versions; old versions are
SUPERSEDED automatically.

Owner Dec 20 12:56 CST, on intro v5: "that's good it looks good. And all
the rigs look good... you got rid of the invisible square crop window...
they look like the approved rigs... hand and scaling is doing good. Make
sure you save that corrected rigging for his hand scale and the pointing
hand and all that improved stuff all the fixed defects... save that as
the new approved rigs for them. So we're only using the approved rigs
for them and not regressing to any of the broken ones."

## Approved highest version (use ONLY these, no re-approval, no regress)
- BROTHERMAN rig v16 APPROVED (Dec 20 12:56 CST, bae5cf2aa5c8):
  `production/2d-parking-lot/brotherman-fla/full-gp-v16/` - point hand
  scale parity 1.306 (baby hand fixed), wrist flush under tape, gate all
  hand types/poses, no crop window, border alpha 0. v1-v15 SUPERSEDED.
- AfroBeatz rig v7 APPROVED (Dec 20 12:56 CST, 1a48af312270):
  `production/characters/afrobeatz/rig-v7/` - wrist-flush sensed
  attachment, hand scale canonical, face v5 approved form exact,
  chain+blade present, no crop window. v1-v6 SUPERSEDED as rigs
  (v5 face form lives inside v7 exact).
- Intro scene v5 APPROVED (Dec 20 12:56 CST, f5cae500a6d2):
  `production/scenes/afrobeatz-intro-v5/` BROTHERMAN v16 + AfroBeatz v7.
  Intro v1-v4 SUPERSEDED (v4 was approved test clip, replaced by v5).
- Sable golden rig APPROVED, only rig for her (Dec 20 12:44 CST "perfect
  now we save this as the only rig we use for her", c4cde47d416b):
  `production/cold-open-pensive-window/rigs-golden/sable/rig.py` - eye
  auto-placement (no four eyes) + sensed elbows, forearm behind bicep.
  Chowder outfit texture attached to dancer models by default (lane).
- Velvet golden rig APPROVED PERFECT (Dec 19 05:00 CST)
- Roxie golden rig APPROVED PERFECT (Dec 19 05:01 CST)
- Cape Jones 2D approved rig (cold open, fight v2, photo gag scenes)
- BROTHERMAN "this used to be me" scene + funny voice APPROVED LOCKED
  (Dec 19 22:16 CST, c985eb60); scene movement = baseline. Rebuilds of
  that scene use v16 rig, scene/voice themselves unchanged.
- AfroBeatz concept APPROVED (Dec 19 20:04 CST); draft song voice kept
  (V3 mix lead); Pop Smoke/RZA zones REJECTED Dec 20 01:15 CST.
- Cape Jones masculine walk APPROVED PERFECT new default 3D
  (Dec 19 17:22 CST, d219e0c0)
- Cold-open Pensive Window v6 APPROVED base (Dec 19 19:33 CST)

## Pending owner verdict (only these wait)
- Jerome rig v3 no-crop (9a22561a62ee) + concept sheet v3
- Cold-open title-card fade cut on approved v6 (860dda38a29c)
- Sunset Punch improved rigs/cards 90s (d78ab1d2754e)
- Round8 fight/swap/cape, fight v2, dnc bank, dojo stage, Spawn grade
  play-test (older lanes, unchanged by this update)

## Superseded, do not use, do not re-present as current
BROTHERMAN rig v1-v15; AfroBeatz rig v1-v6; intro scene v1-v4;
Jerome rig v1/v2 render; dancers rig v3/v4; cold-open upgraded cut
8988de3b; Jerome concept v1/v2.

## Next work (keep working, approved rigs only)
1. New scenes on BROTHERMAN v16 + AfroBeatz v7 + Sable/Velvet/Roxie
   approved rigs; voice-context law (understand actual lines first).
2. Jerome verdict, then Jerome scene on approved rigs.
3. Cold-open re-render on fixed Sable once v6 builder recovered/rebuilt.
4. Sunset Punch verdict, then dialogue/audio or Ep3/4 decision.
5. Lock holes: BROTHERMAN junction samples to zero in strict gate,
   Jerome numeric gate fields, CI workflow scope.

## Dec 20 12:44 CST update
- Sable elbow rig APPROVED PERFECT, ONLY Sable rig from now on (rigs-golden/sable/rig.py: sensed elbows, forearm behind bicep, eye fix exact); older Sable rigs SUPERSEDED.
- Chowder outfit texture ATTACHED TO MODEL default always for Sable/Velvet/Roxie (SPEC chowder_outfit default=True, render_character auto screen-space pattern any canvas, outfit-masked; chowder=False owner-order opt-out only). Never re-attach per scene.

- BROTHERMAN angles-fighting pack (side/threequarter/back/fighting FLA, canonical 1200px, dual overlays, Hogan moves proof): NOT APPROVED pending owner verdict Dec 20 2026 14:48 CST. Path production/2d-parking-lot/brotherman-fla/angles-fighting/. Approved v16 front remains default.

## Update Dec 20 16:30 CST - Sable pattern APPROVED, walks to improve
- Sable Chowder pattern movement APPROVED (scene-sable-chowder-moving-visible,
  main 4381093dc255): save blotch step46 scale + screen-fixed movement as her
  default for any colour/pattern replacement on her outfit cuts, same as
  Velvet/Roxie perfect. Rosette sizing superseded.
- Traverse test motion NOT approved as a walk (fast, stiff, weird): improve
  dancer walks next/going forward. Keep working on rest of stuff.
- Owner Dec 20 16:30 CST: "Yep that pattern movement is good. You can save that as her pattern scale and pattern movement how we can do when we replace the color or pattern for her cut to her outfits just like how we did with Roxy and Velvet and then that movement that motion was a little weird that might have just been a test motion it was still kind of a little weird we would need to make better walks and that it was a little fast and a little stiff not really a good walk but either way it's good for the test for the movement of the texture and the scale and everything. So it did good on what it did but we need to improve the walks going forward and now we can keep working on the rest of the stuff. This is approved"

- BROTHERMAN angles-clean-v2 pack (side/threequarter/back/fighting FLA, exclusive anatomical segmentation, socket caps, gate PASS): NOT APPROVED pending owner verdict Dec 20 2026 15:32 CST. Path production/2d-parking-lot/brotherman-fla/angles-clean-v2/. v1 angles-fighting SUPERSEDED (square-crop duplicate arms). Approved v16 front remains default.

- BROTHERMAN side torso clean replacement (angles-clean-v2, arms removed, no second arm down side, gate PASS): NOT APPROVED pending owner verdict Dec 20 2026 16:47 CST.

- Dancer outfit rigs APPROVED Dec 20 2026 16:55 CST: Velvet/Roxie/Sable x
  cold-open, spy-catsuit, detective-trench, disco-dress, evening-gown,
  varsity-cheer, fill/mask/shadow-linework pieces pegged to approved rig
  slots, Chowder moving texture inside outfit outlines behind
  linework/shadows/body, gate PASS diff outside outfit 0px. Path
  production/dancers-side-stories/outfit-rigs/ (landed 4cd3e8436ea7).
  Owner verbatim: "Yep, those are approved and landed and then we can do different textures, different colors and always have them where when they're on screen they have the chowder moving texture effect on them and then we'll make more outfits for them later and more different cuts and styles and things like that but this is enough for now and then for now we'll just swap out different textures and different effects and different things on the little chowder universe like texture moving pattern thing so this is approved so far."
  Standing: dancers on screen always have the Chowder moving texture
  effect; for now swap textures/colours/effects on that system; more
  outfits/cuts/styles later owner-ordered, enough for now. Next scenes
  render direct final-frame with outfit_rigs.render_girl on these
  approved rigs.

- BROTHERMAN angles-clean-v2 side lower-body clean completion (pelvis/pants/thigh/forearm/hand complete clean FLA, gate PASS): NOT APPROVED pending owner verdict Dec 20 2026 16:58 CST. Approved v16 front remains default.

## Update Dec20 17:49 CST - arms-front APPROVED
- Dancers arms-front sweep APPROVED; ARMS-FRONT/ANATOMICAL LAYERING LAW all rigs (docs/ARMS-FRONT-LAYER-LAW.md). Behind only authored reason.
- Ep1 audit docs/story/EP01-APPROVED-CUTS-AUDIT-DEC20.md, next-scene proof pending verdict.

- BROTHERMAN angles-generated-v3 side generated FLA pieces (generated exploded sheet torso/pelvis/arm/forearm/fist/thigh, gate PASS, no-shortcuts gate PASS): NOT APPROVED pending owner verdict Dec 20 2026 17:50 CST. Angles-clean-v2 side procedural/painted pieces superseded. Approved v16 front remains default.

- Ep01 fight pose APPROVED PERFECT Dec20 18:11 CST (far-foot flip 396449573599 + near-foot clean 810c044fc8e5 going forward); pre-flip/cropped-toe NOT APPROVED. Detail: production/ep01-immortal-qombat/next-scene-proof-dec20/APPROVED-FIGHT-POSE.md

- BROTHERMAN angles-measured-v4 side measured rig (similarity-fit generated FLA, elbow forward gated, head seated, GP dual overlays, zoom gate PASS): NOT APPROVED pending owner verdict Dec 20 2026 18:10 CST. Angles-generated-v3 superseded (elbow backwards). Approved v16 front remains default.

- BROTHERMAN angles-tank-tape-v5 side tank+tape rig (generated FLA strap/armhole, white tape flush, measured landmarks, zoom gate PASS): NOT APPROVED pending owner verdict Dec 20 2026 18:27 CST. Angles-measured-v4 superseded (tank covered shoulder, wrist tape broken). Approved v16 front remains default.

- BROTHERMAN angles-knee-hand-v6 side knee+hand rig (generated FLA connected leg both sides, near right back-of-fist, far left hand, measured fit, zoom gate PASS): NOT APPROVED pending owner verdict Dec 20 2026 18:46 CST. Angles-tank-tape-v5 superseded (knee/shin disconnected, two left hands). Approved v16 front remains default.

- BROTHERMAN angles-right-hand-v7 side right-hand+layer rig (generated RIGHT back-of-fist thumb top pinky bottom, far left hand, near arm z64-66 above head z60 above far arm z13-16, measured fit, zoom gate PASS): NOT APPROVED pending owner verdict Dec 20 2026 18:55 CST. Angles-knee-hand-v6 superseded (still left hand thumb underneath, head over near arm). Approved v16 front remains default.

- BROTHERMAN angles-back-fist-v8 side back-fist rig (generated RIGHT dorsal back fist, no palm/curled fingers, thumb hidden, pinky bottom, eye-checked before attach, measured fit, zoom gate PASS): NOT APPROVED pending owner verdict Dec 20 2026 19:17 CST. Angles-right-hand-v7 superseded (still palm-side left hand). Approved v16 front remains default.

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

- BROTHERMAN universal-8dir 8-direction rig: front v16 APPROVED, side-right v8 APPROVED perfect Dec20 19:25 CST; 3Q-front-right/3Q-back-right/back generated FLA + baked vertical-axis mirrors (side-left from v8) NOT APPROVED pending owner verdict. Mirror rule vertical axis baked, near/far swap, text readable, no runtime negative scale.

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

- BROTHERMAN universal-8dir-v2 8-direction rig (Dec20 19:41 CST): v1 REJECTED by owner as slop, SUPERSEDED. Front v16 APPROVED, side-right v8 APPROVED perfect, both unchanged; 3Q-front-right/back clean existing whole figures, 3Q-back-right generated whole-figure reference, left dirs baked vertical-axis mirrors (text readable) — all new dirs NOT APPROVED pending owner verdict.

- Cape Jones measured turntable WITH PUPILS: APPROVED PERFECT owner Dec20 20:23 CST (expression variant). No-pupils articulated 8-dir rig: NOT APPROVED pending verdict. Path production/universal-rig-8dir/cape-jones-nopupils-rig-dec20/

- Pantera classic fixed (exact panther thigh design) + 6 Western Heart attire 8-angle sheets Dec20 20:49: NOT APPROVED pending verdict (production/universal-rig-8dir/pantera-attires-dec20/). Other cast 8-dir packs APPROVED Dec20 20:49 CST.

- Pantera exact pants design + classic-purple fixed 8-dir: APPROVED PERFECT Dec20 22:51 CST owner "Perfect." (production/universal-rig-8dir/pantera-attires-dec20/). Locked, never splotch/regress.

- BROTHERMAN belt-angles-dec20 belt front fix side rig + side-left other direction + back + 8 angles (generated FLA full belt front plate, clean hem, pre-render gate PASS): NOT APPROVED pending owner verdict Dec 20 2026 23:41 CST. Approved v16 front / v8 side base unchanged.

- BROTHERMAN belt-restore-dec20 belt front fix side rig + side-left other direction + back + 8 angles (generated FLA full belt front plate, clean hem, pre-render gate PASS): NOT APPROVED pending owner verdict Dec 20 2026 23:41 CST. Approved v16 front / v8 side base unchanged.

- Clean-alpha FLA rebuild Dec20 23:12 CST: NOT APPROVED pending owner verdict. brotherman 40/40 cells 600 pieces owed 0 coverage min 0.981 mean 0.991; cape-jones 40/40 cells 625 pieces owed 15 coverage min 0.978 mean 0.988; velvet 40/40 cells 593 pieces owed 7 coverage min 0.994 mean 0.996; roxie 40/40 cells 599 pieces owed 1 coverage min 0.992 mean 0.995; sable 40/40 cells 600 pieces owed 0 coverage min 0.984 mean 0.992; afrobeatz 40/40 cells 600 pieces owed 0 coverage min 0.995 mean 0.999; jerome 40/40 cells 600 pieces owed 0 coverage min 0.988 mean 0.998; pantera-2d 40/40 cells 600 pieces owed 0 coverage min 0.954 mean 0.994. Path production/universal-rig-8dir/clean-alpha-fla-dec20/. Spherical triangle-partition pieces superseded, never build base.
