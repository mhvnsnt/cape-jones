# Repo audit Dec 21 2026 13:59 CST — nothing held hostage

Owner order (verbatim): "And make sure you're getting all this pushed and merged cleanly into the repo all your work and all the conversations and everything on the computer nothing held hostage in the home hatch or secret folders or anywhere on your computer. Everything into the repos."

## State at audit
- Disk: 97G/150G used (65%), 53G free.
- cape-jones main head at audit start: 3a9fd56e4331 (studio system).
- GitHub API core remaining at audit: 4852/5000, resets ~14:52 CST. Blob-per-file landing of the two big FLA packs exceeds one rate window; they land sequentially, never faked as landed before read-back.
- Local git clone route: blobless sparse clone content failed an execution-risk check; clone deleted, no git commands run inside it. Landing continues via GitHub git-data API (batched blobs/tree/commit/non-force ref), the established no-tap route.

## Unlanded Cape Jones work found locally, and disposition
1. `cape-clean-alpha-dec20` — clean-alpha FLA, 8 characters 40/40. BROTHERMAN/Cape/Roxie landed Dec 20 (rate limit stopped the rest). This audit lands Velvet, Sable, AfroBeatz, Jerome, Pantera-2D + docs sequentially via its land.py. Velvet verified on main during this audit.
2. `cape-clean-fla-giga-dec20` — 5,520 files / 659MB local (5,108 labeled pieces + 320 GP overlays + study/proof). NOT yet on main; individual-file landing needs ~5,430 API calls, more than one rate window. Exact next command after reset: `python3 ~/workspace/cape-clean-fla-giga-dec20/land.py`. Until read-back verifies, it is NOT landed and must not be swept.
3. `cape-source-rig-room-dec21` — source rigs/settings report + Blender rig-room .blend + proof, being built by its own lane at audit time (files written 14:00-14:02 CST). That lane lands it; this audit does not race it.
4. Conversations: verbatim log for Dec 21 13:27-13:59 orders appended with this audit (`docs/verbatim-log/cape-jones-repo-audit-dec21-1359.md`). Earlier Dec 14-20 backfill and per-turn parts already on main.
5. Everything else under `cape-*` in workspace (~140 dirs) is local working copies of packs already landed on main in their own lanes (rigs, scenes, spherical, timeline-projects, studio, vocal packs), plus regenerable caches (cape-measure-dec20-venv 1.1GB). Verified-in-repo copies are sweep candidates under the storage-sweep rule; unverified/in-progress/active-lane dirs are never swept. Other projects' dirs (bannon-*, god-molecule-*, wh*, xxxsl-*) belong to their own chats/repos and are landed by those lanes; this audit does not touch them.

## Rules restated
- Finished work lands repo main same session, read-back verified, findable (AGENT_COMMS / WHERE-IS-EVERYTHING / AGENT-PING).
- Nothing finished only in home/hidden/temp/downloads. Secrets never land (tokens stay in secure storage, never in repo).
- Exact states only: staged/local is not landed; rate-limited is named with the exact resume command.
