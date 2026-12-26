# Lock bake seated/standing 3Q rig-34 V6 — Dec 25

Owner 2026-12-25 23:53 CST: "lock that in and bake everything that needs to
bake so nothing drifts when he stands up and so it doesn't regress."
Locked base main `94def025` (standing right thigh+shin left 25).

Baked in manifest `baked.bake_all_lock`
(`master/baked-seated-3q-rig/baked-seated-3q-rig.json`): 19 pieces sha256 +
source/render scale + seated placement/rot/flip + pivot fraction/px/world,
layer order back->front (thighR on top of pelvis), canvas 1400x1600, joint
anchors seated + standing world px, segment FK parent/joint/stand rotation,
standing leg shifts (thighL 0,+25; thighR -25,+25), root rise -190, cape warp,
breathing/idle preset (48f@24fps, toggleable, params baked, OFF exact seated),
mask-contact audits seated+stand, FLA registration + timeline placement.

Standing anchors: hipL (542,567), hipR (681,591), kneeL (554.3,802.5),
kneeR (707.1,854.2), waist (678,492), neck (700,202).
Alpha-mask contact 0.0px all 18 connections seated and standing.

FLA `master/baked-seated-3q-rig/cape-jones-baked-seated-3q.fla` XFL 40 entries:
19 symbols registration at baked pivot, timeline 19 layers top-first,
instance matrix render scale/flip/seated rotation at pivot world.
Animate open verification owed, not claimed.

Runtime free only: pose angles from baked anchors, breathing toggle, timing,
cape lag within baked warp. Any baked change = new version, never edit lock.

Gate: `gate_baked_seated_3q_rig.py` incl. bake-all-lock checks. Seated diff
vs approved V6 confined to owner-ordered thighR-over-pelvis overlap
(343px, bbox x737-776 y763-797); everywhere else exact.
Gate PASS != final approval — verdict owed on locked proof.
Honest defects unchanged: chair-bent thigh art rotated straight standing,
pelvis briefs visible, cape ends at knees standing, knee balls prominent,
ankle rigid in shin_boot piece.

Proof: proof/baked-seated-3q-rig/seated-baked-on-grey.jpg,
standing-straight-neutral.jpg, sit-to-stand-straight.mp4,
breathing-idle-toggle-on.mp4, joint-anchors-standing-straight-marked.jpg.

— Muse Cape (lock bake seated standing lane)
