# Spawn walk fix — unhunched default, campy hunched option, foot IK

Owner verdict Dec 19, 2026 12:52 CST: Spawn grade proof still showed the
hunched campy bent-arm walk. Root cause: proof rendered
`walk_clean_r6_clothsim` and the Spawn actor played legacy `idle`/`walk`
clips from the old CDN model. The unhunched r7 clips existed in the GLB
but nothing defaulted to them.

## Fix
- New Spawn GLB `cape-jones-spawn-walkfix.glb` built from round-8 master:
  - `idle` = `idle_default_ik`, `walk` = `walk_default_ik` (unhunched,
    upright bind-pose spine, arms down, elbow mean 158°)
  - `run`/`wave`/`talk_gesture`/`react_laugh` = r7 clips
  - `campy_hunched_walk` = exact saved hunched bent-arm clip, OPTION only
    (KeyF toggle in Spawn; `campy_walk` = unhunched campy r7 also kept)
  - Legacy clips kept as `*_legacy_hunched_option`, nothing deleted
  - Cape morphs 116 -> 80 (drape + basis + correctives for actor clips)
- Foot IK baked (`walk_default_ik`, `idle_default_ik`): stance foot
  flattened heel-toe, hips grounded to sole height, weight shift toward
  stance foot. Industry-standard locomotion default in every environment.
- Spawn wiring: `actor.js` defaults to IK clips, campy tracks selectable;
  `walk.js` campy button (KeyF); `follow.js` toggle passes campy state.
- Environment registry: `docs/ENVIRONMENT-REGISTRY.md` lists Spawn
  lounge/lot/street, dojo + purple-lot reskin, held Tekken stages
  stg01-stg21 + ENV/customization/viewer, 2D show environments.

## Savi model swap
Fetch the walkfix GLB from this repo (`spawn/quality/walkfix/`, chunks +
manifest + reassemble, or raw link once landed) and swap it in as the
Jones model; actor clip names above are in the file. Keep game private,
no caption text in play. Play-test: default walk upright arms down,
KeyF = campy hunched option, feet flat on ground.

## Proof
- `spawn-walkfix-proof.mp4` — default idle/walk unhunched + campy option
- `dojo-walk-ik-proof.mp4` — dojo purple-lot, default walk foot IK
- Gate: `walkfix_gate.py` (clips present, morphs <=116, toe grounded,
  default elbow >150°, campy distinct)
