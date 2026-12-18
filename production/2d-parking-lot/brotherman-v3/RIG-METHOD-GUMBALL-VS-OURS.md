# Rig method: the Gumball way, and our improved way

Owner ask (2026-12-18 11:23 CT, verbatim in `TEAM-CONVERSATION.md`): "You gotta
document and tell me and list out to me the gumball way, the improved way, that
we're making even cleaner rigs and even better industry standard rigs than the
ones I have, and keep doing towards that. Pretty much keep raising the ceiling,
keep raising the floor, keep raising the standard and the gate to not regress
past, and then show me that."

**Where this comes from (epistemic status).** Part 1 is the cutout-rig method as
it is publicly described for TV shows made in Flash / Animate and Toon Boom
Harmony (Gumball, Metalocalypse, Star vs., Wander and others): talks,
software manuals and making-of material. It is general industry practice,
not a reading of any studio's production files; no studio file was opened to
write it. Part 2 is what this repo actually does, verified by the scripts and
the gate in this folder.

---

## 1. The Gumball way (TV cutout rig, as publicly described)

1. **One rig per view.** Front, 3/4, side and back are separate drawing sets
   (often separate rigs) built from the model sheet. A head turn swaps the
   whole set, not one rotated drawing.
2. **Pieces = symbols / drawings on pegs.** Each body part is its own layer
   with a pivot (peg) and a parent: hand under forearm under upper arm under
   torso.
3. **Drawing substitution (swap libraries).** Each piece holds many drawings:
   a hand library (fist, point, open, grab, thumb, relaxed, at several
   angles), a mouth chart (the standard 7-10 shapes), eyes and lids, brows.
   The animator picks the drawing per frame on the X-sheet / timeline.
4. **Draw what rotation can't.** Big poses (a flex, a jump, a foreshortened
   arm) get new drawings or a whole replacement arm, because rotating a
   hanging arm that far breaks the drawing.
5. **Joints hidden by overlap.** Round ends ("balls") on limbs that tuck under
   the parent piece, or a cut placed inside a crease, so a bend never shows a
   gap.
6. **Mixed media where it serves the joke.** Some characters are drawn, some
   are 3D, puppet or photo, over photographed backgrounds; each is made in
   the medium that suits it.
7. **Quality is held by people.** Leads and model checkers catch off-model
   drawings in review. Most rigs have no automatic check.

## 2. Our improved way (Rig Jones 3, this folder)

Everything in Part 1 stays. On top of it:

| # | Gumball way | Our way, and the file that does it |
|---|---|---|
| 1 | Pieces redrawn from the model sheet by hand | **Cut from the owner-approved concept itself** (sha-locked), so the rig *is* his likeness, pixel for pixel at rest. `make_parts_v3.py` |
| 2 | Ball ends or caps hide joints | **Socket cuts with no caps:** each cut sits on the crease, the hidden part is a named **underlap** fill (e.g. "torso under deltoid R", 4,367 px), so nothing floats or doubles. |
| 3 | Pivots placed by eye | **Measured pivots** (shoulder, elbow, wrist, hip, knee, ankle, neck, waist) from the art; the gate checks each piece turns on its pivot. |
| 4 | Fixes to the drawing happen off the record | **Documented source fixes:** a change to the concept before cutting is a named, reviewed module with its own mask, e.g. `mustache_v3.py` turns the metal-horseshoe sides into hair (owner 11:23 CT). The rig JSON records it under `source_fixes`. |
| 5 | Swap drawings registered by hand | **Swap library with registered pivots:** every swap (`HandL_point`, `Head_fullhair`, `Head_bandana`) is aligned by landmarks (irises + teeth for heads) and checked to sit on its pivot and to never open a hole where the base piece was. `make_swaps_v3.py`, `make_head_swaps_v3.py` |
| 6 | One drawing per costume | **Accessory swaps:** the bandana is laid over the approved face, so every mouth and blink still works with it on. |
| 7 | Mouth chart drawn per head | **One face set for every head:** 7 mouths x 3 lid states draw on all three heads; the mustache always stays on top. `face_v3.py` |
| 8 | Draw order by habit | **Written layer order** (`docs/2D-RIG-LAYER-ORDER.md`), checked by the gate. |
| 9 | Review catches regressions, sometimes | **A gate that only rises:** `check_rig_v3.py` runs in CI. When the owner approves a level, `APPROVED-FLOOR.json` records it, and the gate fails if anyone lowers a floor. |
| 11 | One rig per view, joints by eye | **Per-view kits gated over their range of motion:** the 3/4 kit (`view34/`, `make_34_v3.py`) is cut from his v4 concept the same way, writes each joint's range in `rig_34.json`, and the gate bends every joint to both ends and fails on loose bits, new holes or dark wedges. Past the range, swap a drawing (the Gumball rule), never over-bend. |
| 12 | Shoulders hidden with a cap | **Ball shoulders measured on the art:** the near deltoid is fitted to a circle round its pivot so the arm turns on its own outline; the far deltoid stays with the torso so a lowered arm never pokes up. Colour rules keep tank on the Body, hair on the Head, eyes on the face. |
| 10 | Close-ups trusted to the drawing | **Close-up checks:** the mustache is measured at close-up size: plate pixels, nail holes, strand direction, tapered tips, no grey smear. |

### The gate today (all pass, 2026-12-18)

- 15 pieces, no caps, measured pivots, layer order.
- Rest pose matches the fixed concept: mean diff 1.047 (max 1.5), pixels off
  0.48% (max 0.6%), coverage 98.98% (min 98.5%).
- Face: every mouth x lid state draws with the mustache untouched.
- Swaps: point hand, full-hair head, bandana head present, on their pivots,
  heads cover the whole rig head (0 px open), talking swap heads land on the
  swap's own offset (0 px off).
- Mustache close-up: 8 plate px (max 30; concept 1,946), 0 nail holes,
  strands run down the sides (min 3.5), each side ends in ONE clean point
  (round 2c; round 2b's two locks read as torn ends), 68 grey smear px under
  the tips (max 100; the first try had 206), top of the mustache unchanged.
- 3/4 kit: 8 pieces, rest diff 1.70 (max 2.0), coverage 99.52% (min 99%),
  every piece one solid shape, every joint at both ends of its range: 8 px
  loose bits (max 10), 23 px new holes (max 30), 69 px new dark (max 150).
- Arms down: neither deltoid rises more than 12 px.
- The floor in this file may never be lower than `APPROVED-FLOOR.json`.

## 3. What raises the ceiling next (in order)

1. **Flex arms and open / grab hands.** None of his concepts draw them, so
   they need new drawings matched to his line and colours. Each new piece
   enters the library only through the same gate (pivot, no holes, likeness).
2. **3/4 view kit: started (round 3).** Next in it: cut the legs (thigh, shin,
   boot), a 3/4 mouth and blink set, then side and back views.
3. **Squash and stretch, secondary motion** (hair, belt, tank) as deformers,
   per `docs/JONES-VERSIONS.md` V6.
4. **Export** of the same rig to Blender / Grease Pencil and Tahoma2D, as the
   Purple Lot rig already does, with a match check.

Each item, once the owner approves it, adds its own floor to the gate.
