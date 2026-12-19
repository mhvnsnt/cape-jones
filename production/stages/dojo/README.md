# Dojo stage (reskinnable show stage)

Ready stage GLB wired in for the 3D parts of the show (owner order 2026-12-18
20:52 CST: bring the held fighting-game stage/cutscene/rig material into the
show, organised by show use, reskin some of it, use some arenas as they are).

- `stage.glb` — 5,493,832 bytes, 1,019 nodes, 285 meshes, 1 animation
  (measured on import). Source held in `mhvnsnt/game-reverse-engineering`
  `tekken7/stages/mishima-dojo/mishima-dojo.glb`; copied byte-for-byte,
  hash in `../MANIFEST.json` one level up under `production/animation/`
  wave manifest.
- Reskin rule: identity-bearing names/branding from the source game never
  ship as-is (TRANSFER-MAP rule); geometry, layout, wall/break structure and
  lighting rig are the show material. Rename/reskin before any public use.
- Next: export further held stages one at a time (uassets held in
  game-reverse-engineering, stg01-stg21) instead of bulk-copying raw uassets.
