# Savi round: swap in Marq's Tripo Cape Jones model (Dec 18, 2026)

Sent to Savi on the Cape Jones Spawn game (private, slug `cape-jones`). Marq's words behind it are in `DEVLOG.md` (Dec 18, 10:04 AM CT).

---

Replace the blocky Cape Jones figure with this model. It is Marq's own Cape Jones, made in Tripo 3D and rigged for real-time:

**Model (GLB, 9 MB, public link):**
https://raw.githubusercontent.com/mhvnsnt/cape-jones/main/3d-assets/cape-jones-tripo/cape-jones-tripo-rigged.glb

What is in the file:
- Meshes: `CapeJones_Body` (his own Tripo textures: colour, normal, ORM), `CapeJones_Cape`, `CapeJones_Eyes`, `CapeJones_MouthCavity`, `CapeJones_TeethUpper`, `CapeJones_TeethLower`, `CapeJones_Tongue`.
- One skeleton, 140 bones: a full humanoid (Hips, Spine, Spine1, Spine2, Neck, Head, Left/Right Shoulder, Arm, ForeArm, Hand, all fingers, UpLeg, Leg, Foot, ToeBase), Left/Right ShoulderHelper bones (keyed in every clip, they keep the shoulders from squashing when the arms go up), a `Jaw` bone, and 88 `cape_*` bones that carry the cloth.
- Six animation clips, all in place and looping: `idle`, `walk`, `run`, `wave`, `talk_gesture`, `react_laugh`. They are real motion capture, so the shoulders, spine and hips move, not just the elbows. The cape's cloth motion is baked into each clip, pinned at the collar.
- Blinks: morph targets `blink_L` and `blink_R` on `CapeJones_Eyes` (0 open, 1 shut).
- Mouth: rotate the `Jaw` bone about its local X axis by a negative angle to open (about -6° half open, -12° wide). The talk and laugh clips already move it. The mouth has a dark cavity, teeth and a tongue inside.
- Walk and run speed for moving him across the ground is in each clip's extras as `cj_speed_mps` (walk about 1.2 m/s, run about 2.7 m/s), with the frame count and mocap source; the same facts are in `cape-jones-tripo-rigged.clips.json` beside the model.

How to use it (three.js):
```js
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
const gltf = await new GLTFLoader().loadAsync(MODEL_URL);
const cj = gltf.scene; scene.add(cj);
cj.traverse(o => { if (o.isMesh) { o.castShadow = true; o.frustumCulled = false; } });
const mixer = new THREE.AnimationMixer(cj);
const clip = n => mixer.clipAction(THREE.AnimationClip.findByName(gltf.animations, n));
let current = clip('idle'); current.play();
function play(name) { const next = clip(name); if (next !== current) { next.reset().fadeIn(0.25).play(); current.fadeOut(0.25); current = next; } }
// blink every few seconds
const eyes = cj.getObjectByName('CapeJones_Eyes');
const iL = eyes.morphTargetDictionary.blink_L, iR = eyes.morphTargetDictionary.blink_R;
let nextBlink = 2, t = 0;
function update(dt) {
  mixer.update(dt); t += dt;
  const ph = t - nextBlink; const v = ph < 0 ? 0 : ph < 0.08 ? ph / 0.08 : ph < 0.2 ? 1 - (ph - 0.08) / 0.12 : 0;
  eyes.morphTargetInfluences[iL] = eyes.morphTargetInfluences[iR] = v;
  if (ph > 0.2) nextBlink = t + 2 + Math.random() * 3;
}
```
Use `walk` / `run` while the joystick moves him (move the model at `cj_speed_mps` times the stick amount), `idle` when he stops, `talk_gesture` when he speaks ("ah, that's better."), `wave` and `react_laugh` for reactions. Keep his own textures; do not repaint or recolour him. Under the LED remote light, only the rim light and glows change colour, as before.

If you can do the mouth and blink in your own way, that's fine, as long as it looks at least this good.

Keep it smooth. No caption, label or debug text on screen during play. Keep the game private. When it runs, show me pictures from your test, and commit the game's code to GitHub so it can be copied into `spawn/game/` in this repo.

CMU motion credit (put it in the game's credits, not on the play screen): The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.
