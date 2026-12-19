# Backend systems registry — Cape Jones 2D + 3D world (Lane C, Dec 19, 2026)

Owner order (Dec 19): pull the backend systems characters are built on —
animation, lighting, occlusion, god rays, physics, collision, cloth,
camera, post — from Tekken 7 / Western Heart / modding / GTA VI into
cape-jones, to build Jones's 2D+3D world. **Systems and methods only:
no GTA environment, no GTA/Tekken characters, names, costumes or music
ship** (TRANSFER-MAP rule). 2D is 2D, 3D is 3D; the same system has a
2D form and a 3D form, never a flat-angle substitute for either.

## Honest held material (audited Dec 19)

- **Tekken 7 — DATA held** (`mhvnsnt/game-reverse-engineering`):
  57/57 `rotsm.arc` clip banks + `common.arc`, 57 `mot.bin` / 54
  `mot.json`, decrypted pakchunk0 (200 customization item GLBs +
  textures, UE4 skeleton = finger-bone source), pakchunk1 (~7,572
  uassets: stages stg01–stg21 ~3.8 GB, StoryMode demo 108 MB,
  character-common cloth material instances, mob Skeleton/PhysicsAsset
  uassets). Mishima Dojo already exported GLB and reskinned purple-lot
  (cape-waves-dec19 laneA). Detail: `cape-tekken-bankB-dec19/TEKKEN-SHOW-WAVES.md`.
- **Western Heart — TOOLS + baked results held**: 105-file `t7_*`
  decoder suite (0x64 decoder, clipmap, move/graph/hit-reaction/throw
  bakes, show bank), auto-rig + finger tools, baked show clips
  `anims/show/cape-jones/`, customization parts-converted (1,980 GLB),
  game JS with T7 systems wired (movesets/input/combat-core/stages/
  customization/select). Eastern-mind soul is show material, separate.
- **teardown-tekken7 — DOCS held**: systems teardown, TRANSFER-MAP
  T1–T12, WIRING-PLAN. Frame-data schema, crush/homing/screw/Rage/
  throws, stage wall/break structure.
- **GTA VI — SAVES/LAYOUT/CATALOGUE only.** Xbox save work, layout,
  catalogue/schema knowledge. **No RAGE code, no GTA meshes, no GTA
  animation clips, no solver values held — never claim pulled.**
  GTA contributes *system shapes* (streaming/LOD, camera, lighting
  rig ideas, collision discipline) reimplemented in our engines.
- **Spawn (cape-jones `spawn/`)**: own WGSL engine, purple-lot grade
  wired in game code Dec 19 (spawn-quality-wave2: `light.js` GRADE/RIG/
  `gradeWGSL`, lotMix walk, tonemap once). Cape morph ceiling 116/116
  on round-8 master; Spawn variant 37 with headroom.
- **cape-jones repo** (GitHub API read-only audit): `production/`
  (2d-parking-lot, animation, assets, chowder-hq…), `docs/`
  (2D rig layer order, anim gate, AI rig research Dec 19), `spawn/`
  (DEVLOG: own GLB player/mixer + WGSL, not three.js).

Status key: **wired** = in cape-jones/Spawn and proven · **partial** =
held + partly wired/proven · **missing** = not held / not built yet.
Machine-readable twin: `BACKEND-SYSTEMS.json` (same rows).

## Registry

### 1. Animation banks + decoder — partial
Held: 57 banks + common, mot tables, decoder suite, baked show clips.
Lawful route to more: bake on demand from held banks with held tools;
0x64 joint-frame fix (crumple defect) before 0x64 clips ship — no
guessed rotation. 2D: baked motion drives Grease Pencil rig timing/
poses, boards as start/end frames. 3D: retarget onto Jones/Pantera
rigs (Pantera Tekken attires on Tekken King skeleton; Tripo rig
untouched). Gate: clip resolves in clipmap, eye-checked side-by-side
vs source, facing gate (characters face each other unless directed).

### 2. Frame data / combat state machine — partial
Held: teardown schema (startup/advantage/tags/transitions), Western
Heart combat-core wired in its game JS. Route: port schema + state
prefixes (FC/WS/BT/SS/stance), crush/homing/screw/Rage shapes into
cape-jones fight code with Jones/Pantera moves only. 2D: hit-stop,
smear frames timed from frame windows. 3D: same windows drive
hitbox/hurtbox activation. Gate: every move has frame row; no move
ships without startup/active/recovery measured.

### 3. Lighting rig + grade — wired (3D Spawn) / partial (2D)
Held: Spawn `light.js` grade (amber→purple, key/fill/rim, exposure
.94), dojo purple-lot reskin grade, Tekken stage lighting rigs inside
held uassets (reference). Route: export stage light rigs with stages
one at a time (UModel/UE export of own held uassets); GTA lighting =
method only (three-point + practicals + fog), reimplemented.
2D: same palette as colour script — amber practicals, purple rim,
cool fill painted as light-wrap/shadow shapes on rig layers.
3D: WGSL grade once in tonemap (done), per-stage rig values in JSON.
Gate: grade applied exactly once; white suit reads, cape separates
via rim; eye-check stills both ends of any mix.

### 4. God rays / volumetric shafts — partial (proof this lane)
Held: no volumetric solver held from any source; braziers/practicals
in dojo frame are real light positions. Route: implement ourselves —
screen-space radial-blur shafts (GPU-Gems method, public technique)
in Spawn WGSL + 2D compositor; true volumetrics later via froxel/
raymarch in own shader, or Blender Eevee volumetrics for beauty
passes. No GTA/Tekken code needed or claimed.
2D: shaft shapes on additive layer, masked by character silhouette
(occlusion), dust motes inside shaft only. 3D: same screen-space pass
post-tonemap-pre or depth-aware raymarch. Gate: shafts originate at a
visible source, break around the character, never wash the face;
flicker tied to source. **Proven Dec 19: `proof/backend-proof.mp4`.**

### 5. Occlusion (AO / contact shadow / shaft occlusion) — partial (proof this lane)
Held: contact ellipse in dojo proof; PhysicsAssets as reference;
no SSAO pass in Spawn yet. Route: own SSAO/GTAO-style shader (public
methods) in WGSL; 2D cavity shading from rig layer order.
2D: contact shadow under feet (feathered, core+penumbra), cavity
darkening where cape meets body/floor, shafts occluded by silhouette.
3D: SSAO + contact-hardening shadow maps; morph cape self-occlusion
via AO bake per pose family. Gate: feet planted (no float), no giant
blob shadow, alpha edges clean, no invisible window/clip rect.
**Proven Dec 19 in same proof (mask/rays/contact diagnostic included).**

### 6. Light wrap / rim — partial (proof this lane)
Held: purple rim in Spawn grade (0.32→1.47 lounge→lot); wrap not yet
a named pass. Route: own edge-band wrap (dilated silhouette) in 2D
compositor; fresnel rim + wrap term in WGSL for 3D.
2D: amber wrap from practicals on outer edge, purple rim opposite,
bleeding just inside the ink line. 3D: `pow(1-NdotV)` rim tinted by
stage rig + wrap diffuse. Gate: wrap follows silhouette, never a
square crop fringe; clean alpha audit per piece.

### 7. Physics / ragdoll / hit reaction — partial
Held: mob PhysicsAssets + Skeleton uassets (reference), hit-reaction
bake tool, M-Endorphin dynamic-physics work (procedural bodies,
tired/velocity variants, yaw earned by force). Route: own solver
(Jolt/Rapier-class open physics in Godot/Spawn) tuned to teardown
reaction shapes; Endorphin Learning Edition only legitimate copy.
2D: reaction timing/arcs from physics sim as reference, drawn.
3D: ragdoll blend on KO/wall-splat, physics decides landing.
Gate: downed body never slides through attacker; no random spin.

### 8. Collision (stage walls, breaks, character) — partial
Held: stage wall/balcony/floor-break structure in teardown + held
stage uassets; dojo floor emblem/walls in GLB. Route: author
collision shells per reskinned stage (own geometry), wall/break
zones as data. GTA collision = discipline only (nothing phases,
hands slide on hips/thighs), reimplemented.
2D: floor line + wall plane in layout, contact shadow anchors feet.
3D: capsule vs stage shell, break triggers. Gate: penetration
measured, zero phase-through in proof video.

### 9. Cloth (cape) — partial
Held: cape morph bank 116/116 (21 peak active/frame), cloth material
instances + PhysicsAssets reference, walk clothsim clips. Route:
morph-bank cape stays master; XPBD cloth (own/open solver) on fitted
real material for new garments; never rigid tubes, flush fit first.
2D: cape as rigged shape with cloth-sim reference arcs.
3D: morph cape in Spawn (variant 37), solver cape in Godot/Blender.
Gate: morph gate ≤116, no clipping through skin, eye-checked closeups.

### 10. Camera / cutscene — partial
Held: StoryMode demo anim uassets (97, camera not separated),
show clips, dojo proof camera arc/push-in. Route: extract camera
tracks from held uassets (named gap); author fight camera from
teardown stage framing (side-on, wall-aware zoom).
2D: layout camera moves (pan/push) under rig, facing gate.
3D: fight cam + cutscene cam in Spawn/Godot. Gate: both fighters
framed at wall, no clip through stage, faces readable.

### 11. Post (tonemap, bloom, fog, vignette) — wired (grade) / partial
Held: Spawn tonemap+grade+haze fix, dojo fog/filmic soft-clip.
Route: own WGSL passes — bloom threshold on practicals only, fog
colour follows grade mix. 2D: same stack in compositor (ffmpeg/
Blender) with identical values from `grade.json`-style registry.
Gate: post applied once, no candy-daylight haze at night, proof
frames eye-checked full-size.

### 12. Streaming / LOD / world (GTA-shape, own build) — missing→partial
Held: GTA saves/layout/catalogue knowledge only; **no RAGE, no
meshes**. Spawn world + dojo stage are own/held-reskin geometry.
Route: GTA-style streaming/LOD/culling/prefetch reimplemented
(public methods: cell streaming, HLOD, impostors) over Jones's own
purple-lot world; infinite-nesting zoom per God Molecule standard.
2D: parallax layers + held background cards, streamed by scene.
3D: cell load around player, LOD by distance. Gate: no pop-in in
proof walk, solid quality deep before specks, honest held-material
labels on every claim.

### 13. Customization / parts system — partial
Held: 200 item GLBs + textures, parts-converted 1,980 GLB, CI/CCI
tables, customization consumer wired in Western Heart.
Route: parts into cape-jones by show use (shared-parts), reskin/
rename identity-bearing items; every slot swappable/fitted.
2D: attire layers on rig. 3D: fitted shells, same skeleton/weights.
Gate: equipped = fitted, proof worn front/side/back.

### 14. Input / notation — partial
Held: 4-limb notation + state prefixes (teardown), Western Heart
input wired. Route: port notation into fight code + move list UI
shape (own art). 2D: n/a (authoring). 3D/game: buffer + notation
display. Gate: input log matches frame data startup.

## Proof this lane (Dec 19)

`proof/backend-proof-still.png` + `proof/backend-proof.mp4` (3 s,
72 frames @24 fps) + before/after + diagnostic (mask/rays/contact):
god rays from the frame's own amber braziers, occluded by Jones's
silhouette; cavity AO + feathered contact shadow under his feet;
amber→purple light wrap on his edge. Existing dojo frame only —
nothing redrawn, character/stage untouched, effects on top.
Script: `proof/backend_proof.py` (reproducible, sources measured
from frame). Next wiring: same three passes as WGSL in Spawn
(`light.js` values) and as compositor nodes for the 2D cut.

## Ranked next steps
1. Port god-rays/occlusion/wrap to Spawn WGSL (values from proof) —
   playable proof, not stills.
2. 0x64 joint-frame fix → unlocks full Tekken bank for fight moves.
3. Export next held stage (stg01) uasset→GLB + light rig + collision
   shell, reskin purple-lot, one stage per wave.
4. Extract StoryMode camera tracks from held uassets.
5. SSAO + contact-hardening shadows in Spawn; 2D cavity/wrap layer
   preset in rig template so every scene gets it by default.
