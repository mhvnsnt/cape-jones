# Cape Jones 2D rig: layer order (read this before drawing any 2D shot)

Marq has given this order many times (to Muse and every other agent). It is written
here so no agent asks him again. Every 2D shot uses the **2D rig** in
`cape-jones-rig/` (clean-sliced pieces) on **2D background plates**. Never a 3D
model, 3D render or 3D camera forced into a side view.

## The order, back to front

| # | Layer | Notes |
|---|-------|-------|
| 1 | Cape_Back_Main | The cape body. Always the bottom layer. |
| 2 | Leg_Back (upper, lower, knee cap) | |
| 3 | Leg_Front (upper, lower, knee cap) | |
| 4 | Arm uppers (back, front) | |
| 5 | Pelvis | Legs are always under the pelvis. |
| 6 | **Cape_Collar** | **Behind the torso.** The collar/shoulder piece never covers the chest. |
| 7 | Torso_Chest | Sits over the collar. |
| 8 | Belt_Overlay | |
| 9 | Arm lowers + elbow caps | |
| 10 | Chest pass, then cowl pass | Cowl pass redraws the **upper arm only**, and only when the arm is raised past the shoulder (more than 90 degrees). A whole-arm cowl pass is banned. |
| 11 | Neck | |
| 12 | Head_Front, then face pass | Head is always on top. |

## Where this comes from in the repo

- `cape-jones-rig/CAPE-LAYER-CORRECTION-20261031.md` (Mars v2 correction): collar goes
  **under** the torso. The older `cape-jones-rig/CAPE-JONES-RIG.md` listed the collar on
  top; that is superseded.
- `cape-jones-rig/locked-default-rig.json` (joint-locked-v6, approved 2026-10-31):
  joint positions for shoulders, hips, head, neck, torso, pelvis, belt, collar, cape.
- `cape-jones-rig/coming-forward-walk-kneefeet-fix-20261031/` (`snap_figure`,
  `kneefeet_figure.py`): the full draw order above, the upper-arm-only cowl pass, and the
  knee-feet rule (thigh turned in and knees not crossed: use the mirrored FootIn lower
  leg pieces in `cape-jones-rig/dance-kneefeet-fix-correction-20261031/pieces/`).
- `cape-jones-rig/cut-limbs-v7c/`: limb pieces and their ball-joint centres.

## Enforced by a check

`mspawn-world/tools/check_2d.mjs` (also in `.mspawn/still_works.txt`) fails a build when:

- any 2D frame loads an image from the 3D side (`3d-assets/`, `.glb`, `.gltf`, `.blend`,
  `.fbx`, the 3D engine files) or the 2D page path imports three.js;
- the collar is drawn after the torso, the cape body is not the bottom layer, legs come
  after the pelvis, or an upper arm sits over the collar outside the cowl pass;
- a pixel test finds the collar showing over the torso (it also runs a self-test that
  deliberately puts the collar on top and must be caught).

The M Spawn world's 2D view (`mspawn-world/engine/rig2d.js`) draws in exactly this order.
The Purple Lot clean-rig renderer (`production/2d-parking-lot/clean-rig-cut/`) should be
checked against this page too.
