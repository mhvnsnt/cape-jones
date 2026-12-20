# Pensive Window upgraded v6 — boss fixes 2026-12-19 17:34 CST + adds

PARTIAL — shortfalls first: plate interior window still right of original
(set dressing); Sable hand still crosses Velvet's face some beats (original
arms/layout); silhouette area still below original first cut; faint dotted
crease at Roxie neck base; post stack implemented in builder post(), not
Natron/Blender nodes, grade is lift/gamma/gain (no .cube in sparse tree);
Velvet cheetah spots sparser/larger than baked original.

FIXED vs v5 (boss orders, nothing else changed):
1. Steeple fingertips AND thumbs touch — triangle finger pillar
   (tools/cj_sit_rig.py index-fingertip aim + peak; tap acting parts/meets).
2. Interior post lighting from repo systems: pink color-key grade matching
   window light, AO crease occlusion, pink rim/bleed, disco spots, bloom,
   vignette; key drops in scratch/silence. See PROCESS.md audit.
3. Disco ball sparkling/spinning, refracting colour flecks off
   walls/everything + ball glints, frozen/dimmed in scratch.
4. Chowder outfit textures: print fully replaced, generated exact-look
   (cheetah/tiger/snow leopard), world/screen-fixed underneath, perfect
   visibility masking, line work + body shading on top.
5. Hip/pelvis TOP layer default z=43 all Golden rigs, bikini-line clean
   alpha attach (saved in rigs-golden/*/rig.py).

Video: pensive-window-upgraded-v6.mp4 (30.00s, 1920x1080, 24fps, H.264
yuv420p + AAC, 35,137,538 bytes, full-decode verified)
sha256 07a55659059c341c86606e405b06e1b8463845bb259dad11efbd56940959415f
Builder: build_scene_v6.py · Process: PROCESS.md · Sprites: sprites-v6/
Gate stills gate-f048/150/240/300/380/430/466/470/490/510/522/550/660 +
mp4-f300/380/470.png extracted from final mp4, own-eyes checked (MCU
steeple triangle, interior dance/Chowder/hip, scratch dimming).
Frames 192-647 rendered v6 (pool OOM once, resumed pool-2, 720/720);
exterior 0-191/648-719 byte-identical v5.
Not pushed to repo (parent lands via browser UI). No spend, no taps.
