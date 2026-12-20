# CI rig-gate status (Dec 20 2026) — NOT ACTIVE, exact blocker

The permanent-lock CI workflow is NOT active on GitHub. Do not claim it is.

- Intended file: `.github/workflows/rig-gate.yml` (copy kept at
  `production/scenes/afrobeatz-intro-v4/rig-gate-workflow.yml`, inactive
  there — GitHub only runs workflows under `.github/workflows/`).
- Blocker: the established git-data API token (`gh`, account mhvnsnt) has
  OAuth scopes `gist, read:org, repo` — no `workflow` scope. GitHub refuses
  create/update of `.github/workflows/*` without it (404 on ref update).
  Same token via git push is refused for workflow files for the same reason.
- Lawful routes tried Dec 20: git-data API (established landing route),
  token scope check (`gh auth status` / `X-OAuth-Scopes`), GitHub App
  connector route (Dec 20 attempt: 403 Resource not accessible by
  integration on PUT .github/workflows/rig-gate.yml). Both lawful routes
  refused; activation needs the owner
  to grant `workflow` scope once (gh auth refresh -s workflow) or paste
  the yml in the GitHub web UI — one-time, then CI runs every push/PR.
- Until then enforcement that IS active: `.githooks/pre-commit`
  (enable once per clone: `git config core.hooksPath .githooks`) running
  `tools/rig/permanent_lock_gate.py` on AfroBeatz v7 + Jerome v3 +
  BROTHERMAN v17 gate jsons, plus the gate asserted in rig builds.
  Pre-commit proof (Dec 20, this lane): gate PASS on all three canonical
  gate jsons; regressed fixture FAILs (border/baby-hand/junction/overlap).
- Canonical-schema gates in CI list: AfroBeatz rig-v7, Jerome rig-v3,
  BROTHERMAN full-gp-v17. Approved BROTHERMAN v16 gate is NOT in the list:
  its junction bg=1 at 5 poses (gate allowed <=2) fails strict lock;
  v17 candidate closes it to 0, NOT APPROVED pending owner verdict.
  Legacy gate jsons without canonical fields fail closed in the gate;
  they are not silently passed and not added to CI until normalized.
