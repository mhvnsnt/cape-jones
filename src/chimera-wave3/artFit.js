// Sharp art path — Muse Fringe, Wave 3 Dec 26.
// Contain-fit only: one uniform scale for both axes (never squeezed),
// capped at 1 so his painted plates/rig art are never upscaled past their
// own pixels (never blurry from stretching). Leftover space letterboxes
// evenly instead of cropping or stretching the art.
export function containFit(srcW, srcH, dstW, dstH) {
  const scale = Math.min(dstW / srcW, dstH / srcH, 1);
  const w = srcW * scale, h = srcH * scale;
  return { scale, w, h, x: (dstW - w) / 2, y: (dstH - h) / 2 };
}
