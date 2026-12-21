# Storage sweep audit — 2026-12-20 18:51 CST owner threshold order

Owner order: sweep repos/disk every 2 minutes; clean while filling fast or
above 75% used; pause beneath 60% used; land verified work on repo main;
sweep verified local copies only; never delete unverified work; Wish x Note
untouched / inventory-only.

## Threshold runners verified executing

- Hook `disk-watch-2m`: enabled, poll interval 120s, script
  `~/hooks/scripts/disk-watch-2m-2.sh` implements the exact thresholds:
  active at/above 75% used, active when used space grew >=256 MiB since the
  previous 2-minute poll (filling fast), stays active until beneath 60%,
  then pauses; between 60% and 75% not filling = monitor only.
- Local runner `workspace/system/disk-sweep.sh`: running (restarted
  18:51 CST with the threshold header), logs every 120s. Quota guard: local
  writes block around 104G used (~69% df), so at >=100G used it also sweeps
  regenerable caches (`__pycache__` older than 30m, `tmp_pack_*` and `/tmp`
  files older than 120m) even between 60% and 75%. It never deletes
  unverified or in-progress work.
- Disk at audit: 101G used / 50G available / 67% before this sweep,
  99G used / 52G available / 66% after. Above the 60% pause line and the
  100G quota guard, below the 75% line: cache sweep active, repo offload
  continues, pause happens automatically beneath 60%.

## Swept this pass (verified only, 2,419 MB gross)

Twelve clean local clone copies deleted only after every check passed:
`git status --porcelain --ignored=matching` completely clean (no dirty, no
ignored local material), no active process using the path, and the exact
HEAD commit verified on the remote repository through the GitHub commits API.

- `god-molecule-wave5` — mhvnsnt/God-Molecule-Show-Studio `30d8ac58fecf`, 555M
- `god-molecule-leonida-laneD-dec20/repo-land` — mhvnsnt/God-Molecule-Show-Studio `11a28f04411d`, 553M
- `bannon-helper-dec20` — mhvnsnt/Bannon-game `eebfbbe70b92`, 416M
- `bannon-arena-shell-dec20` — mhvnsnt/Bannon-game `653226d9ea66`, 270M
- `cape-sable-eye-fix-dec20/cj` — mhvnsnt/cape-jones `e942a8601367`, 234M
- `cape-lock-holes-dec20/repo` — mhvnsnt/cape-jones `e942a8601367`, 169M
- `bannon-laneA-sentinel-dec20` — mhvnsnt/Bannon-game `d73edbff2a81`, 72M
- `bannon-physics-dec20/bannon` — mhvnsnt/Bannon-game `be1f1f48dc56`, 56M
- `bannon-integrate-dec20b` — mhvnsnt/Bannon-game `c6a6409e295e`, 36M
- `bannon-integrate-dec20c` — mhvnsnt/Bannon-game `46d440854d70`, 34M
- `leonida-living-landing-dec20/gm` — mhvnsnt/God-Molecule-Show-Studio `e0dc20e103ba`, 21M
- `leonida-living-landing-dec20/sr` — mhvnsnt/so-real `161e2acc5ea1`, 3M

Net df movement across the sweep: 101G/67% to 99G/66% while other lanes
kept writing. Largest remaining trees are active staging (XXXSL cloth/game,
Bannon, God Molecule lanes) whose intermediates are not verified on a repo
main; they stay until their lanes land them.

## Kept, honestly

- `workspace/browser_downloads/.../Lucia_V1.1.rar` (515M): source archive /
  GLB chunks still not verified on XXXSL-assets origin/main. Not deleted,
  not duplicated. Chunk-landing still owed by its owner lane.
- Wish x Note material: untouched, inventory-only.
- Dirty clones, clones with ignored local material, active render/build
  lanes, and staging trees not verified on main: kept. Nothing unverified
  was deleted in this pass.

## Repo landing state

- cape-jones main head verified at `9e955b270af8` before this audit landed;
  0 open pull requests, nothing clean waiting to merge there.
- This audit lands on cape-jones main as
  `docs/STORAGE-SWEEP-AUDIT-2026-12-20-1851.md` by the no-tap git-data
  route, with read-back byte verification.
