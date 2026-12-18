# Cape Jones turnaround 2D rig (round 3, 2026-12-18)

Asked for by Marq on 2026-12-18 (task "Build a turnaround 2D rig for Cape Jones"):
a 2D rig that turns like a character in real space, the way network cutout
rigs do it: a drawing of every part at each angle, a head turn, and eye
controls (an eye scroller), aiming at Gumball / Metalocalypse level.

2D only. Every pixel comes from his own 2D drawings ("Mars" sheets). No 3D
model, render or 3D piece is used anywhere (the gate checks this).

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
| `proof/` | Round 2 proof; `proof/round3/` round 3 proof for both sets |

Run: `python3 make_turn_test.py`, `python3 export_viewer.py`,
`python3 check_turnaround.py`. Controller: `cd viewer && python3 -m http.server`.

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

## Honest gaps (round 3)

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
