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
3. `scripts/cj_reskin.py` — refit all 49 joints onto the mesh (Tripo's skeleton sat about 10 cm above and behind the arms) using western-heart's refit landmarks (`data/wh_fit_landmarks.json`), then skin it geometrically.
4. `scripts/cj_step2_face.py` — the face: eye patches copied to `CapeJones_Eyes` with blink shape keys (`blink_L`, `blink_R`), the cowl repainted under them, a mouth slit cut on the upper-lip line, a `Jaw` bone (child of Head, negative X opens), and a mouth cavity, upper and lower teeth and a tongue skinned to Head/Jaw.
5. `scripts/cj_bvhdump.py` + `scripts/cj_retarget2.py` — real motion capture from this repo's CMU BVH files (`3d-assets/animation/mocap-cmu`) retargeted onto the full skeleton: idle, walk, run, wave, talk_gesture, react_laugh. Yaw and hip-line alignment, clavicles follow 30% of the arm swing (CMU clavicle channels are flat), relaxed finger curl, hips scaled by leg length, loops made in place with the speed stored, feet kept on the ground.
6. `scripts/cj_cloth.py` — the cape is real cloth: an 11×9 particle grid on the cape surface pinned to Spine2 at the collar, Verlet integration with stretch, shear and bend constraints, gravity, the clip's real travel speed, body-capsule collision (thighs, shins, arms) and collision with 4,000 points of his actual posed back and legs (3.5 cm margin, moved without adding speed), baked per clip into 88 `cape_*` bones that skin the cape mesh.
7. `scripts/cj_reskin2.py` (run before the shoulder and cloth steps, so the cloth collides with the final skin) — re-skin v2, made after the gate caught tearing: cuts the places where Tripo fused the inner arm to the waist and fingers together, soft skeleton-distance candidates, 25 rounds of edge smoothing, and the face rides the Head only.
7b. `scripts/cj_rhythm.py` (after reskin2) — shoulder rhythm: when an upper arm goes above shoulder height, 35% of that lift moves into the collarbone and the upper arm counter-rotates so the arm points exactly where the mocap had it (a real shrug; hands rise a little).
7c. `scripts/cj_helpers.py` (after rhythm, before cloth) — `LeftShoulderHelper` / `RightShoulderHelper` deform bones at each shoulder joint that follow the upper arm at half rotation, baked into every clip. Skin within 22 cm of the joint gives up to 85% of its Arm, Shoulder and half its Spine2 weight to the helper, smoothed, so the joint bends in two half steps instead of one crease. `scripts/cj_shoulder_measure.py` measures the squash (see Gate).
8. `scripts/cj_export.py` + `scripts/cj_glb_extras.py` — talk and laugh jaw flaps, the lips closed at rest, feet put on the ground per clip, textures at 2048 colour / 1024 normal and ORM, exported to `cape-jones-tripo-rigged.glb` with each clip's speed, frames and mocap source in its extras (also in `cape-jones-tripo-rigged.clips.json`).
9. `gate/gate_tripo_rig.py` — the standard this model can't drop below (see Gate).
10. `scripts/cj_proof.py` — stills and video rendered from the exported GLB itself (`proof/`).

Run each step with a Python that has the `bpy` module (Blender 5.x): `python scripts/<step>.py <in> <out>`. `blend/cape-jones-tripo-rigged.blend` is the finished, editable file.

## The rigged model

`cape-jones-tripo-rigged.glb` (9 MB). Public link for Savi, the world build and any engine:
https://raw.githubusercontent.com/mhvnsnt/cape-jones/main/3d-assets/cape-jones-tripo/cape-jones-tripo-rigged.glb

- Meshes: CapeJones_Body (64k verts, his own textures), CapeJones_Cape, CapeJones_Eyes, CapeJones_MouthCavity, CapeJones_TeethUpper, CapeJones_TeethLower, CapeJones_Tongue.
- 140 bones: full humanoid with clavicles, shoulder helpers and fingers, Jaw, 88 cape cloth bones.
- Clips (30 fps, looping, in place): idle, walk (1.2 m/s), run (2.7 m/s), wave, talk_gesture, react_laugh.
- Blinks: morph targets blink_L / blink_R on CapeJones_Eyes. Mouth: Jaw bone, rotate about local X, negative opens.

## Gate

`gate/gate_tripo_rig.py <model.glb> <result.json>` loads the GLB and fails if any of these drop below `gate/thresholds.json`: the required skeleton bones, at least 40 cape bones, all six clips, clavicle / upper arm / spine / hips rotation in every moving clip (no elbow-only motion), cape hem movement on walk and run (no frozen cape), jaw movement in talk, blinks closing at least 70%, the mouth cavity on the jaw, his colour texture at 1024 px or more, body edges tearing open (over 2.5x and 1.2 cm), his upper back poking through the cape, and shoulder/chest squash on high arm raises (skin within 16 cm of each shoulder joint, on frames where that upper arm points more than 30 degrees above horizontal: at most 3.5% of triangles collapsing below half size and at most 10% area lost). Numbers only go up. Latest result: `reports/gate-result.json` (PASS, Dec 18). Proof the gate bites: `reports/gate-negative-old-skin.json` (the first skin: tearing plus back through the cape) and `reports/gate-negative-old-cloth.json` (the cape before body collision) both FAIL. `reports/gate-negative-before-shoulder-fix.json` (the model before the shoulder helpers: wave loses 15% and laugh 13% of shoulder skin) FAILs too.

Shoulder squash, Dec 18: the shoulder helpers plus collarbone lift halved the skin lost on high arm raises (wave 15% to 8%, laugh 13% to 7%; `reports/shoulder-before.json`, `reports/shoulder-after.json`, `proof/shoulder_cmp.png` top row before, bottom after). Gap left: some ink-line smearing across the chest on the highest raises; next step is pose-driven corrective shapes, and the shoulder floor drops as that lands.

Credit: The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.
