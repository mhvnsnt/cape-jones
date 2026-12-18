// The front of his house: the door swings open into the room as he walks up to it (from either side) and
// closes behind him, and the front wall fades out while it stands between the camera and him (the standard
// game cutaway, so the follow camera never looks at a wall when he's inside and it's outside, or back).
// Rows: objects/house_front.yaml (door, fade). The house itself: tools/build_house_front.py.
let THREE;

export function init(ctx) {
  THREE = ctx.THREE;
  const { self } = ctx, d = self.row.door, s = self.state;
  self.door = self.nodes[d.node];
  s.open = 0;
  self.doorAt = new THREE.Vector3();
  if (self.door) { self.door.getWorldPosition(self.doorAt); self.doorAt.x -= 0.47; }   // middle of the doorway (hinge is on the right)
  // every material under a fade node gets its own copy, so fading the wall never touches the room
  self.fadeMats = []; self.fadeNodes = [];
  for (const name of self.row.fade || []) {
    const n = self.nodes[name]; if (!n) continue;
    self.fadeNodes.push(n);
    n.traverse((o) => {
      if (!o.isMesh) return;
      o.material = o.material.clone();
      self.fadeMats.push({ m: o.material, op: o.material.opacity, tr: o.material.transparent, dw: o.material.depthWrite });
    });
  }
  s.fade = 0;
}

export function update(ctx, dt) {
  const { self, world } = ctx, d = self.row.door, s = self.state;
  const cj = world.objects.cape_jones?.state;
  if (!self.door || !cj) return;
  const dist = Math.hypot(cj.pos.x - self.doorAt.x, cj.pos.z - self.doorAt.z);
  const want = dist < d.open_within_m ? 1 : dist > d.close_beyond_m ? 0 : s.open > 0.5 ? 1 : 0;
  const k = Math.min(1, dt * d.speed);
  s.open += (want - s.open) * k;
  const e = s.open * s.open * (3 - 2 * s.open);
  self.door.rotation.y = -e * d.open_deg * Math.PI / 180;     // negative = into the room
}

export function beforeRender(ctx, camera) {
  const { self, world } = ctx, s = self.state, cj = world.objects.cape_jones?.state;
  if (!cj || !self.fadeMats.length) return;
  const z = self.doorAt.z, inside = cj.pos.z < z, camIn = camera.position.z < z;
  // fade while the wall is between camera and him, or while the camera is passing through the wall itself
  const across = (inside !== camIn || Math.abs(camera.position.z - z) < 0.7) && Math.abs(camera.position.x) < 4.4;
  const want = across ? 1 : 0;
  s.fade += (want - s.fade) * 0.25;
  if (s.fade < 0.01 && want === 0) s.fade = 0;
  for (const f of self.fadeMats) {
    const on = s.fade > 0.01;
    f.m.transparent = on || f.tr; f.m.depthWrite = on ? false : f.dw;
    f.m.opacity = f.op * (1 - 0.85 * s.fade);
  }
  for (const n of self.fadeNodes) n.visible = s.fade < 0.9;        // fully out of the way once faded
}
