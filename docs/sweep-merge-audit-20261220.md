# Cape Jones Sweep + Merge-Clean Audit — 2026-12-20

Owner order: keep working everything, nothing hostage, push main merged every chat, don't repeat. Conservative sweep: delete ONLY verified repo-landed local copies; never unverified / in-progress / owner files; ambiguous = keep.

## Disk
- Before: 150G total, 96G used, 54G available (65%).
- After sweep: 54G available (65%). Parallel lanes were actively writing during the audit, so total cape-* staging grew despite the sweep.
- cape-* staging at audit start: ~4.54 GB across 62 dirs; 63 dirs at audit end (new active lane dirs appeared during audit).

## Sweep method (verification)
- Fetched mhvnsnt/cape-jones main recursive tree via authenticated GitHub API (53,952 entries, truncated=true, 43,442 blobs). Presence in that tree is proof of landing; absence is NOT proof (truncation), so absence = keep.
- For every file in every cape-* staging dir (excluding .git/venv/__pycache__/node_modules), computed the git blob SHA-1 and checked membership in the main tree blob set.
- Only dirs with 100% of files (and bytes) verified on main, not modified today, and superseded by later versions were deleted.

## Deleted (verified 100% on main) — 20,241,276 bytes freed (~20.2 MB)
- cape-brotherman-gp-full-dec19 — 33/33 files, 8,038,393 B, superseded by gp v5-v15 chain.
- cape-brotherman-gp-v5-dec19 — 44/44 files, 9,486,675 B, superseded by gp v6-v15.
- cape-scene-afrobeatz-intro-dec19 — 11/11 files, 2,716,208 B, superseded by intro v2/v3/v4.

## Kept, and why (plain reasons)
- cape-velvet-golden-dec19 (36/36 verified, 0.9 MB): APPROVED PERFECT golden rig source; kept as local source despite verified landing — trivial size, high reuse.
- cape-jones-music-land (56/57 files, ~100% bytes): modified minutes before audit end — active parallel lane, in-progress. Never delete active work.
- cape-brotherman-golden-v2-dec19 (74/77), cape-voice-music-dec19 (3/4): not 100% verified — ambiguous, keep.
- Everything else: partial or 0% blob match against the (truncated) main tree, so landing of the full local copy is unverified — keep. Largest kept: cape-dance-upgrade-dec19 811M (5% bytes verified), cape-pantera-round8 587M (21%), cape-dance-cutscene-dec19 316M (3%), cape-laneD-brotherman 269M (contains venv/dl, excluded from hashing), cape-fight-v2-dec19 251M (28%), cape-walk-cape-fix-dec19 197M (0%), cape-scene-afrobeatz-intro-v2/v3/v4 ~195-198M each (2-3%; frames/ intermediates not landed — only final scene files land), cape-afrobeatz-dec19 154M (35%).
- Note: most staging dirs contain frames/, intermediates, venvs and logs that are intentionally not landed; only final deliverables land on main. That is why full-dir verification rarely reaches 100%, and why the conservative rule keeps them. Freeing the big dirs safely requires per-lane confirmation that intermediates are disposable, or landing them — not a blind sweep.

## Open PR audit (mhvnsnt/cape-jones)
- At audit start: 1 open PR — #488 "Runner + agent ping check 2026-12-20 (0 self-hosted)", non-draft, 1 file added (docs/runner-ping-check-20261220.md, +21/-0, 0 deletions), mergeable_state unstable / checks pending at first check. Held at that moment: checks had not yet passed, and the PR body itself required checks run/pass before merge.
- During audit: cast check completed success and #488 was merged by its own lane — merged_at 2026-12-20T18:09:31Z, merge commit b0cfa20953e950f38337c280a4d48ad049bd18ca, which is current main.
- At audit end: 0 open PRs. Nothing held, nothing draft, nothing deletion-bearing, nothing superseded left open. No blind merges performed by this audit; the one clean PR merged through its own lane after its check passed.

## Landing
- This audit doc landed direct to main via authenticated GitHub git blob/tree/commit API (the established cape-jones landing method), 0 deletions, verified on origin/main after landing (commit recorded in the landing report).
