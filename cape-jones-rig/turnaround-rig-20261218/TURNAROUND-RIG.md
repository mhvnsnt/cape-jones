# Cape Jones turnaround 2D rig (round 1, 2026-12-18)

Asked for by Marq on 2026-12-18 (task "Build a turnaround 2D rig for Cape Jones"):
a 2D rig that turns like a character in real space, the way network cutout
rigs do it: a drawing of every part at each angle, a head turn, and eye
controls (an eye scroller), aiming at Gumball / Metalocalypse level.

2D only. Every pixel comes from his own 2D drawings ("Mars" sheets). No 3D
model, render or 3D piece is used anywhere (the gate checks this).

## Files

| File | What it does |
|---|---|
| `turnaround_rig.py` | The rig: angle views, head drawings, eye detection, `render(body, head, look, blink, eyes, mouth)` |
| `make_turn_test.py` | Renders the 14 s turn test, the 8-angle sheet and the eye-controls sheet |
| `export_viewer.py` | Exports the drawings + `rig.json` for the controller page |
| `viewer/index.html` | The controller: body turn, head turn, eye scroller pad, blink, white eyes / pupils, play turn |
| `check_turnaround.py` | The gate (floor below). Run it after any change |
| `proof/` | Turn test video, angle sheet, eye sheet, controller stills |

Run: `python3 make_turn_test.py`, `python3 export_viewer.py`,
`python3 check_turnaround.py`. Controller: `cd viewer && python3 -m http.server`.

## How it is made (the process)

1. **Angle drawings (drawing substitution).** One body drawing per angle slot,
   like a cutout turnaround: 0 front, 45 three-quarter, 90 side, 135
   back-three-quarter, 180 back. Negative angles are the same drawings
   mirrored. Between slots the body squashes horizontally (to 0.88 at the swap
   point) so the swap reads as a turn and not a pop. Body is drawn on twos.
   - 0 front: the approved Purple Lot v3 front rig (`render_clean_rig_cut.figure`,
     `skip_head=True`), layer order as `docs/2D-RIG-LAYER-ORDER.md`.
   - 45 three-quarter: his 3/4 sheet pieces (`search-system-3quarter-rig-20261101/pieces/`)
     for torso, belt, cape and head; arms and legs are the front rig's
     two-piece limb chains so the joints match; far arm whole behind the
     torso, near upper arm behind and forearm in front; then flipped to face
     screen right.
   - 90 side: `side-pack-new-20261101/` pieces in the side-rig-fixed idle layout.
   - 180 back: `back-pack-base-20261101/` pieces at the batch-b layout, cape
     over the back and legs, arms over the cape.
   - 135 back-three-quarter: for now the back drawing squashed to 0.86 with
     the head shifted. Real 3/4-back drawings are owed.
2. **Same size in every angle.** Each view is scaled so the neck join lands on
   the same line, the feet on the ground line and the turn axis on the centre,
   and every head is drawn at the same height. The gate holds this to 3 px at
   the feet and 3% at the head top.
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

`check_turnaround.py` fails if any of these drop:
8 angles render from 2D art; feet and head top level across angles; right
head drawing per angle facing the turn; head turn separate from the body and
clamped; eyes found in front (2), 3/4 (2) and profile (1) heads; pupils move
and stay in the whites; blink 1.0 leaves no white; no 3D file in the rig;
controller files present. When Marq approves a higher level, add checks here.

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

## Honest gaps (round 1)

- 3/4 pieces come from a low-res sheet, upscaled; the 3/4 head reads close to front.
- 135 is a squash of the back, not its own drawing.
- Back head reads narrow with a long neck (as on his back sheet).
- Side cape drape reads a little like a scarf.
- Mouth only on the front head.
- Blender Grease Pencil / Tahoma2D export of this rig not wired yet.
