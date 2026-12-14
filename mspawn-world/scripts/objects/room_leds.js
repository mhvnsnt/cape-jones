// The living room's LED strips, the violet room fill and the rim light follow
// whatever the remote set for the room. Lamps, TV and window stay as canon has them.
const LED_MESHES = ['LED_Back', 'LED_Left', 'LED_Right'];
const LED_LIGHTS = ['RoomLight', 'RimLight'];

export function init(ctx) {
  const n = ctx.self.nodes;
  ctx.self.state.mats = LED_MESHES.map((k) => n[k]).filter(Boolean).flatMap((m) => {
    const out = []; m.traverse((o) => { if (o.isMesh) { o.material = o.material.clone(); out.push(o.material); } }); return out;
  });
  ctx.self.state.lights = LED_LIGHTS.map((k) => n[k]).filter(Boolean).map((o) => (o.isLight ? o : o.children.find((c) => c.isLight))).filter(Boolean);
}

export function update(ctx) {
  const c = ctx.world.state.show.room;
  for (const m of ctx.self.state.mats) m.emissive.copy(c);
  for (const l of ctx.self.state.lights) l.color.copy(c);
}
