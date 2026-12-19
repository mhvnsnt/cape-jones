# Cape Jones turnaround 2D rig (round 4, 2026-12-18)

Asked for by Marq on 2026-12-18 (task "Build a turnaround 2D rig for Cape Jones"):
a 2D rig that turns like a character in real space, the way network cutout
rigs do it: a drawing of every part at each angle, a head turn, and eye
controls (an eye scroller), aiming at Gumball / Metalocalypse level.

2D only. Every pixel comes from his own 2D drawings ("Mars" sheets). No 3D
model, render or 3D piece is used anywhere (the gate checks this).

## Round 4 (2026-12-18)

Asked for in the round 3 review: set B's head at +-45 had the hood lopsided
(one side dropped lower) and the side views (+-90) bunched cape at the neck;
fold those in with set A's 3/4 back and belt, keep the head-turn lock
untouched, then mouths on turned heads and the export.

- **Even hood (set B +-45).** Set B's 3/4 head is now `parts/head_Q_wrap.png`,
  made by `make_head_q_wrap.py` from his clean 3/4 head: the hood's lower wrap
  is redrawn as one even curve (smoothstep edge, 2 px ink). Hood width at 90%
  of the head height over width at 50%: round 3 0.96, now 0.55 (round 1 is
  0.61). Gate: at most 0.70 on the F, Q and S heads.
- **Side cape (+-90).** The side view uses the long side cape alone, pinned at
  the shoulder (`SIDE_CAPE`), and the scarf-like drape piece is off. Cloth off
  the neck: 3 px (round 3 allowed 70). Gate: at most 20.
- **Set A 3/4 back (+-135) turned as a rig.** Instead of the back drawing
  squeezed, the back sheet's pieces are laid out again and turned with a
  cylinder warp, x' = u(A + Bu) about the body's centre (A 0.75, B 0.20,
  radius 217): flat planes (torso, cape, cowl) bend round the body, limbs ride
  the warp at their centres, the far arm tucks 46 px behind the torso, and the
  near arm hangs out to his side. Draw order back to front: far arm, far leg,
  near leg, belt, torso, near arm, cape, drape, cowl.
- **Set B 3/4 back faces the turn.** His 3/4-back sheet body faced the other
  way from the head (a look over the shoulder), so at +135 the cape jumped
  sides between 90 and 180. The body drawing is mirrored (`SHEET_BODY_FLIP`)
  so the cape sits screen-left at +135, continuous with 90 and 180. Gate: the
  cape's upper half sits at least 8 px to the turn side of the figure.
- **Standing 3/4 belt (set A +-45).** The belt from his sitting 3/4 sheet hung
  low like a diaper. The 3/4 view now takes the front rig's own
  `sliced/Belt_Overlay.png`, turned with the same cylinder warp (A 0.80,
  B 0.20), as wide as the torso's waist x 1.08, drawn after the torso with its
  bottom at the pelvis top + 26. Gate: set A's 3/4 belt is `Belt_Overlay`.
- **Mouths on turned heads.** `mouth_spot()` finds the painted mouth on each
  head (widest dark mark inside the skin, 35-85% down the face).
  `draw_mouth_turned()` paints the old mouth out with the face's own skin
  (column blend, softened), then draws the Purple Lot rig's mouth shapes
  (`render_clean_rig_cut.mouth_shape`: gum, teeth, tongue, ink) turned with
  the cylinder warp (3/4: A 0.75, B 0.25; profile: A 0.5, B 0.5) and clipped
  to the face. Shapes: closed, halfsmile, A, E, O, TH, plus rest (the painted
  mouth). Gate: each shape changes the face by more than 20 px and nothing
  outside it; the controller carries all 6 per head.
- **Head-turn lock untouched.** The round 1 pixel lock passes unchanged on
  both sets; the turn test's frames 96-172 are the round 1 head turn.
- **`layers()`.** The rig now returns a frame as two layers (body on the
  canvas, dressed head with its top-left); `render()` stacks them. The
  Blender and Tahoma2D lanes use the layers as their drawings.

### Blender lane (round 4)

`bl_turnaround_rig.py` builds `blender/cape_jones_turnaround_<set>.blend`
from the controller's exported drawings: armature `TurnRig` (root, body,
head) with custom properties `body_turn`, `head_turn`, `mouth` (index into
closed, halfsmile, A, E, O, TH; rest is the painted mouth) and `eyes`; every
drawing is an image plane, swapped by visibility keys on twos (constant
interpolation); the swap squash is the body bone's x scale; the head is
placed per frame. It plays the turn test's own controls (`make_turn_test.py`,
including its mouth line on the 3/4 settle) and writes the timing as
`-xsheet.json`. Ortho camera, Cycles.

Needs Blender's Python module: `python3.11 -m pip install --user bpy numpy
pillow scipy` (bpy 5.0.1 runs on Python 3.11 here).

    python3.11 bl_turnaround_rig.py build A blender/cape_jones_turnaround_A.blend
    python3.11 bl_turnaround_rig.py gate A blender/cape_jones_turnaround_A.blend 0 116 200 230 262 320

Blender gate: every checked frame matches the 2D rig's own render (outline
overlap IoU at least 0.985, mean colour difference at most 12). Round 4:
IoU 0.9953-0.9996, colour 3.0-4.0, both sets.

### Tahoma2D lane (round 4)

`export_tahoma_turnaround.py` writes, per set, an X-sheet Tahoma2D /
OpenToonz import (File > Import > XDTS):
`tahoma/<set>/cape_jones_turnaround_<set>.xdts` (+ `-xsheet.csv`) with two
levels, BODY (the 8 angle drawings) and HEAD (each head drawing where the rig
puts it), every drawing registered on the 1100x1500 rig canvas (turn axis
x 550, ground y 1338) so cells swap with no hand placement. Sheet, on 6s:
the 8 angles, the head turn on the front body (-85..+85 by 10), and the 7
mouths on the front, 3/4 and profile heads (282 frames, 47 cells). The swap
squash is a pegbar move in a scene, not a cell, so it is not in the sheet.
Same XDTS layout as the Purple Lot lane's `export_tahoma_xdts.py`.

    python3 export_tahoma_turnaround.py          # export + gate
    python3 export_tahoma_turnaround.py --check  # gate only

Tahoma gate: BODY + HEAD stacked in cell order equal the rig's render of that
frame (stacking soft head edges twice may round at most 12 levels on at most
200 px; front and head-turn cells match exactly).

## Two piece sets (round 3)

Marq liked both sets of pieces (2026-12-18 17:37 UTC), so the rig keeps both
as named rig sets and the gate holds both to the same floor:

- **Set A** = the round 1 pieces (the colors and look he liked): round 1
  front, the round 1 3/4 head, round 1 3/4 body, side, back; 135 is the back
  drawing turned a little (see gaps).
- **Set B** = the model-sheet pieces from round 2: the sheet 3/4 front and
  3/4 back bodies, a cleaned sheet 3/4 head (`parts/head_Q_clean.png`, the
  cape cloth that was stuck to it cut off) and the sheet 3/4-back head.

Pick one with `turnaround_rig.use_set("A")` / `use_set("B")`; the controller
page has a "Pieces: set A / set B" button; `make_turn_test.py <out> B` renders
set B. Both sets share the front, side and back heads, so the head turn on a
front body is the same in both.

### The head turn is locked to round 1

Root cause of the round 2 break: round 2 swapped the head turn's 3/4 head for
the model-sheet head (which carried a piece of cape) and re-registered the
front body (a 0.26 deg skew and a few px), so every head-turn frame moved.

Fix: the front body uses round 1's registration again (then moves 4 px as a
whole onto the turn axis), the head placement is one function
(`place_head`) shared by the rig and the controller, and the frames Marq
approved are saved in `approved/round1-head-turn/` (rendered by the round 1
code). The gate compares every head angle -100..+100 to them pixel by pixel.
Set B's own 3/4 head is put where set A's skull is for the same head angle
(skull centre on skull centre), so its turn has round 1's pivot, timing and
path.

## Files

| File | What it does |
|---|---|
| `turnaround_rig.py` | The rig: angle views, head drawings, eye detection, `render(body, head, look, blink, eyes, mouth)` |
| `make_turn_test.py` | Renders the 14 s turn test, the 8-angle sheet and the eye-controls sheet (`<out> A` or `<out> B`) |
| `make_round3_proof.py` | Round 1 vs fixed head-turn side by side (still + video), proportion audit, centre-line audits |
| `approved/round1-head-turn/` | The approved round 1 head-turn frames the gate compares against |
| `export_viewer.py` | Exports the drawings + `rig.json` for the controller page |
| `viewer/index.html` | The controller: body turn, head turn, eye scroller pad, blink, white eyes / pupils, play turn, piece set A/B (drawings in `viewer/A/`, `viewer/B/`) |
| `check_turnaround.py` | The gate (floor below). Run it after any change |
| `make_head_q_wrap.py` | Set B's even-hood 3/4 head (`parts/head_Q_wrap.png`) |
| `bl_turnaround_rig.py` | Blender lane: builds and gates `blender/cape_jones_turnaround_<set>.blend` (python3.11 + bpy) |
| `export_tahoma_turnaround.py` | Tahoma2D lane: XDTS turnaround sheet + registered levels in `tahoma/<set>/`, with its gate |
| `proof/` | Round 2 proof; `proof/round3/`, `proof/round4/` later rounds for both sets |

Run: `python3 make_turn_test.py`, `python3 export_viewer.py`,
`python3 check_turnaround.py`, `python3 export_tahoma_turnaround.py`,
`python3.11 bl_turnaround_rig.py gate A blender/cape_jones_turnaround_A.blend 0 116 200 230 262 320`
(and B). Controller: `cd viewer && python3 -m http.server`.

## How it is made (the process)

1. **Angle drawings (drawing substitution).** One body drawing per angle slot,
   like a cutout turnaround: 0 front, 45 three-quarter, 90 side, 135
   back-three-quarter, 180 back. Negative angles are the same drawings
   mirrored. Between slots the body squashes horizontally (to 0.88 at the swap
   point) so the swap reads as a turn and not a pop. Body is drawn on twos.
   - 0 front: the approved Purple Lot v3 front rig (`render_clean_rig_cut.figure`,
     `skip_head=True`), layer order as `docs/2D-RIG-LAYER-ORDER.md`. His sliced
     `Leg_Back.png` stops at its own canvas edge, which cut the right toe off
     flat, so in this view only the right leg is his left leg drawing flipped
     (`parts/Leg_Front_flipped.png`); no source file is changed.
   - 45 three-quarter: his own hand-drawn 3/4-front model sheet
     (`sliced-clean-20261031/B-model/model-sheet-3quarter-front-set2`), cut into
     head + body at the chin (`SHEET_CUTS`, written to `parts/`). Round 1's
     composite of 3/4 torso + front limbs is gone (it read as falling over).
   - 90 side: `side-pack-new-20261101/` pieces in the side-rig-fixed idle layout.
   - 135 back-three-quarter: his 3/4-back model sheet
     (`model-sheet-3quarter-back-set2`), cut the same way. No more squashed back.
   - 180 back: `back-pack-base-20261101/` pieces. Layer order (Marq,
     2026-12-18): legs, belt, torso, arms out at his sides, then the cape on
     top of the back and the inner arm, then the drape top and cowl neck. The
     cape is drawn at 0.82 width so the arms show at his sides. Relaxed hands
     from behind show the back of the glove (`sliced/Hand_2_FistBack.png` hung
     on the gauntlet at the wrist), not open palms.
2. **Auto-registration solve (no hand placement).** Like a pivot solve in
   Harmony / Moho / Grease Pencil, each angle drawing is measured and placed by
   code, never by eye. Sensors, measured on the picture:
   - the **neck**: this angle's own head hung where `render()` hangs it, then
     the centre of the purple cowl neck in a thin band at the collar;
   - the **ground line**: the lowest figure pixel;
   - the **stance**: the midpoint between where the two boots touch the
     ground (each boot = a light blob in the bottom 12%; blobs that overlap in
     x are one boot; contact = its lowest 14 rows). In a 3/4 view the far boot
     sits higher on the page, which is why a flat bottom band is not enough.
   Actuators, in order: **scale** (neck to the neck line, feet to the ground
   line, so every angle is the same height and every head the same size),
   **balance** (a skew about the ground line, so the feet stay flat, putting
   the neck straight over the stance), **register** (that plumb line onto the
   turn axis). His hand-drawn sheets need little correction (45: 2.6 deg,
   135: 0.6 deg); the solve is stored per angle and the gate reads it.
   Between drawings the body squashes about the turn axis, so the feet never
   slide: over a full 360 in 5 degree steps the stance moves 3 px at most.
3. **Head turn (its own control).** The head picks its own drawing from
   body angle + head angle: front, 3/4, profile or back, mirrored for the
   other side. The neck is clamped to 100 degrees each way from the body.
   The profile skull sits forward of the neck. This follows
   `HEAD-TURN-RULE-20261101.md`: a real head turn swaps to a side-facing head
   drawing.
4. **Eyes, found in the drawing.** The eye whites are found in each head
   drawing itself (near-white shapes enclosed by the cowl in the upper head).
   Nothing is placed by hand, so a redrawn head keeps working.
   - Eye scroller: look x/y from -1 to 1 moves round pupils inside the whites,
     clipped to them.
   - Blink 0 to 1: the upper lid comes down from above in the cowl colour with
     an ink line on its edge; 1.0 closes the eye to a line.
   - White eyes are his canon default (HANDOFF canon locks); pupils are for a
     beat that needs them. The controller opens on white eyes.
5. **Mouth.** The drawn mouth set from Purple Lot v3 works on the front head.
   Mouth shapes for the 3/4 and profile heads are owed.

## The floor (gate) — only rises

`check_turnaround.py` fails if any of these drop.

Round 1: 8 angles render from 2D art; feet and head top level across angles;
right head drawing per angle facing the turn; head turn separate from the body
and clamped; eyes found in front (2), 3/4 (2) and profile (1) heads; pupils
move and stay in the whites; blink 1.0 leaves no white; cape one drape from
the shoulders in every angle; back views show the back of the glove; 45 and
135 are his model-sheet drawings; no 3D file in the rig; controller files
present.

Round 2 (Marq's review of the turn test, 2026-12-18: head turn good, body
turn 60-70%):
- centre line: neck and stance on the turn axis to 3 px in every drawing;
  stance drift over a full 360 sweep at most 4 px;
- balance: neck over the stance to 0.25 deg after the solve, and no drawing
  needs more than 6 deg of correction (more means the art is broken);
- back view: at least 30 px of arm outside each cape edge at shoulder and
  upper-arm height; cape listed after the arms in the back layer order;
- front view: both boots whole (toe to toe symmetric about the axis);
- head turn (approved level): +-45 gives the 3/4 head, +-85 the profile, each
  facing the turn, and the head stays on the neck line.

Round 3 (Marq, 2026-12-18 17:37 UTC: the round 2 turn test broke the head
turn he approved; keep both piece sets and perfect both). Every check runs on
set A and set B:
- head turn locked: body front, head -100..+100 in 5 deg steps, compared with
  `approved/round1-head-turn/` pixel by pixel (no pixel more than 24 levels
  off; set A and set B's shared heads are 0 px off); the front may move at
  most 4 px as a whole; set B's own 3/4 head has its skull centre within 2 px
  of set A's, the same head top and height, and no cape cloth on it;
- proportions: the back view's arm span and stance within 5% of the front's,
  shoulder line within 6 px, skull width within 5%; a 3/4-back skull within 8%
  of the 3/4-front skull; a neckless head reaches the body's neck line;
- back view: at least 50 px of arm outside each cape edge at upper-arm and
  forearm height (was 30);
- side view: the cape hangs from the shoulders behind the back (cloth flying
  back off the neck at most 70 px; round 2's scarf was 120) and reaches below
  the hips.

Round 4 (round 3 review, 2026-12-18 18:04 UTC), both sets:
- even hood: hood width at 90% of the head height over width at 50% at most
  0.70 on the front, 3/4 and profile heads (set B was 0.96, now 0.55);
- side cape: cloth off the neck at most 20 px (was 70; now 3);
- 3/4 back faces the turn: the cape's upper half at least 8 px to the turn
  side of the figure at +-135;
- set A: the 3/4 belt is the front rig's `Belt_Overlay`, and the 3/4 back is
  turned as a rig, not a squeezed back drawing;
- mouths on turned heads: all 6 shapes found and drawn inside the face on the
  3/4 and profile heads, and in the controller;
- separate gates: Blender lane (IoU at least 0.985, colour at most 12 against
  the rig) and Tahoma2D lane (cells equal the rig's frames).

When Marq approves a higher level, add checks here. Never lower a number.

## Industry method this follows

Studio cutout rigs (Toon Boom Harmony, Moho Smart Bones, Blender Grease
Pencil, Tahoma2D) turn a character by drawing substitution per angle, driven
by one turn control, with pivots and registration solved from the drawings
(Harmony's pegs and pivots, Moho's switch layers and smart-bone driven
actions). This rig does the same in code: one body-turn control picks the
drawing and squash, one head-turn control picks the head drawing, and the
registration and balance come from measuring the drawings. Its controller
page is the slider panel. Export to Grease Pencil / Tahoma2D is the next lane.
## Where I looked (2026-12-18)

- Front: `cape-jones-rig/sliced/`, the Purple Lot v3 rig in `production/2d-parking-lot/clean-rig-cut/`.
- 3/4: `cape-jones-rig/search-system-3quarter-rig-20261101/` (his 3/4 sitting sheet, low-res),
  `exposure-sheet-8-turnaround` strips (too small), `spinning-flexing-bust` (bust only),
  mouth packs `THREEQUARTER`.
- Side: `side-pack-new-20261101/`, `side-rig-fixed-20261101/`.
- Back: `back-pack-base-20261101/`, `batch-b-side-rig-next-20261101/`.
- Rig tool lanes noted for round 2 (not wired yet): Blender/Grease Pencil
  `cape-jones-rig/afterglow-videos-20261031/blender_layers_punch*`,
  `production/tools/blendertools`; Tahoma2D `cape-jones-rig/wired-100-20261031/wired-tahoma-level`,
  `cape-jones-rig/clean-100-20261031/stack-tests/tahoma-cape-jones-24f`,
  `docs/2D-PARKING-LOT-PRODUCTION.md` section 3; Toon Boom `toon-boom-linux-20261101`.
- Technique: public turnaround / cutout practice (drawing substitution per
  angle, squash on the swap, head leading the body, eye controls as clipped
  pupils + lids) and his own repo rules above.

## How the proportions are solved (round 3)

Sensors measure the drawings: arm span (widest suit row 120-330 px below the
neck), stance (boots 60-110 px above the feet), shoulder line (first row the
suit is 60% of the arm span wide), skull width (median head width over 25-55%
of its height), arm outside the cape (35% and 45% of neck-to-feet). Actuators
then move the back drawing until it matches the front: grow about the feet
(1.086x) so the shoulder line meets the front's, arms in 36 px and legs out
19 px a side, the back head scaled 1.198x (top kept) so its skull is the
front skull's width, and the cape narrowed until 50 px of arm shows each side.
The 3/4-back sheet head (set B) is a skull with no neck: it is scaled to the
3/4-front skull, its top kept level, and its cowl carried down as a neck into
the body's neck with the cut faded.

## Honest gaps (round 4)

- Set A's 3/4 front body still shows a grey shoulder disc on the far side
  (from the 3/4 sheet piece), and the pelvis piece under the new belt keeps a
  U-shaped line from that sheet.
- Set A's 3/4 back is turned from the back pieces, not a drawn 3/4 back; it
  reads as a slight turn. A drawn set A 3/4-back would finish it.
- Blender lane: pupils and blink are not in the Blender file yet (it uses the
  white-eye heads); the 2D rig and controller have them.
- Tahoma2D is not installed here, so the XDTS has not been opened in it; its
  layout matches the Purple Lot lane's exporter and the published spec.
- The 45 and 135 sheet drawings are upscaled about 1.05x; fine at turn-test
  size.
- The Purple Lot rig's own `Leg_Back.png` toe clip is fixed only in this rig's
  front view.

## Honest gaps (round 3, kept for the record)

- Set A's 135 is the back drawing turned a little, not its own drawing; set
  B's 135 is his sheet 3/4 back. A drawn set A 3/4-back would finish it.
- Set A's 3/4 body still uses the belt piece from his sitting 3/4 sheet.
- Set B's 3/4 head shows a faint straight edge where it meets the neck in
  close-ups.
- The 45 and 135 sheet drawings are upscaled about 1.05x; fine at turn-test
  size.
- Mouth shapes only on the front head; the 3/4 and profile heads have none yet.
- Blender Grease Pencil / Tahoma2D export of this rig not wired yet (Blender
  download is okayed; that is the next round).
- The 2D Purple Lot rig's own `Leg_Back.png` toe clip is fixed here only, in
  this rig's front view; the Purple Lot render still uses the clipped piece.
