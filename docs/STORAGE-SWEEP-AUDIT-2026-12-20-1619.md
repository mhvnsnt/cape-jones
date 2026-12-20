# Storage sweep audit — 2026-12-20 16:19 CST owner order

Owner order: everything into repos, clear storage, sweep every 2 minutes,
land verified work on main, sweep verified copies only, never delete
unverified work. Wish x Note inventory-only / untouched.

## Runners verified executing

- Hook `disk-watch-2m`: enabled, poll interval 120s. Live logs show polls
  every ~2 minutes on 2026-12-20; wakes on local staging over 500 MB with
  15-minute cooldown below 90% disk, immediate wake at critical disk.
- Local runner `workspace/system/disk-sweep.sh`: running, logs every
  120s (verified 22:23Z, 22:25Z, 22:27Z, 22:29Z, 22:31Z). It removes only
  regenerable `__pycache__` in its scoped dirs and `/tmp` files older than
  120 minutes; it never deletes unverified or in-progress work.
- Cron `disk-offload-sweep`: enabled every 15m; a run triggered by the
  owner 16:19 CST sweep order was running at audit time, last scheduled
  run succeeded 16:13 CST.
- Cron `repo-auto-land-merge`: enabled every 30m; a run was in progress
  at audit time, last run succeeded 15:53 CST. It merges only clean,
  non-draft, non-held, gate-green work; never blind-merges held, draft,
  WIP, partial, gate-red, deletion, proof-only, or superseded work.

## Disk state

- Audit start: 101G used / 50G available / 68% on `/home/hatch`.
- After this sweep: 99G used / 51G available / 67%.
- Workspace apparent size is inflated by sparse/large staging trees;
  `df` is the authority for free space. Active lanes refill disk while
  sweeps run, so net freed is reported, not gross.

## Swept this pass (verified only)

Thirteen clean local clone copies were deleted only after all of these
checks passed for each: `git status --porcelain` clean, no ignored files,
no active process using the path, and the exact HEAD commit verified on
the remote repository through the GitHub commits API.

- `top-rope-oracle-clips/pull-dec19/bannon-sparse` — mhvnsnt/Bannon `bb9b2f830dec`, 214M
- `blender-stack/tools/mpfb2` — makehumancommunity/mpfb2 `232321450cb8`, 107M
- `blender-stack/tools/VRM-Addon-for-Blender` — saturday06/VRM-Addon-for-Blender `7add7ed877d8`, 153M
- `blender-stack/tools/TexTools-Blender` — franMarz/TexTools-Blender `89cb4cfe486d`, 11M
- `chimera-save-garage/linux-route/xbox-to-larp` — Mika-Diavola/xbox-to-larp `fdd21471606d`, 3.9M
- `chimera-save-garage/save-garage-src` — NotHGM/save-garage `bdf5ee11473d`, 133M
- `gta6-extraction-hunt/awesome-gta6-reverse-engineering` — Ahmet-Dedeler/awesome-gta6-reverse-engineering `ed44293a0d70`, 2.7M
- `gta6-extraction-hunt/gta6-explorer` — HolyRoses/gta6-explorer `bbe8d5b0e1ad`, 8.1M
- `gta6-extraction-hunt/rage-tools-vi` — lynxnathan/rage-tools-vi `39e463becc82`, 161M
- `gta6-extraction-hunt/openRAGE` — Two-Play/openRAGE `d4796ed48cd2`, 23M
- `genesis-wiring-dec17/xxxsl-src` — mhvnsnt/XXXSL `14a8b5246366`, 14M
- `kiriko-textured-dec19/xxxsl-assets` — mhvnsnt/XXXSL-assets `3c4f0cd38cff`, 328K
- `dial-hunt-wave3-dec19/land` — mhvnsnt/XXXSL-assets `9e7d85138d73`, 324K

Net free-space gain measured across the deletion: 529,928 KB
(about 530 MB) while other lanes kept writing.

## Kept, honestly

- `workspace/browser_downloads/.../Lucia_V1.1.rar` (538,981,993 bytes,
  SHA-256 `a3169825128f5c59df70a15769ccb6ba35d22955184a3bfb63ad14d4c772ada4`):
  source archive / GLB chunks are not verified on XXXSL-assets
  origin/main. Chunk-landing is still owed by its owner lane. It was not
  deleted and not duplicated by this sweep.
- Wish x Note material: inventory-only, untouched.
- Dirty clones, clones with ignored local material, active render/build
  lanes, and large staging trees whose intermediates are not verified on
  a repo main: kept. Examples at audit time included XXXSL cloth/game
  staging, Bannon nameplate render, Jerome voice chunk landing, Leonida
  walk render, XXXSL v70 build, and music-study renders.
- `/tmp` and `~/.cache` were negligible at final check and contained
  active-lane scratch; left alone.

## Repo landing state

- cape-jones main was live and advancing during the audit; head verified
  at `59fec9a9b6c463135c4204993284d0c381a109ef` before this audit landed.
- No open pull requests on cape-jones at audit time; nothing clean was
  waiting to merge there.
- This audit itself lands on cape-jones main as
  `docs/STORAGE-SWEEP-AUDIT-2026-12-20-1619.md` by the no-tap git-data
  route, with read-back verification.

## Standing rule

Finished work lands on its repo main the same session and is verified on
origin/main before any local copy is swept. A local copy is deleted only
when clean, inactive, and remote-verified. Unverified, dirty, ignored, or
active material is never deleted to make the disk number look better.
