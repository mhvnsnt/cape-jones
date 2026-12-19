# APPROVED RIG STANDARD — audit (2026-12-19)

PARTIAL: audit + rebuild plan only. No rig rebuilt in this lane, no proof
presented. Boss verdict 2026-12-19 05:15 CST: Velvet V5 (this chat's
Blender mesh rig) DISAPPROVED — does not pass gate, not approved. Same
for Jerome and Brotherman rigs from this lane. The other Muse agent's
rigs in mhvnsnt/cape-jones main are better, gate-passed, approved; build
to that level. Evidence below from main @ a61cca1 (2026-12-19).

## The approved rigs found in repo

1. **BROTHERMAN Rig Jones 3** — owner accepted 2026-12-18 11:23 CT
   ("push that as the next Rig Jones version of him, the accepted one").
   `production/2d-parking-lot/brotherman-v3/` — BROTHERMAN-2D-RIG-V3.md,
   APPROVED-FLOOR.json (floor only rises; gate fails if lowered), CI gate.
   Registry: docs/APPROVAL-REGISTRY.md. RJ1/RJ2 superseded, never graft.
2. **Golden dancers Velvet/Roxie/Sable** — c407201 (Velvet) + a61cca1
   (Roxie+Sable, all-three dance proof), gate PASS each.
   `production/cold-open-pensive-window/rigs-golden/{velvet,roxie,sable,dance}/`
   Method stated: "Duet Rig Jones 3 method, defect-empty gate before showing."
3. **Dancers loop Rig Jones V2** — boss "perfect" 2026-12-18 21:58,
   f75b306. Approved direction floor for dancers.
4. **Cape Jones clean built rig** — approved, Duet's rig, build on top;
   square-crop rebuilds banned (registry).
5. **docs/RIG-STANDARD.md + tools/rig** (1da9153): Gumball-level standard,
   cut_sheet/rig_gate, clean-alpha + square-crop detector, 86 pieces PASS.

## What level they hit (measured, from their gate files)

- **Cut, don't redraw:** parts cut from approved art; rest pose IS the
  concept. Brotherman rest mean diff 1.05, floor ≤1.5, px-off ≤0.6%,
  coverage ≥98.5%. Golden: source sheet sha256-locked in spec + gate.
- **Whole-component extraction:** border-connected flood-key, shaped
  alpha, fringe decontamination, native scale, tight bbox+offset, NO
  crop boxes/square windows. Gate: 0 opaque border px across 28–33
  parts; fringe 0.00–0.15%.
- **Measured pivots:** joint dots/crosses on the art measured (circle
  fit / centroid), inpainted out; gate pivots==marks max err
  0.00–1.41px. Segment lengths pivot-to-pivot, ROM written.
- **Socket cut, no caps:** joint ball belongs to lower piece, upper
  keeps socket; deltoid rides with arm, trap stays torso. Gate: "no cap
  pieces". Named hidden underlaps, own nearest colour + ink rim.
- **Rig-as-data spec:** parents (pelvis root > torso > neck/head/hair,
  arm/leg chains), written z-order, layer-pair gate (back_hair5 <
  head60 < front70, head last), swaps registered on pivots.
- **Swap sets complete:** 16–17 body pieces + 6 hands + 6 mouth visemes
  (+4 eye swaps Sable; Brotherman 7 mouths, 3 lids, hand/head swaps).
  Face drawn in art's ink on prepared base, never pasted rectangles.
- **Motion:** FK local rotations + aim() 2-bone IK, planted heels,
  hand targets; full-canvas premultiplied bicubic affine layers, alpha
  composite in z-order. Dance 72 poses (6s, 24fps on twos) gate-checked
  connected + in frame, heels grounded (sole y == ground y).
- **Screen-fixed print:** Unmoving Plaid pattern in screen space masked
  to outfit only, gate-counted pattern px inside outfit mask.
- **Character-specific gates:** Roxie bangs cover eye line at bounce
  extremes (0.88–0.89), necklace pendulum swing; Sable straps peg
  no-shear (sv ratio 1.000, anchor resid ≤2.1px); Brotherman mustache
  hair floors, swap offset 0, 3/4 kit ROM holes ≤30px.
- **Approval registry gate:** every version APPROVED / NOT APPROVED /
  SUPERSEDED with date + owner words; silence is not approval; nothing
  not-approved used as build base or shown as canon.

## Current lane vs approved (why V5 failed boss gate)

- Velvet V5: Blender weighted-mesh deform, not cut parts. Own gate
  passed on holes/loose counts, but own-eyes defects remained (neck
  tabs, yellow speck, bust shading wedges) — gate measured the wrong
  things vs golden defect-empty gate. No sha-locked owner sheet, no
  measured joint dots, no swap hand set, mesh stretch/webbing risk
  golden parts don't have. DISAPPROVED 05:15 CST — do not present again,
  do not use as build base.
- Jerome V5: gate FAIL honestly (holes, socket slit, cuff tabs);
  earlier fake-pass allowance caught. No approved Jerome rig exists yet:
  registry says corrected locked sheet (cross+grill) owed for owner
  approval BEFORE any Jerome rig/scene build. V1 purple/J superseded.
- Brotherman: this lane built none to RJ3 level; RJ3 is the approved
  base — use it, raise floor only, never graft RJ1/RJ2 or redraw.

## Rebuild plan to exact approved level

1. Velvet/Roxie/Sable: adopt golden rigs as base (already gate PASS);
   verify against boss locks (likeness, print, heights), raise floors
   in APPROVED-FLOOR style, no mesh-deform rebuild. Scene work uses
   golden parts + dance.py choreography.
2. Jerome: first corrected locked sheet (wicks, leopard open jacket no
   shirt, tattoos, diamond grill, metallic gold chain, black/gold
   cross, no J) → boss approval → golden method: owner sheet with
   joint marks, whole-component extraction, 16+ body pieces, 6 hands,
   6+ mouths w/ grill, socket cuts, named underlaps, rig-as-data spec,
   gate.py defect-empty (sha, counts, no caps, pivots==marks, alpha,
   fringe, ROM, 72-pose connected), proof only after PASS.
3. Brotherman: RJ3 base only; any new view/swap cut from approved
   concept, floor file raised, CI gate green.
4. Every rig: registry entry NOT APPROVED until boss words; gate
   before showing; proof video itself; land main via browser UI.
5. Ban list: weighted-mesh body deform for final 2D rigs, square
   crops, caps/discs, pasted mouth rectangles, fake gate allowances,
   presenting below-gate proofs with shortfall notes as substitute.
