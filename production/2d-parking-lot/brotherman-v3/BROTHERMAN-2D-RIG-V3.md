# BROTHERMAN — Rig Jones 3 (2D cutout rig cut from the approved concept)

Owner ask (2026-12-18 10:52 AM CT, verbatim in TEAM-CONVERSATION.md): "start
working on getting the Brotherman rig perfected to like his concept, because
the Brotherman rig ... is not to the level of quality industry standard or to
the likeness of his concept, and he's going to be in one of the next cuts."

Rig Jones 1 (`../brotheman/`, draft) and Rig Jones 2 (`../brotheman-v2/`,
PIL-redrawn blocky parts) stay in the repo untouched. Rig Jones 3 replaces
neither file; it is the rig to use for 2D cuts from now on.

## Where the source art was found

Searched: every path on main (`brother|hogan|hulk` in file names),
`characters/`, `shared/`, `SHOW-BIBLE.md`, `docs/CANON-MASTER-SHOW.md`,
`docs/BROTHERMAN.md`, and all commit messages in history. Brotherman art
lives only in `production/2d-parking-lot/brotherman/` (5 concept images,
locked by docs/BROTHERMAN.md) plus the two older rig folders.

- Body, head, face: `brotherman-v3-exact-bald-top.webp` (default look,
  sha 8879ad707b12, 1120x2240).
- Pointing hand: `brotherman-v4-cape-jones-correct.webp` (he points at Cape).

## How it is made (the process)

1. **Cut, don't redraw.** `make_parts_v3.py` cuts 15 pieces straight out of
   the approved concept, so the rest pose IS the concept (gate: mean RGB diff
   1.05, 0.48% of figure pixels differ by more than 60).
2. **Matte:** rembg isnet-anime on the single figure (allowed for single
   figures, cape-jones-rig/CLEAN-CUT-NOTES.md), ghost background in the
   arm/torso gaps removed, small holes filled.
3. **Cuts follow the drawing:** the art's own ink (L<60) splits the figure
   into cells; each cell goes to the group its rough polygon covers most, ink
   pixels go to the nearest cell. Hands are claimed first.
4. **Socket cut, no caps (AGENTS.md §9):** each joint's ball (circle on the
   measured pivot) belongs wholly to the lower piece, the upper piece keeps
   the socket. Shoulder: the round deltoid rides with the arm, the trapezius
   slope above and inboard stays on the torso (no trap tip swinging past the
   neck). Every figure pixel is in exactly one piece (asserted).
5. **Hidden underlap, named in rig_v3.json:** torso under deltoids and under
   the fists, tank under the belt, neck behind the jaw, belt ends under the
   fists, hips under the fists, thigh tops under the pelvis, and an inked
   inner arm edge so a raised arm never shows a raw cut. Colour = nearest own
   non-line pixel, softened; new outer edges get the art's ink.
6. **Pivots measured on the concept** (rig_v3.json `joints`); children
   inherit the parent's rotation (Pelvis root > Torso > Head / UpperArm >
   Forearm > Hand; Pelvis > Thigh > Shin > Foot).
7. **Draw order** (2D-RIG-LAYER-ORDER family): legs, torso, pelvis/belt over
   the tank hem, arms over torso and belt, head last.
8. **Face set** (`face_v3.py`): the painted grin is the rest mouth; closed,
   smile, A, E, O, TH are drawn in the art's ink after covering the grin with
   his own skin. The horseshoe mustache stays on top (drawing masked by the
   mustache pixels). Blinks: half and closed lids drawn the same way. No lips
   or eyelid pieces pasted on.
9. **Hand swap** (`make_swaps_v3.py`): the v4 pointing hand, cut on its ink,
   scaled 1.42 to the v3 fist, turned so it keeps v4's angle to its forearm,
   re-centred on the v3 wrist pivot. Same plane, parent and z as the fist. One
   hand plane per side.
10. **Render** (`rig_v3.py` Rig.draw): premultiplied bicubic affine
    compositing, same family as the approved Purple Lot renderer. `aim()` sets
    limb directions in screen degrees (0 = down, clockwise +).

Rebuild: `python3 make_parts_v3.py && python3 make_swaps_v3.py && python3
render_test_cut_v3.py && python3 check_rig_v3.py` (pillow, numpy, scipy,
opencv-headless; rembg only if the mattes in `work/` are missing).

## ACCEPTED (owner, 2026-12-18 11:23 CT)

"push that as the next Rig Jones version of him, the accepted one." Rig Jones 3
is the accepted Rig Jones. Its floor is frozen in `APPROVED-FLOOR.json`; the
gate fails if anyone lowers it. Rig Jones 1 and 2 stay as they are.

## Round 2 (2026-12-18): mustache as hair, head swaps, higher floor

Owner: "why does his mustache look like it's turning into a literal horseshoe?
... You gotta make it look like hair, you know, like the top of his mustache."

- **Mustache source fix** (`mustache_v3.py`, run by `make_parts_v3.py` before
  cutting): the pale horseshoe plate is found by colour and filled with its
  nail holes; the square heels are cut off and replaced by tapered hair locks;
  the sides are repainted as blond hair with strands running down them (line
  integral convolution along the shape, 3x supersampled), darker toward the
  mouth, warm black outline. The top of the mustache is untouched and the seam
  feathers into it. Where the heels were, skin and jaw ink are painted back as
  two separate layers so nothing smears grey.
- **Face set keeps the new sides**: `face_v3.py` protects the repainted hair
  mask, so mouth shapes never paint over it.
- **Head swaps** (`make_head_swaps_v3.py`): `Head_fullhair` from
  `brotherman-v3-no-bandana-full-hair.webp` (flashback / "this used to be me"),
  aligned by irises + teeth, same mustache fix; `Head_bandana` from
  `brotherman-v3-pink-bandana.webp` as an accessory laid over the approved
  head, so every mouth and blink works with it on.
- **Talking swap heads**: `rig_v3.draw` takes a swap as `(image, offset)` so a
  swap head with a mouth drawn on lands exactly where the swap head does.
- **Gate raised** (`check_rig_v3.py`): mustache close-up floors (plate, nail
  holes, strand direction, tip taper, grey smear, top unchanged), head swaps
  cover the rig head and sit on the neck pivot, talking swap heads land on
  their own offset, and `APPROVED-FLOOR.json` can't be lowered.
- **Method doc**: `RIG-METHOD-GUMBALL-VS-OURS.md` lists the Gumball way and our
  improved way side by side.
- Proof: `proof/rj3-mustache-closeup.jpg` (concept / round 1 / round 2),
  `proof/rj3-swap-library.jpg` (three heads, talking, point pose + bandana).

## Gate (never regress)

`check_rig_v3.py`, run in CI by `.github/workflows/brotherman-rig-gate.yml`.
Floors are today's measured values: cut from the approved concept (sha),
15 pieces, no caps, one hand per side, measured pivots, layer order, rest pose
matches the concept (mean diff <= 1.5, pixels off <= 0.6%, coverage >= 98.5%),
all 7 mouths x 3 lid states draw with the mustache untouched, the pointing
hand sits on the wrist pivot, arms-down never lifts a deltoid tip (<= 12 px).
When the owner approves a level, raise FLOOR in check_rig_v3.py to it; never
lower it.

## Proof

- `proof/rj3-vs-concept.jpg` — concept, Rig Jones 2, Rig Jones 3 rest, arms
  down, pointing at Cape.
- `proof/rj3-pose-range.jpg`, `proof/rj3-face-set.jpg`
- `renders/brotherman-rj3-test-cut.mp4` (5 s, silent line test "keep up with
  the Joneses") + `proof/brotherman-rj3-test-cut-sheet.jpg`

## Not done yet (honest)

- Big arm raises (double-bicep flex) need drawn flex-arm swaps; rotating the
  hanging arm that far looks wrong, so the test cut does not use it.
- 3/4, side and back views for a Gumball-style turnaround (front only now;
  the v4 art gives a 3/4 head and torso to start from).
- Open and grab hands, and flex arms: no source drawing in his concepts yet.
- Mouth timing waits for the owner's recorded read.
- Small seams at the elbow inner side and armpit when an arm swings far.
- Blender/Grease Pencil export of this rig.
