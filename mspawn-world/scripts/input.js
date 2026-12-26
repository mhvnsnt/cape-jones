// Input arrives already in world space: {move:{x,z}} (length 0..1) and {press:true}.
// index.html turns keys into this; tools/capture.mjs scripts it for the proof video.
export function onInput(ctx, ev) {
  const i = ctx.world.state.input;
  if (ev.move) { i.move.x = ev.move.x; i.move.z = ev.move.z; }
  if (ev.press) i.press = true;
  // Wave 2 save/load slot (K/L in index.html); no-op where unwired (2D view).
  if (ev.save) ctx.world.saveGame?.();
  if (ev.load) ctx.world.loadGame?.();
  // Wave 3: T talks to whoever is here, X skips the active cutscene hook.
  if (ev.talk) ctx.world.talk?.(ctx.world.state.npcsHere?.[0]);
  if (ev.skip) ctx.world.skipCutscene?.();
}
