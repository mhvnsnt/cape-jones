# Bake audit — every joint, seated 3Q rig-34 V6 (2026-12-25)

Owner: shins not baked to knees, arm joint/elbow missed — list exactly what
was missed, fix all. Pivots must be exactly where connected, measured visual.

## What was missed (honest list)

Previous "all joints baked" audit measured **piece-pivot offsets** parent→child
and reported 0.0px — tautological: it proved offsets were preserved, not that
pieces stayed connected. Piece pivots are NOT anatomical joints:

- shinL pivot (347,945) vs kneeL ball centre (417,932): **71px off** — shin
  rotated about its top-centre, swung off the knee ball (visible gap standing).
- shinR pivot (523,985) vs kneeR centre (597,997): **75px off** — same.
- elbowCapL/R centres were in graph, but forearmL pivot (511,610) /
  forearmR pivot (779,680) are not the elbow centres (496,611)/(806,641):
  forearms rotated about wrong points, detached from elbow balls standing.
- handL/handR pivots are hand centres, not wrists: hands swung off forearms.
- upperArmL/R pivots are top-centres, not shoulder sockets.
- thighL/R pivots are top-centres, not hip sockets on pelvis.
- pelvis pivot is pelvis centre, not waist; neck/head pivots not neck joint.
- cape was absent from the joint graph entirely; torso root unanchored.
- breathing preset used free per-piece offsets, not joint FK.
- ankle is rigid inside shin_boot piece (no separate ankle piece) — stated,
  not a separate lock. FLA symbol registration is at piece pivots, not joint
  anchors (Animate open still owed).

## Fix — baked anatomical joint anchors

Measured on approved seated V6 pose at visual connection points (ball/socket/
wrist/waist centres), seated world px on 1400×1600 canvas, baked in manifest
`joint_anchors_baked_seated_world`:

neck (700,392) · shoulderL (548,428) · shoulderR (852,448) ·
elbowL (496.5,611.5) · elbowR (806.5,641.5) · wristL (566,752) ·
wristR (662,786) · waist (678,682) · hipL (542,732) · hipR (706,756) ·
kneeL (417,932) · kneeR (597,997) · cape_collar (700,400)

Every segment now rotates **about its joint anchor**; children inherit the
parent transform (anchor coincidence exact). Elbow/knee balls ride their
parent segment centred on the anchor. Cape anchored at collar to torso.
Seated t=0 render unchanged (max diff 1, resample only).

## Audit that actually checks connection

Alpha-mask contact distance between every connected piece pair, seated and
standing: **0.0px (overlap/touch) for all 18 connections** — neck-torso,
head-neck, shoulderL/R, elbow ball-upper L/R, elbow-forearm L/R, wristL/R,
waist-pelvis, hipL/R, knee ball-thigh L/R, knee-shin L/R, cape collar-torso.
See `proof/baked-seated-3q-rig/all-joints-bake-audit.json`.

Proof: `joint-anchors-seated-marked.jpg` (anchors on approved pose),
`all-joints-closeups-seated-stand.jpg` (every joint seated|stand, order:
neck, shoulderL, shoulderR, elbowL, elbowR, wristL, wristR, waist, hipL,
hipR, kneeL, kneeR, cape_collar), stand-straight + sit-to-stand re-rendered
from anchor FK.

Honest defects unchanged: chair-bent thigh art rotated straight standing,
pelvis briefs visible, cape ends at knees standing, knee balls prominent.
Gate PASS ≠ owner approval; verdict owed.

— Muse Cape (bake audit all joints lane)
