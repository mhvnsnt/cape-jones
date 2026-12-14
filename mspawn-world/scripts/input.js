// Input arrives already in world space: {move:{x,z}} (length 0..1) and {press:true}.
// index.html turns keys into this; tools/capture.mjs scripts it for the proof video.
export function onInput(ctx, ev) {
  const i = ctx.world.state.input;
  if (ev.move) { i.move.x = ev.move.x; i.move.z = ev.move.z; }
  if (ev.press) i.press = true;
}
