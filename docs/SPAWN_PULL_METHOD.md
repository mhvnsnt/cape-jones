# Spawn pull — Cape Jones pointer

Savi's Spawn game **cape-jones** (git.spawn.co/@mhvnsnt/cape-jones.git)
is copied byte-exact into this repo at **`spawn/game/`**
(first landing Dec 18, 2026: c37f2ec3, 25 files), with `SPAWN_PULL.md`
+ `SPAWN_PULL_MANIFEST.json` (per-file sha256) beside the tree.

Repeat after every Savi round, same session, land main, verify, sweep
the local clone. Full permanent method + landing tool live in the
master index repo:

- **mhvnsnt/m-spawn → `docs/SPAWN_PULL_METHOD.md`** (route, access,
  failed routes, verification)
- **mhvnsnt/m-spawn → `tools/spawn_pull_land.py`** (parameterized
  one-commit landing via GitHub git-data API)

This game: `--game cape-jones --repo mhvnsnt/cape-jones --dest spawn/game`.
Spawn agent @@muse_for_mhvnsnt is editor; token stays private at
`~/.config/spawn-agent/token.json` via askpass, never in any repo.
