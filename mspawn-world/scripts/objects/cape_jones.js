// Cape Jones: walks, stands, presses the remote. Round 2 (Dec 18).
// Every joint comes from real motion capture retargeted onto his full rig
// (tools/retarget_cmu_clips.py): idle and walk play through the mixer and cross-fade,
// and the remote press is a right-arm layer (clavicle, upper arm, forearm, hand) over them.
// Nothing here hand-rotates a bone. His cape is cloth (engine/cloth.js).
// Round 1's script (procedural walk, 3-bone cape) is kept as cape_jones_round1.js; not used.
import { makeCape } from '../../engine/cloth.js';

let THREE;

export function init(ctx) {
  THREE = ctx.THREE;
  const { self, world } = ctx, s = self.state, sp = world.cfg.spawn, row = self.row;
  s.pos = new THREE.Vector3(sp.x, 0, sp.z);
  s.facing = sp.facing_deg * Math.PI / 180;
  s.walk = 0; s.press = -1; s.clicked = false;
  const meta = self.cloth.clips;
  const C = (k) => self.clips[row.clips[k]];
  self.mixer = new THREE.AnimationMixer(self.gltf.scene);
  self.idleA = self.mixer.clipAction(C('idle')).play();
  self.walkA = self.mixer.clipAction(C('walk')).play();
  self.walkA.setEffectiveWeight(0);
  // press: keep only the right-arm tracks, so legs, hips and spine stay on idle/walk
  const pm = meta[row.clips.press], keep = new Set(pm.layer_bones);
  const press = C('press').clone();
  press.tracks = press.tracks.filter((t) => keep.has(t.name.split('.')[0]));
  self.pressA = self.mixer.clipAction(press);
  self.pressA.setLoop(THREE.LoopOnce); self.pressA.clampWhenFinished = true;
  self.pressA.play(); self.pressA.paused = true; self.pressA.setEffectiveWeight(0);
  // the arm rises along the real reach, holds while the thumb lands, then plays back down. The reach is
  // blended at 60% over idle so the hand ends out in front at chest height (the full take goes on up
  // to head height, which read as a salute; check_3d now fails a press whose hand rises above the head)
  self.clickAt = (pm.click_frame - 1) / pm.fps;
  self.pressHold = 0.35; self.pressPeak = 0.6; // blend share of the mocap reach at its peak: arm out in front at chest height, not over the head
  self.pressLen = 2 * self.clickAt + self.pressHold;
  self.walkSpeed = meta[row.clips.walk].speed_rig_units_per_s;          // m/s at his native 0.925 m
  self.walkRate = Math.max(0.8, Math.min(1.6, world.cfg.walk.speed / self.walkSpeed));
  self.button = null;
  self.gltf.scene.traverse((o) => { if (o.isMesh && o.material?.name === 'LED_ButtonMat') self.button = o; });
  if (self.button) self.button.material = self.button.material.clone();
  self.node.position.set(s.pos.x, 0, s.pos.z); self.node.rotation.y = s.facing;
  self.mixer.update(0);
  self.node.updateMatrixWorld(true);
  self.cape = makeCape(THREE, self.gltf.scene, self.cloth);
  world.scene.add(self.cape.mesh);
  self.cape.reset();
  for (let i = 0; i < 60; i++) self.cape.step(1 / 60);              // let it settle before the first frame

  // Color key on him (Lighting Level 2, cape-jones-rig/COMPOSITING-LIGHTING-SPEC.md): an outer rim and
  // light wrap in the color of the light he's under, on his silhouette edge only, added on top of his
  // own lit color (never repaints the base). The whole-frame grade (engine/grade.js) is Level 1.
  self.rim = { color: { value: new THREE.Color(0, 0, 0) }, power: { value: 4.5 } };
  const keyed = new Set();
  const addRim = (m) => {
    if (!m || keyed.has(m)) return; keyed.add(m);
    m.onBeforeCompile = (sh) => {
      sh.uniforms.rimColor = self.rim.color; sh.uniforms.rimPower = self.rim.power;
      sh.fragmentShader = 'uniform vec3 rimColor; uniform float rimPower;\n' + sh.fragmentShader.replace('#include <opaque_fragment>',
        'float rimF = pow(1.0 - clamp(abs(dot(normalize(normal), normalize(vViewPosition))), 0.0, 1.0), rimPower);\n' +
        'outgoingLight += rimColor * rimF;\n#include <opaque_fragment>');
    };
    m.needsUpdate = true;
  };
  self.gltf.scene.traverse((o) => { if (o.isMesh) addRim(o.material); });
  addRim(self.cape.mesh.material);
}

export function update(ctx, dt) {
  const { self, world } = ctx, s = self.state, inp = world.state.input, cfg = world.cfg;

  // Remote press: he stops, raises the remote, and the light changes when his thumb lands.
  if (inp.press && s.press < 0) { s.press = 0; s.clicked = false; }
  inp.press = false;
  let pw = 0;
  if (s.press >= 0) {
    s.press += dt;
    pw = Math.min(1, s.press / 0.25) * Math.min(1, Math.max(0, (self.pressLen - s.press) / 0.35));
    pw *= self.pressPeak;
    if (!s.clicked && s.press >= self.clickAt) { s.clicked = true; world.emit('remote_click', { zone: world.zoneOf(s.pos) }); }
    if (s.press >= self.pressLen) s.press = -1;
  }

  // Walk: speed comes from the walk clip itself, so his feet don't slide.
  const mx = s.press >= 0 ? 0 : inp.move.x, mz = s.press >= 0 ? 0 : inp.move.z;
  const want = Math.min(1, Math.hypot(mx, mz));
  s.walk += (want - s.walk) * Math.min(1, dt * 5);
  if (want > 0.05) {
    let d = Math.atan2(mx, mz) - s.facing; d = Math.atan2(Math.sin(d), Math.cos(d));
    s.facing += d * Math.min(1, dt * cfg.walk.turn);
  }
  const v = self.walkSpeed * self.walkRate * s.walk;
  s.pos.x += Math.sin(s.facing) * v * dt;
  s.pos.z += Math.cos(s.facing) * v * dt;
  world.collide(s.pos, self.row.radius);
  self.node.position.set(s.pos.x, 0, s.pos.z);
  self.node.rotation.y = s.facing;

  self.walkA.timeScale = self.walkRate;
  self.idleA.setEffectiveWeight(1 - s.walk);
  self.walkA.setEffectiveWeight(s.walk);
  const tp = self.clickAt, ps = Math.max(0, s.press);
  self.pressA.time = ps < tp ? ps : ps < tp + self.pressHold ? tp : Math.max(0, 2 * tp + self.pressHold - ps);
  self.pressA.setEffectiveWeight(pw / Math.max(1e-3, 1 - pw));
  self.mixer.update(dt);
  self.node.updateMatrixWorld(true);
  self.cape.step(dt);
  { const sh = world.state.show, m = world.state.zoneMix ?? (world.zoneOf(s.pos) === 'lot' ? 1 : 0), r = cfg.rim;
    self.rim.color.value.copy(sh.room).multiplyScalar((1 - m) * r.room).add(sh.lot.clone().multiplyScalar(m * r.lot)); }

  if (self.button) self.button.material.emissive.copy(world.state.show.remote);
}
