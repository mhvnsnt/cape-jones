# Lane C REPORT — backend systems registry + god-rays/occlusion/wrap proof (Dec 19, 2026)

## Done
- Audited: cape-jones repo via GitHub API read-only (production/, docs/, spawn/),
  `cape-waves-dec19` (dojo purple-lot stage/grade), `cape-tekken-bankB-dec19/TEKKEN-SHOW-WAVES.md`
  (Tekken/Western Heart held inventory), `spawn-quality-wave2` (Spawn grade wired, morph ceiling).
- `BACKEND-SYSTEMS.md` + `BACKEND-SYSTEMS.json`: 14 systems (animation banks/decoder,
  frame-data/combat, lighting/grade, god rays, occlusion/AO/contact, light wrap/rim,
  physics/ragdoll, collision, cloth/cape, camera/cutscene, post, streaming/LOD,
  customization/parts, input/notation) — each: source held, status wired/partial/missing,
  lawful route to more, 2D application, 3D application, gate.
- Honest held: Tekken = data+tools in own repos; GTA VI = saves/layout/catalogue ONLY,
  no RAGE/meshes/clips/solver values, never claimed. Systems/methods only — no GTA/Tekken
  environment, characters, names, costumes or music ship. No downloads, nothing landed to GitHub.

## Proof (eye-checked, iterated 3x: too subtle -> glow -> shafts read)
- `proof/backend-proof-still.png` (1280x720, sha256 840ccd86…)
- `proof/backend-proof.mp4` (3.0 s, 72 frames @24 fps, 350,327 bytes, sha256 322053fb…) —
  brazier flicker drives rays/wrap/bloom
- `proof/backend-proof-before-after.png`, `proof/backend-proof-diagnostic-mask-rays-contact.png`
  (red=silhouette mask, green=occluded rays, blue=contact shadow — gate evidence)
- `proof/backend_proof.py` reproducible script.
Base = existing `cape-waves-dec19/laneA/dojo-purple-lot-frame.png`, untouched, nothing redrawn.
Effects on top: god-ray shafts (radial-blur + soft cones) from the frame's own amber braziers,
occluded by Jones's silhouette (shafts break around him); cavity AO + feathered core/penumbra
contact shadow under his feet; amber->purple light wrap on his edge; brazier bloom.
Eye-check: shafts read both sides, face not washed, suit/cowl/cape read, feet planted,
no square crop/window, wrap follows silhouette.

## Percentages (denominators stated)
- Systems registered 14/14 named in owner order; wired 2 (lighting/grade 3D, post grade),
  partial 11, missing->partial 1 (streaming/LOD).
- Proof passes implemented 3/3 ordered (god rays, occlusion/contact, light wrap).

## Ranked next
1. Port the 3 proof passes to Spawn WGSL (light.js values) — playable proof.
2. 0x64 joint-frame fix — unlocks full held Tekken bank for fight moves.
3. Next held stage uasset->GLB + light rig + collision shell, purple-lot reskin, one per wave.
4. Extract StoryMode camera tracks from held uassets.
5. SSAO/contact-hardening in Spawn; 2D cavity/wrap preset in rig template by default.
