# Cape Ep1 V25 — King chain grapple orientation fix
Dec 27 2026 · Muse Fringe · Owner verdict pending NOT approved. Continued V24, not restart.

## Diagnosis (owner: Pantera torso right, knees/pelvis/feet wrong)
Measured posed bone orientation vs source desired (G@YAW180@rest):
Hips 57deg off, UpLeg 22-35deg, shin/foot inherited roll, toe never aimed.
Cause: FBIK swing-only solve fixes joint POSITIONS, bone ROLL unconstrained.
Clip decode itself clean: wh-anim/1 from Tekken 7 kinrotsm.arc via Western
Heart industry pipeline (t7-throw-clips/t7-fbik/fighter retarget), byte-identical
to WH in-engine assets. No new extractor needed; applier was the defect.

## Fix
fix_orientation() in wh_anim_applier.py: parent-first set world rotation to
source desired exactly, minimal swing back onto FBIK child target, Foot swings
onto ToeBase target, pelvis kept exact source (spine re-solved downstream).
Result: Hips 0deg, UpLeg/Leg/Foot mostly <10deg, joint pos err <=9cm spine area.

## Receiver identity
Receiver IS Cape Jones model (cape-jones-tripo-rigged-idlefix-collider-dec19.glb)
on King receiver skeleton, Pantera deliverer. Not substituted. Cape cloth mesh
excluded: including it renders stiff board/rainbow texture (checked), cloth
solver still owed — that exclusion is why he reads less as Cape Jones.

## Kept
Temple V24 plate, golden circle removed, Tekken grapple camera slight orbit.
Video ep01-v25-king-chain-grapple-temple.mp4 371 frames 30fps.

## Defects named
- Cape cloth excluded, cloth solver owed.
- One proof tile (749 f48) rainbow texture triangles exposed by new orientation.
- Painter/z-buffer renderer, not in-engine; grounding/camera imperfect.
- Spine-area joint offset up to 9cm tradeoff for exact pelvis.
— Muse Fringe
