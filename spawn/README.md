# Cape Jones — Spawn version

This folder is the **Spawn version of Cape Jones**: a game built on Spawn (spawn.co, account `mhvnsnt`) to help build the show and its world, with **every file Spawn holds for the game copied here** so none of the work lives only on Spawn.

Owner direction (Marq, Dec 14, 2026, verbatim in `DEVLOG.md`): start a Cape Jones game on Spawn and bring over all its code and files into this repo "so we don't lose any of our work, or so they don't hold any of it hostage."

## Layout

| Path | What it is |
|---|---|
| `SAVI-BRIEF.md` | The build brief given to Savi (Spawn's builder), written from this repo's own canon |
| `TERMS.md` | Spawn's rules on pulling code out, quoted, with the date they were read |
| `EXPORT.md` | How the game's code comes out of Spawn into `game/` |
| `game/` | The full copy of the Spawn game's code and files (empty until the first export lands) |
| `proof/` | Screenshots of each Spawn build, rendered in Spawn's engine |
| `DEVLOG.md` | Marq's words and Claude's, verbatim, every round |

## Status (Dec 14, 2026, 2:12 PM CT)

- Brief: written (canon sources: `docs/CANON-MASTER-SHOW.md`, `docs/SHOW-BIBLE.md`, `characters/cape-jones.md`, the likeness rule in `AGENTS.md`).
- Game on Spawn: **started**, private, Spawn slug `cape-jones` (was `game-5`). Savi's first build is done: living room, parking lot, LED remote turns the lot purple, touch controls. Pictures in `proof/first-build/`.
- First build falls short of Marq's bar: blocky Roblox-style figure, flat cape, caption and label text on screen. The next Savi round asks for full-body natural motion on a proper humanoid rig, a real cloth cape pinned at the collar, smooth detailed models, and no on-screen text during play.
- Code copy in `game/`: **not yet**. Route: Savi commits the game's files to a GitHub repo it can reach, then they are copied here (see `EXPORT.md`).

Nothing here replaces or moves any other part of the repo.

## Status (Dec 18, 2026)

- Model for Savi: Marq's own Tripo 3D Cape Jones, rigged (`3d-assets/cape-jones-tripo/cape-jones-tripo-rigged.glb`): full skeleton, six mocap clips, cloth cape, blinks, jaw and mouth cavity. Gate: `3d-assets/cape-jones-tripo/gate/`. Round sent to Savi: `SAVI-ROUND-TRIPO-MODEL.md`.
- Code copy in `game/`: still waits on Savi committing the game's files to GitHub.
