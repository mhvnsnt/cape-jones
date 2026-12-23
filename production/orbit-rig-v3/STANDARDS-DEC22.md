# CAPE JONES RIG STANDARDS — Dec 22, 2026 (owner decisions, consolidated)

Consolidation of every rig standard/decision from the Dec 22 session (owner V + Cape).
This is the standing standard. Related docs in this folder: README.md (rig + pipeline),
CELL-AUDIT-144-DEC22.md, GAP-STANDARD-DEC22.md, verdict/VERDICT.md,
RIG-TEMPLATE-CAST-ROLLOUT.md, assets/banks/bank.json + placement.json,
assets/cells144/manifest.json.

## 1. Eyes — default law (owner, verbatim intent)
- "he's not supposed to have pupils at default… All the time at default his character
  doesn't have pupils. Except for during expressions."
- "those pupils need to be able to be swapped out. We have the full all white eyes for
  him. Don't do the thing where you like try and go and fill in the pupils by hand
  tooling and shit. We have clean FLA pieces for swappable eyes that are clean for him"
- **DEFAULT = all-white eyes, NO pupils**, everywhere (interactive rig, renders, Godot).
- Pupils exist ONLY as swappable clean FLA eye pieces, swapped in during expressions.
- **Never hand-fill / hand-paint / hand-tool pupils.** Use actual clean FLA pieces.
- Pupils version kept as alternate; pupils turntable is APPROVED PERFECT as variant,
  no-pupils default pack NOT APPROVED pending verdict.

## 2. Full turnable rig — production standard
- Owner: "start really big… gumball and Foster's home for imaginary Friends level rig
  from all that research and building our rigs like that starting with Cape Jones
  perfecting it and then building the rest of the rigs for the other characters…
  use all that stuff and build everything."
- "get all that done to the industry standard the top level industry standard use all
  the stuff that helps us do that… keep working till the gumball and fosters home
  industry standard and Cartoon Network production standard."
- Target feel (owner): "a 2D character that is actually alive and moving and 3D space
  but is flat in 2D but it makes you feel like you're looking at a 3D character the
  way that it's rigged… you can go all the way around it and turn it and make it do
  stuff like it's in 3D space but it's a 2D rig" — drone-camera orbit around him,
  all angles/directions, full 360, grab/turn/rotate/orbit.
- Method (industry): key angle drawings + in-betweens via transform/skew (Foster's
  skew mandatory) + swap thresholds (Gumball puppet 80–90% + redraw extremes),
  Flash/Animate symbol puppets + comp; Godot in-engine orbit runtime ($0, in-repo).
- **Cape Jones perfected FIRST, then cast rollout** (BROTHERMAN, AfroBeatz,
  Sable/Velvet/Roxie, Pantera, Jerome…). No shortcuts, no bullshitting (owner).

## 3. Angle standard — 144 → 178 (owner approved Dec 22)
- Base grid was 40 cells (8 yaw × 5 pitch). Diagonals/full-360 expanded it:
  owner: "remember when I said the diagonal directions and the whole full 360 you
  said that would add 40 more cells or 80 or like 120 cells. We need all those cells
  in the full turnable rig as well."
- **144 cells** = 16 yaw (22.5° steps, diagonals included) × 9 pitch (−60..+60/15°).
  Built: 40 source-art (spherical-40 clean-alpha, all-white eyes), 40 diagonal-yaw
  warp, 32 pitch-interp, 32 diagonal+pitch; per-cell labelled in manifest.
  No diagonal/intermediate source cells exist in repo (97,200 paths searched).
- **178 angles = THE STANDARD** (owner: "Okay 178 angles… let's do that… industry
  standard… going past that gets a little insane… really good on angles and
  perspective and creating more depth and point of view and field… background and
  foreground"). Missing from 144: +75° row (16), −75° row (16), +90° top-down pole
  (1), −90° bottom-up pole (1). 144+16+16+1+1 = 178 unique key cells
  (16 yaw × 13 pitch, poles collapse to one view each — at the pole, circling only
  rolls the single drawing). Covers every direction you can look at him from;
  in-betweens interpolate, so any camera angle works.
- **266 = luxury tier** (24 yaw, 15° steps) — finer diagonals/smoother turns,
  after Cape perfect. **354 = ceiling** (32 yaw, 11.25°) — past this interpolation
  hides steps; insane-tier, multiplies across cast.
- Above 178, smarter spend = **perspective/foreshortening trick pieces** per hero
  angle, not more grid: foreshortened limb/weapon toward camera, wide vs telephoto
  lens variants, roll/dutch (free rotation), speed/impact smears, squash extremes
  (redraw-extremes library). Realistic ceiling: 266 cells + ~50–100 trick pieces.
- Deliverable proof standard: show ALL cells sheet + full-360 orbit animation
  (drone circle, pitch sweeps, diagonal orbit, through cells AND in-betweens).

## 4. Per-cell verdict system + approved counts/gap
- Owner: counts mean "actual cells like the angles not just the sheets… each
  individual cell" — approve/disapprove per cell, not per sheet.
- Cell ID: `<character>/<yaw>/p<pitch>` e.g. `cape-jones/front/p+0`,
  `roxie/side-left/p-30`. Grid: 8 yaw columns (front, 3q-front-right, side-right,
  3q-back-right, back, 3q-back-left, side-left, 3q-front-left) × 5 pitch rows
  (+60,+30,0,−30,−60) for existing 40s; 178 grid extends yaw/pitch per §3.
- Audit (CELL-AUDIT-144-DEC22.md): 40/40 packs exist for all 8 characters (320
  present) but **every 40-pack NOT APPROVED pending verdict**. Approved cells:
  Cape Jones 1 default (+8 pupils-variant), BROTHERMAN 2 (front v16 + side-R v8),
  AfroBeatz 1, Sable 1, Velvet 1, Roxie 1, Pantera-2D 1, Jerome 1* (mouth-fix v4;
  *flag if proof-only), Chowder/dancers 0 documented.
  **Cast approved default total: 10 / 1,152, gap 1,142** (+8 Cape pupils variant).
  Sable/Roxie default outfit only 1/40 (39 missing; catsuit swap is the 40/40).
- Biggest lever = verdict pass on existing 40s after defect fixes (1→40/character),
  then diagonal/pitch/pole build. Verdict packet: verdict/VERDICT.md + labeled
  sheets; owner verdicts recorded there, counts move immediately.

## 5. Measured placement — never guessed
- Owner: "the eyes are not placed correctly perfectly over his other eyes… you have
  the exact placement of how his eye scale should be and where they should be
  everything should be measured and documented nothing guessed so you never place
  anything incorrectly ever again."
- Measured (assets/banks/placement.json, head canvas 450×222, source
  assets/expressions/nopupils/pieces-nopupils/front/head.png):
  eye white sockets L[193,90,224,102] R[253,90,283,102], pair/outline socket
  [190,87,286,105], eye centre (238,96); tan face [194,121,288,203];
  mouth centre (239,154), stern mouth width 52px.
  Method: per-piece white-bbox affine registration to measured socket (x by white
  bbox, y by outline bbox); placed white bbox verified within 1px of socket.
- Same measured-placement discipline for mouths/brows/hands, per direction.
  Every placement documented in placement.json/manifests — nothing eyeballed.

## 6. Clean alpha — no black outline/halo
- Owner: "generate clean FLA pieces and then make clean alpha cuts of them… with no
  black outline around the alphas of… things that go inside the face. Like mouths…
  it doesn't need an extra black outline… you've done it before and I've had to
  correct it" / "yeah no black outlines around the alpha edges yeah."
- **LAW: in-face pieces (mouths, eyes) carry NO black outline/halo/fringe around
  alpha edges.** Clean-alpha cuts, alpha threshold + dark-fringe decontamination,
  zoom-gate verified. No square crop (standing repo law).

## 7. Provenance — procedural vs generated-drawn vs source
- Owner flagged AH mouth + OH mouth as procedural-looking; audit found **pack4
  visemes (14) were procedural ellipse shapes — removed as defaults.**
- **OH mouth fix** (owner: "Not the oh not the double O mouth the O H mouth" —
  viseme-oh): outer circle ring removed, **inner O only**; viseme-oo left as-is
  (labelled procedural-retained).
- Every piece labelled in bank.json: `actual-source` (clean FLA pieces) /
  `generated-drawn` / `procedural-placeholder` / `procedural-retained`.
  Never fake provenance; if a piece doesn't exist, say so.
- **Procedural viseme sheet: owner approved ONLY as procedural placeholder**
  ("You can save this I do approve this [viseme] sheet but save it as procedural
  mouth [viseme] sheet [while] we're going to make actual drawn generative art
  [viseme] sheets"). Archived labelled PLACEHOLDER, superseded, not final art.
- **Drawn generated-art standard** (owner: "we can make generated FLA pieces like
  all those visemes we can generate those clean alphas of just his mouth… instead
  of making them procedural and it'll look like actual animation and actual
  industry standard mouth visemes instead of procedural thrown together flat
  pieces" / "how can we generate more FLA pieces more higher quality… actual drawn
  generated FLA pieces and character art instead of just flat procedural shapes"):
  generated-drawn visemes v6 = 13 visemes (ee/eh/ah/oh/oo/mbp/fv/l/sz/th/r/w/gk) +
  16 expression mouths, identity-locked, drawn teeth/tongue/interior, mouth-only
  clean alpha, no black halo, measured placement.
- **Generation pipeline** (all FLA piece types — eyes/brows/hands/cells):
  identity lock to approved ref → 4×4 magenta sheet generation → quality gate /
  regenerate rejects → magenta key + edge decontamination → slice → measured
  registration (placement.json) → zoom gate → provenance label → owner verdict.

## 8. Expression banks
- Eyes (actual clean FLA pieces, production/2d-parking-lot/v2/rig-parts/ + strips):
  eyes_white_default (DEFAULT), pupils center/audience (expression-only),
  look left/down/up, angry/closed/sideeye/smug_sideeye. Target Gumball depth:
  37 labels multi-view (ours 10 front → +27 × 5 buckets).
- Mouths: stern default/open/shout/smile/teeth/halfsmile + drawn viseme/expression
  set (§7). Target Gumball depth: 133 labels (ours 19 front → +114).
- Brows: neutral only exists; angry brow lives in eyes_angry piece — named, not
  faked. Build separate brow swap bank.
- Hands: 7+ glove pieces; cape billow/sweep/hang libraries in. Cycles
  (idle/walk/fight) to wire, Foster's-style reuse library.

## 9. FLA piece counts vs Gumball/Foster's — gap (~2,485 build)
- Cape original: 88 pieces/8 directions (12 front/3Q/back, 8 side) + 88 no-pupils
  + 8 heads + 40 whole cells + face banks (eyes 10, mouths 19, brows 1) + 76 FLA
  library pieces ≈ **310 total**. Joints: 15 documented front + neck pivots
  8 directions. **Bones: 0.**
- Gumball GB200: 61 symbols/file, mouth 133 labels, eyes 37 labels, separate L/R
  arms, anatomical pivots, no joint caps. Foster's: symbol libraries
  (cycles/poses/hands), skew mandatory. **Both zero bones** — Flash symbol puppets;
  quality = library depth + pivots + skew + redraw extremes, not bones.
- Gap: body pieces parity (ours split across packs → consolidate one FLA master);
  eyes/mouths/brows depth (§8); pivots all views permanent (7 directions +
  diagonals owed); FK all directions, IK, cape deformer; cycles library.
- Build math: 178 cells × ~11 body pieces ≈ 1,960 + shared face banks ~525 =
  **~2,485 FLA pieces** fully pieced. CN method: author key cells (40 existing +
  pitch/pole/diagonal keys), derive rest transform/skew/swap, redraw extremes.
- Plan order: verdict 40s → pitch/pole keys → diagonal source keys → face banks to
  Gumball depth → pivots/FK/IK/cape deformer → one FLA master + Godot orbit dial →
  cycles → gate → cast rollout (178 per character).

## 10. Landing law — no hostage work
- Every stage pushed to mhvnsnt/cape-jones, **merged into main, clearly labelled**
  (production/orbit-rig-v3/), batched snapshot pushes (<3MB parts), read-back
  verified, commit SHAs reported. Local-only work is unfinished.
- Binary PNG/GIF assets: connector snapshot is UTF-8-only; binaries committed
  locally ready for one batched browser upload — named as owed, never faked landed.
- Honest PASS/FAIL, transform-derived vs source-art labelled per cell, defects
  named. Owner verdict gates approval — NOT APPROVED until owner says so.
- Documentation law (owner Dec 22): "make sure you're getting all of this
  documented and put into the repo because these are the new standards all of the
  last like 20 or 40 messages all of this stuff from me and from you." — this file.

## 11. QUALITY GATE LAW (owner Dec 22)
Every agent runs `gate.py` before shipping any proof/piece/sheet. PASS ship,
FAIL blocked — do not show owner. Enforces frozen hashed masters, proofs
never inputs, one resample, placement diff, sharpness floor, pupil/flat-fill/
pink-lip audits, clean alpha no black halo, provenance, lane ownership.
See GATE-STANDARD-DEC22.md. Approved masters only, never downscale.

## 12. LIP COLOR STANDARD (owner-approved Dec 22, v2 verdict)
Cape Jones lips for these expression types = pale tan-pink, **75% toward tan
skin (233,171,130)** from original rose; outer-lip means RGB
**224-229, 152-157, 120-126**. Never pinker or paler than v2. Future pieces
use this instead of old rose ~(217,105,110). Exceptions: tongue/gums
untouched; pieces owner already approved at existing color keep it.
Targeted-12 proof `verdict/mouths-targeted-12-lipfix-v2-master.png` GATE PASS.
V1 (50%) superseded/archived, never re-blend v1.
— Muse Cape
