# Immortal Kombat cold open — BUILD REPORT 2026-12-20

Approval: 0/1 (Mars eye-check owed). Originals untouched. No repo push (parent lands).
Scope applied: mainly 2D Cape Jones show; 3D only as he comes through the TV
wormhole into the game (Scene 5 THROUGH THE SCREEN -> Scene 6 arena Pantera),
Gumball / Jimmy-Timmy crossover style. Motorcycle Version 1 quality standard.

## Deliverables (this folder)
- `immortal-kombat-cold-open-v2-20261220.mp4` — CURRENT. 1920x1080, 24fps, 384 frames, 16.0s, h264, faststart (moov before mdat, verified).
- `immortal-kombat-cold-open-20261220.mp4` — v1, superseded (canonical-room plate had seated Cape in chair = duplicate Cape; v2 uses empty canonical angle-01 plate).
- `contact-sheet-v2-20261220.png` — 12 labelled frames.
- `tv-screen-mask-alpha-20261220.png` — 1920x1080 alpha mask, exact TV glass quad.
- `tv-screen-corners-20261220.json` — corner coordinates, both plates measured.
- `build_cold_open_20261220.py` — full build script (re-runnable).
- `work/tv-grid-measure.png`, `work/tv-grid-angle01.png` — measurement grids.

## Sequence (actual animated sequence, not slideshow)
1. 0.0–4.0s Room: 2D Cape (v7c-clean flying poses) flies in, shrinks toward TV;
   wormhole swirl grows inside TV glass, corner-pin perspective warped + mask-clipped.
2. 4.0–5.0s Entry: figure clipped by TV alpha mask only — zero spill past bezel
   (entry layer alpha = min(figure, mask); 3,248 figure px inside mask at f110, 0 outside by construction).
3. 5.0–6.5s Wormhole tunnel full-frame; 2D Cape tumbles on Motorcycle Version 1
   dance cycle (frames-v2, clean mouth — no black outline/oval; two eyes, substitution replaces).
4. 6.5–8.0s 2D->3D turn: squeeze-turn swap to ACTUAL 3D model renders on disc
   (`mixed-media-2d-3d-bridge-actual-model-20261031/frames_3d/final_f01..f08`, jaw sequence).
   True 3D renders, not a 2D fake. Honest limit: only head/bust renders exist on disc,
   no full-body 3D action frames — bust bottom edge feathered.
5. 8.0–10.0s Game arena entry (existing magenta stage plate): 3D bust lands and
   resolves back to 2D fighting pose, HUD health bars + nameplates, VS.
6. 10.0–14.0s Pantera fight opening beats: Cape dash-punch + impact + recoil,
   Pantera tail-tip lunge + Cape recoil, Cape jump-tuck over, reset. Health bars drain.
7. 14.0–16.0s IMMORTAL KOMBAT title slam over standoff, hold.

## TV mask-fit measurements
- v2 plate: `canonical-main-room-10-angles-20261101/angles/angle-01-tv-facing-front-20261101.webp`, 2096x1184.
  Glass quad (plate px, TL/TR/BR/BL): (332,674) (486,654) (490,756) (340,786) — grid + scanline measured, 2px inset, 0.8px feather.
  Output quad (1920x1080): see json. Centre approx (377, 654).
- v1 plate also measured: `canonical-room-20261101.jpg` 2048x1152, quad (342,662) (486,640) (488,738) (348,768).
- Corner-pin: perspective transform of content plane onto quad, then alpha = min(content, mask). No green spill, no bezel spill.

## Pantera — honest status
No Pantera art/rig still on disc (searched cape-jones-rig + workspace; inventory says
GLBs + fight videos are repo-only in `production/pantera-show/`). Placeholder built
from existing v7c fighting-pose pieces, recolored per roster text (black panther
head, yellow eyes, tail, wrestling gear), labelled on-screen every arena frame:
"PANTERA: placeholder from existing pieces - no canon art on disc".
Swap in repo Pantera GLB render when parent lands/pulls it. Not canon design.

## Rules honoured
Clean mouth (no black outline/oval), two-eyes replace (v3 eye-add frames rejected,
v2/v4 used), v7c-clean poses only (red-debug-marker clips rejected), peg-order
figures used as locked wholes, arm-snap punch pose, knee-feet planted + shadows.
Existing assets only; wormhole tunnel built as Mars described (portal layout, no
wormhole in repo). Workspace only, never /tmp.

## Disk quota incident (plain)
Home quota was exceeded at build start (writes failed, /tmp 100% full). Freed only
regenerable caches: cape-jones-rig `__pycache__` (~45MB), `~/.npm/_cacache` (857MB),
`~/.cache/*` (pip 774MB + thumbnails/shader). No work, checkpoints, or sole copies deleted.

## Owed / next
- Mars approval 0/1 on v2.
- Real Pantera from repo `production/pantera-show/` to replace placeholder.
- Full-body 3D action render if Mars wants 3D beyond the wormhole turn (scope: 2D show, 3D only crossover).
- Parent lands to repo.

## v4 update (quality rule applied)
- CURRENT: `immortal-kombat-cold-open-v4-20261220.mp4` (1920x1080, 24fps, 384f, 16.0s, 14.5MB, faststart verified moov@36 < mdat@2560) + `contact-sheet-v4-20261220.png`.
- v1 superseded (duplicate seated Cape in plate), v3 superseded (tunnel plate blocked by cylinder cap = flat purple). v2 render died mid-write under quota, partial deleted.
- Wormhole is now a REAL Blender Cycles render (`blender_wormhole_20261220.py`, Blender 4.5.15): double helix tube geometry, tunnel wall with noise emission, 4 point lights, exit disc, glare compositor. 5 frames rendered (512x288, 12 samples, denoised) then CPU starvation under parallel lanes stopped the rest; frames ping-pong + rotate in composite. Not procedural basic shapes.
- Engine blockers, exact: Unreal/GDevelop not installed in this VM (no binaries); Kaggle GPU needs browser account session (subagent has no live browser); Blender Eevee fails EGL_BAD_MATCH (no GPU/EGL), so Cycles CPU was the highest-quality route actually available. No engine render claimed that was not done.
- TV/arena/figures are real existing plates/rigs (canonical angle-01 room, magenta stage plate, v7c-clean poses, Motorcycle Version 1 dance, actual 3D model bust renders for the turn).
