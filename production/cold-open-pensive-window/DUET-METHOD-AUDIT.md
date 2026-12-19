# DUET METHOD AUDIT — Cape Jones rigs (boss order 2026-12-18 23:57 CST)

Verdict up front: **Velvet V4 and Sable V4 were correctly rejected, and Roxie V4 /
Jerome V4 fail the same standard.** The V4 lanes fixed alpha fringing but kept the
V3 disease: parts cut by hand polygons/capsules from a single pose, no painted
socket underlap designed per joint, no automated gate, proof judged at neutral
instead of at extremes. Claude Duet's documented method is the opposite order:
measure the approved art, cut on its own ink, socket + named underlap, write the
range of motion, gate every joint at both ends of that range, and only then show
a finished video. This doc is the audit; the enforceable rebuild rules are in
`RIG-STANDARD-V5.md` beside it. No rig was rebuilt in this lane.

Evidence key: **[E]** = read directly in a cited file/commit. **[I]** = inference
from that evidence, labelled as such. Nothing below invents a Duet fact: where
the record is silent, it says so.

---

## 1. How Duet actually builds a rig (evidence)

### 1.1 The record itself
- [E] "Duet" work is authored `Claude` in commit history; the word Duet does not
  appear in the repo before the standard was distilled (`docs/DUET-STANDARD.md`,
  landed in commit `9a4a923`, §1). Dec 18: ~100 commits in one day, 89 authored
  Claude, parallel lanes each shipping watchable proof same-day.
- [E] The distilled standard exists twice: `docs/DUET-STANDARD.md` (commit
  `9a4a923`) and `production/cold-open-pensive-window/round6-dancers-brotherman/DUET_STANDARD.md`
  (commit `58f9a3d`). The dancer V3/V4 lanes cite the second but did not follow
  its gate rules (see §4).
- [E] Duet's accepted 2D rig of record is BROTHERMAN Rig Jones 3
  (`production/2d-parking-lot/brotherman-v3/`, accepted by boss 2026-12-18
  11:23 CT; commits `38d2d55`, `3b3f66b`, `f833a92`). Its method doc
  `RIG-METHOD-GUMBALL-VS-OURS.md` and build doc `BROTHERMAN-2D-RIG-V3.md` in
  that folder are the primary rig evidence. Cape Jones' own joint/layer laws
  are in `AGENTS.md` §9 and `cape-jones-rig/2D-RIG-LAYER-ORDER.md`.

### 1.2 Source first: cut the approved art, never redraw it
- [E] "Cut, don't redraw": 15 pieces cut straight out of the approved concept
  (1120×2240, sha-locked in `rig_v3.json`), so rest pose **is** the concept —
  gate-measured mean RGB diff 1.05 (max 1.5), 0.48% of figure pixels off by
  >60 (max 0.6%), coverage 98.98% (min 98.5%) (`BROTHERMAN-2D-RIG-V3.md`,
  `check_rig_v3.py` FLOOR).
- [E] Matte: rembg isnet-anime on the **single figure** only, ghost background
  in arm/torso gaps removed, small holes filled. Full multi-piece sheets are
  never AI-matted (`cape-jones-rig/CLEAN-CUT-NOTES.md`: u2netp on a full sheet
  ghosted/faded pieces; scripted component method for sheets, AI matte only
  per single figure/crop).
- [E] A defect in the source is fixed as a **named, reviewed module with its
  own mask and gate checks** (`mustache_v3.py`, recorded in `rig_v3.json`
  `source_fixes`), never silently repainted.
- [I] Why the boss corrected Duet less: the likeness question is settled before
  rigging starts, because the rig's rest frame is pixel-identical to art he
  already approved. Every V3/V4 dancer rig instead re-litigated likeness
  (new generated source, or a panel crop) at the same time as mechanics.

### 1.3 Measurement: pivots and proportions come off the art
- [E] Joints are measured coordinates in concept pixels, stored in
  `rig_v3.json` (`joints`, `ball_radius`: shoulder 92, elbow 84, hip 108,
  knee 64, ankle 62 on a 1120×2240 canvas), and the gate asserts every piece
  pivots exactly on its measured joint (`check_rig_v3.py`).
- [E] `AGENTS.md` §9: pivots at the real anatomical point (hand bone head at
  the anatomical wrist, not the fist bottom); forearm/shin **inherit** parent
  rotation — setting local rotation to the parent value doubles world rotation
  and folds the limb back.
- [E] Cape Jones joint locks are the same pattern: shoulders (430,445)/(670,445),
  hips (495,760)/(585,760) on the 1100×1500 canvas, corrections in px
  (`cape-jones-rig/JOINT-LOCKED-v4.md`, `ANIMATION-SYSTEM.md`); leg–pelvis
  overlap was tuned 83px → 98px and leg gap 200px → 180px by measurement
  (`cape-jones-rig/LEG-CONNECTION-v8-20261031.md`).
- [E] Range of motion is written per joint (`view34/rig_34.json` `rom_deg`);
  past the range, swap a drawing — never over-bend (Gumball rule,
  `RIG-METHOD-GUMBALL-VS-OURS.md` §1.4/§2.11).

### 1.4 Connections: socket cut + named hidden underlap, no caps
- [E] `AGENTS.md` §9 (boss law, paid for by a rejected cut): **NO joint
  caps/discs/circles ever.** Each joint is cut along the ball's own outline
  (RANSAC + Kasa circle fit on the dark outline, RMS ~1.1px on Cape Jones);
  the ball belongs entirely to the **lower** piece, the upper piece ends in a
  concave socket of the same circle. "If a gap shows, the CUT is wrong — fix
  the cut, never cover it."
- [E] Rig Jones 3 cuts follow the drawing: the art's own ink (L<60) splits the
  figure into cells; each cell goes whole to the piece whose polygon covers
  most of it; ink pixels go to the nearest cell. Polygons only *assign* ink
  cells — they never slice through painted form. Every figure pixel is in
  exactly one piece (asserted in the builder).
- [E] Hidden underlap is **named per joint** in `rig_v3.json` (torso under
  deltoids/fists, tank under belt, neck behind jaw, thigh tops under pelvis,
  inked inner arm edge so a raised arm never shows a raw cut). Colour =
  nearest own non-line pixel, softened; new outer edges get the art's ink.
- [E] 3/4 kit numbers: 4px seam bleed under every piece in front, 4px feather
  where a piece is cut against one behind it (not along ink); near deltoid
  fitted to a circle r≈150px round its pivot so the arm turns on its own
  outline; far deltoid stays with the torso so a lowered arm never pokes a
  shard up (`BROTHERMAN-2D-RIG-V3.md` round 3).
- [E] Shoulder rule: round deltoid rides with the arm; trapezius slope above
  and inboard stays on the torso — no trap tip swinging past the neck. Gate:
  arms-down, neither deltoid rises >12px (today 9px; the old trap tip rose
  100+px).

### 1.5 Layer order is written and gated
- [E] Owner order (`cape-jones-rig/2D-RIG-LAYER-ORDER.md`, enforced by
  `check_layer_order.py` painting collar red / torso green across the whole
  cut): cape back → legs (back leg first, knee ball on the shin) → upper arms
  behind body → pelvis → cape collar BACK layer → torso → belt → forearms +
  hands → neck → head with eye/mouth swaps → effects/grade.
- [E] Only two allowed moves: **arm-front-snap** (forearm crosses chest → whole
  arm chain above torso) and **cowl pass** (arm raised >90° → upper piece only
  after torso/belt; forearm/hand keep normal place).
- [E] Rig Jones 3 draw order is the same family: legs, torso, pelvis/belt over
  tank hem, arms over torso/belt, head last — written in the build doc and
  checked by its gate.

### 1.6 Face: one registered swap set, drawn in the art's ink
- [E] 7 mouths × 3 lid states draw on all three heads; rest mouth is the
  painted grin itself; other shapes drawn in the art's ink after covering the
  grin with his own skin; mustache always on top (drawing masked by mustache
  pixels). "No lips or eyelid pieces pasted on" (`face_v3.py`).
- [E] Swap registration: every swap variant re-centred **in the art** on one
  common canvas (hands 132×144, cuff centre x=66; mouths 105×95), same plane /
  pivot / parent / z — re-centre the art, never move the plane. The old
  overlay design (second hand plane covering the fist = four hands, swaps
  teleporting 0.24 units) is logged INCORRECT in `AGENTS.md` §9.
- [E] Viseme plan of record: 14 visemes front + 3/4, 8 eye/brow strips,
  lip-sync on 2s, snaps on 1s; mouth shapes are edited from the approved
  reference, never regenerated (`cape-jones-rig/MODEL-SHEET-VISEME-PLAN.md`).
- [E] One rig per view: front/3/4/side/back are separate drawing sets; a head
  turn swaps the set, it does not rotate/scaleX one drawing
  (`RIG-METHOD-GUMBALL-VS-OURS.md` §1.1; turnaround rounds r1–r4, commits
  `f0eab58`, `7f2792f`, `82b702b`, `d573edc`).

### 1.7 Deformers and timing
- [E] Deformers are named as ceiling work, not a substitute for cuts:
  squash/stretch + secondary motion (hair, belt, tank) after the socket rig
  passes (`RIG-METHOD-GUMBALL-VS-OURS.md` §3.3). Cape = one deforming piece
  parented to torso only, never lifted by the arm (`AGENTS.md` §9).
- [E] Timing: 24fps timeline, normal on 2s (12 drawings/sec), snaps on 1s,
  holds 6–24 frames; a clip is joint angles per keyframe, not new drawings
  (`cape-jones-rig/ANIMATION-SYSTEM.md`).
- [E] Chowder screen-fixed print is a separate layer clipped to the outfit,
  shading/lines on top unchanged (`GATE-CONCEPT-QUALITY.md` line 4;
  `cape-jones-rig/METHODS-PULLED-20261031.md` item 5).

### 1.8 QA gates, proof, self-correction (the part V3/V4 skipped)
- [E] Every Duet lane builds an **automated gate in round 1** and adds each
  boss-approved level to it the moment he approves it; floors only rise
  (`APPROVED-FLOOR.json` carries his words + time; gate fails if a floor is
  lowered). Cold-open gate grew 15/15 → 25/25 → 37/37 across rounds
  (commits `c6fac4d`, `81c48e9`, `c4781ce`, `72522f8`).
- [E] Gate checks are **numbers measured from the deliverable**: rest-pose
  diff/coverage, wrist gap 0.00px every frame, palms ≥8px apart on the
  steeple, and at **both ends of every joint's range**: loose bits 8px
  (max 10), new holes 23px (max 30), new dark at joints 69px (max 150) on
  the 3/4 kit (`check_rig_v3.py` FLOOR).
- [E] Proof = **whole video for movement** (never frames/contact sheet as a
  substitute), contact/close-up sheets for detail, named by round+frame,
  listed first in the round doc; one documented rebuild command; own-eyes
  check at every beat **before** showing (`AGENTS.md` REUSE-FIRST §3,
  OWN-EYES-BEFORE-DELIVERY, §9 short-test rule).
- [E] Round docs open with the boss's last note verbatim and map each
  complaint to a measured fix; known gaps labelled in the same doc
  ("Not 100 yet, remaining defects named"); percentages only proof-backed
  with the defect list beside them (`docs/DUET-STANDARD.md` §2.5–2.6,
  commit `9a4a923`).
- [E] Search before building, negative results written down; locked material
  read-only; correct only what is broken, never rebuild to fix one thing
  (`AGENTS.md` MISTAKES §1, REUSE-FIRST).
- [I] Self-correction habit, distilled: Duet finds its own defects because the
  gate renders the extremes the boss would otherwise find first (arms-down
  deltoid rise, ROM-end holes, swap teleport). The boss's corrections then
  land as **new gate floors**, so the same defect cannot return. V3/V4 lanes
  named shortfalls in READMEs but built no gate, so the same tabs/notches
  shipped twice and the boss had to be the gate.

---

## 2. Measurements taken in this audit (V3/V4, from rig.json + builders)

Segment lengths in source px (pivot-to-pivot, left side):

| Rig | Source figure | Upper arm | Forearm | F/U | Thigh | Shin | S/T | Shoulder W | Hip W |
|---|---|---|---|---|---|---|---|---|---|
| Velvet V3 | 550×955 panel crop | 132.6 | 100.2 | 0.76 | 158.2 | 178.1 | **1.13** | 160 | 94 |
| Velvet V4 | 1024×1792 generated | 242.6 | 199.9 | 0.82 | 367.1 | 300.0 | 0.82 | 310 | 154 |
| Roxie V3 | 324×605 panel | 81.4 | 64.6 | 0.79 | 115.2 | 107.2 | 0.93 | 100 | 60 |
| Roxie V4 | 324×620 panel, 3× Lanczos upscale | 81.9 | 67.2 | 0.82 | 94.0 | 98.1 | 1.04 | 88 | 44 |
| Sable V3 | 310×600 panel, 2× upscale | 211.0 | 145.6 | 0.69 | 250.1 | 220.3 | 0.88 | 160 | 108 |
| Sable V4 | 2032×1136 generated (figure ≈1030px tall) | 170.5 | 122.6 | 0.72 | 214.1 | 210.5 | 0.98 | 204 | 119 |
| Jerome V3=V4 | 560×950 panel, V4 3× upscale | 172.3 | **76.1** | **0.44** | 157.0 | 158.0 | 1.01 | 210 | 90 |

- [E] Jerome's elbow pivot (y=472) to hand pivot (y=548) is 76px against a
  172px upper arm: the "elbow" sits at the jacket cuff, not the anatomical
  elbow, so forearm rotation bends at the cuff. V4 copied V3 pivots unchanged
  (`rigs/jerome-locked-v4/rig.json` = V3 pivots verbatim).
- [E] No V3/V4 rig folder contains a gate/check script, ROM table, rest-pose
  diff, or APPROVED-FLOOR file (folder listings, this audit). QA in V4 is
  edge-zoom stills at neutral only (Velvet `qa/*_edge.jpg`, Sable
  `qa/parts-on-magenta.png`, Jerome `qa/alpha-qa.json` fringe % = 0.0 —
  alpha only, no joint/extreme metric).
- [E] Proof specs: Velvet V4 576×864 12fps (README admits "for speed");
  Sable V4 760×1180 24fps; Roxie V4 720×1080; **Jerome V4 has no proof video
  at all** — `proof/` holds frame-000.png + 11 frames, no mp4, no README.

---

## 3. Itemized V3/V4 failures vs the Duet standard

### Velvet (`rigs/velvet-locked-v3`, `rigs/velvet-locked-v4`)
1. V3: binary alpha (`fg_alpha`: hard threshold + MinFilter + blur 1.2, no
   despill/unmultiply) on a 550×955 panel crop; parts = hand polygons + joint
   **discs** (`poly_mask(..., discs)`) — discs are the banned cap pattern
   (`AGENTS.md` §9). Shoulder-cap tabs at armpits admitted in its README.
2. V3 proof mixed FK dance with a DANCE 1–4 **pose-cutout cycle** (builder
   docstring) — slideshow history inside a "true rig" claim; README later
   re-labelled pose cutouts "reference only".
3. V4: alpha genuinely improved (magenta chroma key, 1px choke, despill,
   guided feather — builder lines 24–52), but parts are still **capsule/
   ellipse/polygon masks** (`capsule()` radii 66→50 arm, 108→72 thigh) that
   slice painted form instead of following ink cells; torso/arm separation by
   mask subtraction leaves the admitted yellow armpit tab + shoulder notch at
   arms-up (README; visible elbow spike/tab in `proof/frame-054.png`).
4. V4: no mouth/eye chart at all (painted mouth only), no 3/4 set, proof
   rendered below concept resolution (576 wide), no gate, no ROM, no
   rest-diff vs the locked sheet — the new generated source was never
   diff-gated against `concepts/velvet-flow-concept-v1.jpg` likeness.

### Roxie (`rigs/roxie-locked-v3`, `rigs/roxie-locked-v4`)
1. Both versions cut from a **324×620px panel** of a 1344×756 sheet — the
   resolution wall. V4's "3× work space" is Lanczos upscale: soft/blurry ink
   at proof size (`proof/frame-067.png`), exactly the soft-upscale failure.
   Upscaling is not source resolution (contrast Duet cutting a 1120×2240
   concept, §1.2).
2. V4 parts are polygons + `disc_mask` socket discs with nearest-colour
   `extend_fill` flaps — cap/disc pattern again, flaps painted from median
   colour, not named underlap with inked edges. Shoulder strips and elbow
   notch visible in `proof/frame-067.png`; torso print smears across the
   bandeau (screen-fixed layer clipped by colour mask, shading not re-applied
   cleanly).
3. Mouth chart = 4 variants made by **resizing the locked mouth + a drawn
   dark ellipse** (`mouth_variant(..., open_dark=1)`) pasted over a
   gradient-filled head — overlay mouths, not ink-drawn shapes on a common
   registered canvas; no eye/lid set (bangs exception never documented as a
   gate line); no gate/ROM/rest-diff. Cowl pass in the animator is the one
   correct layer-order element.

### Sable (`rigs/sable-locked-v3`, `rigs/sable-locked-v4`) — boss-rejected
1. V3: 310×600 panel at 2× upscale, polygon cuts, same disc/tab family.
2. V4: hi-res source and clean alpha are real gains, but parts are capsules/
   polygons (`capsule(...,50)` thigh, torso polygon, rectangle hand/foot
   polygons); README itself admits elbow notch/spike, knee straight edge,
   waist-side skin triangles from the torso polygon, thigh-top line — all
   visible in `proof/frame-058.png`. Root cause named in its own README:
   cut-from-single-pose parts with no painted socket extensions/under-parts.
3. V4 layer order in the renderer is wrong vs owner order: forearms+hands are
   pasted **before** upper arms and torso (`build_sable_v4.py` render order),
   so forearms slide under the torso they should cross in front of.
4. Mouth chart = generated chart cells cropped, ellipse-feathered, resized to
   50×27 and pasted over the painted mouth (`mouth swaps on beat`) — overlay,
   not registered swap on a mouthless base; teeth read oversized in
   `proof/frame-058.png`. Alt-face swap layer exists but is not wired as a
   registered head swap with the mouth set.

### Jerome (`rigs/jerome-locked-v1/v3/v4`)
1. V1 was a pose-swap slideshow (rejected 22:48, per V3 README) — the history
   the TRUE RIG LAW bans; V3/V4 are FK, but head turn is shift+scaleX of one
   front drawing, not a 3/4 set (§1.6).
2. V3: polygon/rect region cuts on a 560×950 panel, hard alpha; cuff gap/strip
   at extreme arm gesture admitted. V4 softens alpha and adds socket discs
   (`socket_extend` nearest-texture discs) — still discs, still 3× upscale of
   the same small panel, pivots copied from V3 including the cuff-elbow
   measurement error (§2).
3. Mouth chart V4 is **drawn with PIL ellipses/arcs** + transplanted teeth
   resized into them (`mouth_shape()`): flat procedural shapes under the
   concept-quality gate, grill reads tiny/misplaced in `proof/frame-000.png`.
   No proof video, no README, no gate — V4 cannot even be judged in motion.

### Shared root causes (all four)
1. **Cut geometry invented by the lane** (polygons/capsules/discs) instead of
   the art's own ink cells + socket circle. Every tab/strip/notch/spike above
   is a mask edge crossing painted form and then rotating into view.
2. **No underlap design.** Duet names underlap per joint before cutting;
   V3/V4 discover holes at extremes and patch with discs/flaps — the banned
   cover-up.
3. **No gate.** No rest-diff, no ROM-end hole/loose/dark metrics, no layer
   check, no floor file. Neutral-pose edge zooms cannot catch extreme-pose
   failures, so the boss caught them.
4. **Source resolution faked by upscale** (Roxie/Jerome 3×, Sable V3 2×) or
   likeness re-generated without a diff/landmark gate (Velvet/Sable V4).
5. **Face as overlay** (resized/ellipse mouths pasted on painted mouths)
   instead of a registered swap set on a prepared base.
6. **Proof below the floor**: small/soft renders, contact-sheet habits,
   missing video (Jerome V4), shortfalls in README footnotes instead of
   PARTIAL-first headlines with the fix already moving.

---

## 4. What "work like Duet" means for the rebuild lanes
Order of operations, every character, no step skipped:
boss words verbatim in the lane doc → search/reuse note → locked source
sha-recorded → measured joints/ball radii/ROM written before cutting →
ink-cell socket cut + named underlap → registered face/hand swap sets →
gate script (rest-diff + ROM ends + layer order + alpha) → short test video
own-eyes at extremes → full proof video → defects named + floors raised →
coordinator lands. Exact pass numbers: `RIG-STANDARD-V5.md`.
