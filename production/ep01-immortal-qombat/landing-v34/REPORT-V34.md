# Cape Ep1 V34 — arena upgrade + locked walk/idle + joint gate — Muse Fringe

Jan 1-2, 2027. Owner: V33 temple cool but low quality, save/label LOW
QUALITY, flat card reference, upgrade like card with lighting,
reflections, glowing pink neon lamps/fires, stepping stones, Tekken 8
level textures/lighting/scenery, pull T8 decoded standard. Then:
Pantera limbs backward, walk more broken every video, lock perfect
walk/idle exact never modify, lock approved / bake what should baked /
don't lock shouldn't, registry per asset.

## Arena V34 (integrated into episode, flat plate gone)
`temple-arena-3d-v34.glb` 54,047 verts / 91,158 tris, PBR stone
material + emissive pink lamp material, plate texture embedded.
V33 saved `temple-arena-3d-LOW-QUALITY-v33.glb`. Flat card
`temple-plate-v24-REFERENCE-ONLY.jpg` kept reference only.
Real 3D: slab floor with seams, blue stepping-stone discs, 13-step
staircase tread/riser split with pink edge light, carved fluted
columns capitals/plinths, tree canopy, cheek walls/platforms,
distant silhouette pillars, sky gradient, lamp poles/dishes/emissive
pink eggs. Textured dense from exact approved card crops.
Lighting (render_v34, per frame, not baked): hemisphere ambient,
key directional, blue rim, two pink neon point lights with falloff,
Blinn specular reflections on wet floor/stone/stepping stones, lamp
reflection streaks, depth fog, emissive bloom, vignette/grade,
contact shadows. Baked where static: AO, edge light, seams, stones.
Orbit proof parallax correct all angles.

## Tekken 8 standard, exact held vs gap
Applied T8 UE5 stage standard: baked-GI feel, PBR materials, emissive
+ point lights, specular reflections, fog, density/heaviness.
Held/wired: King/Lars decoded banks in fight, King neutral/walk/
intro clips, frame data 43/43, pre-done toolchain registry Dec 30.
NOT held: T8 content bytes 0/7 classes (meshes, clips, arenas, audio,
PhysicsAsset, IK, Niagara). Xbox owned, no PC, readable PC copy =
owner money word. No pirated/AES/fake claim. Joint limits are
anatomical King-standard gates measured on held King clips.

## Backward limbs root cause + locked walk/idle
- Pantera GLB `Idle` broken: feet -0.10..+0.47m, hips 0.77..1.33,
  bend sign opposite King clips. Swapped out for King `neutral`.
- V33 hips-lock/ground-clamp/Idle overlay modified locked clips,
  crushed root motion into limbs. Removed all of it.
- V34 clips exact authored; placement only (anchor/yaw/root-drift
  compensation). Walk isolated proof first: facing=velocity dot 1.0,
  alternating steps corr -0.739, feet 0.111..0.20 ground contact,
  backward frames 0/90.
- Cutscene gate 764 frames/1528 records: backward knees 0, height
  1.618..1.861 no crush, max hips jump 0.062, footY 0.074..0.25.
  25 elbow sign flags in intro_c cross-body gesture, eye-checked
  frames normal anatomy, not backward elbows. No T-pose walking.
- Fight exact V31 frames composited over arena, not re-posed:
  Lars Cape left, King Pantera right, cape cloth, King chain,
  Pantera wins. No combo counter, HUD health/timer only.
- Cutscene Dark Awakens grammar, verbatim lines only, no extra AI
  lines, no em dashes, HUD pops at marks.
- Lock/bake registry: `LOCK-BAKE-REGISTRY-V34.md`.

## Single cut
`ep01-v34-cutscene-fight-temple.mp4` 51.8s = cutscene 25.5s + fight
26.3s, arena integrated both halves, no flat plate.

## Defects plain
Painter not in-engine; floor pink saturation stronger than card;
contact shadow discs dark/large in some fight angles; throat-slice/
thumbs-down clip not held, not faked; no voice/announcer audio;
Pantera neutral idle is King stance (guard arms) as listener;
actual T8 arena/effects bytes still 0 held pending PC copy.

— Muse Fringe
