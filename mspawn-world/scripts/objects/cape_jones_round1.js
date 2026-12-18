// Cape Jones: walks, stands, presses the remote.
// His own clips do the acting (idle_heroic_breathe, led_press_R from his .blend).
// Walking is layered on his bones here, because his rig has no walk clip yet.
// The cape is "the most competent character": it billows whether or not there is wind.

let THREE;
const qa = () => new THREE.Quaternion();

function rotWorld(bone, axis, angle, tmp) {
  if (!bone) return;
  bone.parent.getWorldQuaternion(tmp.pq);
  bone.getWorldQuaternion(tmp.wq);
  tmp.q.setFromAxisAngle(axis, angle);
  tmp.wq.premultiply(tmp.q);
  bone.quaternion.copy(tmp.pq.invert().multiply(tmp.wq));
  bone.updateMatrixWorld(true);
}

const B0 = (B) => [B.thighL, B.thighR, B.shinL, B.shinR, B.armL, B.armR, ...B.cape].filter(Boolean);

export function init(ctx) {
  THREE = ctx.THREE;
  const { self, world } = ctx, s = self.state, sp = world.cfg.spawn;
  s.pos = new THREE.Vector3(sp.x, 0, sp.z);
  s.facing = sp.facing_deg * Math.PI / 180;
  s.walk = 0; s.phase = 0; s.press = -1; s.clicked = false;
  self.mixer = new THREE.AnimationMixer(self.gltf.scene);
  self.idle = self.mixer.clipAction(self.clips[self.row.clips.idle]).play();
  self.pressA = self.mixer.clipAction(self.clips[self.row.clips.press]);
  self.pressA.setLoop(THREE.LoopOnce); self.pressA.clampWhenFinished = true;
  self.pressA.play(); self.pressA.paused = true; self.pressA.setEffectiveWeight(0);
  self.pressLen = self.clips[self.row.clips.press].duration;
  self.tmp = { pq: qa(), wq: qa(), q: qa(), axis: new THREE.Vector3() };
  const n = self.nodes;
  self.bones = {
    thighL: n.thigh_L, thighR: n.thigh_R, shinL: n.shin_L, shinR: n.shin_R,
    armL: n.upperarm_L, armR: n.upperarm_R, cape: ['cape_1', 'cape_2', 'cape_3'].map((k) => n[k]).filter(Boolean),
  };
  // three's mixer only writes a bone when its keyed value changes, and the cape bones
  // aren't keyed at all, so each bone touched below gets back its clip pose from the
  // last frame before the clips run; the walk and cape then always start from the clip.
  self.rest = [];
  for (const b of [B0(self.bones)].flat()) self.rest.push([b, b.quaternion.clone()]);
  self.button = n.LED_Button?.isMesh ? n.LED_Button : null;
  if (!self.button) self.gltf.scene.traverse((o) => { if (o.isMesh && o.material?.name === 'LED_ButtonMat') self.button = o; });
  if (self.button) self.button.material = self.button.material.clone();
}

export function update(ctx, dt) {
  const { self, world } = ctx, s = self.state, inp = world.state.input, cfg = world.cfg;

  // Remote press: he stops, presses, the light changes on the thumb-down.
  if (inp.press && s.press < 0) { s.press = 0; s.clicked = false; }
  inp.press = false;
  let pw = 0;
  if (s.press >= 0) {
    s.press += dt;
    pw = Math.min(1, s.press / 0.12) * Math.min(1, Math.max(0, (self.pressLen - s.press) / 0.2));
    if (!s.clicked && s.press >= cfg.remote.click_at_s) { s.clicked = true; world.emit('remote_click', { zone: world.zoneOf(s.pos) }); }
    if (s.press >= self.pressLen) s.press = -1;
  }

  // Walk.
  const mx = s.press >= 0 ? 0 : inp.move.x, mz = s.press >= 0 ? 0 : inp.move.z;
  const want = Math.min(1, Math.hypot(mx, mz));
  s.walk += (want - s.walk) * Math.min(1, dt * 6);
  if (want > 0.05) {
    const target = Math.atan2(mx, mz);
    let d = target - s.facing; d = Math.atan2(Math.sin(d), Math.cos(d));
    s.facing += d * Math.min(1, dt * cfg.walk.turn);
  }
  const v = cfg.walk.speed * s.walk;
  s.pos.x += Math.sin(s.facing) * v * dt;
  s.pos.z += Math.cos(s.facing) * v * dt;
  world.collide(s.pos, self.row.radius);
  if (world.view === '2d') s.pos.x = cfg.spawn.x;   // 2D: he lives on one lane, left and right only
  s.phase += dt * v * 4.6;

  const root = self.node;
  root.position.set(s.pos.x, Math.abs(Math.sin(s.phase)) * 0.012 * s.walk, s.pos.z);
  root.rotation.y = s.facing;

  for (const [b, q] of self.rest) b.quaternion.copy(q);
  // His own clips first...
  self.pressA.time = Math.max(0, Math.min(self.pressLen - 1e-3, s.press));
  // The mixer blends by share of total weight, and fades unkeyed bones toward the bind
  // pose when the total is under 1. So idle stays at 1 and the press weight is sized to
  // take a pw share: his left arm and legs keep the idle while the right arm presses.
  self.pressA.setEffectiveWeight(pw / Math.max(1e-3, 1 - pw));
  self.idle.setEffectiveWeight(1);
  self.mixer.update(dt);
  for (const r of self.rest) r[1].copy(r[0].quaternion);
  root.updateMatrixWorld(true);

  // ...then the walk and the cape on top, about his own left-right axis.
  const B = self.bones, ax = self.tmp.axis.set(Math.cos(s.facing), 0, -Math.sin(s.facing)), w = s.walk, sw = Math.sin(s.phase);
  const t = ctx.now();
  rotWorld(B.thighL, ax, -0.42 * sw * w, self.tmp);
  rotWorld(B.thighR, ax, 0.42 * sw * w, self.tmp);
  rotWorld(B.shinL, ax, 0.75 * Math.max(0, -Math.cos(s.phase)) * w, self.tmp);
  rotWorld(B.shinR, ax, 0.75 * Math.max(0, Math.cos(s.phase)) * w, self.tmp);
  rotWorld(B.armL, ax, 0.3 * sw * w, self.tmp);
  rotWorld(B.armR, ax, -0.3 * sw * w * (1 - pw), self.tmp);
  B.cape.forEach((b, i) => {
    const lift = 0.04 + 0.035 * Math.sin(t * 1.3 - i * 0.7) + 0.02 * Math.sin(t * 3.1 - i * 1.1) + 0.16 * w;
    rotWorld(b, ax, lift * (0.6 + 0.4 * i), self.tmp);
  });

  if (self.button) self.button.material.emissive.copy(world.state.show.remote);
}
