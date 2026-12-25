# Cape Jones Orbit-Face Rig — Prototype v1 (NOT APPROVED, pending owner verdict)

Local workspace build only. **Not pushed to GitHub** — batch push after verdict.
Spec: `~/workspace/cape-jones-rig-research.md`. Godot binary not available on this VM,
so: Godot 4 project files + HTML5 canvas fallback + Python/PIL sheet renderer,
all implementing identical orbit math. Open `index.html` in any browser; open
`godot/` in Godot 4 to run in-engine.

## Controls
- Drag head = orbit yaw/pitch; sliders yaw −180..180, pitch −60..60, roll
- Auto-orbit toggle; 40-cell grid view; click any of 40 cells (8 yaw × 5 pitch) to pose — interpolates, no pops
- Swap libraries: eyes open/blink/half/happy/angry/wide · mouth closed/smile/wide/O/teeth/frown · brows neutral/raised/angry/worried
- Godot keys: drag, A auto, 1/2/3 eyes, Q/W/E mouth

## Architecture (Gumball/Foster/Smiling Friends method, computed)
Static white hood sphere silhouette + black face void. Features (eyeL/R, browL/R,
nose, mouth, earL/R) anchored at fixed sphere lon/lat. Per frame: rotate yaw→pitch,
orthographic project, depth z = visibility/z-order (hide z≤0, wrap behind),
foreshorten along tangent + **Foster mandatory skew**, clip to void. Angle buckets
front/3Q/profile/back3Q/back select swap drawings at thresholds (Harmony grid rule).
40-cell whole-figure substitution (owner law) + interpolation between cells.
Clean alpha, shaped silhouette, no square crop, vector shapes in code, no external assets.

## Inventory — approved/used versions in mhvnsnt/cape-jones (reuse first)
Sources: research report + `docs/RIGS-AND-FLA.md` read 2026-12-21 (paced, no 429 hit;
one search_code returned 0). Binary FLA/blend pieces are referenced, not copied —
prototype reuses their *standards/pivots/libraries*, approved art drops in as swap
drawings at FLA stage (no CN art into show files).

| Version / piece | Path | Status | Reused in prototype | Missing / to build |
|---|---|---|---|---|
| Cape Jones 2D rig | cape-jones-rig/ (sliced-clean-20261031 packs A–G) | APPROVED, dance-proven | front look: white hood, black void, white eyes; clean-alpha/no-crop law | orbit angles beyond front |
| Spherical 40-cell standard | docs/SPHERICAL-TURNAROUND-RIG-STANDARD.md; production/universal-rig-8dir/spherical-40-dec20 | NOT APPROVED pending verdict | 8 yaw × 5 pitch grid, baked-mirror rule, bucket swaps | owner verdict; gated cell art |
| Clean-alpha FLA sweep 8/8 | production/universal-rig-8dir/clean-alpha-fla-dec20 | NOT APPROVED | shaped alpha, gate/extractor standard | verdict; Cape head pieces per cell |
| Pantera-2D FLA rebuild 9/9 | production/universal-rig-8dir/ (Dec 21 chunks) | NOT APPROVED | 40 spherical cells, socket pieces method | verdict |
| Fight v10 no-square-crop | production/pantera-show/fight-v10-no-square-crop-20261220, PR #525 merged | merged, approval unverified | margin gate ≥24px, limb layers | verify approval |
| Cape checkpoints | cape-checkpoints-20261220/, PRs #526/#527 merged | merged | builders/frames/stills preserved | — |
| BROTHERMAN v16 / AfroBeatz v7 / intro v5 | production/2d-parking-lot/brotheman/ etc | APPROVED | cast rollout targets after Cape perfect | orbit versions later |
| Sable/Velvet/Roxie golden rigs | production/universal-rig-8dir/ | APPROVED (golden) | swap-library standard | orbit versions later |
| Roxie/Sable canonical40 sheets | production/universal-rig-8dir/roxie-sable-default40-dec21 | GATE FAIL (photoreal/wrong outfit), reference only | slice/alpha pipeline lesson | regenerate identity-locked |
| Blender rigs: brotheman ×3 | production/2d-parking-lot/brotheman/ | ON MAIN | anatomical pivots, 26-bone reference | — |
| purple-lot v2/v3 rigs (Rig Jones 1/2) | production/2d-parking-lot/rig/, v3/ | STAGED; v2 official, handswap/mixed rejected cuts, rigs landed | socket-cut joins, measured pivots, hand swap | no-caps fix on handswap |
| Gumball vault 138 FLA / GB200 v008 | docs/FLA-INVENTORY.md; Release gumball-fla-unique-79.zip | study only, no CN art in show files | 61 symbols, mouth 133 labels, eyes 37, per-side arms, no joint caps | JPEXS parse 9 binary FLA |
| Gigaleak 39 repos | cn-gigaleak-space-ghost/-fosters/-gumball… | private, study only | production method | tree traversal (was 429) |
| TRIPPEDD FLA standard | TRIPPEDD-Production-studios- docs/wizard-gang/ | derived standard | FLA-PRODUCTION-STANDARD, WG-RIG-TEMPLATE | read in full next pass |
| JSFL builders / Spine export | cape-jones repo (build-cape-jones-rig*.jsfl, cape-jones-rig-spine.json) | existing | FLA master + interchange path | orbit JSFL version |

**Built new here (only the missing piece):** continuous orbit-face math + controls +
40-cell posing/interpolation + expression swaps, in Godot/HTML/Python. No approved
art redrawn; placeholder vector shapes stand in for approved drawings.

## Maps to FLA/Animate master + repo layout
FLA symbol library = swap sets above (Eye[expr][bucket], Mouth[phoneme][bucket]…);
orbit math ports to JSFL/Animate JS or drives symbol transforms per frame; Godot
scene = in-engine runtime (TOP LAW), GDevelop web export, Spine interchange.
Target repo home (batched push after verdict):
`production/universal-rig-8dir/cape-jones-spherical-v1/{cells,face,hands,outfits,cape,rig/{cape-jones.fla,build.jsfl,orbit.json,godot,spine.json},proof}`

## Proof renders
`proof/level-row-8yaw.png` (8 yaw @ pitch 0, front-first) ·
`proof/contact-sheet-40.png` (8×5) · `proof/expression-swaps.png`
Regenerate: `python3 render_sheets.py`

## Next steps
1. Owner verdict on prototype + existing spherical chart (gate packet).
2. Drop approved Cape drawings into swap slots; identity-locked sheet regen for missing buckets.
3. Body part rig per cell (IK/FK, hands, cape deformer), idle/walk/fight cycles.
4. FLA orbit version via JSFL; Godot binary run + orbit-test video; comp pass.
5. Cast rollout only after Cape perfect. Batched GitHub push.

## v2 — ACTUAL pieces wired (2026-12-21)
Source: `production/universal-rig-8dir/cape-jones-v2/` on mhvnsnt/cape-jones main
(NOT APPROVED pending verdict per WHERE-IS-EVERYTHING; approved front likeness:
purple cowl, white eyes, tan lower face, stern mouth, white suit purple V, black cape).
Fetched via GitHub connector listing + raw download (sparse git checkout blocked
by execution-risk check on local clone; no git commands run in clone).
- `assets/directions/` 8 whole-figure clean-alpha PNGs (front/3Q/side/back…)
- `assets/pieces-front/` 12 FLA pieces: cape, torso, pelvis, head, upper_arm L/R,
  forearm_hand L/R, thigh L/R, shin_boot L/R
- `assets/head360/` 8 head pieces + head-pivots.json (neck pivots measured)
- `render_v2.py` renders proof/level-row-8yaw.png (real 8 directions),
  proof/contact-sheet-40.png (8 yaw × 5 pitch; pitch rows = squash/skew transform
  of level art — pitch cell art still missing), proof/expression-swaps.png
  (real head-360 strip; eye/mouth expression banks still missing — next:
  cape-jones-nopupils-rig-dec20 pupils-approved + mouth banks)
- `index.html` v2: drag/slider yaw bucket-swaps real direction art, pitch transform.
Missing: pitch-row art, eye/mouth/brow expression banks, per-direction piece
download (88 pieces exist in repo), body IK/FK wiring, Godot run (no binary).
Local only, NOT pushed.

## v3 — all 88 pieces + pupils/no-pupils + FK assembly (2026-12-21)
Fetched read-only via GitHub connector listings + raw download, paced, no 429,
no push. Sources in mhvnsnt/cape-jones `production/universal-rig-8dir/`:
- `cape-jones-v2/pieces/` → `assets/pieces-<direction>/`: **88 pieces**
  (12 each front/3Q-front-L/R/3Q-back-L/R/back, 8 near-side each side-L/R)
  + `assets/pieces-head-360/` 8 heads + head-pivots.json. Pack NOT APPROVED
  pending verdict (front likeness approved). All RGBA clean alpha verified.
- `cape-jones-nopupils-rig-dec20/` → `assets/expressions/nopupils/`:
  8 no-pupils whole figures, 88 no-pupils pieces, rig-pivots.json, README,
  proof/gate json. Per its README: **pupils version APPROVED PERFECT**
  (owner Dec 20 20:23 CST; pupils-approved/ holds only turntable mp4 +
  corrected-sheet jpg — no separate pupil PNG bank), **no-pupils default
  face NOT APPROVED pending verdict**. No mouth/brow/eye-expression bank
  exists in either pack (full listings checked; zero mouth/brow/eye files)
  — not faked. The eye swap that exists is pupils ⇄ no-pupils, wired in
  index.html as a bucket-aware toggle over all 8 directions.
- Pivots: no pivot JSON in cape-jones-v2; nopupils rig-pivots.json is
  alpha-centroid prox/dist in ~half-scale coords (kept as reference).
  Front piece placement **measured**: exact template match of all 12 pieces
  into whole-figure front, mean RGB diff **0.0** every piece; offsets +
  estimated anatomical joint pivots (visually checked) in
  `assets/pieces-front/body-pivots.json`.
- `render_v3.py` → `proof/body-assembly-fk.png`: whole vs assembled-neutral
  (**pixel-identical**, diff 0.0, same alpha count) vs FK arm-raise vs FK
  leg-swing, real pieces. Pieces are overlapping band slices, so posed
  frames use derived socket-masked copies (`assets/pieces-front-masked/`,
  11; originals untouched, no redraw). Known socket artifacts: black cape
  mantle triangles at shoulders, straight thigh inner cut in leg swing.
- `proof/expression-pupils-vs-nopupils.png`: real head crops front/3Q/side.
- `index.html` v3: yaw/pitch orbit (pitch still transform-only) + pupils
  toggle + canvas piece-assembly FK view (arm/forearm/thigh/shin sliders,
  chained pivots; 0 = exact neutral assembly).
Still missing: pitch-row art, mouth/brow expression banks (don't exist in
source packs), per-direction FK wiring beyond front, IK, Godot binary run,
owner verdict on v2/nopupils packs, batched GitHub push. Local only.

## v4 — DEFAULT NO PUPILS + expression banks (2026-12-22, owner law)
**Character law: Cape Jones has NO pupils at default/all the time. Pupils
appear only during expressions.** v3 defaulted pupils — fixed everywhere:
index.html (toggle default OFF, labelled EXPRESSION), renders, Godot
(eye_set="default-blank"; pupils drawn only for pupils-* expression sets),
FK head piece = no-pupils head.
- `build_banks.py` → `assets/banks/` from ACTUAL clean FLA pieces only
  (no hand-painted pupils/mouths/brows; hand-drawn draft deleted Dec 22):
  eyes default-blank = eyes_white_default (DEFAULT all-white), pupils-center/
  audience (EXPRESSION ONLY), look-left/down/up, angry, closed, sideeye,
  smug-sideeye — all production/2d-parking-lot/v2/rig-parts/eyes_*;
  mouths stern/open/shout/smile/teeth = mouths-clean, halfsmile, visemes
  ee/eh/ah/oh/oo/mbp/fv/l/sz/th/r/w/gk = pack4 visemes; brows neutral only
  (no separate brow piece exists; angry brow is in eyes_angry piece).
  Searched: cape-jones-rig/pieces, eyes-normal-v4, pack4, nopupils-rig-dec20,
  repo-wide ls-tree (no .fla binaries in repo; these are clean FLA pieces).
  Source pieces copied to assets/fla-pieces/ (eyes/mouths/hands/cape/visemes).
  Full-canvas 450x222 clean-alpha overlays registering on front head piece.
- `render_v4.py` proofs: level-row-8yaw + contact-sheet-40 (8 yaw x 5 pitch;
  pitch rows still squash/skew transform — no pitch-row source art, labelled),
  expression-bank.png, default-nopupils-vs-pupils-expression.png.
  body-assembly-fk.png re-rendered no-pupils, assembly diff still 0.0.
- index.html v4: eye/mouth/brow swap selects (front-bucket overlay register),
  pupils expression toggle swaps all 8 directions, FK assembly no-pupils.
Still missing: pitch-row art, per-direction FK beyond front, IK, Godot run.
Landed: production/orbit-rig-v3/ on mhvnsnt/cape-jones main (see AGENT_COMMS).

## LAW (user 2026-12-22)
- Default eyes: ALL-WHITE, NO PUPILS. Pupils only during expressions, as swappable clean FLA eye pieces.
- Never hand-fill/hand-paint pupils. Use actual clean FLA swappable eye pieces.
- Full turnable rig, all swappable pieces, no shortcuts.

## v5 — FULL 360: 144 cells + measured placement + generated visemes (2026-12-22)
- **16 yaw (22.5° steps, diagonals included) × 9 pitch (-60..+60/15°) = 144 cells**,
  every cell addressable in index.html (yaw/pitch sliders snap to cells, drag orbits)
  and Godot (`cell_id()`), manifest `assets/cells144/manifest.json`.
- Source art found: `production/universal-rig-8dir/spherical-40-dec20/cape-jones/cells`
  = 8 yaw × 5 pitch (+60/+30/0/-30/-60) clean-alpha, all-white eyes. Repo tree
  (97,200 paths) searched: NO diagonal/intermediate-yaw or intermediate-pitch
  Cape source cells exist. Counts: **40 source-art, 40 diagonal-yaw warp,
  32 pitch-interp, 32 diagonal+pitch** — per-cell type in manifest, no faking.
  Diagonal/pitch cells = single-source cylindrical warp (foreshorten+skew+shift,
  Foster mandatory skew), no crossfade ghosting.
- Proofs: `proof/contact-sheet-144.png` (ALL 144, SRC/TRF labelled),
  `proof/level-diagonal-row-16yaw.png`, `proof/pitch-column-9.png`,
  `proof/orbit-360.gif` (level 360 + pitch sweep + diagonal orbit, in-betweens),
  `proof/inbetween-front-to-side.png`.
- **In-between method (industry standard):** key angle drawings + in-betweens via
  transform/skew + drawing-swap at thresholds — Gumball/Foster's Flash puppet +
  Harmony Master Controller grid (research: cape-jones-rig-research.md).
  Orbit renderer interpolates continuously through cells and in-betweens.
- **Measured placement** (`assets/banks/placement.json`, never guessed again):
  head canvas 450×222; eye white sockets L[193,90,224,102] R[253,90,283,102],
  pair centre (238,96), outline socket [190,87,286,105]; tan face [194,121,288,203];
  mouth centre (239,154), stern width 52px. Eye pieces hybrid-registered
  (x by white bbox, y by outline bbox); placed white bbox verified [192,91,282,102].
- **Provenance audit:** pack4 visemes (14) were procedural ellipse shapes — REMOVED.
  Visemes ee/eh/ah/oh/mbp/fv/l/sz/th/r/w/gk now **generated-clean** (image-model
  mouth-only sheet, magenta-keyed, decontaminated, no black halo; oh = inner O
  only, no outer ring). viseme-oo retained original per owner correction.
  Eyes + mouths-clean = actual clean FLA pieces. Per-piece provenance in bank.json.
- **Clean alpha law:** in-face pieces carry NO black outline/halo around alpha
  edges — alpha threshold + dark-fringe decontamination on every bank piece.

## v6 — DRAWN generated-art visemes (2026-12-22, owner verdict)
Previous viseme sheet APPROVED ONLY as **procedural viseme sheet** placeholder
(`assets/generated-drawn/procedural-viseme-sheet-PLACEHOLDER.png`, labelled in
bank.json `procedural_viseme_sheet`). Superseded by generated-drawn pieces:
13 visemes (ee eh ah oh oo mbp fv l sz th r w gk) + 16 expression mouths
(stern halfsmile smile grin teeth frown open shout laugh worried snarl
surprised determined smirk yawn whisper), proof
`proof/expression-bank-drawn-v6.png`, zoom `proof/viseme-zoom-v6.png`.
Provenance per piece in bank.json: `generated-drawn` vs
`procedural-placeholder` vs `actual-source`.

### FLA piece generation pipeline (all piece types: mouths/eyes/brows/hands/cells)
1. Identity lock: pass approved head/figure piece as reference image; prompt
   locks skin tone, line weight, CN puppet look; piece-only, no face/head.
2. Sheet layout: strict 4x4 grid, one piece per cell, solid magenta #FF00FF,
   large centred pieces, no text/labels/shadow/halo, no tan/skin surround
   blob for in-face pieces (mouth opening only).
3. Quality passes: generate -> visual gate (drawn teeth/tongue dimension,
   not flat procedural shapes) -> regenerate with fix notes (e.g. remove
   surround) -> gate again.
4. Keying: magenta key + fringe removal + edge-only spill decontamination
   (never recolour interior; tongue stays pink). NO black outline/halo
   around alpha edges of in-face pieces.
5. Slicing: grid slice, alpha-bbox crop, clean alpha, no square crop.
6. Measured registration: place at documented centre/scale only
   (mouth centre 239,154, stern width 52, placement.json); never guessed.
7. Gate: composite on real head, zoom proof, provenance label per piece
   (actual-source / generated-drawn / procedural-placeholder), owner verdict.

## v7 — 178-ANGLE STANDARD (2026-12-22, owner approved)
144 + p+75 row (16) + p-75 row (16) + pole +90 top-down (1) + pole -90
bottom-up (1) = **178 unique key cells** = 16 yaw x 11 pitch rows + 2 poles.
Poles are single views (yaw undefined at pole, roll only). Generated-drawn
keys: both poles + front p+-75 (identity-locked, magenta-keyed clean alpha,
no black halo, all-white eyes). Other p+-75 yaw cells transform-extrapolated
from p+-60, labelled per cell in `assets/cells178/manifest.json`.
Counts: 40 source-art, 4 generated-drawn-key, 134 transform-derived.
Proofs: proof/contact-sheet-178.png, proof/pitch-column-poles.png,
proof/orbit-178-poles.gif (drone over top / under bottom + level + diagonal).
index.html pitch -90..90; Godot cell_id() pole-aware.
**266 luxury tier** (24 yaw x 11 + 2 poles) documented; build next per owner.

## v8 — PUPPET DEPTH to Gumball/Foster standard (2026-12-22)
Generated-drawn lanes (assets/puppet-v8/, identity-locked magenta sheets,
clean alpha, NO black halo/extra outline inside pieces, provenance per piece):
- Eyes 10 -> **37 labels** (GB200 depth): +27 (look dirs, lids, wide, squint,
  winks, pupils-left/right/up/down EXPRESSION ONLY; default all-white no pupils)
- Mouths 32 -> **144 labels** (GB200 133 exceeded): +112 viseme intensity/
  talk/expression/battle variants, centre (239,154) measured
- Brows 1 -> **16 labels**: angry/raised/worried/sad/determined/questioning/
  smug/surprised/furrowed/relaxed/stern/confused/fear/contempt/focused
- Hands +16 glove gestures (28 total w/ fla-pieces), cape cycle 12 frames +
  cape parts 4 (shoulder L/R, clasp, hem-wave), pivots in lane manifest
- Mask wiring: index.html FaceMask clip ellipse (measured) over eye/brow/mouth
  swaps; Godot FACE_MASK + mask_contains + label arrays + cycle_frame
- Cycles: index cycle player idle/walk/fight (FK, 12fps frame-sync) + cape
  12-frame cycle; puppet.json cycles + frame_labels rebuilt (build_banks_v8.py)
- Proofs: proof/bank-v8-eyes|brows|mouths.png; lane proofs in puppet-v8/*/
Defects flagged honest in lane manifests (mouths-a lip-ring/pout set, subtle
look dirs, hand snap/salute/claw) — owner verdict. 354/tricks = separate lane.

## v8 — 266 + 354 FULL GRID + tricks + libraries (2026-12-22, owner)
Sequence built: **178 standard** (16 yaw) → **266** (24 yaw x11 +2 poles) →
**354 full grid** (32 yaw x11 pitch rows +2 poles, yaw step 11.25°).
Individual cell files + manifests with per-cell provenance in
`assets/cells178|cells266|cells354/`; FLA-style contact sheets per pitch row
`proof/sheets354/row-p*.png` + full `proof/contact-sheet-354.png`.
354 counts: 40 source-art, 4 generated-drawn keys, 310 transform-derived
(yaw/pitch warp — drawn replacement owed per doctrine below).
**Trick/extreme pieces: 76** (`assets/tricks/`, proof/trick-sheet.png):
4 generated-drawn keys (fist-to-camera, foot-to-camera, wide-lens hero,
smear-multiples) + 72 transform variants (smear/squash/stretch/wide/tele/
multiples/foreshorten/cape-billow x hero angles).
**FLA piece count full coverage: 354 cells x 11 pieces avg = 3,894 +
face banks ~525 + tricks 76 = 4,495 pieces** (`assets/cells354/fla-piece-count.json`).
**Libraries** (`assets/libraries/libraries.json`, proof/libraries-sheet.png,
proof/cape-cycle.gif): 12 generated-drawn expressions, cape cycle 8 generated
+ 10 source cape pieces (billow/sweep/hang/settle/diag — cape is unique,
most CN characters lack it), hands 12 source (+16 new in bank), eye cycle +
mouth cycle frame lists, body cycles idle/walk/fight 8f each, pivots measured
16 yaw level (head/body/arm estimates labelled; front exact).
Banks already at Gumball depth in bank.json: **eyes 37 labels, mouths 144,
brows 16** (target eyes 37 / mouths 133 — met/exceeded, per-bucket owed).
**Doctrine: draw every angle AND use skew where necessary** (in-betweens,
cycles, extremes) — skew supplements drawn keys, never replaces them.
Separate head/body/arm pivots all directions. Clean alpha, no black halo,
all-white default eyes throughout.

## DEFECT FIX Dec22: purple pill behind eyes
Cause: proof renderer hand-tooled flat rectangle fill (90,40,140) to blank original eyes — mismatched purple, proof-only; eye pieces verified clean (no purple). Fix: blank by vertical interpolation of exact sampled mask pixels; same for mouth tan rectangle. Also cleaned gray semi-transparent line artifacts from source eye pieces (3956 px). No flat fills behind face pieces ever.

## APPROVED Dec22: eyes bank (fixed version only)
Owner: fixed eye sheet "perfect and approved". Eyes bank 37 labels APPROVED
(fixed version only — sampled-interpolation blanking, no flat fill, no purple
pill; proof/bank-v8-eyes.png). Default all-white NO pupils, pupils
expression-only. Wrong flat-fill versions archived
assets/superseded-do-not-use/ — DO NOT USE. Only approved fixed eye pieces
referenced in bank.json / index.html / Godot EYE_LABELS.
Flat-fill audit Dec22 (all sheets/pieces): banks 197, puppet-v8 197,
tricks/libraries 44, proofs 24 scanned — pieces clean (no flat purple/tan,
no purple in eye pieces, no tan-rect mouth overlays). Defect was proof/script
only: build_banks.py (tan patch baked in mouth overlay builder),
build_banks_v6.py + render_v4.py (flat tan rectangle in proofs). All three
fixed to exact sampled-pixel interpolation; proofs regenerated:
expression-bank.png, expression-bank-drawn-v6.png, viseme-zoom-v6.png
(flat-color pixel count 0, zoom verified). No flat fills behind face pieces ever.

## Pupil-remnant fix (Dec 22, owner-caught, minimal redo owner-approved)
First fix blanked whole eye boxes (2772px head) flattening outline thickness
+ purple gradients — owner rejected. REDO, owner-approved before/after proof:
interior-only removal. Front head/figure: only true-black px inside approved
eyes-default-blank white interior eroded 1px (head 57px inside, 0 outside).
Directions/source40/non-front heads: pupil/remnant is a separate black
component inside eye white — whiten only that component (20 files, 7617px
inside, 0 outside). Outline thickness + gradients preserved. Applied to all
non-pupil sheets/cells/directions: 144/178/266/354 re-derived from cleaned
source40, mouth verdict + targeted-18 + pink sheets, bank-v8, expression-bank,
level-row/contact-40. Pupil-labelled expressions keep pupils. Sheet rendering
matches approved proof: NEAREST upscale (LANCZOS was grainy/pixely).
See proof/pupil-remnant-fix.json + fix_pupil_remnant.py.
