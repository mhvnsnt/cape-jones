# PURPLE LOT — clean-sliced rig test cut (2D) — 2026-12-14

**Track: 2D.** Test cut, for the owner's eyes. Not called final until he says so.

File: `purple-lot-clean-rig-test.mp4` — 480 frames, 20 s, 1280x720, 24 fps, silent,
sha256 `77cd894c368fcb19e73f3c26b2542da7431abac14ef0a5c1b79e949e22bce854`.
Poses change on twos (240 drawings). Rebuild: `python3 render_clean_rig_cut.py <frames_dir>`
then `ffmpeg -framerate 24 -i <frames_dir>/f%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 out.mp4`.
Proofs: `proof/contact-sheet.png`, `proof/f*.png`, `proof/purple-lot-clean-rig-test.gif`.

## Why this cut exists
V2 was rejected on 2026-11-26 (`docs/CANON-MASTER-SHOW.md` §8): square box crops at the
shoulders, forearms and hands missing, and the rig swapped without being asked. The note's
next step was to rebuild on the clean-sliced rig that already existed. This is that rebuild.
V1 and V2 stay on main as the rejected cuts.

## What it is built from (everything already in the repo)
| Piece | Source |
|---|---|
| Jones body parts | `cape-jones-rig/sliced/` — slice_clean.py cuts of the owner's exploded sheet (2026-10-31), clean alpha along the art's own edges |
| Arms | ONE piece each (the sheet draws them that way), pivot at the shoulder ball, top of the piece under the cape collar. No caps, discs or added joint pieces anywhere |
| Remote hand | `v2/rig-parts/remote_small.png`, laid on top of the arm's own fist, wrist to wrist, fingers at the far end, remote pointing down at rest |
| Glove gag hand (CJ-PL-04 only) | `v2/rig-parts/hand_bare_gag.png` |
| Smug side-eye | `v2/rig-parts/eyes_smug_sideeye.png` |
| Half-smile | `cape-jones-rig/sliced/Mouth_Smile.png` |
| Pupils (fourth-wall button) | drawn dots, the `production/pipeline/pupil_gag.py` method |
| Cape | `Cape_Back_Main.png` as one continuous piece, bent by a strip mesh (pinned at the collar); the sweep starts before the arm moves (cape-first gag) |
| Background | `purple-lot-layered-v2/composite-sodium.png` → `composite-purple.png`, hard switch at the click (f206) |
| Rim light | 2–4 px on the light side, sodium orange before the click, purple after. Suit base stays white |
| Timeline | `boards/BOARD-LIST.md`, CJ-PL-01..07 frame ranges and cuts |

No Cartoon Network file was opened for this cut.

## Beat by beat
- f1–72 WIDE: Jones small in the lot, arms down, breathing idle, cape stirring.
- f73–120 MEDIUM: right hand (screen left) drifts to the belt, takes the remote at f112.
- f121–168 MEDIUM: cape sweeps up first (from f115), arm rises overhead with the remote.
- f169–205 CLOSE (glove gag): Jones out of focus at left, bare hand lifts slowly, thumb click f196–199.
- f206–312 WIDE hero: lot switches to broken-streetlight purple, arm still up, purple rim.
- f313–379 MEDIUM: arm comes down, head looks left then right, smug no-pupil side-eye, half-smile.
- f380–468 MEDIUM CLOSE: small nod, pupils appear (f418) and roll to the audience (to f440), held.
- f469–480: hard cut to black.

## Honest gaps (labeled)
- **Remote part edge:** `remote_small.png` was cut with its right side and wrist touching the
  image border, so the thumb side of the glove and the remote end in a straight edge. At
  medium size it is a few pixels; it still breaks the clean alpha law and needs a re-slice
  from source art.
- **No elbow bend:** the sheet's arm is one drawing, so the arm swings from the shoulder only.
  A bent-arm pose needs a drawn bent-arm piece (the Gumball method draws the bend).
- **Mouth swap reads as lips, not the comic-book half-smile** of the board; a drawn half-smile
  mouth on the head's own line work is owed.
- **Cape is a strip mesh bend in Python, not Wiggle 2** (Wiggle 2 runs in Blender, which is not
  installed in this computer).
- **Silent:** "ah, that's better" is the owner's recorded voice only, never synthesized; no track yet.
- **Background cars:** the plate keeps its parked cars (board continuity note).

---

# Round 2 — 2026-12-14/15: 2D rig + cape collar layer fix

Owner's correction (verbatim in TEAM-CONVERSATION.md): the 2D shots must use
the 2D rig, and the cape collar was layered over the torso when it belongs on
the back layer.

What changed:
- **Rig:** the Nov 1 2D rig of record — two-piece limbs (upper arm + forearm +
  hand, thigh + shin) from `cape-jones-rig/sliced/`, socket-cut at the elbow and
  knee ball along the ball's own outline (V3 method, no caps). Ball circles
  re-fitted from these exact files (`check_layer_order.py --fit`, RMS ~0.85 px).
  Elbows bend now, and the shoulder lifts up to 9 px on the big raise.
- **Layer order:** `cape-jones-rig/2D-RIG-LAYER-ORDER.md` — collar under the
  torso. `LAYER_ORDER` in `render_clean_rig_cut.py` follows it.
- **Gate:** `check_layer_order.py` — PASS on 11 poses across the cut; fails on
  the old order (23,013 collar pixels over the torso).
- **Added, named:** a 3 px solid ink band on the edge of each limb piece (the
  slicer left see-through gaps in the outline that read as a dashed edge once
  the arm rotates). Pieces rotate premultiplied so no dark fringe appears.
- **Output:** `purple-lot-2d-rig-cut-v2.mp4` (480f, 1280x720, 24fps, silent),
  proof in `proof-2d-rig/` incl. `collar-before-after.png`. The round-1 cut
  stays as the rejected one.

- **Cowl pass (2026-12-18):** when an arm is raised past the shoulder
  (more than 90 deg), its UPPER piece only is drawn after collar/torso/belt, as
  `docs/2D-RIG-LAYER-ORDER.md` and `kneefeet_figure.py` say. The forearm stays
  in its normal pass (a whole-chain cowl is banned). This tucks the shoulder
  ball under the bicep on the big raise. Proof: `proof-2d-rig/cowl-before-after.png`.
  The gate now also fails a raised arm whose upper piece is under the collar
  (checked: it fails f146 and f206 with the cowl pass switched off).

Still open: remote hand image has a flat edge; the half-smile mouth reads as lips; voice
and track are owner-gated. 3D cut waits on Blender + a full skeleton.
