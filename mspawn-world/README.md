# Cape Jones: the first M Spawn world

The living room and the parking lot, built as **one space** with the M Spawn method
(`.mspawn/MSPAWN.md`): the repo is the game, one small file per object, behavior in scripts.
First mechanic: the **LED remote** changes the light.

> "The world is a dim orange streetlight, he fixes the light, it's better. Not saved — better."
> (docs/CANON-MASTER-SHOW.md)

## Play it

```bash
# from the repo root
python3 -m http.server 8000
# 3D:  http://localhost:8000/mspawn-world/
# 2D:  http://localhost:8000/mspawn-world/?view=2d   (the 2D rig on 2D plates)
```

- **WASD / arrows**: walk. **Space or E**: press the remote. **V**: switch 3D and 2D.
- HUD is one dot: the remote's current color. No on-screen text.

## What's in the world

| Piece | Where it comes from |
|---|---|
| Living room | `stages/cape-house/living-room.glb`, loaded as-is (SCENE-CANON colors untouched). Its front is open, so you walk straight out to the lot. |
| Cape Jones | His own rig and mesh: `3d-assets/cape-jones-rig/cape_jones_rigged_w5r_idle_armsdown.blend`, exported by `tools/export_cape_jones_glb.py` to `assets/cape-jones.glb` (3.3 MB). His own clips: `idle_heroic_breathe`, `led_press_R`. |
| Parking lot | Asphalt, curb, stoop, painted bays, two parked cars (canon sofa blue and chair coral), dumpster, fence, dark town silhouettes. One row each in `objects/`. |
| Streetlight | `objects/streetlight.yaml`. Starts dim sodium orange. |

## The remote (first mechanic)

- He stops, plays his own `led_press_R`, and the light changes on the thumb-down (`click_at_s`).
- **In the room**: the LED strips, the violet room fill and the rim light step through
  `room_cycle` (canon violet `#731AE5` -> red -> green -> blue -> yellow -> magenta -> cyan -> broken-streetlight purple).
- **In the lot**: the streetlight goes from sodium orange to **broken-streetlight purple `#A448A4`**
  ("ah, that's better", SHOW-BIBLE §8), then on through the canon colors.
- The LED on the remote in his hand shows the color he just set. Lights fade, they don't snap.
- All colors live in `world.yaml` -> `colors`. `tools/check_world.mjs` fails if the canon violet or the broken-streetlight purple ever change.

## Files (the M Spawn shape)

```
world.yaml                 shared settings: seed, spawn, zones, colors, remote cycles, object list
objects/*.yaml             one row per object (kind, body, shape/material or model, script)
scripts/sim.js             global rules: tick(ctx), light state, the remote_click event
scripts/input.js           onInput(ctx, input)
scripts/objects/*.js       per-object update(ctx, dt): cape_jones, room_leds, streetlight, night_sky
engine/runtime.js          loads the rows, builds the scene, runs scripts (browser and headless)
engine/cameras.js          3D follow camera + set shots; 2D side-on cutaway (room left, lot right)
vendor/                    three.js r162 (MIT), js-yaml (MIT): no install needed to play
tools/capture.mjs          renders the world in its own engine to PNG + MP4 (headless WebGL)
tools/check_world.mjs      still-works check (wired into .mspawn/still_works.txt)
tools/export_cape_jones_glb.py   his .blend -> game GLB (opens the .blend read-only, never saves it)
proof/                     stills and videos from the capture tool
```

## The 2D view (rebuilt Dec 15, 2026 after Marq rejected round 1)

Round 1's 2D view was the 3D model in a side camera. Marq rejected it: 2D shots come only from
his **2D rig** and **2D art**. The 2D view is now its own engine with no three.js in it:

| Piece | Where it comes from |
|---|---|
| Cape Jones | `cape-jones-rig/sliced/` + `cape-jones-rig/cut-limbs-v7c/`, joint-locked-v6 positions, knee-feet FootIn pieces |
| Walk | his owner-corrected coming-forward walk keys (contact / passing / contact) |
| Living room | `cape-jones-rig/canonical-main-room-10-angles-20261101/canonical-main-room-approved-2d-20261101.png` (approved Nov 1) |
| Parking lot | `production/2d-parking-lot/purple-lot-layered-v2/composite-sodium.png` and `composite-purple.png` |
| Remote | `production/2d-parking-lot/v2/rig-parts/remote_small.png` |

- Code: `engine/rig2d.js` (the rig, in his layer order), `engine/world2d.js` (zones, light, walking, remote).
- Layer order: `docs/2D-RIG-LAYER-ORDER.md`. The cape collar is behind the torso.
- Gate: `node mspawn-world/tools/check_2d.mjs` fails the build if anything 3D gets into the 2D path or the collar covers the torso.
- Proof: `proof/2d-rig/` (video, stills, draw log). The old `proof/cape-jones-world-2d-gag.mp4`, `07-2d-room.png`, `08-2d-lot-fixed.png` are the **rejected** round-1 2D and are kept only as history.

Re-render: `node mspawn-world/tools/capture2d.mjs --take gag` (needs `@napi-rs/canvas`, in `tools/package.json`).

## The 3D, round 2 (Dec 18, 2026, after Marq rejected round 1)

Round 1 bent only at the elbows, the cape was flat pieces and he moved like a stiff figure. Round 2:

| Piece | How |
|---|---|
| Model | Marq's Tripo 3D Cape Jones (`CapeJones_Body` in `3d-assets/cape-jones-rig/cape_jones_rigged_w5r_clean.blend`), on the fixed full rig, 52 deform joints. Export: `tools/export_cape_jones_full.py` -> `assets/cape-jones-full.glb`. |
| Motion | Real CMU mocap retargeted with the repo's `cj_retarget.py` (`tools/retarget_cmu_clips.py`): walk 02_01, idle 140_06, right-arm reach 13_14 as the remote press layer (clavicle, upper arm, forearm, hand). Press is held at 60% of the reach so it lands at chest height, not a salute. |
| Cape | His own Tripo cape cut out as its own mesh, driven by a cloth sheet (verlet 28x15, pinned at the collar, collision capsules from his body). `engine/cloth.js`. |
| Gate | `tools/check_3d.mjs`: fails on elbow-only arms, H arms, a stiff or detached cape, a press hand above the head or not forward of the shoulder; self-tests prove each failure is caught. |
| Proof | `proof/3d-rig-cloth/` (close-up video + 8 stills). |

## The lot light takes over (show grade + color key, Dec 18)

Marq: the purple streetlight has to hue-shift and relight the whole area and him, "not just a slight tint on the background".
This uses his own system, not a new look:

- **Grade library:** `production/pipeline/grades.py` (the show's ffmpeg grades, incl. `purple-streetlight`, "Defective LED streetlight ... Tints suit (intentional)").
  `tools/grades_to_json.py` turns it into `assets/grades.json` (32 grades); the gate fails if that copy drifts from grades.py.
- **Levels:** `cape-jones-rig/LIGHTING-LEVELS-0-5.md` Level 1 (grade) and Level 2 (shadows, outer rim, color bleed, color key bleed, color keying). Rim/bleed rules from `COMPOSITING-LIGHTING-SPEC.md`: rim takes the environment color, the cape stays black.
- **3D:** `engine/grade.js` renders the scene to a float buffer, then grades the whole frame (ACES, his mixer, saturation, contrast/brightness, curves). Each light maps to a grade in `world.yaml` -> `grade` (sodium = `bulb-orange`, fixed streetlight = `purple-streetlight`); the grade fades with the light and blends room/lot by where he stands (`grade_door`). A rim in the light's color sits on his edges.
- **2D:** the same grade over the whole 2D frame, plus a color key on his 2D figure (multiply by the light, so the black cape stays black) and the lot's night density. Strengths: `grade_strength_2d`, `color_key_2d`, `density_2d` (the room stays light so the approved plate reads).
- **Gate:** `tools/check_grade.mjs` (3D and 2D): under sodium 75%+ of lit pixels warm, after the fix 75%+ cool with a big mean color shift, and his chest flips from warm to cool. Self-tests: grade off and key off must fail.
- **Proof:** `proof/grade-takeover/` (3D and 2D gag videos, before/after stills).

## The approved floor (Marq's standing rule, Dec 18)

> "make a gate on, when I approve, make a gate that never regresses in the repo of the work, and push it to main, so we do not drop beneath the standard ever."

- `APPROVED-FLOOR.json` locks the exact gate lines (thresholds) of check_3d, check_grade and check_2d, and the list of gates in `.mspawn/still_works.txt`.
- `tools/check_floor.mjs` fails if any locked line is changed or removed, or a gate is dropped. Self-test: a loosened cloth threshold is caught.
- To raise the bar: tighten a gate and update `APPROVED-FLOOR.json` in the same commit, with his words as a new level. Never loosen.

Run all gates from the repo root: `bash .mspawn/scripts/still_works.sh`.

## Re-render the proof

```bash
cd mspawn-world/tools && npm install && cd ../..          # gl, pngjs, jpeg-js
xvfb-run -a node mspawn-world/tools/capture.mjs --take gag  --view 3d
xvfb-run -a node mspawn-world/tools/capture.mjs --take room --view 3d
node mspawn-world/tools/capture2d.mjs --take gag                 # 2D rig view
xvfb-run -a node mspawn-world/tools/capture_closeup.mjs --out /tmp/closeup   # 3D close-up (rig + cloth)
# add --grade off to the 3D captures to see the ungraded frame
```

## Honest status (Dec 14, 2026, round 1; Marq rejected the 3D motion and cape and the 2D view the same day)

**Solid (seen in the renders)**
- Room + lot are one space; he walks from the living room out under the streetlight.
- Remote mechanic in 3D and 2D: room colors step; lot goes sodium orange -> broken-streetlight purple.
- His own idle and press clips play on his own rig; remote sits in his right hand.

**Needs a check on your machine**
- The browser page (`index.html`). The capture tool runs the same engine headless, but no
  browser could be opened in the build sandbox, so keys, resize and the HUD dot are untested.
- Headless capture swaps three's skinning shader for a WebGL 1 version (`tools/webgl1_skinning.mjs`);
  browsers use the normal WebGL 2 path.

**Will need work**
- Walking is first-pass code on his leg and arm bones (his rig has no walk clip yet). A real walk clip should replace it.
- The cape is three bones that billow as a fairly stiff sheet. The cloth/Wiggle lane's cape chain would look better.
- Export drops the body's shape keys (most likely the elbow/jaw/neck correctives), so those don't run in game.
- His source .blend has 2,834 fingertip vertices with no bone weights (they spike when the arms move).
  The export fills them from the nearest weighted vertex; the .blend itself is unchanged.
- (Round 1, rejected) 2D was the 3D world in a side view. Replaced on Dec 15, see "The 2D view".
- No voice: the "ah, that's better" line is left for your own recording.
