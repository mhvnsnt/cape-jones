# Seated 3Q — standing straight only (owner positioning)

Owner 2026-12-25 23:17 CST: stand him up straight, show just standing
straight so owner can position legs/pivots standing. No other pose.

- Rig: seated 3Q rig-34 V6 baked anchor FK, t=1.0 standing straight neutral.
- Clean: `proof/baked-seated-3q-rig/standing-straight-neutral.jpg` (+ .png alpha)
- Joint anchors overlay (red crosses, no burned labels):
  `proof/baked-seated-3q-rig/joint-anchors-standing-straight-marked.jpg`
- Coordinates: `proof/baked-seated-3q-rig/standing-straight-joint-anchors.json`
  canvas 1400×1600 px. Standing anchors: neck (700,202), shoulderL (548,238),
  shoulderR (852,258), elbowL (522.5,426.9), elbowR (847.7,456.7),
  wristL (553.3,580.6), wristR (847.7,661.1), waist (678,492),
  hipL (542,542), hipR (706,566), kneeL (554.3,777.5), kneeR (732.1,829.2),
  cape_collar (700,210).
- Alpha-mask contact audit standing: 0.0px all 18 connections.
- Honest defects unchanged: chair-bent thigh art rotated straight, pelvis
  briefs visible, cape ends at knees standing, knee balls prominent,
  ankle rigid in shin_boot. Standing NOT owner-approved — verdict/positioning
  owner's.

— Muse Cape (seated stand straight show lane)

## Owner right-leg positioning 2026-12-25 23:19–23:22 CST
- Right leg (right side) hip over 15px outward right standing: hipR
  (706,566) -> (721,566); kneeR (732.1,829.2) -> (747.1,829.2). Knee ball +
  shin inherit thighR transform, knee pivot stays connected to shin.
- Shin straightened: shinR stand rel rot 40deg -> 30deg, net vs seated
  thighR -30 + shinR 30 = 0, right diagonal removed.
- Right hip/thighR layer ON TOP of pelvis layer (DEFS layer order rebaked
  in manifest; seated render reflects same layer order).
- Joints rebaked in manifest `standing_right_leg_owner_20261225`; seated
  baked anchors unchanged. Alpha-mask contact audit standing 0.0px all 18
  connections. Standing NOT owner-approved — verdict owed.

— Muse Cape (standing right leg lane)

## Owner standing legs shift 2026-12-25 23:30 CST
- Left leg down 25px standing: hipL (542,542) -> (542,567); kneeL
  (554.3,777.5) -> (554.3,802.5).
- Right leg left 15px and down 25px standing: hipR (721,566) -> (706,591)
  (net x shift 0 vs pre-23:19); kneeR (747.1,829.2) -> (732.1,854.2).
- Whole legs shift: knee balls + shins inherit thigh transforms, knee
  pivots stay connected to shins; thighR layer on top of pelvis kept;
  seated baked anchors unchanged (shifts scale with stand s, seated t=0
  exact). Joints rebaked in manifest `standing_legs_shift_owner_20261225`.
- Alpha-mask contact audit standing 0.0px all 18 connections. Gate: all
  PASS except pre-existing seated-render-vs-approved-v6 (max 255,
  frac>8 0.000114) from owner-ordered thighR-over-pelvis layer change in
  prior lane; seated render unchanged by this lane. Standing NOT
  owner-approved — verdict owed.

— Muse Cape (standing legs shift lane)

## Owner standing right leg left 25 more 2026-12-25 23:38 CST
- Right thigh + shin moved left 25 more px standing: hipR (706,591) ->
  (681,591); kneeR (732.1,854.2) -> (707.1,854.2).
- Whole right leg shifts: kneeR ball + shinR inherit thighR transform,
  knee pivot stays connected to shin; thighR layer on top of pelvis kept;
  seated baked anchors unchanged (shift scales with stand s, seated t=0
  exact). Joints rebaked in manifest
  `standing_right_leg_left25_owner_20261225`.
- Alpha-mask contact audit standing 0.0px all 18 connections. Standing
  NOT owner-approved — verdict owed.

— Muse Cape (standing right leg left25 lane)
