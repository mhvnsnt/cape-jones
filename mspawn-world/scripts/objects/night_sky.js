// A little of the lot's light gets into the night air, so a fixed streetlight changes the whole lot.
export function update(ctx) {
  const l = ctx.self.light, lot = ctx.world.state.show.lot;
  l.color.set('#2A2240').lerp(lot, 0.18);
}
