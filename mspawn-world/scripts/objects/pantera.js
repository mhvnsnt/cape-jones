// Pantera in the world (Dec 26 eye-check lane, Muse Fringe): spawns his classic
// show-rig GLB at the Wave 3 placed body (state.npcBodies from
// src/chimera-wave3/tuning.js) and plays his own baked 'neutral' stance.
// He stands facing the house/streetlight side of the lot. state.walkTo = [x, z]
// walks him there on his 'walk' clip, facing == velocity the whole way, then
// back to neutral; nothing sets walkTo in normal play yet (no invented patrol
// or dialogue — his talk hook and lines stay exactly as Wave 3 wired them).
// Hidden when the schedule has him elsewhere. No flat stand-in, no rescale:
// native 1.75 m.
//
// Eye-check fixes (Dec 26, measured on skinned vertices, proof/pantera-spawn-dec26):
// - 'Idle' is a traveling show clip: it arcs 0.35 m off the ground and drifts
//   ~1 m, so standing on it floats. 'neutral' is grounded (feet y 0.00±0.03).
// - 'Walk'/'Run' are static T-poses; lowercase 'walk' is the real walk.
// - 'walk' root translation travels sideways (+X local, 0.58 m per 0.33 s cycle)
//   while his stride faces +Z, so looped raw he slides sideways and snaps back.
//   Both clips are made in-place here: Hips horizontal translation is pinned to
//   its first frame, vertical bob kept; the node carries the travel, so feet
//   plant instead of skating. Clip rate is matched to node speed from the
//   clip's own root speed (0.58 m / 0.33 s = 1.74 m/s).
let THREE;
const CLIP_ROOT_SPEED = 1.74;   // m/s, measured from the walk clip's root travel

function inPlace(clip) {
  const c = clip.clone();
  for (const t of c.tracks) {
    if (!/Hips\.position$/.test(t.name)) continue;
    // Hips local axes in this GLB: x/z are the horizontal plane, z is height
    // after the Character node's -90 deg X rotation (rest hips z = 1.06).
    // Pin x and y (horizontal), keep z (the bob).
    const v = t.values;
    for (let i = 3; i < v.length; i += 3) { v[i] = v[0]; v[i + 1] = v[1]; }
  }
  return c;
}

export function init(ctx) {
  THREE = ctx.THREE;
  const { self } = ctx, s = self.state, row = self.row;
  s.pos = new THREE.Vector3(1.2, 0, 11.4);   // Wave 3 lot_ground stand; syncs to npcBodies every tick
  s.facing = Math.PI;                        // face -Z: toward the house and streetlight
  s.walk = 0; s.walkTo = null; s.present = false; s.speed = row.walk_speed || 1.3;
  self.mixer = new THREE.AnimationMixer(self.gltf.scene);
  self.idleA = self.mixer.clipAction(inPlace(self.clips[row.clips.idle])).play();
  self.walkA = self.mixer.clipAction(inPlace(self.clips[row.clips.walk])).play();
  self.walkA.setEffectiveWeight(0);
  self.walkA.timeScale = s.speed / CLIP_ROOT_SPEED;
  self.node.position.copy(s.pos);
  self.node.rotation.y = s.facing;
  self.node.visible = false;
  self.mixer.update(0);
  self.node.updateMatrixWorld(true);
  // Color key rim, same as Cape Jones (Lighting Level 2): the light he's under
  // wraps his silhouette edge; base color is never repainted. Without it the
  // sodium grade crushes the purple tights and black mask to near-black.
  self.rim = { color: { value: new THREE.Color(0, 0, 0) }, power: { value: 4.5 } };
  const keyed = new Set();
  self.gltf.scene.traverse((o) => {
    const m = o.isMesh && o.material;
    if (!m || keyed.has(m)) return; keyed.add(m);
    m.onBeforeCompile = (sh) => {
      sh.uniforms.rimColor = self.rim.color; sh.uniforms.rimPower = self.rim.power;
      sh.fragmentShader = 'uniform vec3 rimColor; uniform float rimPower;\n' + sh.fragmentShader.replace('#include <opaque_fragment>',
        'float rimF = pow(1.0 - clamp(abs(dot(normalize(normal), normalize(vViewPosition))), 0.0, 1.0), rimPower);\n' +
        'outgoingLight += rimColor * rimF;\n#include <opaque_fragment>');
    };
    m.needsUpdate = true;
  });
}

export function update(ctx, dt) {
  const { self, world } = ctx, s = self.state;
  const body = (world.state.npcBodies || []).find((b) => b.npc === 'pantera');
  s.present = !!body;
  self.node.visible = s.present;
  if (!s.present) return;
  // Placed body is the anchor: when the schedule moves him (lot -> back fence)
  // and he is not mid-walk, he stands at the new stand.
  if (!s.walkTo && body.at) {
    const dx = body.at.x - s.pos.x, dz = body.at.z - s.pos.z;
    if (dx * dx + dz * dz > 4) { s.pos.x = body.at.x; s.pos.z = body.at.z; }
  }
  let want = 0;
  if (s.walkTo) {
    const dx = s.walkTo[0] - s.pos.x, dz = s.walkTo[1] - s.pos.z, d = Math.hypot(dx, dz);
    if (d < 0.08) { s.walkTo = null; }
    else {
      want = 1;
      s.facing = Math.atan2(dx, dz);        // facing == velocity direction, set before moving
      const step = Math.min(d, s.speed * dt);
      s.pos.x += Math.sin(s.facing) * step;
      s.pos.z += Math.cos(s.facing) * step;
      world.collide(s.pos, self.row.radius);
    }
  }
  s.walk += (want - s.walk) * Math.min(1, dt * 6);
  self.idleA.setEffectiveWeight(1 - s.walk);
  self.walkA.setEffectiveWeight(s.walk);
  self.mixer.update(dt);
  self.node.position.set(s.pos.x, 0, s.pos.z);
  self.node.rotation.y = s.facing;
  self.node.updateMatrixWorld(true);
  if (self.rim && world.state.show) {
    const m = world.state.zoneMix ?? 1, r = world.cfg.rim;
    self.rim.color.value.copy(world.state.show.room).multiplyScalar((1 - m) * r.room)
      .add(world.state.show.lot.clone().multiplyScalar(m * r.lot));
  }
}
