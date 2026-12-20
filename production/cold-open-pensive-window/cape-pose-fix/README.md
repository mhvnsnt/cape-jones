# Cape Jones default/idle/walk pose fix (boss 2026-12-19 16:19 CST)

PARTIAL: proof + build patch done; Purple Lot full 480f re-render with
fixed idle not yet run (hours at ~35s/frame); Pensive Window sitting
steeple unchanged (boss-ordered exact pose, not default/idle).

Root cause: Purple Lot build used pre-fix `idle` action. Dec18 fix
(DEVLOG 20:39 CST) created `idle_default_r6` + `walk_default_r6`
(arms at sides, palm to thigh, wrist 90->2.3deg, reciprocal swing,
no shoulder crumple) in cape-jones-tripo-rigged-round6.glb, campy
walk saved exact for comedy only — but Purple Lot never wired it in.

Measured elbow bend (mean/max deg): idle 28.7/32.0 -> idle_default_r6
18.0/19.6; walk 31.5/71.4 -> walk_default_r6 21.5/33.9; campy walk
31.6/71.3 (comedy only, never default).

Gate (permanent): default/idle/walk clips must be *_default_r6 or
better; elbow mean <=22deg idle, <=25 walk; arms at sides palm-to-
thigh; no squashed/crumpled torso; campy/curved-arm clips only when
boss orders a comedy beat. Own-eyes default/idle/walk before showing.

Patched: cape-jones-purple-lot/production/3d-purple-lot/build_purple_lot_3d.py
imports idle_default_r6 from round6 GLB if blend lacks it.

## Relaxed shoulder girdle (boss 2026-12-19 16:47 CST)
PARTIAL: proof done; Purple Lot re-render + build wiring of delta owed.
Industry fix: clavicle/shoulder-girdle neutral depression 8deg +
upper-arm abduction compensation 8deg (hand x restored -0.37, shoulder
joint drops 0.033 local units ~3.3cm), trap slope down from neck,
deltoid hangs below clavicle line, armpit web opens. Variants tested
own-eyes dep6/8/10/14; dep10+ droops pecs, dep8 chosen. Broad armpit
weight-smoothing REJECTED own-eyes (3684 verts melted pecs) — not used;
true armpit volume needs narrow corrective shape key, owed.
Gate: shoulders below ear/trap line, neck visible, no shrug, hands
palm-to-thigh, own-eyes idle+walk. Proof relaxed/cape-relaxed-idle-walk-proof.mp4
48f 24fps 400x520 sha256 8b5372a2... Spec relaxed/relaxed-spec.json,
builder relaxed/make_proof.py.

## Armpit crush fix (boss 2026-12-19 17:33 CST)
PARTIAL: proof done; wiring into Purple Lot build + re-render owed;
boss verdict owed.
Cause: Left/RightShoulderHelper (deltoid/pec volume, ~3.6k dominant
verts) child of clavicle with no UpperArm follow — arm rotates ~82deg
down from T-pose, helper volume stays horizontal, shelf crushes over
armpit ("invisible bowling balls"). Prior relax delta was not
keyframed, render evaluation reverted it (base/relax hashes identical).
Fix, no invented geometry/weights: helper Copy-Rotation from UpperArm
influence 0.49 (deltoid-helper driver, ~40deg of 82deg), clavicle
depression 4deg, arm abduction +6deg, baked into duplicate actions
from recorded matrices. Idle arm 10.2deg from down, hand x -0.383,
shoulder y -1.287. Own-eyes idle+walk: deltoid hangs into upper arm,
armpit crease open, pec shelf reduced, arm gap from torso.
Proof armpit/cape-armpit-fix-proof.mp4 48f 24fps 400x520.
Spec armpit/armpit-spec.json, builder armpit/make_proof.py.
Gate: helper follow ~0.49, no horizontal deltoid shelf, armpit crease
visible, own-eyes idle+walk before showing.

## Torso-crush fix (boss 2026-12-19 19:35 CST, armpit fix NOT approved)
PARTIAL: proof done, boss verdict owed; Purple Lot wiring/re-render owed.
Cause measured vs source rest: pec-front verts 52% Shoulder-owned,
lat/armpit 69% Shoulder+Helper, Spine2 ~0 in lat — clavicle/helper
rotation dragged ribcage/pec shelf (front depth z1.16 0.225->0.150,
upper width 0.27->0.34, hollow armpit, deltoid horizontal shelf);
prior +6deg abduction pushed arms outward. Source itself has huge
pecs/narrow waist (rest waist halfwidth 0.166) — kept, not invented away.
Automatic industry fix (torso-crush/make_proof.py, blend saved):
1) weight transfer 8457 torso/lat/pec verts Shoulder/Helper/Arm ->
Spine1/Spine2 smooth mask 85% (chest-rigid); 2) deltoid helper
Copy-Rotation 0.49->0.80; 3) baked pose delta arm adduction 8deg +
chest extension 6/3.6deg; 4) PSD corrective shape key
PSD_torso_armpit_armsdown (20035 verts, max 0.028 world delta,
inverse-skinning solved: pec front restore/lat fill/deltoid tuck),
driven by LeftArm-vs-Spine2 rotation difference (rest 1.612 ->
idle 3.178 rad, PSD ~0.95 idle/walk). Idle arm 4.8deg from down
(was 10.2), hand x -0.319 (was -0.383).
Proof torso-crush/cape-torso-crush-fix-proof.mp4 48f 24fps 400x520
sha256 a032d7e5... Own-eyes: arms in, deltoids vertical, chest
fuller, armpit hollow reduced; pec shelf/narrow waist = source.
Gate: torso verts chest-owned not clavicle-owned, helper follow
0.80, PSD driver on, arm <=7deg from down idle, own-eyes idle+walk
+ source compare before showing. Never abduction-push default arms.
