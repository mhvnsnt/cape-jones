# GATE — Concept-Quality Floor (boss law, 2026-12-18 22:43 CST)

Locked concept art is the GATE and the FLOOR for everything: character rigs,
the dancing scene, the house, the setting, props. Same art style, ink line
work, real shadows/lighting, detail level as the approved concepts — only up
from there. Any frame below concept level FAILS the gate and does not
ship/show as done. No flat procedural shapes. No V2 rigs. No AI-slop faces.

## Locked references (concepts/)
- Velvet: velvet-concept-painted-v2.webp + velvet-turnaround-side-back-v1.webp
  + velvet-dance-poses-v1.webp + velvet-flow-concept-v1.jpg (likeness locked)
- Roxie: roxie-flow-concept-v1.jpg (approved 2026-12-18)
- Sable: sable-flow-concept-v1.jpg (approved; current face = DEFAULT look,
  kept. Improved-detail face = alternate only, both kept, boss may swap)
- Jerome: jerome-cross-pendant-lock-v1.webp (likeness locked; black cross,
  gold outline, J retired; grill in most of the time, Chowder sparkle)
- House/setting: house-stage-concept-v1.webp (room wide / window side /
  stage side — pink wingback, pink window shade, purple stage pool, navy)

## Frame-by-frame checklist (every proof frame, before showing boss)
1. LIKENESS: face/hair/body match locked sheet exactly — no drift, no
   generic face, no flat/AI-slop face. Sable default face unless boss
   calls the alternate.
2. INK LINES: bold black ink outlines present and clean, same weight as
   concept. No missing/fuzzy outlines, no vector clip-art edges.
3. SHADOWS/LIGHTING: cel shading + real cast shadows present (body, hair,
   furniture, floor contact). No flat color fills, no piss-filter gloss.
4. OUTFIT TEXTURE: print is Chowder screen-fixed (body moves through it),
   clipped inside outfit, shadows/lines on top unchanged. Print never
   stretches with the body. Jerome grill: screen-fixed diamond pattern,
   sparkly realistic; leopard jacket print same rule.
5. BACKGROUND/HOUSE: painted same style/detail as house-stage concept —
   navy walls, pink/purple party light, furniture shading, floor shadows.
   No flat shapes, no empty gradient walls, no procedural boxes.
6. POSES: dance poses hit concept poses exactly (Velvet DANCE 1-4; Roxie/
   Sable front/arms-up/hip-sway), readable holds, no detached parts, no
   gaps at joints, feet/heels planted with contact shadow.
7. SCALE/HEIGHTS: Roxie tallest, Velvet mid, Sable shortest (group lineup);
   characters sized to room/stage, chair and window proportions consistent.
8. SILHOUETTE BEAT: through-window frames read as clean dancer silhouettes
   on the pink shade (2 full + 3rd partial), same shapes as rigs inside.

FAIL any line = frame does not ship. Fix in same motion, re-proof, or
report exact shortfall labeled PARTIAL first. Never bury a fail in a note.

## Scene proof plan — dancers in the house (Pensive Window beats)
Setting plate: build background layers from house-stage-concept-v1.webp
(room wide master; window-side and stage-side for push-in/pull-back),
split into back wall / window+shade / stage floor / foreground furniture
so dancers composite between stage and chair with correct occlusion.

Assembly order (rigs building in parallel lanes):
1. Velvet rig (velvet-locked-v3) — parts + dance 1-4 + screen-fixed cheetah.
2. Roxie rig (roxie-locked-v3) — parts + poses + screen-fixed tiger.
3. Sable rig — starts from approved default sheet (alternate face swap
   layer kept separate); snow-leopard screen-fixed, harness lines locked.
4. Jerome rig (jerome-locked-v1) for party scenes; Cape Jones sitting rig
   for chair beats (existing locked sitting rig, gate-checked same way).

Rig parts that MUST arrive before scene assembly (per dancer):
- clean-alpha painted parts at concept quality (hair back/front, head,
  torso/outfit, arms upper/forearm/hands, legs thigh/shin/heels)
- pivots measured + pose set hitting concept poses
- outfit print as separate screen-fixed layer + shading/line overlay
- proof video passing checklist lines 1-6 solo, before compositing

Scene proof: 8s loop, three dancers on stage pool in room-wide plate,
Jones/Jerome presence per beat, window silhouette version of same loop.
Both checked frame-by-frame against this gate before showing boss.
Existing dancers-dance-loop-v2 / tools/dancers.py = timing reference only,
NOT quality reference (flat V2, below floor).
