# Giga actual rig/background internals — measured findings
Date: 2026-12-21. Lane A, deeper than the prior production study.
Study-only absolute: technique/structure/naming/pivot/timeline mechanics only.
No art, names, logos or dialogue in this report or into production; symbol
names below are genericized (CHAR/EP tokens). Downloads swept after parsing;
only this report + structural JSON kept. Not landed to cape-jones (parent lands).

## What was actually parsed (every number below from these files)
Range-fetched from the S2 rigs release zip (686MB) without downloading it
whole: central directory + 3 entries, ~27MB transferred.
1. Stock puppet FLA v008, 1,740,533 B, XFL 2.1, Flash CS5.5, stage
   2730x1625 @25fps, 89 zip entries, 61 library symbols.
2. Scene Clean FLA v023 (the prior-study scene), 22,851,853 B, stage
   1920x1080 @25fps, 78 entries, 50 symbols.
3. Scene Clean FLA small (3,756,513 B), 1920x1080 @25fps, 65 entries, 36 symbols.
4. Foster's rig FLA, 18,385,408 B, old OLE/CFB binary FLA: directory parsed
   (607 streams), UTF-16 string taxonomy counted. Symbol-stream geometry NOT
   decoded (honest limit, section 8).
Method: sequential local-header XFL reader (Flash FLAs have a central
directory offset quirk; python zipfile rejects them), DOMDocument.xml +
every LIBRARY symbol XML parsed: layers, frames, spans, tween types,
instances, matrices, transformation points, shape-edge bounding boxes
(twips/20, 24-bit signed hex edge coords decoded). Bboxes are frame-0,
guide/mask layers excluded, instance transforms applied: approximate to
~1px, good for pivot ratios.

## 1. The headline: there are (almost) no tweens. It is keyframed swaps.
- Stock puppet: 1,760 keyframes across all timelines, tweenType counts:
  none 1,760. Motion tweens 0, shape tweens 0, ease entries 0.
- Small scene: 2,082 keyframes, tweens 0 of any kind, eases 0.
- v023 scene: 3,562 keyframes, shape tweens 10 (all 2-frame, 8 of them
  pupil layers, 2 generic layers), motion tweens 0, eases 0.
- Raw-token census confirms: `tweenType="motion"` 0, `motionTween` 0,
  `<Ease` 0, `CustomEase` 0, `acceleration=` 0 in all three files.
- Easing is hand spacing. Measured on the v023 run-cycle main layer:
  per-frame keyframes, instance firstFrame increments 6,7,8,..., tx steps
  65, 64, 72, 119, 122, 82, 58, 48, 52, 38, 38 px — accelerate then
  decelerate, typed in by hand, no ease curve stored anywhere.
- Held drawings: stock keyframe durations 1f x976, 2f x244, 3f x205,
  6f x48, 9f x24 (of 1,760). Small scene 1f x1,097, 2f x229, 3f x171,
  6f x98, 4f x75, 8f x67. At 25fps this is mostly ones and twos with
  longer holds inside pose banks.
- The one "tween" artifact in stock is a blink/eating cycle stored as
  8 separate single-shape symbols (Tween 1..8) in REF/EXTRAS — inbetweens
  as a swap set, not a tween.

## 2. Symbol system: 100% graphic symbols, scrubbed timelines
- Stock: 61/61 symbols are graphic. Small scene 36/36 graphic. v023
  49 graphic + 1 default movie clip. Buttons 0 everywhere.
- Graphic = timeline is scrubbed by the parent frame, so a part symbol IS
  a pose bank: parent keyframe sets loop mode + firstFrame to pick the pose.
- Instance loop modes: stock 303 instances = single-frame 246, loop 44,
  play-once 13. Small scene 684 = single-frame 630, play-once 30, loop 24.
  v023 671 = single-frame 485, loop 142, play-once 44.
- Single-frame swap targets reach firstFrame 230 (stock), 212 (small
  scene), 93 (v023): banks are deep, swaps address them by frame number.
- Nesting depth (symbol levels, main timeline adds 1): stock max 4
  (52 symbols depth1, 5 depth2, 3 depth3, 1 depth4 = the 3/4 puppet comp).
  Small scene max 3. v023 max 5 (run-cycle comp over puppet over headcomp
  over mouth/eyes over leaf shapes). Shallow: puppet > headcomp > part
  bank > drawn shape is the whole tree.
- Leaf symbols are pure drawn shapes (DOMShape): stock 870 shapes vs 303
  instances vs 238 static-text labels vs 101 groups vs 1 bitmap.
  v023: 2,276 shapes, 1,451 groups, 671 instances, 117 texts, 2 bitmaps,
  1 video. Small scene: 735 shapes, 684 instances, 224 texts, 1 bitmap,
  1 video. Text is bank labeling, not dialogue (counts only studied).

## 3. The puppet comp, layer by layer (stock 3/4 puppet, 15 layers, 95f)
Top to bottom (XML order = top first):
POSES_LABELS / R_ARM_OL (overlay shapes) / ROUGH_POSES (guide) /
R_LEG_FRONT / L_LEG_FRONT / L_ARM_FRONT / HIDE_NECK (patch shapes) /
HEADCOMP / BODYCOMP / L_ARM_BEHIND / L_LEG / L_LEG (duplicate name,
anti-pattern) / R_LEG / R_ARM / TAIL.
- Front/behind sandwich per limb: same arm symbol instanced on a FRONT
  layer above the body and a BEHIND layer below it; animator keys which
  one shows. Legs likewise (FRONT variants + base layers).
- HIDE_NECK is its own patch-shape layer between head and body (16
  keyframes, 14 shapes): the neck join is covered by a drawn patch, not
  by perfect part edges.
- OL = overlay layer of loose shapes above everything (19 kf, 6 shapes)
  for shot-specific fixes on top of the puppet.
- ROUGH_POSES guide layer (18 kf, no elements in final) keeps the rough
  reference inside the comp, non-rendering.
- The puppet timeline itself is a pose bank: 95 frames, 13 pose labels
  with spans 29, 9, 6, 3, 6, 3, 6, 15, 3, 3, 6, 3, 3 frames. Each part
  layer is keyframed 15-29 times across it, instances swapped per pose.
- View puppets are shallower single-frame assemblies: frontview 10
  layers/1 frame, flopped 9/1, backview 8/1, same sandwich order
  (HIDE_NECK top, headcomp, front arms, body, arms, legs, tail bottom).
- Stock main timeline is a sheet, not animation: 162 frames, 7 layers,
  each view puppet on its own layer in one 162-frame span, over locked
  LINES template + FRAME asset-container layers (bitmap template
  2730x1630, the stage size). All views visible stacked for reference.

## 4. Head comp and banks (the expression machine)
Headcomp (3/4): 13 layers, 309 frames, 378 keyframes, 15 labels
(spans: 86, then ten 1-2f labels, 8, 45, 25, 134).
Top to bottom: LABELS_HEAD / NOTES guide / STD_MOUTH / eyes-separated
folder (guide) / STD_EYESCOMP / STD_HEAD / STD_EAR2 / STD_EAR1.
- Mouth, eyes, head, ears are separate swap layers; headcomp keyframes
  (mouth 26 kf, eyes 19, head 20, ears 19/18) pick bank frames:
  mouth instances 20 single-frame-with-firstFrame + 3 play-once.
- The separated-eyes alternate build lives inside the same comp as a
  hidden guide folder: brows / eye-lines / white-mask / pupils /
  white-mask, 48-54 kf each, guide type so it never renders. Two builds
  of one part kept in one file, one switched off.
- Mouth bank: 280 frames, 6 layers (2 label guides + cheek-overlay /
  muzzle / mouth shape layers + 1 empty), 444 kf, 133 labels.
  LABEL_01 = 10 category spans (17, 20, 42, 26, 17, 17, 9, 17, 63, 50f).
  LABEL_02 = 123 per-frame labels, each 1f, with a static-text element
  beside the drawing. Mouth shape layer 124 kf/105 shapes, muzzle
  149 kf/131 shapes, cheek overlay 33 kf/26 shapes: three drawn layers
  keyframed together per mouth pose.
- Eyes bank: 445 frames. Two label guides (10 category spans up to 154f;
  27 per-frame labels) over brows 61 kf / eye-lines 55 kf /
  WHITE_MASK_01 (true mask layer) 54 kf / pupils 56 kf / white shape
  54 kf. Pupils are masked by the eye-white shape above them; brows and
  lines are separate drawn layers. A wrapper eyescomp symbol (3 layers,
  labels + mask shapes only) also exists; headcomp instances the full
  symbol version.
- Arm bank (L): 90 frames, 4 layers (LABELS / ARM / PROPS / NOTES guide).
  Frames 0-23 unlabeled standard arm shapes (24 kf), then 12 labeled
  special poses: nine 1f, one 20f, one 35f animated pose. R arm 89f/14
  labels. Body bank 11 drawn shapes/11f, leg 10/10, tail 7/7: small
  unlabeled step banks (rotation/pose steps), each with a NOTES guide
  text layer.
- Every bank carries its own label layer(s) inside the symbol: category
  span labels on top, per-pose labels under, text elements in guide
  layers. The index travels with the asset.

## 5. Pivots / registration: origin at the part's top-left, joint at origin
Frame-0 bbox vs symbol origin (0,0), normalized (0,0 = top-left corner):
- Body (n=4 views): median (0.002, 0.000), bbox ~74x124px.
- Legs (n=8): median x 0.001-0.021, y 0.000, bbox ~38-43 x 72-74px.
- Tail (n=4): (0.001, 0.000), ~42-51 x 31-46px.
- Mouth (n=3): (0.009, 0.005). Ears (n=5): (0.000, 0.029).
  Eyes (n=4): (0.022, 0.015), bbox ~186x138-156px.
  Head shape (n=4): (0.008, 0.021), bbox ~295x232px.
  Headcomp 3/4: (0.008, 0.093), bbox 328x255px.
- Arms: standard arm origin near top corner (L median (0.007,0.009)
  incl. variants; 3/4 L arm (0.018,0.015) bbox 58x101, R arm (0.000,
  0.001) bbox 31x109): the shoulder joint sits at/near the origin.
- FRONT_PART arm variants: origin ABOVE the part (normalized y -0.625
  and -0.679): pivot stays at the shoulder, the symbol contains only the
  lower segment, drawn below the origin. Registration is joint-true,
  not bbox-true.
- Law measured: parts are drawn in the positive quadrant from their
  registration point; origin = joint/top-left, never center. Rotation
  in the parent therefore swings the part around its joint.
- Every instance carries an explicit transformationPoint (303/303 stock,
  671/671 v023, 684/684 small scene) — pivot is set per instance, not
  left default.
- Rotation is common, skew is rare: instances rotated >0.5deg = 118/303
  stock, 385/671 v023, 328/684 small scene (top angles are the puppet's
  built-in part tilts, e.g. 6.8deg x23, -9deg x13 in stock). Skewed
  instances (non-orthogonal matrix): 0 stock, 0 small scene, 62 in v023
  (run-cycle comp). Scale: median instance scale 1.0 in all three;
  character instances in scenes scale 0.53 / 0.72 (v023) and 3.07 /
  -3.19 flipped (small scene) — parts authored ~430px tall unit,
  scaled 0.5x-3.2x per shot, vector so no quality loss. Negative-a
  flip is used for facing (run return, second character).

## 6. Scene files: animation inside the puppet, main timeline is a rack
Both scenes: main timeline 56 frames @25fps = 2.24s. Layer rack top to
bottom (v023, 9 layers; small scene 8, same pattern):
folder / audio (stream sound, 1 span 56f, locked) / framecounter
(locked) / fieldguide (guide, locked) / character layer(s) / prop shape
layer (v023) / background (locked) / layout mov (guide, hidden, locked).
- Character layer = ONE span (56f) holding one puppet instance, graphic
  loop/play-once: the acting is keyframed inside the puppet symbol's own
  timeline (scene copies run 60-249 frames), scrubbed in sync. Main
  timeline only racks audio, counter, guide, characters, BG, layout.
  Exception measured: the v023 run cycle is keyframed per-frame on main
  (20 kf) because translation + cycle frame are hand-keyed together.
- Scene library folders: Scene atributes [sic] / BACKGROUNDS /
  CHARACTERS / FX / PROPS / VIDEO AND SOUNDS (+ COSTUME in small scene),
  plus Field&Framecounter. Character puppet folder pulled in whole;
  scene copies diverge from stock (puppet copies at 249/184/160 frames
  vs stock 95; a literal "copy" folder in the small scene).
- Media in scene: layout video item (guide layer, hidden), stream audio
  (44kHz 16bit, mono in small scene / stereo+mono pair in v023), BG
  bitmap, prop bitmap/SWF. Sound is on the main timeline frame 0,
  soundSync=stream: lip-sync timing is read off the waveform in-file.

## 7. Backgrounds, field guide, frame counter (measured)
- BG is ONE flat bitmap plate. No matte layer, no foreground layer, no
  parallax split in either scene. v023: plate 3840x2160 (2x stage)
  inside a 1-layer `bg` symbol (1 bitmap instance), placed scale 0.848,
  tx 948, ty 188, transformation point (0,0): oversized plate with pan
  room, offset so a window of it fills 1920x1080. Small scene: plate
  1920x1080 exactly, bitmap instance direct on the background layer at
  (0.2, 0.1), no symbol wrapper. Two grades of the same method: exact-fit
  plate, or 2x plate in a wrapper symbol for camera moves.
- Foreground occlusion, when needed, is a drawn shape layer above BG
  (v023 prop layer, 1 shape, 56f span, locked) — not part of the BG.
- Fieldguide symbol: 3 layers (normal/guide/normal), 3 shapes, bbox
  2120x1280, origin bottom-center (normalized 0.5, 1.0), instanced on a
  guide layer at tx 959, ty 1178, scale 1: field chart larger than
  stage, anchored bottom-center, never renders.
- Framecounter: digit-wheel symbols. framecount 001/002/003 = 10 static
  text frames each (0-9); counter001 = 999 frames, 3 digit instances;
  framecounter1000 = 1,999 frames, 7 instances. Instanced scale 1.684
  at tx 2027, ty 198 (off the right edge, top), locked normal layer:
  burns into preview renders, cropped out of final frame.

## 8. Foster's rig FLA (OLE binary): structure measured, geometry not decoded
- CFB directory: 608 entries = 599 Symbol streams + 6 Page streams +
  Contents (284,161 B) + 1 Media stream (666,878 B). Symbol stream sizes
  min 308 B, median 8,237 B, max 1,261,277 B, total 16.7MB of 18.4MB.
  6 pages = 6 scenes/sheets in one file. One media item only: the rig is
  vector, not bitmap-based.
- UTF-16 strings: 7,552 occurrences, 1,817 unique. Stock `st-` names
  397 unique; scene-coded names 145 strings across 13 distinct scene
  codes (cNNNsNNN pattern, top scene 23 strings). Stock/scene split is
  in the same file: stock library + scene variants side by side.
- st- name grammar (token positions over 397 names): st-CHAR-<view or
  part>-<part>-<number>: position2 = view codes fv 47 / sv 29 / bv 21 /
  numbered-view 72 / hnd 59 / body 48; position4 = number in 225/397.
  View-token totals across all strings: 34 (3/4) 172, bv 82, sv 67,
  fv 63. 3/4 is the dominant drawn view; front/side/back all present.
- Hand bank: hnd numbers 59 distinct, range 1-70 (gaps at 2, 3, 23,
  62-69): numbered library with retired numbers left empty.
- Part taxonomy counts (unique strings): hair 102, body/torso 68,
  back 59, laying-state 53, mouth 40, shoe/foot 36, head 31, front 24,
  dress/skirt 20, neck 19, arm 19, eye/pupil 17, line 14, leg 11,
  teeth 6, brow 6, finger 4, mask 3. Hair is the biggest part family.
  Emotion baked in names: happy 17, sad 13.
- Anti-patterns measured: 600 unique generic `Symbol N` names (the 599
  symbol streams are generically named at stream level), 92 `Layer N`,
  copy duplicates, personal paths (7), external file refs 42. Do not copy.
- NOT studied (honest): Foster's pivots, layer order inside symbols,
  frame spans, tween use. The binary symbol streams were not decoded;
  no numbers above claim geometry. Same for Gumball files beyond the 3
  parsed (59 of 62 S2 FLAs unparsed), AE comp, and any BG matte/foreground
  system beyond the single-plate method measured in 2 scenes.

## 9. Build-like-their-studio spec for Cape Jones (our material, their mechanics)
1. Graphic-symbol pose banks everywhere; zero motion tweens as the
   default. Animate by keyframed instance swaps (single-frame +
   firstFrame) and redrawn shapes; easing = hand-spaced keyframes.
   Shape tween reserved for 2-frame pupil/eye morphs only.
2. Puppet comp = 13-15 layer sandwich: labels / overlay / rough guide /
   front limbs / hide-join patch / headcomp / body / behind limbs /
   tail. Front+behind instance of every limb; join patches as drawn
   layers; overlay layer for shot fixes.
3. Headcomp = mouth/eyes/head/ears swap layers over label spans;
   alternate part builds kept as hidden guide folders in the same comp.
4. Banks carry their index: category label spans + per-pose labels +
   guide text, inside the symbol. Mouth-class bank ~280f/130+ poses,
   eyes-class ~445f with mask-over-pupils layering, arm-class ~90f
   (standard steps first, labeled specials after), body/leg/tail small
   step banks. Cape numbers scale to our cast; the structure is the law.
5. Registration: part origin at joint/top-left, art in positive
   quadrant, front-segment variants keep the joint pivot above the art.
   Transformation point set explicitly on every instance. No centered
   pivots.
6. Scene file = rack: audio stream / framecounter / fieldguide /
   character puppet instances (one span each, acting inside) / BG plate
   / hidden layout video. 25fps, scene length = shot length.
7. BG = single plate, exact-fit 1920x1080 or 2x plate in wrapper symbol
   with pan room; foreground occlusion as separate drawn layer; field
   guide bottom-center anchored, counter off-frame top-right.
8. Stock/scene split with scene copies allowed to diverge; stock sheet
   file stacks all views over asset-container + lines templates.
9. Naming: stock prefix + view code (fv/34/sv/bv) + part + number;
   scene code prefix for variants; retired bank numbers stay empty.
   Banned, measured in their files: Layer N, Symbol N, copy, duplicate
   layer names, personal paths.
Files kept: findings/structural.json (genericized per-symbol structure
for 3 FLAs), findings/foster-ole.json, findings/foster-taxonomy.json.
Downloads swept.
