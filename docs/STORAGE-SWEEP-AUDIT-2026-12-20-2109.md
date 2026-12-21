# Storage sweep audit — Dec 20, 2026 21:09 CST

Owner asked whether local storage is being cleared into the repos as work proceeds.

## Honest state at audit

- Disk: 104G used / 150G, 69%, 47G free. Above the 60% pause line, so sweep stays active; near the ~104G quota where writes have blocked before, so verified sweeping matters now.
- The 2-minute local runner had died: last log line 2026-12-21T02:21:58Z (20:21 CST), nothing for ~50 minutes. Root cause found on restart: its workspace-wide `find -maxdepth 6` scan took over 6 minutes across 601 workspace directories and starved the 120-second log cycle.
- Fix applied same session: sweep bounded to regenerable caches only (`__pycache__` maxdepth 3 with 30s timeout, old /tmp files with 20s timeout), log line guaranteed every cycle. Runner restarted and verified logging again 2026-12-21T03:27:37Z. Thresholds unchanged: active while filling or above 75%, quota guard at >=100G used, pause beneath 60%, resume above.
- The runner never deletes unverified or in-progress work, staging, clones, or Wish x Note. Verified-copy sweeping of clones/staging remains an agent action per landing: land on origin/main, verify read-back, then sweep the local copy.

## Checked and kept (not swept, with reason)

- Ten Dec 20 Bannon-game clones checked (visuals, playable, integrate-dec20a, integrate-final, crowd-dec20b, archive-dec20b, moves-dec20b, bound-bf01, nameplate, orbit-dec20b): every one dirty or carrying untracked proof/assets/clip-root material. None clean, none swept. Their owning lanes must land and verify before any local copy comes off disk.
- `cape-measure-dec20-venv` 1.1G and `~/.cache/rtmlib` 458M: the wired DWPose measurement tool and model cache for the measured rig pipeline, in active use tonight. Kept.
- Active Cape Jones staging lanes (spherical FLA, Pantera attires, 40-cell, no-pupils rig): in progress, kept until landed and verified on main.
- Wish x Note: untouched, inventory-only.
- browser_downloads: 515M per runner log, includes material not verified on a repo main; kept until its owning lane lands it verified.

## Rule going forward

Every lane: finished work lands repo main same session, verified on origin/main, then the verified local copy is swept off disk. Nothing unverified, active, or unique is ever deleted to make space. Sweep runner logs every 2 minutes while disk is above 60% or filling.
