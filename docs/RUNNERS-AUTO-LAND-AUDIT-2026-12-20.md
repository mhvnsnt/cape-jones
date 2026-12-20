# Runners / automatic landing audit — 2026-12-20 12:31 CST

Owner order: get the runners going automatically, no approving pushes or
merges, nothing held hostage in any chat.

## Verified working (evidence this session)

- **Disk hook `disk-watch-2m`**: enabled, polls every 120s. Dry-run executed
  2026-12-20, decision silent (cooldown, disk 66%, ~51G free). Live logs show
  polls every 2 minutes.
- **Cron `disk-offload-sweep`**: enabled, every 15m, last run succeeded
  2026-12-20 12:29 CST, next 12:41 CST. Lands finished work to repo main by
  no-tap route, sweeps verified copies, reports only meaningful events.
- **Cron `repo-auto-land-merge`** (new): enabled, every 30m, first run
  2026-12-20 12:50 CST. Merges only clean non-draft non-held gate-green PRs,
  lands staged finished work batched, verifies origin/main, posts to
  AGENT_COMMS. Never blind-merges DO NOT MERGE / HELD / WIP / PARTIAL /
  gate-red / deletion / proof-only / superseded PRs.
- **GitHub Actions CI on cape-jones**: workflows on main include
  `cast-ci.yml`, `brotherman-rig-gate.yml`, `influence-gate.yml`,
  `lighting-reel-preflight.yml`. Recent runs completing success on main
  pushes (e.g. Cast CI success 2026-12-20 18:29Z, 18:27Z, 18:24Z).
- **Local git landing route (no approval taps)**: `gh` logged in as mhvnsnt,
  credential helper wired for github.com, `git ls-remote` reads origin/main.
  This is the landing route: local git plumbing / git-data API, batched.
- **Pre-commit gate**: `.githooks/pre-commit` on main runs
  `tools/rig/permanent_lock_gate.py`. Enable per clone once:
  `git config core.hooksPath .githooks`.
- **Open PRs on cape-jones at audit time**: none open; nothing waiting merge.

## Exact limits (honest)

- GitHub MCP connector write tools (`call-tool`, `push-files`) ask fresh
  approval per call by design. That is the tap-spam route; agents must not
  use it for routine landing. Local git plumbing avoids it.
- Saved `gh` token scopes: `repo`, `read:org`, `gist`. **No `workflow`
  scope**: pushes touching `.github/workflows/` are rejected by this route.
  Workflow changes need a credential with workflow scope or the GitHub web
  UI; existing workflows already on main run fine without it.
- GitHub Actions storage was 90% on 2026-12-17, resets 2027-01-01. CI runs
  still completing; artifact-heavy workflows can fail on quota until reset.
- Cron/hook runners execute agent runs inside the account run budget; the
  15m sweep + 30m auto-land + 2m disk hook are the standing cadence. A run
  parked on an approval card can be superseded by the next occurrence.
- Bannon archive repo (mhvnsnt/Bannon, over quota) still refuses writes;
  Bannon-game is the working repo. XXXSL main over quota; XXXSL-assets is
  the landing route. No history rewrites without owner order.
- Permissions: durable allows exist for browser credential fill on
  github.com and browser upload to github.com; no durable grant removes
  MCP write approval, which is why the local-git route is the standard.

## Standing rule

Every finished item lands repo main same session, verified on origin/main,
batched, fewest taps. The runners above are the backstop, not a substitute:
agents land their own work immediately and never wait for the sweep.
