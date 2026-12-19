# RIG STANDARD V5 — corrected measurement spec (rebuild lanes must pass)

Boss order 2026-12-18 23:57 CST, from `DUET-METHOD-AUDIT.md` beside this file.
Applies to Velvet / Roxie / Sable / Jerome rebuilds and every Cape Jones 2D rig
after them. A rig that fails any **FAIL** line is PARTIAL in its headline, is
not shown as done, and the fix starts in the same motion. Numbers marked
[Duet] are measured floors from the accepted Rig Jones 3 gate
(`production/2d-parking-lot/brotherman-v3/check_rig_v3.py`, commit `f833a92`);
numbers marked [V5] are this standard's corrected tolerances, set so the V3/V4
defects (tabs, strips, notches, soft upscale, mouth overlays) cannot pass.

Units: **H** = figure height crown→heel at rest, native source px.
**Wj** = limb width at joint j, native source px. Proof metrics are measured
on the proof render at its delivered size; state the size beside every number.

---

## 1. Source (before any cut)
- Locked concept identified by path + sha256 in `rig.json`; locked art is
  read-only input. Source fixes are named modules with masks, recorded in
  `rig.json` `source_fixes` [Duet].
- Native figure height **H ≥ 1500px** [V5]. Panel crops below that (Roxie
  620px, Jerome 950px) FAIL — get/generate a full-figure source at size and
  likeness-gate it (below) instead of upscaling. Upscale >1.25× never counts
  toward H; supersampling is for anti-aliasing only and must be declared.
- Ink line width at source ≥3px on limbs/face [V5] (below that, cuts cannot
  follow ink and proof ink reads fuzzy at 720 wide).
- New generated rig source (Velvet/Sable route): likeness gate vs locked sheet
  before cutting — face/hair/outfit landmark checklist from
  `GATE-CONCEPT-QUALITY.md` lines 1–4 signed line by line, plus side-by-side
  proof still landed in `qa/`. No checklist = source not approved, do not cut.
- Matte: single figure only (AI matte allowed per figure/crop, never a full
  multi-piece sheet — `cape-jones-rig/CLEAN-CUT-NOTES.md`); ghost background
  in limb/torso gaps removed; holes filled; matte kept in `work/`/`source/`.

## 2. Measurement sheet (written before cutting, in `rig.json`)
- Every joint as concept-px coordinates: neck, shoulder/elbow/wrist L+R,
  waist/pelvis, hip/knee/ankle L+R, mouth centre, head centre. Pivots are
  anatomical (wrist at hand base, elbow at the bend crease — not cuff/hem).
- Ball radius per joint recorded [Duet pattern: shoulder/elbow/hip/knee/ankle].
- Segment sanity [V5]: forearm/upper-arm 0.70–0.95; shin/thigh 0.80–1.10;
  elbow at 52–60% of shoulder→wrist; knee at 46–56% of hip→ankle.
  Outside = re-measure against the art and document the concept's own
  proportion, or FAIL. (Jerome V3/V4 forearm/upper 0.44 and Velvet V3
  shin/thigh 1.13 fail this line.)
- Left/right segment lengths within 2% unless the locked concept is
  deliberately asymmetric and the asymmetry is written down [V5].
- ROM table per joint in degrees (`rom_deg`) [Duet]: the range the cut is
  designed and gated for. Past ROM = swap drawing, never over-bend.
- Heights locked across the cast: Roxie tallest, Velvet mid, Sable shortest
  (`GATE-CONCEPT-QUALITY.md` line 7); record each H and the cast scale factors.

## 3. Cut geometry — socket + underlap, no caps
- **No caps/discs/circles/tabs, ever** [boss law, `AGENTS.md` §9]. A disc in
  the builder (V3 `discs=`, V4 `disc_mask`/`socket_extend`) is an automatic
  FAIL. If a gap shows, the cut is wrong; fix the cut.
- Cuts follow the art: ink-bounded cells assigned whole to pieces [Duet], or
  a cut line traced on the crease/ink contour. Hand polygons/capsules may
  only *assign* regions; a mask edge must never slice painted form where it
  can rotate into view. Straight mask edges across skin/cloth FAIL.
- Socket rule [Duet]: joint ball belongs wholly to the lower piece; upper
  piece ends in a concave socket of the same circle (fit on the ball outline,
  RMS ≤2px at source [V5, Duet measured ~1.1px]). Pivot = ball centre within
  10% of ball radius [V5].
- Shoulder rule [Duet]: deltoid ball rides with the arm; trapezius slope stays
  on torso. Arms-down gate: deltoid tip rise ≤12px at H≈2240 scale, i.e.
  ≤0.55% of H [Duet floor, normalised].
- Named underlap per joint in `rig.json` [Duet]: what is painted under what
  (torso under deltoid, thigh top under pelvis, neck behind jaw, inner-arm
  ink edge…). Underlap extent beyond the pivot, under the parent piece, in
  every ROM direction: **≥ max(0.8% of H, 18% of Wj)** [V5]. Underlap colour =
  nearest own non-ink pixel, softened; exposed new outer edges get the art's
  ink line at concept weight. Median-colour flaps FAIL.
- Seam bleed 4px under every front piece; feather ≤4px at source where a
  piece is cut against one behind it, never along ink [Duet 3/4 kit].
- Every figure pixel in exactly one piece at rest, asserted in the builder
  (underlap pixels are the named exception, listed per joint) [Duet].
- One solid component per piece; loose crumbs >200px at source FAIL unless
  named (hair strands, jewellery) [V5, from Duet "one solid shape" gate].

## 4. Clean alpha tolerances
- Edge transition 1–2px at proof size; no hard binary stair, no wide soft
  halo [V5]. Feather/choke values written in the builder.
- Fringe: <0.5% of edge pixels (alpha 10–245) may carry background hue
  dominance (key colour channel exceeding the other two by >25) after
  despill/unmultiply [V5]. Report the % per part in `qa/alpha-qa.json`
  (Jerome V4 format) — for **every** part, not a sample.
- No rectangular/box edges, no baked background inside a cutout
  [boss clean-alpha law]. QA stills required: parts on magenta, parts on
  navy, parts on light background, edge zooms at hair/hand/heel/shoulder —
  at neutral **and** at one extreme pose per limb [V5].

## 5. Layer order (owner order, gated)
Back→front [owner, `cape-jones-rig/2D-RIG-LAYER-ORDER.md`]:
hair-back / cape-back → far leg (thigh→shin→foot) → near leg → upper arms
(behind torso) → pelvis → torso (+ screen-fixed print, shading/lines on top)
→ forearms → hands → neck → head → mouth/eye swaps → hair-front/bangs →
pendant/props → effects/grade.
- Only moves allowed: arm-front-snap (forearm crosses chest → whole chain
  above torso) and cowl pass (arm >90° → upper piece only above torso).
  Forearms/hands pasted before torso (Sable V4) FAIL.
- Far/near leg and arm sides named in `rig.json`; back leg drawn first.
- Gate paints two adjacent layers red/green across extreme poses and fails on
  any wrong-order pixel inside the front piece [Duet layer gate pattern].

## 6. Face, mouth, hands — registered swaps, no overlays
- Mouth chart ≥7 shapes: rest, smile, grin, AH, EH/EE, OH, OO (+ MBP/FV for
  speaking roles; Jerome grill variants count only if grill is in, per lock).
  Eye/lid set 3 states where eyes are visible; bangs-hidden eyes documented
  as a gate exception, mouth chart still required (Velvet V4 FAILs today).
- All variants on **one common canvas**, re-centred in the art on shared
  landmarks (mouth centre / cuff centre), same plane/pivot/parent/z; swap
  must be invisible — 0px plane movement [Duet/`AGENTS.md` §9].
- Base head is prepared mouthless (own-skin fill) before swaps draw; pasting
  a mouth over the painted mouth FAILs. Shapes drawn/transplanted in the
  art's ink and paint — PIL ellipse/arc mouths and resized-mouth variants
  FAIL (Jerome/Roxie V4 pattern). Teeth width 80–95% of mouth width [V5].
- One hand plane per side; hand variants (relaxed/point/open/fist) registered
  on the wrist pivot, thumbs medial, fingers at far end [boss hand law].
- Head turn = view set swap (front/3/4/profile kits), never shift+scaleX of
  the front head beyond ±8° tilt [V5]. Each view kit gated over its ROM.

## 7. Deformers and print
- Deformers (hair sway, torso bend, cape, squash) are mesh warps parented to
  the torso/head chain; a deformer may not move a joint pivot >2px at proof
  size or change limb length >3% [V5]. Whole-part skew as "hair lag" must
  still pass the pivot test.
- Outfit print = screen-fixed layer clipped to outfit mask, shading/lines
  re-applied on top unchanged [concept gate line 4]. Print must not stretch,
  smear across seams, or cover harness/ink. Jerome chain = metallic gold,
  distinct from jacket leopard; cross black + gold outline, no J.

## 8. Extreme-pose gate (the gate V3/V4 never built)
A `check_rig.py` in the rig folder, run before any proof is shown, result in
the README. Minimum checks [Duet floors, normalised to source px]:
- Rest pose vs source concept: mean abs diff ≤1.5, pixels off (>60) ≤0.6%,
  coverage ≥98.5% [Duet]. For generated sources, vs the approved rig source,
  plus the §1 likeness checklist.
- Every joint bent to **both ROM ends**, plus dance extremes (arms-up ≥150°
  shoulder raise or ROM max, elbow flex, hip sway, knee bend, head tilt):
  loose bits ≤10px, new see-through holes ≤30px, new dark wedge growth
  ≤150px, measured at H≈2240 and scaled by (H/2240)² for other sizes [Duet].
- Silhouette spike test [V5]: no protrusion >6px at 720-wide proof beyond the
  smooth limb contour at any joint (tabs/spikes), no visible straight cut
  edge >8px at proof size (notches/strips). Own-eyes frame check backs this.
- Pivot audit every proof frame: wrist gap 0px, hands attached and moving
  with forearm, one hand per arm, feet planted with contact shadow on holds.
- Layer-order paint test (§5) and alpha fringe report (§4) included.
- `APPROVED-FLOOR.json` in the rig folder: boss approvals with words + time;
  gate fails if any floor is lowered [Duet]. Floors only rise.

## 9. Proof requirements
- Whole **video** for movement (never contact sheet/stills as substitute):
  ≥6s, 24fps timeline (on 2s normal, snaps on 1s, holds 6–24f), proof render
  ≥720px wide [V5] (Velvet V4 576 FAILs), neutral → concept poses → extremes
  → neutral, mouth swaps on beat where charted.
- Close-up sheets for detail: face/mouth set, each joint at ROM ends,
  alpha edges (§4), rest-vs-concept side by side. Named by round+frame.
- Frame-vs-concept checklist (`GATE-CONCEPT-QUALITY.md` lines 1–8) signed
  line by line in the README by the builder's own eyes before showing.
- One documented rebuild command; builder + gate + rig.json + parts + proof
  land together. Shortfalls in the README **headline** as PARTIAL with the
  fix route named — never footnotes [boss no-footnote law].
- Percentages only with proof video + named remaining defects beside them.

## 10. Process (Duet order, every lane)
Boss words verbatim in lane doc → search/reuse note (negative results too) →
source locked + measured (§1–2) → socket cut + underlap (§3) → swaps (§6) →
gate (§8) → short test video own-eyes at extremes → full proof (§9) →
defects named, floors raised → coordinator lands same session. Correct only
what is broken; never rebuild a working rig to fix one thing; never touch
pivots/parenting that are not the broken thing [`AGENTS.md` MISTAKES §1].
