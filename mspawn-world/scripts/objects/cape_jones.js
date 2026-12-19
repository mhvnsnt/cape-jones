// Cape Jones: walks, stands (breathing, looking around, blinking), presses the remote. Round 2 (Dec 18).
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
  // Idle in layers (Dec 18; the standard game setup: base idle + look layer + breathing + blinks):
  //   body   = the idle mocap on every bone but neck and head (feet, hips, chest and head all face one way:
  //            the old cut had his hips, chest and head 87 deg off his feet, fixed in retarget_cmu_clips.py)
  //   look   = that take's own neck/head motion as an ADDITIVE layer, played now and then (he looks down
  //            the street one way, then the other, then back), so he isn't whipping his head every 4 s
  //   breathe= a keyed additive breath over every clip (chest and collarbones rise, the head stays level)
  //   blinks = the lids built from face (tools/build_face_lids.mjs), on their own timer
  //   (Dec 18: the body is 137_41 "Strong Man Wait", upright; the look comes from 40_10, whose own body slouched)
  const lk = row.clips.look || row.clips.idle, im = meta[lk], lookBones = new Set(im.look_layer_bones || []);
  const isLook = (t) => lookBones.has(t.name.split('.')[0]);
  const bodyIdle = C('idle').clone(); bodyIdle.tracks = bodyIdle.tracks.filter((t) => !isLook(t));
  self.idleA = self.mixer.clipAction(bodyIdle).play();
  const look = self.clips[lk].clone(); look.name = 'look_layer'; look.tracks = look.tracks.filter(isLook);
  THREE.AnimationUtils.makeClipAdditive(look, im.look_ref_frame || 0, look, im.fps || 30);
  self.lookA = self.mixer.clipAction(look); self.lookA.play(); self.lookA.paused = true;
  self.lookRef = (im.look_ref_frame || 0) / (im.fps || 30); self.lookA.time = self.lookRef;
  self.lookLen = look.duration;
  const br = C('breathe').clone(); br.name = 'breathe_layer_add';
  THREE.AnimationUtils.makeClipAdditive(br, 0, br, 30);
  self.breatheA = self.mixer.clipAction(br).play();
  self.life = row.idle_life;
  let seed = 0x5eed1e;                                  // own generator: the idle never shifts the world's randoms
  self.rand = () => { seed = (seed + 0x6D2B79F5) | 0; let t = seed; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const between = (r) => r[0] + (r[1] - r[0]) * self.rand();
  self.between = between;
  s.lookT = -1; s.lookWait = between(self.life.look_wait_s); s.lookW = 0;
  s.blinkT = -1; s.blinkWait = between(self.life.blink_wait_s); s.blink = 0;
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
  // Blink lids: his eye-white triangles copied out of his body mesh, in his own cowl purple, riding the same
  // skin weights; one morph target (0 = lid up on the eye's top edge, nothing shows; 1 = lid over the eye).
  self.lids = null;
  if (self.face) {
    let bm = null; self.gltf.scene.traverse((o) => { if (o.isSkinnedMesh && o.name === self.face.body) bm = o; });
    if (bm) {
      const bg = bm.geometry, SI = bg.attributes.skinIndex, SW = bg.attributes.skinWeight, BN = bg.attributes.normal;
      const pos = [], closed = [], nrm = [], si = [], sw = [], idx = [];
      for (const side of ['L', 'R']) {
        const L = self.face.lids[side], map = new Map(), o = pos.length / 3;
        L.vertices.forEach((r, i) => { map.set(r.v, o + i); pos.push(...r.open); closed.push(...r.closed);
          nrm.push(BN.getX(r.v), BN.getY(r.v), BN.getZ(r.v));   // his own face normals: the lid shades like the skin it covers, no facets
          si.push(SI.getX(r.v), SI.getY(r.v), SI.getZ(r.v), SI.getW(r.v)); sw.push(SW.getX(r.v), SW.getY(r.v), SW.getZ(r.v), SW.getW(r.v)); });
        for (const t of L.tris) idx.push(...t.map((v) => map.get(v)));
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      g.setAttribute('skinIndex', new THREE.Uint16BufferAttribute(si, 4));
      g.setAttribute('skinWeight', new THREE.Float32BufferAttribute(sw, 4));
      g.setIndex(idx); g.morphAttributes.position = [new THREE.Float32BufferAttribute(closed, 3)];
      g.setAttribute('normal', new THREE.Float32BufferAttribute(nrm, 3));
      const c = self.face.color.map((v) => v / 255);
      const mat = new THREE.MeshStandardMaterial({ roughness: bm.material.roughness ?? 0.8, metalness: 0 });
      mat.color.setRGB(c[0], c[1], c[2], THREE.SRGBColorSpace);
      const lid = new THREE.SkinnedMesh(g, mat); lid.name = 'CapeJones_BlinkLids';
      lid.position.copy(bm.position); lid.scale.copy(bm.scale); lid.setRotationFromMatrix(new THREE.Matrix4().extractRotation(bm.matrix));
      lid.frustumCulled = false; bm.parent.add(lid); lid.bind(bm.skeleton, bm.bindMatrix);
      lid.morphTargetInfluences[0] = 0;
      self.lids = lid;
    }
  }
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
  self.gltf.scene.traverse((o) => { if (o.isMesh) addRim(o.material); });   // includes the blink lids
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

  // Idle life: look-arounds and blinks on their own timers (seeded, so every run is the same take).
  const life = self.life, still = (1 - s.walk) * (s.press >= 0 ? 0 : 1);
  if (s.lookT < 0) {
    if (still > 0.9) s.lookWait -= dt;
    if (s.lookWait <= 0) { s.lookT = 0; self.lookA.paused = false; s.blinkWait = Math.min(s.blinkWait, 0.06); }  // people blink as the head turns
  } else {
    s.lookT += dt * life.look_rate;
    if (s.lookT >= self.lookLen) { s.lookT = -1; self.lookA.paused = true; self.lookA.time = self.lookRef; s.lookWait = self.between(life.look_wait_s); }
  }
  s.lookW += (life.look_weight * still - s.lookW) * Math.min(1, dt * 4);
  self.lookA.timeScale = life.look_rate;
  self.lookA.setEffectiveWeight(s.lookW);
  if (s.blinkT < 0) { s.blinkWait -= dt; if (s.blinkWait <= 0) s.blinkT = 0; }
  if (s.blinkT >= 0) {
    s.blinkT += dt; const p = s.blinkT / life.blink_s, sm = (x) => x * x * (3 - 2 * x);
    s.blink = p < 0.4 ? sm(p / 0.4) : p < 0.55 ? 1 : Math.max(0, 1 - sm(Math.min(1, (p - 0.55) / 0.45)));
    if (p >= 1) { s.blinkT = -1; s.blink = 0; s.blinkWait = self.rand() < life.double_blink ? 0.12 : self.between(life.blink_wait_s); }
  }
  if (self.lids) self.lids.morphTargetInfluences[0] = s.blink;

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
