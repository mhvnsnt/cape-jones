# Cape Jones — Marq's Tripo 3D model, rigged for the show, the M Spawn world and Spawn

Owner direction (Marq, Dec 18, 2026, verbatim in `spawn/DEVLOG.md`): use the Cape Jones model he made with Tripo 3D as the higher-quality base, rigged and set up well, with a mouth, mouth cavity and blinks, so the Spawn game (Savi) and the M Spawn world match its quality.

## Where the model was found

Searched (Dec 18, 2026):
- `mhvnsnt/cape-jones`: every branch (167), every `.glb/.gltf/.fbx/.vrm/.blend/.zip` path. Only the **sitting** Tripo model is here (`3d-assets/tripo-sitting-model/`, pose reference only, per its README).
- `mhvnsnt/western-heart` (Cape Jones = Cyborg X there): **found** `game/assets/models/cape-jones.glb`, the Tripo main attire pulled with tripo-pull on 2026-10-16 (`roster/cyborg-x/ATTIRE-SLOTS.md`: "Tripo 3D model = DEFAULT attire"). Also its Nov 6 refit `roster/cyborg-x/attires/attire1/model-rigged-refit.glb` (same mesh, 50 joints).
- Marq's mail (Tripo) and GitHub code search across his repos (TRIPPEDD, physics-playground-pwa): no other standing Cape Jones Tripo file.

`source/cape-jones-tripo.glb` is a byte-identical copy of the western-heart file: 991,082 verts, one mesh, 3 PBR textures (colour, ORM, normal), Tripo's 49-joint humanoid skeleton (Mixamo-standard names: Hips, Spine–Spine2, Neck, Head, Left/RightShoulder (clavicles), Arm, ForeArm, Hand, fingers, UpLeg, Leg, Foot, ToeBase), T-pose, 1.75 m, faces +Y.

## Process (how it's made)

1. `scripts/unpack.mjs` — decode meshopt so Blender's Python module can read it.
2. `scripts/cj_step1.py` — decimate for real-time, weld seams, find the cape by texture colour + neighbour smoothing + connectivity, split it into its own mesh (`split_sheet.png`: cape in red).
3. Cloth cape, face (blink, mouth cavity, mouth shapes) and full-body motion: in progress, see `spawn/DEVLOG.md`.
