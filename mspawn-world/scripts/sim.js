// Global rules, run once per tick after every object's update.
// The light state lives here: which canon color each zone is set to, and the
// color each zone is showing right now (the LED fade).
export function init(ctx) {
  const { world } = ctx, s = world.state, c = world.cfg;
  s.input = { move: { x: 0, z: 0 }, press: false };
  s.light = { ...c.start_light };                         // names from world.yaml colors
  s.show = { room: world.color(s.light.room), lot: world.color(s.light.lot), remote: world.color(s.light.room) };
  s.presses = 0;
  // grade weights per zone (names from world.yaml grade:), faded like the LEDs
  s.gradeW = { room: { [c.grade[s.light.room]]: 1 }, lot: { [c.grade[s.light.lot]]: 1 } };
  s.grade = {};
}

export function onEvent(ctx, name, data) {
  if (name !== 'remote_click') return;
  const { world } = ctx, s = world.state, r = world.cfg.remote;
  const cycle = r[data.zone + '_cycle'];
  const i = cycle.indexOf(s.light[data.zone]);
  s.light[data.zone] = cycle[(i + 1) % cycle.length];     // not in the cycle yet = its first color
  s.presses += 1;
}

export function tick(ctx, dt) {
  const { world } = ctx, s = world.state;
  const k = 1 - Math.exp(-dt / Math.max(1e-3, world.cfg.remote.fade_s / 3));
  for (const z of ['room', 'lot']) s.show[z].lerp(world.color(s.light[z]), k);
  s.show.remote.copy(s.show[world.zoneOf(world.objects.cape_jones.state.pos)]);
  // whole-frame grade: the zone he's in, crossing over at the door
  const c = world.cfg, [z0, z1] = c.grade_door, pz = world.objects.cape_jones.state.pos.z;
  const t = Math.min(1, Math.max(0, (pz - z0) / (z1 - z0))), lotW = t * t * (3 - 2 * t);
  s.zoneMix = lotW;
  const out = {};
  for (const z of ['room', 'lot']) {
    const W = s.gradeW[z], want = c.grade[s.light[z]];
    if (!(want in W)) W[want] = 0;
    for (const n of Object.keys(W)) { W[n] += ((n === want ? 1 : 0) - W[n]) * k; if (W[n] < 1e-4 && n !== want) delete W[n]; }
    const zw = (z === 'lot' ? lotW : 1 - lotW) * c.grade_strength[z];
    for (const [n, w] of Object.entries(W)) out[n] = (out[n] || 0) + w * zw;
  }
  s.grade = out;
}
