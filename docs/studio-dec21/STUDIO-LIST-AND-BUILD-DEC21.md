# Cape Jones studio: actual Giga rigs/backgrounds study + built system
Date 2026-12-21, owner order 13:43 CST. Status NOT APPROVED pending owner verdict.
Study-only: technique/structure/naming/mechanics only, no art/names/logos/dialogue
from studied shows into production. Cape Jones built from its own approved material.

## What was actually looked at (measured, not guessed)
- Gumball stock puppet FLA v008 (1.74MB, 2730x1625@25, 61 symbols), scene Clean
  v023 (22.85MB, 1920x1080@25, 50 symbols), scene Clean small (3.76MB, 36 symbols),
  range-fetched from S2 rigs zip (~27MB transferred, downloads swept).
- Foster's rig FLA OLE (18.39MB, 607 streams, 599 Symbol streams).
- Full detail: GIGA-ACTUAL-RIG-BG-INTERNALS-DEC21.md + structural JSON.
- Internet gaps: RESEARCH-ADDITIONS.md (slugger/X-sheet, BG dept, comp, rig
  mechanics, tracking, Smiling Friends; every claim labeled show/industry/
  our-design/unsourced-gap, verbatim URLs).

## The list: exactly how their rigs/backgrounds are made
1. Almost NO tweens. Stock 1,760 keyframes, 0 motion/shape tweens, 0 eases;
   small scene 2,082 kf 0 tweens; v023 3,562 kf, 10 shape tweens (pupils only).
   Easing is hand spacing. Blink inbetweens = 8 stored single-shape symbols.
2. 100% graphic symbols. Part symbol = pose bank scrubbed by parent timeline;
   instances single-frame, swap firstFrame up to 230. Nesting depth 4-5 max.
3. Puppet comp = 15-layer sandwich, 95 frames: labels / overlay / rough guide /
   front legs+arm / neck-hide patch / headcomp / body / behind arm / legs / arm /
   tail. Front+behind instance per limb, join covered by drawn patch layer,
   overlay layer for shot fixes. Puppet timeline is a labeled pose bank
   (13 labels), view puppets are single-frame 8-10 layer assemblies, stock main
   stacks all views over locked asset-container + lines template.
4. Banks carry their index: mouth 280f/6 layers/444kf/133 labels (cheek/muzzle/
   mouth keyframed together), eyes 445f (brows/lines/mask-over-pupils/white),
   headcomp 309f/13 layers, arm 90f (24 standard + 12 labeled specials),
   body 11 / leg 10 / tail 7 step banks.
5. Pivots: origin at joint/top-left, art in positive quadrant, never center.
   FRONT_PART variants pivot above art (joint-true). Transformation point on
   100% of instances. Rotation common, skew rare. Parts ~430px unit scaled
   0.53x-3.19x per shot.
6. Scene = rack, acting inside puppet: audio / framecounter / fieldguide guide /
   character (one span, graphic scrub) / prop / background / hidden layout guide.
   Library folders BACKGROUNDS/CHARACTERS/FX/PROPS/VIDEO AND SOUNDS (+COSTUME).
7. Background = ONE flat bitmap plate, no matte/foreground split in file:
   3840x2160 plate in 1-layer wrapper, scale 0.848 for pan room; or 1920x1080
   exact-fit. Foreground occlusion = separate drawn shape layer. Fieldguide
   origin bottom-center on guide layer; framecounter digit wheels off-frame.
8. Foster's: 397 unique stock names (st-CHAR-view/part-part-number), 145
   scene-coded strings in same file, view tokens 34:172 bv:82 sv:67 fv:63,
   hand bank 59 numbers 1-70 with retired gaps, hair biggest family (102).
   Vector rig, 1 Media stream. Anti-patterns present and banned for us:
   600 Symbol N, 92 Layer N, copies, personal paths.
9. Timing locks before animation: slugger stopwatch + dialogue = length,
   X-sheet row=frame, ones/twos, circled keys, phonetic dialogue column;
   Gumball Final Animatic locks camera/placement/BG mock-ups.
10. BG department: layout-vs-paint split, 6-12 key BGs as color law, color
    lead sheets/scripts, plate sourcing at breakdown, final look owned at comp.
11. Comp is its own stage: exposure halfway to plate, ambient tint/shadow,
    hard rim only with real source, fog, characters-always-look-same gate.
    No show AE layer stack is public; our 13-layer stack is labeled our design.
12. Stock vs scene hard split, naming carries episode/scene/stage/version,
    reuse indexed or it rots (Foster's uncategorized library needed a human
    search engine).

Honest unstudied: Foster's geometry/pivots/layer order (binary streams not
decoded), 59 of 62 S2 FLAs, AE comp internals, BG matte beyond single-plate
method in 2 scenes, 43.52GB full pull, Smiling Friends material (none held).

## Built for Cape Jones (studio/ in repo, references only, no media copied)
- library/ stock: characters/backgrounds/props/effects/cycles + library-index.json
  28 entries (17 APPROVED / 10 NOT APPROVED / 1 SUPERSEDED) pointing at repo
  homes: BROTHERMAN v16 + side v8, AfroBeatz v7, Velvet/Roxie golden, Sable
  only rig, outfit rigs, Cape white-eyes default (pupils expression variant),
  Pantera design/3D, cold-open v6, environments, clean-alpha/clean-FLA sets.
- episodes/ep01-immortal-qombat/ scene side: script/boards/layout/scenes/comp/
  renders + layout-pack template + CJ-EP01-layout-pack-v018 filled SC001-SC005
  for official EP01-PARTIAL-scenes-V18-full.mp4 (both-3D), vocal 27.0s,
  echo 2:02-end, fight 81.04s; 16 library calls resolve, 0 unresolved.
- tools/studio_naming_gate.py executable: fails Layer N/Symbol N/copy/(N)
  duplicates/personal paths, requires stock- and CJ- prefixes. Proven both
  ways: studio PASS 39 files 0 violations; fail fixture FAIL 11 violations.
- STUDIO-PIPELINE.md: voice-lock > boards > breakdown > layout > scene build >
  key > clean > comp gate > proof > verdict > library lock; 9-department agent
  roles; stock-vs-scene law; BG dept; comp gate numbers.

## Ranked next
1. Owner verdict on studio system + study list.
2. Apply pose-bank/graphic-swap mechanics to next 2D scene build (zero-tween
   default, label-indexed mouth/eye/hand banks, sandwich puppet, joint-origin
   registration) on approved rigs, proof assembled performing.
3. Land arena .blend + v18/v19/v20 builders into episodes/ production layer.
4. Roxie/Sable default-attire 40 cells rerun into library when generation lands.
5. Foster's model-turns + remaining S2 FLA parse only if owner orders.
