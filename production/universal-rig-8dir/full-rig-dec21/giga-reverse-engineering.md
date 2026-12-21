# Giga rig internals — reverse-engineering spec

Date: 2026-12-21. Study-only: mechanics, structure, naming grammar, pivots and
timeline behaviour only. No studied art, character names, logos or dialogue
are reproduced here or to be carried into production; build on our own
approved material. Generic tokens: `CHAR`, `EP`, `SC`.

## 0. Evidence base and confidence labels

Local study packs read for this spec (nothing re-downloaded):

- `cape-studio-giga-actual-dec21/findings/` — measured report +
  `structural.json` (230,754 B, per-symbol structure for 3 parsed files),
  `foster-ole.json`, `foster-taxonomy.json`.
- `cape-source-rig-room-dec21/` — source-rig report, `rig-360-manifest.json`,
  Blender rig-room builder/proof.
- `cape-studio-dec21/` — studio list/build, `STUDIO-PIPELINE.md`, library
  index (28 entries), naming gate + pass/fail fixtures.

Parsed source files behind the numbers: stock puppet FLA v008
(1,740,533 B, stage 2730x1625 @25fps, 61 symbols), scene Clean v023
(22,851,853 B, 1920x1080 @25fps, 50 symbols), scene Clean small
(3,756,513 B, 1920x1080 @25fps, 36 symbols), plus one older binary rig FLA
(18,385,408 B, 607 streams) whose directory/string taxonomy was counted but
whose symbol geometry was **not** decoded. Bboxes are frame-0, guide/mask
layers excluded, instance transforms applied, accurate to ~1px.

Labels used below: **[M]** measured in files, **[I]** inferred mechanic,
**[A]** our adaptation for Cape Jones production.

## 1. The core mechanic: keyframed swaps, not tweens [M]

| File | Keyframes | Motion tweens | Shape tweens | Eases | Instances | Single-frame | Loop | Play-once |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Stock puppet | 1,760 | 0 | 0 | 0 | 303 | 246 (81.2%) | 44 (14.5%) | 13 (4.3%) |
| Scene small | 2,082 | 0 | 0 | 0 | 684 | 630 (92.1%) | 24 (3.5%) | 30 (4.4%) |
| Scene v023 | 3,562 | 0 | 10 (0.28% of kf) | 0 | 671 | 485 (72.3%) | 142 (21.2%) | 44 (6.6%) |
| **Total** | **7,404** | **0** | **10** | **0** | **1,658** | | | |

- The 10 shape tweens are all 2-frame: 8 on pupil layers, 2 generic. That is
  the entire tween budget across 7,404 keyframes.
- Easing is hand spacing. Measured run-cycle translation steps per frame:
  65, 64, 72, 119, 122, 82, 58, 48, 52, 38, 38 px — accelerate then
  decelerate, typed as keyframes; no ease curve is stored anywhere.
- Held drawings: 1-frame keyframes are 55.5% / 52.7% / 69.8% of all
  keyframes; 1–2 frame holds are 69.3% / 63.7% / 85.6%. At 25fps: mostly
  ones and twos, longer holds inside pose banks (stock also has 3f x205,
  6f x48, 9f x24).
- Even a blink is not a tween: 8 separate single-shape symbols stored as a
  swap set in a REF/EXTRAS folder.
- **Replication rule [A]:** zero motion tweens by default; animate by
  keyframed instance swaps + redrawn shapes; easing = hand-spaced keys.
  Shape-tween exception only for 2-frame pupil/eye morphs. A build that
  introduces motion tweens/ease curves is off-spec, gate-fail.

## 2. Symbol system: graphic symbols are pose banks [M]

- Symbol types: stock 61/61 graphic, small scene 36/36 graphic, v023
  49 graphic + 1 default movie clip. Buttons 0 everywhere.
- A graphic symbol's timeline is scrubbed by the parent frame, so a part
  symbol **is** a pose bank: the parent keyframe sets loop mode +
  `firstFrame` to pick the pose. Swap targets reach firstFrame 230 (stock),
  212 (small), 93 (v023) — banks are deep and addressed by frame number.
- Nesting is shallow: stock max depth 4 (52 symbols depth 1, 5 depth 2,
  3 depth 3, 1 depth 4 = the 3/4 puppet comp); small max 3; v023 max 5
  (run comp > puppet > headcomp > mouth/eyes > leaf shapes). The whole tree
  is puppet > headcomp > part bank > drawn shape.
- Leaves are pure drawn shapes: stock 870 shapes / 303 instances / 238
  static-text labels / 101 groups / 1 bitmap; v023 2,276 shapes / 1,451
  groups / 671 instances / 117 texts / 2 bitmaps / 1 video; small 735
  shapes / 684 instances / 224 texts / 1 bitmap / 1 video. Text is bank
  labeling, not dialogue. The rig is vector; bitmaps are templates/BG only.
- **Replication rule [A]:** every part is a scrubbed bank (Animate graphic
  symbol / Blender Grease Pencil Time Offset / Tahoma2D level — same data,
  three doors). Depth cap 5; deeper nesting is a defect, flatten it.

## 3. Layer sandwich: the puppet comp [M]

Stock 3/4 puppet: **15 layers, 95 frames, 272 keyframes, 154 child
instances, 7 distinct children, 13 pose labels** (spans 29, 9, 6, 3, 6, 3,
6, 15, 3, 3, 6, 3, 3 frames). Top to bottom:

```
 1 POSES_LABELS      label spans (the pose index, inside the comp)
 2 R_ARM_OL          overlay loose shapes (19 kf, 6 shapes) — shot fixes
 3 ROUGH_POSES       guide, non-rendering (18 kf) — rough kept in-comp
 4 R_LEG_FRONT       front leg instance
 5 L_LEG_FRONT       front leg instance
 6 L_ARM_FRONT       front arm instance
 7 HIDE_NECK         drawn patch shapes (16 kf, 14 shapes) — join cover
 8 HEADCOMP          head assembly instance
 9 BODYCOMP          body instance
10 L_ARM_BEHIND      behind arm instance (same symbol as front)
11 L_LEG             base leg
12 L_LEG             duplicate name (anti-pattern, do not copy)
13 R_LEG             base leg
14 R_ARM             base arm
15 TAIL             tail/cloth remainder, bottom
```

Mechanics to replicate exactly:

1. **Front/behind sandwich per limb.** The same arm/leg symbol is instanced
   on a FRONT layer above the body and a BEHIND layer below it; the animator
   keys which one is visible. No z-sorting logic, no 3D — layer order is
   the occlusion system. Arms-front is literally this layer order.
2. **Join patches are drawn layers.** HIDE_NECK sits between head and body;
   the neck join is covered by a patch shape, not by perfect part edges.
   Every imperfect join gets a patch layer, keyframed with the pose.
3. **Overlay layer (OL)** of loose shapes above everything for shot-specific
   fixes on top of the puppet — fixes never edit the stock part.
4. **Rough guide layer** keeps the rough reference inside the comp,
   non-rendering. Reference travels with the asset.
5. **The puppet timeline is itself a pose bank**: 95 frames, 13 labeled
   poses; each part layer keyframed 15–29 times across it, instances swapped
   per pose (L_LEG/R_ARM 29 instances each, L_ARM 27, HEADCOMP 22, R_LEG and
   BODYCOMP 16, TAIL 15).
6. **View puppets are shallower single-frame assemblies**: frontview
   10 layers/1 frame, flopped 9/1, backview 8/1, same sandwich order
   (hide-neck top, headcomp, front arms, body, arms, legs, tail bottom).
   Every angle is its own drawn part set; nobody flips front and calls it
   3/4. A "360 turn" is drawing substitution across view sets on shared
   pivots [I, confirmed by view folders + flopped variant].
7. **Stock main timeline is a sheet, not animation**: 162 frames, 7 layers,
   each view puppet on its own layer in one 162-frame span, over locked
   LINES template + FRAME asset-container layers (bitmap template
   2730x1630 ≈ stage size). All views stacked visible for reference.

Our adaptation [A] (from `rig-360-manifest.json`): front-to-back order
near upper-arm z48 / near forearm z47 / near hand z50 / head / neck-hide
patch / torso / pelvis-belt over hem / far arm chain / cape top layer on
back angles / tail-cloth remainder; 8 yaw views x 5 pitch rows
(+60/+30/0/-30/-60) = 40 cells per character, canonical height 1400,
baseline 1460, similarity-only normalization; master dial swaps whole
body+head+shoulders+cape part-set per view on locked pivots (head-only turn
on a static body fails).

## 4. Head comp and pose banks: the expression machine [M]

Headcomp (3/4): **13 layers, 309 frames, 378 keyframes, 15 labels**
(spans 86, ten 1–2f labels, 8, 45, 25, 134). Top to bottom: LABELS_HEAD /
NOTES guide / STD_MOUTH / eyes-separated folder (guide) / STD_EYESCOMP /
STD_HEAD / STD_EAR2 / STD_EAR1.

- Mouth, eyes, head, ears are separate swap layers; headcomp keyframes
  (mouth 26, eyes 19, head 20, ears 19/18) pick bank frames. Mouth
  instances: 20 single-frame-with-firstFrame + 3 play-once.
- **Alternate builds live in the same comp**: a separated-eyes build
  (brows / eye-lines / white-mask / pupils / white-mask, 48–54 kf each)
  sits inside headcomp as a hidden guide folder. Two builds of one part,
  one switched off — never a second file.

Bank dimensions measured:

| Bank | Frames | Layers | Keyframes | Labels | Internal structure |
|---|---:|---:|---:|---:|---|
| Mouth | 280 | 6 | 444 | 133 | 2 label guides + cheek-overlay/muzzle/mouth shape layers + 1 empty; category spans 17,20,42,26,17,17,9,17,63,50f; 123 per-frame labels; mouth 124kf/105 shapes, muzzle 149kf/131, cheek 33kf/26 — three drawn layers keyframed together per pose |
| Eyes | 445 | 7 | 325 | 38 | 2 label guides (10 category spans to 154f; 27 per-frame) over brows 61kf / eye-lines 55kf / WHITE_MASK (true mask) 54kf / pupils 56kf / white 54kf. Pupils masked by eye-white above them |
| Headcomp | 309 | 13 | 378 | 15 | swap layers above |
| Arm L | 90 | 4 | 50 | 12 | LABELS / ARM / PROPS / NOTES guide. Frames 0–23 unlabeled standard shapes (24 kf), then 12 labeled specials: nine 1f, one 20f, one 35f animated pose |
| Arm R | 89 | — | — | 14 | mirror structure, own bank |
| Body | 11 | — | — | — | 11 drawn shapes / 11f step bank |
| Leg | 10 | — | — | — | 10/10 step bank |
| Tail | 7 | — | — | — | 7/7 step bank |

- **Every bank carries its own index**: category span labels on top,
  per-pose labels under, static-text elements in guide layers. The index
  travels with the asset; there is no external pose catalogue to lose.
- Standard poses come first (unlabeled, frames 0–23 on the arm), labeled
  specials after. Small parts (body/leg/tail) are unlabeled step banks —
  rotation/pose steps — each with a NOTES guide text layer.
- Older binary rig taxonomy [M]: hand bank 59 distinct numbers in range
  1–70, gaps at 2, 3, 23, 62–69 — a numbered library with retired numbers
  left empty. Part-family counts (unique strings): hair 102, body/torso 68,
  back 59, laying-state 53, mouth 40, shoe/foot 36, head 31, front 24,
  dress/skirt 20, neck 19, arm 19, eye/pupil 17, line 14, leg 11, teeth 6,
  brow 6, finger 4, mask 3. Hair is the biggest family; emotion is baked
  into names (happy 17, sad 13).
- **Replication rule [A]:** mouth-class bank ~280f/130+ poses with
  co-keyframed sub-layers, eyes-class ~445f with mask-over-pupils, arm-class
  ~90f (standard steps first, labeled specials after), body/leg/tail small
  step banks. Our cast scales the counts; the structure is the law. Cape
  swap banks per manifest: eyes white-default (pupils expression-only),
  mouth viseme bank (Preston Blair 12) same pivot/scale, hands baked L/R no
  runtime mirror (dorsal law, wrist pivot at cut end, deviation <=3%),
  outfit swaps into approved slots same scale/peg/z, pattern as separate
  screen-space layer.

## 5. Pivots / registration: joint at origin, art in positive quadrant [M]

Frame-0 bbox vs symbol origin (0,0), normalized (0,0 = top-left corner):

| Part | n | Origin (x, y) | Bbox px |
|---|---:|---|---|
| Body | 4 views | (0.002, 0.000) median | ~74x124 |
| Legs | 8 | x 0.001–0.021, y 0.000 | ~38–43 x 72–74 |
| Tail | 4 | (0.001, 0.000) | ~42–51 x 31–46 |
| Mouth | 3 | (0.009, 0.005) | — |
| Ears | 5 | (0.000, 0.029) | — |
| Eyes | 4 | (0.022, 0.015) | ~186 x 138–156 |
| Head shape | 4 | (0.008, 0.021) | ~295x232 |
| Headcomp 3/4 | 1 | (0.008, 0.093) | 328x255 |
| Arm L (3/4) | — | (0.018, 0.015) | 58x101 |
| Arm R (3/4) | — | (0.000, 0.001) | 31x109 |
| FRONT_PART arm variants | 2 | y **-0.625 / -0.679** | pivot above art |

- Law: parts are drawn in the positive quadrant from their registration
  point; **origin = joint/top-left, never center**. Parent rotation swings
  the part around its joint (shoulder for arms).
- Front-segment variants keep the joint pivot **above** the art: the symbol
  contains only the lower segment, drawn below the origin. Registration is
  joint-true, not bbox-true — cropping a part must never move its pivot.
- Every instance carries an explicit transformationPoint: 303/303 stock,
  684/684 small, 671/671 v023 (100%). Pivot is set per instance, never left
  default.
- Rotation is common: instances rotated >0.5deg = 118/303 (38.9%) stock,
  328/684 (48.0%) small, 385/671 (57.4%) v023; top angles are built-in part
  tilts (6.8deg x23, -9deg x13 stock). Skew is rare: 0 / 0 / 62 (9.2%,
  run-cycle comp only). Scale: median instance scale 1.0 in all three;
  character instances scale 0.53 / 0.72 (v023) and 3.07 / -3.19 flipped
  (small) — parts authored ~430px tall unit, scaled 0.5x–3.2x per shot,
  vector so no quality loss. Negative-x flip is used for facing.
- **Replication rule [A]:** origin at joint, art positive-quadrant, explicit
  transformation point on 100% of instances, no centered pivots, skew only
  in cycle comps. Gate: any part with |origin_norm - joint| > ~0.03 (except
  authored front-segment negative-y) fails registration.

## 6. Swap dials: how a pose is addressed [M/I/A]

The dial is three values on the parent keyframe [M]:

```
instance = {
  symbol:      <bank symbol>,          # which part bank
  loop_mode:   single-frame | loop | play-once,
  first_frame: <int>,                  # pose address inside the bank
  transform:   {tx, ty, rotation, scale_x, scale_y, skew},
  transform_point: <explicit, always>
}
```

- Single-frame (72–92% of instances) = frozen pose pick; loop = cycle
  (run/blink) scrubbed in sync with parent; play-once = one-shot action
  that holds its last frame.
- Changing expression/pose = new parent keyframe with a different
  `first_frame`; the bank drawing itself is never edited in scene.
- Tool equivalents [A]: Animate Frame Picker; Blender GP Time Offset
  modifier per bank object; Tahoma2D Xsheet cell = drawing number in a
  level; our registry dials (view 0–7 + pitch row, eye/mouth/hand/outfit
  bank index, pivot/scale/z per part) are the same data tool-agnostically.
- Turn dial [A]: master view dial swaps the whole part-set (body + head +
  shoulders + cape) per view cell on locked pivots/scale; swap libraries
  scroll the same pivot. Sequencing view cells on the dial reads as a turn;
  it is substitution, not rotation — never present it as 3D, and never
  present flat-angle 3D as this (2D is 2D, 3D is 3D).

## 7. Stock vs scene: hard split, scene copies diverge [M]

- Stock file = sheet of view puppets + banks (section 3.7). Scene files
  pull the character folder in whole; scene copies then diverge: puppet
  copies at 249/184/160 frames vs stock 95; a literal "copy" folder exists
  in the small scene (anti-pattern for us).
- Scene library folders: Scene atributes [sic] / BACKGROUNDS / CHARACTERS /
  FX / PROPS / VIDEO AND SOUNDS (+ COSTUME in small scene), plus
  Field&Framecounter.
- Older binary rig: stock and scene variants in the same file — 397 unique
  `st-` stock names, 145 scene-coded strings across 13 scene codes
  (cNNNsNNN pattern, top scene 23 strings), 6 pages/sheets, 599 symbol
  streams (min 308 B, median 8,237 B, max 1,261,277 B, 16.7MB of 18.4MB),
  1 media stream. Vector rig, not bitmap-based.
- **Replication rule [A]:** `library/` stock is locked, versioned, final
  color, never scene-edited; scenes instance/call stock by id; a scene
  variant becomes stock only after owner approval as a new version, old
  version SUPERSEDED, never silently edited or re-presented as current.
  Library index currently 28 entries (17 APPROVED / 10 NOT APPROVED /
  1 SUPERSEDED; 4,817 clean-alpha pieces, 5,108 clean-FLA pieces).

## 8. Scene file: main timeline is a rack, acting lives in the puppet [M]

Both scenes: main timeline **56 frames @25fps = 2.24s**. Layer rack top to
bottom (v023 9 layers, small 8, same pattern):

```
folder / audio (stream sound, 1 span 56f, locked) / framecounter (locked) /
fieldguide (guide, locked) / character layer(s) / prop shape layer (v023) /
background (locked) / layout mov (guide, hidden, locked)
```

- Character layer = ONE 56f span holding one puppet instance (graphic
  loop/play-once). The acting is keyframed inside the puppet symbol's own
  timeline (scene copies 60–249 frames), scrubbed in sync. Main timeline
  only racks audio, counter, guide, characters, BG, layout.
- Exception: the v023 run cycle is keyframed per-frame on main (20 kf)
  because translation + cycle frame are hand-keyed together. Rule [I]:
  key on main only when translation and cycle phase must be spaced together.
- Media: layout video item (guide, hidden), stream audio (44kHz 16-bit,
  mono small / stereo+mono v023) on main frame 0, `soundSync=stream` —
  lip-sync timing read off the waveform in-file. BG bitmap, prop bitmap/SWF.
- **Replication rule [A]:** scene = rack (audio stream / framecounter /
  fieldguide / character instances one span each / BG plate / hidden layout
  guide); shot length = scene length; voice locked before boards, timing
  never drifts (Ep1: vocal 27.0s, echo 2:02–end, fight 81.04s).

## 9. Background plates, field guide, frame counter [M]

- **BG is ONE flat bitmap plate.** No matte layer, no foreground layer, no
  parallax split in either scene. Two grades of the same method:
  - Oversized plate for camera moves: 3840x2160 (2x stage) inside a
    1-layer `bg` wrapper symbol, placed scale 0.848, tx 948, ty 188,
    transformation point (0,0) — a window of the plate fills 1920x1080,
    pan room on every side.
  - Exact-fit plate: 1920x1080, bitmap instance direct on the background
    layer at (0.2, 0.1), no wrapper.
- Foreground occlusion, when needed, is a drawn shape layer above BG
  (v023 prop layer, 1 shape, 56f span, locked) — not part of the BG.
- Fieldguide symbol: 3 layers (normal/guide/normal), 3 shapes, bbox
  2120x1280, origin bottom-center (normalized 0.5, 1.0), instanced on a
  guide layer at tx 959, ty 1178, scale 1 — field chart larger than stage,
  anchored bottom-center, never renders.
- Framecounter: digit-wheel symbols; digit symbols = 10 static-text frames
  (0–9); counter = 999 frames / 3 digit instances; full counter 1,999
  frames / 7 instances; instanced scale 1.684 at tx 2027, ty 198 (off the
  right edge, top), locked normal layer — burns into preview renders,
  cropped out of the final frame.
- Room-from-pictures extension [A, from rig-room pack]: plate stack
  back-to-front = background plate (photo/vector/3D-render plate, pan-room
  oversize) / midground furniture plate / character layer / foreground
  occlusion plate / effects-fog; when the camera moves, plate is
  camera-projected onto a room shell (back/side walls, floor) from the
  layout camera (Blender UV Project + emission plate + shadow-catcher
  floor + holdout foreground). Lighting recipe: exposure halfway to plate
  (0.5), ambient tint from room, hard rim only with a real directional
  source in the plate, ambient-colored contact shadow (never black blob),
  fog depth layer, characters-always-look-the-same gate. Layout is the
  contract: framing/camera/plate/2D-3D fit locked before animation.
  BG cards are per location/angle/time; new angle/time = new named card,
  never an eyeballed recolor; a flatter/less colorful plate than the before
  plate is regression — restore before color/atmosphere/depth/lighting
  first, then upgrade above it, side-by-side gated.

## 10. Naming grammar [M] and our gate [A]

Measured grammars:

- Stock (older rig): `st-CHAR-<view or part>-<part>-<number>` — position 2
  view codes fv 47 / sv 29 / bv 21 / numbered-view 72 / hnd 59 / body 48;
  position 4 = number in 225/397. View-token totals across all strings:
  34 (3/4) 172, bv 82, sv 67, fv 63 — 3/4 is the dominant drawn view;
  front/side/back all present.
- Stock puppet folders: `EP_CHAR_ORIGINAL_PUPPET_<VIEW>_vNNN` with nested
  headcomp folders; scene files carry episode/scene/stage/version in the
  name; scene-coded variants use a cNNNsNNN prefix.
- Retired bank numbers stay empty (hand bank gaps above); never renumber a
  bank — scene keyframes address poses by number.

Anti-patterns measured in their files, banned for us: 600 unique generic
`Symbol N`, 92 `Layer N`, `copy` duplicates, `(N)` suffixes, duplicate
layer names (the double L_LEG), personal paths (7), external file refs (42).

Our gate [A] (`studio/tools/studio_naming_gate.py`, fixtures proven both
ways: studio PASS 39 files 0 violations; fail fixture FAIL 11 violations):

- Library asset: `stock-<char-or-thing>-<view-or-kind>-<part>-<side>-vNNN`
  (views fv/34/sv/34bv/bv + spherical pitch rows where built).
- Scene asset: `CJ-EP##-SC###-<stage>-vNNN`, stage in
  board/layout/key/clean/final/comp/render.
- Fails on `Layer N`, `Symbol N`, `copy`, `(N)` duplicates in any filename;
  personal paths banned in every file's content.

## 11. Replication checklist (build order) [A]

1. Author part banks first (mouth/eyes/arm/hand/head/body/leg/tail-class),
   each with internal label index (category spans + per-pose labels +
   guide text), standard poses first, labeled specials after, retired
   numbers left empty.
2. Registration pass: origin at joint/top-left, art positive-quadrant,
   front-segment variants pivot-above-art; explicit transformation point
   on every instance; no centered pivots.
3. Assemble view puppets (fv/34/sv/34bv/bv + spherical rows) as 8–15 layer
   sandwiches: labels / overlay / rough guide / front limbs / join patch /
   headcomp / body / behind limbs / tail. Same limb symbol front + behind.
4. Headcomp with mouth/eyes/head/ears swap layers; alternate part builds
   as hidden guide folders in the same comp; pupils masked by eye-white.
5. Stock sheet: all views stacked over locked lines template +
   asset-container frame; library index entry with status
   APPROVED/NOT APPROVED/SUPERSEDED; naming gate PASS before use.
6. Scene rack per shot: stream audio frame 0 / framecounter off-frame /
   fieldguide guide / character instances (one span each, acting inside
   the puppet) / BG plate (exact-fit or 2x wrapper with pan room) /
   hidden layout guide. Key on main only for translation+cycle spacing.
7. Animate by swaps: parent keyframe sets symbol + loop mode + firstFrame;
   hand-space easing; ones/twos default; shape tween only 2-frame pupils.
8. Comp gate: exposure 0.5 to plate, ambient tint/shadow, rim only with
   real source, fog where plate has depth, clean shaped alphas (border
   alpha 0, no square/triangle/band cuts), facing == velocity, zero
   self-collision penetration, side-by-side vs before plate.
9. Proof assembled performing on video, big in frame, move named,
   eye-checked front/side/back; owner verdict recorded; approved pieces
   lock into library and compound (snowball). Scene fixes never overwrite
   stock.

## 12. Honest limits — not reverse-engineered

- Older binary rig: pivots, layer order inside symbols, frame spans and
  tween use were **not** decoded (607 streams counted, taxonomy only).
  No number above claims its geometry.
- 59 of 62 rig-release FLAs unparsed; only the 3 files in section 0 were
  measured. AE comp internals not held; the comp stack in section 9 is
  our design from the measured plate method + pipeline doc, labeled as such.
- BG matte/foreground system beyond the single-plate method in 2 scenes:
  unstudied. The room-projection extension is our adaptation, not measured
  in the source files.
- Bbox/pivot ratios are frame-0 approximations (~1px); per-pose pivot drift
  inside banks was not measured.
- Status of the studio system built from this: NOT APPROVED pending owner
  verdict. This spec is study output; it does not approve or replace any
  approved rig.
