# HANDOFF — CN Gigaleak: Foster's Home for Imaginary Friends

**Last updated: 2026-11-22 (America/New_York).**
**Repo:** `mhvnsnt/cn-gigaleak-fosters-home` (PRIVATE), default branch `main`.
**Purpose of this file:** any agent that picks up work here reads this FIRST, then the linked docs. It states what we've done, where we're at, and what we're working toward — so the owner can say "go to this repo, pick up the work" and you just know. Update this file in the same PR whenever the state changes (add, don't delete).

## 1. What this repo is

A **study-only** archive of Foster's Home for Imaginary Friends production materials from the Cartoon Network gigaleak (October 2026). The repo itself is small (about 8 KB: README, `docs/`, `AGENTS.md`, `WORKING-METHOD.md`). The archive lives in Releases — nine of them, the most in this batch.

**Study-only, stated plainly:** leaked/gigaleak material is NEVER ingested into production. Characters, logos, names, dialogue, audio, and artwork are NEVER copied into show files. Study timing, exposure, cutting, and layer structure only — how the show was built, not its assets.

The archive: `FOSTERS.zip` (4.37 GB), source Internet Archive item `fosters_20261011` (https://archive.org/download/fosters_20261011/).

**Study focus (per README):** Flash puppet pipeline.

This is the content repo of the Foster's pair. Its twin, `mhvnsnt/cn-gigaleak-fosters`, is a 1 KB pointer repo with no releases — this repo is the one that holds the material.

## 2. Where we're at

### DONE
- **Repo created (2026-10-12).** Description: "CN Gigaleak archive: fosters-home production materials (study only)".
- **Nine releases:** `frankie-rig-fla-v1`, `fosters-cnleaks-main-v1`, `fosters-cnleaks-007-v1`, `fosters-cnleaks-006-v1`, `fosters-cnleaks-002-v1`, `fosters-001-cowchicken-v1`, `fosters-flash-v1`, `fosters-complete-v1`, `fosters-7z-v1` — including a Frankie rig `.fla` release and the CNleaks pulls.
- **No-data-loss rules (2026-10-14, PR #1 merged):** `docs` — deletion guard + NO-DATA-LOSS rules, linked from the agent docs.
- **Anti-clobber docs (2026-10-17):** `AGENTS.md` with the owner's anti-clobber laws, and `WORKING-METHOD.md`. Last commit 2026-10-27 ("Add working method statement").
- **This HANDOFF.md (2026-11-22, owner order):** the repo pickup doc.

### IN PROGRESS
- Nothing in progress. No active work lane.

### BLOCKED
- **Two stale open PRs from 2026-10-17, still open:** #2 "law: ANTI-CLOBBER LAW (owner 2026-10-17)" and #3 "ANTI-CLOBBER LAWS (owner 2026-10-17 — the DXMMII 54k-file wi…". They are law PRs, not content work. Whether they merge or close is the owner's call — see §6. Do not merge them in a lane.

## 3. What we're working toward

Foster's Home is the Flash-puppet reference: how a show builds a huge cast of one-off imaginary friends as reusable puppets, and how a rig (like the Frankie `.fla` in the releases) is built to be posed fast. The goal is a study pass — puppet construction, rig reuse, how a one-off character is designed to be animatable — and write the findings down as method our own shows can use, without copying anything from it.

**The bar for done:** a short study note in this repo (puppet / rig findings, with timecodes, no copied art) that a production lane can actually use. Nothing is owed right now — the study pass has not been ordered yet.

## 4. Standing rules that apply here

- **Study-only, always.** Leaked/gigaleak material is NEVER ingested into production. No characters, logos, names, dialogue, audio, or artwork from this repo ever goes into a show file. Study timing, exposure, cutting, and layer structure only.
- **Branch → PR → merge, always.** Never push to main directly. Add-only, zero-conflict PRs, no force pushes.
- **Checkpoint-and-save law:** CHECKPOINT.md first, update after every step; the repo is the save; resume, never restart.
- **No-temp-storage law:** nothing in /tmp or any wipeable location, ever. Everything goes straight into the repo or a durable folder the second it exists.
- **Real-source-only:** study comes from the actual production files, not from memory or lookalikes. If a claim can't be pointed at in the archive, don't make it.
- **Private repo — stays private.** Do not make it public, do not share the archive outside the owner's repos.
- **Never kill in-progress work.** Never delete archive files or other lanes' work without the standing verification rules.

## 5. Key files and paths

| What | Where |
|---|---|
| This pickup doc | `HANDOFF.md` |
| Readme (archive, source, study focus) | `README.md` |
| Working method | `WORKING-METHOD.md` |
| Agent rules (anti-clobber laws) | `AGENTS.md` |
| Notes and rules docs | `docs/` |
| The archive (9 releases, incl. Frankie rig .fla) | Releases `fosters-complete-v1`, `frankie-rig-fla-v1`, `fosters-flash-v1`, `fosters-cnleaks-main-v1`, `fosters-cnleaks-007-v1`, `fosters-cnleaks-006-v1`, `fosters-cnleaks-002-v1`, `fosters-001-cowchicken-v1`, `fosters-7z-v1` |
| Pointer twin (no releases — not the material) | `mhvnsnt/cn-gigaleak-fosters` |

## 6. Open decisions needing the owner

- **Stale law PRs #2 and #3 (2026-10-17):** merge them or close them? They carry the anti-clobber laws, which already live in `AGENTS.md` on main. His call — lanes do not merge law PRs on their own.
- **Study pass or not?** Nobody has ordered a written Foster's Home study yet. If he wants one, he says what to study — lanes do not pick it themselves.
- **Nothing else is open.** No publish or deletion decision is pending.

## 7. How to pick up

1. Read this HANDOFF.md first, then `README.md` and `WORKING-METHOD.md`.
2. The archive is in the nine Releases (start with `fosters-complete-v1`; the Frankie rig is in `frankie-rig-fla-v1`). Do not re-download what is already here.
3. Check what other agents are already doing before starting anything (never start a duplicate session).
4. Resume from the stated next step — never restart, never re-derive finished work.
5. Land work branch → PR → merge, add-only. Stage finished work to the repo as it lands.
6. Update this HANDOFF.md in the same PR when the state changes. Verify with your own eyes before claiming anything done. Report true counts honestly.

<!-- STANDING-RULES-2026-12-16 -->
## Standing rules (owner, 2026-12-16 — correct by default, never make him repeat these)

- 2D IS 2D, 3D IS 3D LAW (user, 2026-12-16): across all show/cartoon/anime repos, 2D and 3D versions stay separate unless he merges them. Some shows are 2D-only, some 3D-only, some (e.g. Cape Jones) have both. 2D means real 2D animation: drawings, Grease Pencil rigs, generated images/frames and video made the 2D way. 3D means real 3D models/rigs animated the 3D way. Never present 3D from a flat angle or 2.5D as the 2D version, and never present 2D/2.5D as the 3D version. Higgsfield/Kling 4.5/Wan/GPT-6.3 Astra (reel 2026-12-16) get researched, pulled in and wired into all show/cartoon/anime repos under this law: generated video is a 2D-route tool (panels/frames to shots, Grease Pencil cleanup/rigs) and, for 3D shows, previz/reference/inserts only; final 3D stays real 3D rigs in Godot/Blender.

- FINISH FIRST LAW (user, 2026-12-16, all games/shows/everything): agents keep building pipelines, tests, inventories and fixes around the work instead of finishing anything; an animator/studio would have finished Episode 1 by now, AI is supposed to help not hinder, and he has nothing finished to show. From now on every project drives ONE locked-scope finished thing first (rough cut episode, playable match/build) with draft-first proof he can watch/play, polish after. No new pipeline/inventory/perfection lane may jump ahead of the finishable deliverable; reports lead with the finished/watchable/playable thing or exactly what blocks it.

- READY BEFORE CREDITS (user, 2026-12-16): never spend generation credits/money until everything is ready first (script locked, model sheets, start/end frames, prompts, voice, edit timeline) and shown to him; jumping the gun and spending to do it wrong is the failure he keeps catching. Prefer free top-level routes that do as good or better (open weights, daily free tiers) before paid credits.

- ACCOUNTS/TOOLS WIRED INTO REPOS (user, 2026-12-16): everything that can go into show/game work (tools, accounts he authorises, credit routes, top industry-standard method) gets wired directly inside the repos as a non-secret registry/pipeline pack, so he never has to repeat "go get this, go use this, find the best way" to agents again. He has Google AI Pro Flow credits, including a second Google account Marquise Whitaker Gmail account with way more Flow/Veo credits; Higgsfield free account holds 10 welcome credits untouched. No passwords/credential values in repos, ever; saved logins stay in Secure Vault, agent clicks Google/account/Continue.

- CORRECT BY DEFAULT (user, 2026-12-16): work should be done so correct that all he has to do is come in with new ideas. He should not still be repeating something said three months ago a hundred times a day. Every standing rule is applied without being re-asked, checked against the repos/memory/registry before acting and before reporting; if he has to repeat a rule, that is an agent failure to record and fix permanently, not a new instruction.

Tools/accounts registry: docs/higgsfield-anime-pipeline/TOOLS_AND_ACCOUNTS.md in show repos (Flow Pro primary incl. Marquise Whitaker Gmail Pro pool, Higgsfield free 10cr held). Anti-slop: locked model sheets, storyboard start/end frames, Frames-to-Video + Ingredients, one action per short shot, draft-select-retake, Grease Pencil cleanup, edit/sound/captions; never one-prompt text-to-video as finished shot.
<!-- /STANDING-RULES-2026-12-16 -->
