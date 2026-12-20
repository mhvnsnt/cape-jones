# NO SQUARE CROP — PERMANENT, ALL AGENTS (Mars, 2026-12-20 17:01 CST)

Millionth time, final: agents keep putting square crop windows around clean
rigs/FLAs, cropping hands/arms when they reach out to the side. STOP
PERMANENTLY. This strengthens NO-WINDOW-CROP-LAW-20261220.md (15:49 CST).

## The law
- NEVER a square/window crop around any rig, FLA, model, or character, ever,
  in any scene or anything. Clean alphas exist — use the clean alpha, full
  model in scene.
- Render characters on an OVERSIZED canvas. Trim EMPTY alpha only
  (`crop(alpha.getbbox())`). A fixed crop box on a character is banned.
- Placement, scale, ghost/duplicate offsets, and camera drift must never push
  a hand/arm/limb past the frame edge. If arms-out doesn't fit: shrink the
  WHOLE character or move it — never crop the limb.
- MANDATORY GATE before showing/landing: character alpha bbox >=24px inside
  left/right frame edges, every frame (assert in builder), plus eye-check
  hands at widest reach. Run `check_no_crop_gate.py` (repo root copy +
  brotherman-no-crop-fix-20261220/). A claim of "crop removed" without the
  gate + eye-check is banned.

## What was wrong 2026-12-20 (BROTHERMAN mocap clip, rejected)
1. Fixed crop box `im.crop((289,0,1149,1250))` on BROTHERMAN v16 render.
2. Cape placed cx up to 0.82*W at scale 0.52 — right hand past frame edge.
3. Camera drift shifted characters ±39px, pushing hands out.
4. Duplicate ghost offset ±120px cropped ghost hands.
Fixed: oversized canvas, alpha-trim only, margin-clamped placement/scale,
ghost offset clamped by alpha bbox, characters not camera-shifted, builder
asserts the gate every frame.

## Dance saved (Mars 2026-12-20 17:03 CST)
- BROTHERMAN version as-is + Cape fixed version (last 2s: Cape right-side /
  far-from-BROTHERMAN shin+foot turn the other way, thigh untouched,
  realistic) saved as the new dance in `brotherman-no-crop-fix-20261220/`.
- Square crop removed from all limbs; full hands both characters + ghosts.
