# HANDOFF — cn-gigaleak-gumball

**Last updated: 2026-11-22 (America/New_York).**
**Repo:** `mhvnsnt/cn-gigaleak-gumball` (PRIVATE, ~18 MB), default branch `main`.
**Purpose of this file:** any agent that picks up work here reads this FIRST, then the linked docs. It states what we've done, where we're at, and what we're working toward — so the owner can say "go to this repo, pick up the work" and you just know. Update this file in the same PR whenever the state changes (add, don't delete).

## 1. What this repo is

CN Gigaleak archive: Amazing World of Gumball production materials (study only). The Gumball production bible, guides, colour palettes, and the S2 rigs live here — in the tree (`Gumball_Bible_text.pdf`, `GUMBALL_GUIDE_2012_HR_text.pdf`, `COMPGUIDE_CHARACTERS.PDF`, `AWG_Colour_Palettes_001.pdf`) and in the releases. This is a STUDY repo: it feeds the shows' craft, it is not itself a show, and nothing in it is production art for a show.

**Study-only rule — read this before touching anything here:** leaked/gigaleak material is NEVER ingested into production. Study timing, structure, and technique only. Characters, art, names, dialogue, audio, and logos are never copied into show files. This rule is absolute and is not re-decided in a lane.

**One live consumer, as study only:** the Cape Jones 2D rig program studies the Gumball S2 `.fla` rigs (9 files) as the puppet-rig reference for the dance-capable Jones rig. The rigs are studied — the method is what gets used, never Gumball's art or characters.

## 2. Where we're at

### DONE
- **No-data-loss rules (2026-10-14, PR #2 merged):** NO-DATA-LOSS rules + deletion guard added; linked from agent docs.
- **Working method statement (2026-10-27):** `WORKING-METHOD.md` landed.
- **Releases:** `gumball-leak-v1` — Gumball Gigaleak, full 43.52 GB; `gumball-gap-fill-v1` — Gumball gap fill v1; `untagged-1676e192ae8c72e95791` — Gumball S2 Rigs, gigaleak pull v1.

### IN PROGRESS
- **Open PRs:** #3 (ANTI-CLOBBER LAW, owner 2026-10-17); #4 (ANTI-CLOBBER LAWS — the DXMMII 54k-file wipe). Same law filed twice — one lands, the other closes.
- Last push 2026-11-22 — the most recent activity in this batch, but no commit detail was recorded in the survey beyond the push date; check the latest commits first rather than assuming what changed.

### BLOCKED
- Nothing recorded as blocked.

## 3. What we're working toward

The Gumball study store staying complete, findable, and verifiable: the bible and guides in the tree, the full 43.52 GB pull and the S2 rigs in releases, every pull-back proven (a listing alone is not proof). Per the 2026-11-21 Cartoon Network audit, Gumball alone holds ~46 GB in draft releases across the repos — publishing those drafts is the owner's call, not a lane's. The rig study feeds the Cape Jones dance-capable rig; the method travels, the art never does.

## 4. Standing rules that apply here

- **Branch → PR → merge, always.** Never push to main directly. Add-only, zero-conflict PRs, no force pushes.
- **Checkpoint-and-save law:** CHECKPOINT.md first, update after every step; the repo is the save; resume, never restart.
- **No-temp-storage law:** nothing in /tmp or any wipeable location, ever. Everything goes straight into the repo or a durable folder the second it exists.
- **Study-only (absolute):** leaked material is never ingested into production. Study timing, structure, and technique only. Never copy characters, art, names, dialogue, audio, or logos into show files.
- **Anti-clobber / no-data-loss:** never wipe or overwrite another lane's work; the deletion guard stays on.
- **Pull-back proves it:** a pull counts only if it downloads and reassembles. A listing alone is not proof.

## 5. Key files and paths

| What | Where |
|---|---|
| Gumball Bible (read first) | `Gumball_Bible_text.pdf` |
| Guides + palettes | `GUMBALL_GUIDE_2012_HR_text.pdf`, `COMPGUIDE_CHARACTERS.PDF`, `AWG_Colour_Palettes_001.pdf` |
| Docs | `docs/` |
| Agent rules | `AGENTS.md`, `WORKING-METHOD.md` |
| The pulls themselves | Releases `gumball-leak-v1` (full 43.52 GB), `gumball-gap-fill-v1`, S2 Rigs pull v1 |
| Consumer (study only) | `mhvnsnt/cape-jones` 2D rig program — studies the S2 `.fla` rigs |
| Sibling study repos | `mhvnsnt/cn-gigaleak-cartoon-vault`, `mhvnsnt/cn-gigaleak-space-ghost`, `mhvnsnt/cn-gigaleak-teen-titans`, `mhvnsnt/cn-gigaleak-bonus-non-cn`, `mhvnsnt/cn-gigaleak-documents-archive` |

## 6. Open decisions needing the owner

- **Publishing draft releases:** Gumball holds ~46 GB in drafts per the 2026-11-21 audit — publishing is his call, not a lane's.
- **#3 vs #4:** the same anti-clobber law filed twice — which one lands. A lead can pick.
- **What gets pulled next:** the next Gumball batch to catalogue — his call on priority.

## 7. How to pick up

1. Read this HANDOFF.md first, then the Gumball Bible and `README.md`.
2. Check the latest commits (last push 2026-11-22) before assuming anything about current state.
3. Verify a release pulls back before claiming anything about it. If it doesn't, stop and write the gap down here.
4. Study from it, never ingest from it. Land work branch → PR → merge, add-only.
5. Update this HANDOFF.md in the same PR when the state changes.

<!-- STANDING-RULES-2026-12-16 -->
## Standing rules (owner, 2026-12-16 — correct by default, never make him repeat these)

- 2D IS 2D, 3D IS 3D LAW (user, 2026-12-16): across all show/cartoon/anime repos, 2D and 3D versions stay separate unless he merges them. Some shows are 2D-only, some 3D-only, some (e.g. Cape Jones) have both. 2D means real 2D animation: drawings, Grease Pencil rigs, generated images/frames and video made the 2D way. 3D means real 3D models/rigs animated the 3D way. Never present 3D from a flat angle or 2.5D as the 2D version, and never present 2D/2.5D as the 3D version. Higgsfield/Kling 4.5/Wan/GPT-6.3 Astra (reel 2026-12-16) get researched, pulled in and wired into all show/cartoon/anime repos under this law: generated video is a 2D-route tool (panels/frames to shots, Grease Pencil cleanup/rigs) and, for 3D shows, previz/reference/inserts only; final 3D stays real 3D rigs in Godot/Blender.

- FINISH FIRST LAW (user, 2026-12-16, all games/shows/everything): agents keep building pipelines, tests, inventories and fixes around the work instead of finishing anything; an animator/studio would have finished Episode 1 by now, AI is supposed to help not hinder, and he has nothing finished to show. From now on every project drives ONE locked-scope finished thing first (rough cut episode, playable match/build) with draft-first proof he can watch/play, polish after. No new pipeline/inventory/perfection lane may jump ahead of the finishable deliverable; reports lead with the finished/watchable/playable thing or exactly what blocks it.

- READY BEFORE CREDITS (user, 2026-12-16): never spend generation credits/money until everything is ready first (script locked, model sheets, start/end frames, prompts, voice, edit timeline) and shown to him; jumping the gun and spending to do it wrong is the failure he keeps catching. Prefer free top-level routes that do as good or better (open weights, daily free tiers) before paid credits.

- ACCOUNTS/TOOLS WIRED INTO REPOS (user, 2026-12-16): everything that can go into show/game work (tools, accounts he authorises, credit routes, top industry-standard method) gets wired directly inside the repos as a non-secret registry/pipeline pack, so he never has to repeat "go get this, go use this, find the best way" to agents again. He has Google AI Pro Flow credits, including a second Google account Marquise Whitaker Gmail account with way more Flow/Veo credits; Higgsfield free account holds 10 welcome credits untouched. No passwords/credential values in repos, ever; saved logins stay in Secure Vault, agent clicks Google/account/Continue.

- CORRECT BY DEFAULT (user, 2026-12-16): work should be done so correct that all he has to do is come in with new ideas. He should not still be repeating something said three months ago a hundred times a day. Every standing rule is applied without being re-asked, checked against the repos/memory/registry before acting and before reporting; if he has to repeat a rule, that is an agent failure to record and fix permanently, not a new instruction.

Tools/accounts registry: docs/higgsfield-anime-pipeline/TOOLS_AND_ACCOUNTS.md in show repos (Flow Pro primary incl. Marquise Whitaker Gmail Pro pool, Higgsfield free 10cr held). Anti-slop: locked model sheets, storyboard start/end frames, Frames-to-Video + Ingredients, one action per short shot, draft-select-retake, Grease Pencil cleanup, edit/sound/captions; never one-prompt text-to-video as finished shot.
<!-- /STANDING-RULES-2026-12-16 -->
