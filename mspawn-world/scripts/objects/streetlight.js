// The lot's one streetlight. Starts dim sodium orange; the remote "fixes" it.
export function update(ctx) {
  const c = ctx.world.state.show.lot, self = ctx.self;
  self.light.color.copy(c);
  self.parts.lamp_lens.material.emissive.copy(c);
}
