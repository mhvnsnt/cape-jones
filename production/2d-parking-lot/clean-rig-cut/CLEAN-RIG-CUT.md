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

# Round 3 — 2026-12-18: glove-gag hand swap + drawn mouth set

Owner's notes on round 2 (verbatim in TEAM-CONVERSATION.md): the rig and the
animation are good; two things were wrong.

- **Glove gag (CJ-PL-04, f169-205):** no more full-screen hand insert over a
  darkened background. The gag is now a HAND-PIECE SWAP on his own rig: the
  gloved remote hand comes off at the wrist and the bare hand holding the same
  remote goes on, same layer, pivot and angle, while the camera pushes in on
  his raised arm (zoom 3.6 to 4.2). The hand lifts slowly, the thumb clicks
  (f196-199), and the glove is back on at the cut to f206.
  The bare piece is made from the rig's own remote hand by
  `make_bare_remote_hand.py` -> `parts/hand_bare_remote.png` (glove areas
  re-shaded to the locked skin #E5B28C, ink and remote untouched).
- **Mouth:** no lips piece pasted over his mouth. `draw_mouth()` covers the
  head's painted mouth with its own skin and draws one of six shapes in the
  head's own ink line: closed (M/B/P), halfsmile, A, E, O, TH.
  CJ-PL-06 holds the half-smile; CJ-PL-07 speaks "ah, that's better" from the
  X-sheet `LINE_SHEET` (f384-413, on twos). The line is still unvoiced (owner's
  recorded voice only); when his read exists, re-time `LINE_SHEET` to it.
- **Gate:** `check_layer_order.py` now also fails (a) a gag hand bigger than
  10% of the figure (an insert, not a swap), (b) the old full-screen hand in
  the gag code, (c) any Mouth_* lips piece loaded for the face.
- **Output:** `purple-lot-2d-rig-cut-v3.mp4` (480f, 1280x720, 24 fps, silent);
  proof `proof-2d-rig/glove-gag-before-after.png`, `mouth-before-after.png`.

Next: wire the repo's own Blender / Grease Pencil and Tahoma2D rig lanes
(cape-jones-rig/afterglow-videos-20261031/blender_layers_punch*,
cape-jones-rig/wired-100-20261031/wired-tahoma-level,
cape-jones-rig/clean-100-20261031/stack-tests/tahoma-cape-jones-24f) into this
cut's process.


# Round 4 — 2026-12-18: color key relight, Blender/Grease Pencil lane, Tahoma2D, sound, deliverables

Marq approved v3 ("That's way better") and asked for the purple streetlight to
relight and color-grade the whole lot when he presses the remote, not tint the
background. v3 is now the floor: `run_gates.sh` must pass on every later cut.

## Where I looked for the repo's own color/lighting/post tools

- `cape-jones-rig/COLOR-KEY-VFX-STACK-10.md` — compositing order used here:
  background → color key → character → rim → glow → volumetric → LUT.
- `cape-jones-rig/LIGHTING-LEVELS-0-5.md` and his own words in
  `LIGHTING-LEVELS-VERBATIM-MARS-20261031.md` — Level 2 (rim, color bleed,
  color keying), Level 3 (god rays), Level 5 (finish, audio at −14 LUFS).
- `cape-jones-rig/showcase/color-key-lighting-conditions.jpg` — his color-key
  sheet. Purple panel suit (209, 173, 236), background (18, 3, 48), floor
  (40, 9, 83); night panel suit (131, 131, 148). The keys are measured from it.
- `cape-jones-rig/showcase/luts-30/` (approved 30/30, 2026-10-31): lut-04-purple,
  lut-08-warm-lamp. `luts-33-upgraded` is not approved, so it isn't used.
- `production/2d-parking-lot/purple-lot-layered-v2/light/` — the plate's light
  pools and glow (they were only faint alpha tints, so they're boosted here).
- `production/2d-parking-lot/boards/BOARD-LIST.md` — CJ-PL-05 (sky block
  purple, ground wash purple, broken streetlight), CJ-PL-07 (the line is his
  recorded voice only; no sting, no music bed under the line; hard cut to black).
- Audio: searched every audio file in the repo for his read of "ah, that's
  better". None found, so the line stays an empty slot (no synthesized voice).

## Color key (`color_key.py`, gate `check_color_key.py`)

- Before the click: sodium night key on plate and figure, amber from the lamp side.
- Click f196 → lamp stutters f206–213 → purple. The purple state gradient-maps
  the whole plate (ground, cars, sky, buildings) to his purple panel's ramp,
  adds the purple light pool, a volumetric cone from the lamp head, the halo,
  and lut-04 at 0.30. Cape Jones is multiplied by the measured purple key light
  with a lamp-side gradient and light wrap, so his suit reads lilac like his sheet.
- Gate: purple share ≥ 85% of the frame after the click (f233–455), < 60% before
  (f61, f145), lamp-side suit lilac. Measured: 99–100% after, 3–6% before, suit
  (205, 169, 234) vs his (209, 173, 236). v3 scores 25%, so it would fail.
- `COLOR_KEY = False` in the render script reproduces v3 exactly (diff 0).

## Blender + Grease Pencil lane (`blender/bl_cutout_rig.py`)

The same 2D rig pieces as image planes skinned to an armature (bones per limb,
remote, head), cape as a grid mesh with sweep/flare/lift shape keys, mouths and
pupils as Grease Pencil v3 strokes on the head bone, drawing swaps by
visibility, depth keyed per drawing in the repo layer order (collar behind
torso, checked on every row). Gate: Blender render vs the PIL rig, IoU ≥ 0.99
and mean color diff ≤ 8 — passes on 9 frames (IoU 0.9957–0.9983).
Notes for Blender 5: `use_grease_pencil_lights = False`, colors in linear,
fills need a non-zero `fill_id`, call `tag_positions_changed()`.

## Tahoma2D lane (`blender/export_tahoma_xdts.py`)

Exports `blender/tahoma/purple_lot.xdts` (XDTS X-sheet, the format Tahoma2D
imports), a CSV of the same sheet, and the level drawings (MOUTH 7, HAND 3,
EYES 3). Not yet opened in Tahoma2D: the app isn't installed here, and running
its downloaded AppImage waits on Marq's yes.

## Sound (`make_track.py`)

Room tone, sodium buzz until the click, cape rustle, the remote click, the
relight zaps and hum that follow the lamp level, cut to silence at f469.
`--voice his_read.wav --voice-at-s 15.8` lays his recording in (Round 5 below).

## Deliverables (`make_deliverables.py`)

- `purple-lot-standalone.mp4` — 1280x720, 24 fps, with the track.
- `purple-lot-trippedd.mp4` — 1920x1080, 24 fps: black head, segment card,
  the cut, black tail, plus `purple-lot-trippedd.edl` markers. The TRIPPEDD
  episode spec isn't in this repo, so the head/tail and card are a labeled guess.

## Round 5 (Dec 18): v4 is the floor, his line goes in

**The floor.** Marq, 11:36 CT: "that standalone cut. The quality of that, make
that the gate, bro. Don't never let us regress or drop beneath that." The v4
standalone is labeled "Purple Lot v4 standalone, approved Dec 18" and kept
unchanged (`purple-lot-2d-rig-cut-v4.mp4`). `check_v4_floor.py` measures any cut
against `APPROVED-FLOOR-v4.json`: picture size, 24 fps, length; purple share of
the frame after the click (≥ 98%) and before it (≤ 10%); the lamp-side suit
lilac at f401; loudness −15.5 to −13.5 LUFS; true peak ≤ −1 dBTP after the AAC
encode. `--lead 60` checks the TRIPPEDD version (12 black + 48 card frames
first). It runs in `run_gates.sh`. The v4 floor is also registered in
`production/standards/influence-floor.json` (track `purple-lot-2d`).

**His line.** `audio/purple-lot-line-marq-20261218.wav` is his recording, as he
sent it ("oh yeah that's better", 44.1 kHz stereo, 5.1 s). I can't hear audio,
so the timing below comes from the waveform and the file name:
"oh yeah" 0.92–1.48 s, "that's better" 2.91–3.54 s in his file, a breath
before and handling noise after (both left out).

`make_track.py --voice <wav> --voice-at-s 15.8` (`voice_chain`):
1. Find the line on the raw read: start = first 10 ms window within 18 dB of
   the loudest (skips the breath); end = the run that follows the last strong
   word (within 12 dB), held while the level stays within 30 dB (skips the
   handling bump).
2. Clean and color it: 80 Hz high-pass, FFT noise reduction (−28 dB floor),
   3:1 compression, −1.5 dB at 200 Hz, +2.5 dB at 3.2 kHz, de-ess, peak safety.
3. Trim with 50 ms pre-roll and 150 ms tail, set the words to about −12 dBFS
   RMS, fade the tail.
4. Place it so his first syllable lands at 15.8 s (Marq: "about 15.8 ...
   that's actually better than what I said"). The close-up cuts in at f380
   (15.79 s), on the "oh".

**The mix.** The bed is the exact approved v4 bed (`audio/purple-lot-bed-v4-approved.wav`,
used as is; `--synth-bed` rebuilds it from scratch). Under the line it ducks
9 dB with a 60 ms attack and a 250 ms release. After the line the bed drops to
a quiet beat (about −30 dB) for the last 0.6 s before the hard out at f469
(influence standard IS-05). Master: a 4x-oversampled true-peak limiter with a
16 kHz roll-off, make-up gain to −14 LUFS, then the script encodes a test AAC
(256k, as the deliverables use) and lowers the ceiling until that reads
≤ −1.3 dBTP. v5 reads −14.1 LUFS, −1.8 dBTP.

**The mouth.** `LINE_SHEET` in `render_clean_rig_cut.py` is retimed to his read,
each shape one frame ahead of its sound (the animator's lead):
O f379, E f383, A f387, half-smile f393 ("oh yeah"); TH f427, A f429, E f433,
closed f435 (the b), E f437, TH f439, O f441, half-smile f447 ("that's better").
`proof-v5/line-waveform-mouth-sheet.png` shows the sheet over the waveform.
The Blender rig (`bl_cutout_rig.py build`) and the Tahoma2D sheet
(`export_tahoma_xdts.py`) were rebuilt from the same sheet; the Blender gate
still passes (IoU 0.9957–0.9983).

**Cuts.** `purple-lot-2d-rig-cut-v5.mp4` (standalone, 1280x720) and
`deliverables/purple-lot-trippedd.mp4` (1920x1080). Both pass the v4 floor, the
layer-order and color-key gates, and the influence gate at delivery stage
(`production/standards/reports/purple-lot-2d-v5.json`, manifest
`manifests/purple-lot-2d-v5.json`).

## Gaps left

- Tahoma2D opening test (waits on Marq's yes to run the downloaded app).
- 3D Purple Lot (full skeleton, real cloth) is next.
