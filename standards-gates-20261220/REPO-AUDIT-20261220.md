# Repo audit — 2026-12-20 (live, plain words)

Checked live on GitHub on 2026-12-20 at about 11:06–11:11 AM CST (America/Chicago)
through the authenticated GitHub helper (read-only). All times below are Chicago time.
The stale Oct 31 local clone was not used as current.

## The short answer

- **cape-jones (the show): work landed TODAY, 2026-12-20, at 10:36 AM CST.**
  The newest work is character rigs (AfroBeatz v7, BROTHERMAN v15, Jerome v3),
  a cold-open scene cut, and a music beat — all pushed straight to main today,
  after the last merged pull request yesterday (Dec 19).
- **western-heart (the game): last work on main was 2026-12-18 at 5:32 PM CST**
  (about 2 days ago). Nothing has landed on main since. There are **38 pull
  requests still open**, the newest from Dec 5 and the oldest from Oct 15.
- **The "Western Heart cut": no episode/video cut for Western Heart was found**
  in either repo or on local disc (details below). Western Heart has short
  proof-render videos of fighters, not an assembled cut. The actual episode
  cut that exists is in cape-jones: the CJ01–CJ30 clean episode from Nov 1,
  plus newer scene cuts (Purple Lot v4 on Dec 18, cold open v6 today).

---

## 1. mhvnsnt/cape-jones

- Public repo, about 8.1 GiB. Main branch: `main`.
- **Main head: `1a48af3122703046c14c13c8588f7c42a99f9dc8`**
- **Last commit: 2026-12-20 10:36 AM CST, author mhvnsnt**
  "AfroBeatz rig v7 candidate wrist attachment sensed centroid flush universal
  standard gate PASS face chain unchanged"
- Last push to the repo: 2026-12-20 10:36 AM CST (same work).
- Open pull requests: **0**. Open issues: **0**.
- Note: today's work went straight to main as commits, not through pull
  requests. The last merged PR was Dec 19. There were 100+ commits on main
  since Dec 18 evening alone (first 100 checked reach back only to
  Dec 18 10:48 PM CST).

### Last 10 commits on main

| When (CST) | Commit | What |
|---|---|---|
| Dec 20 10:36 AM | 1a48af31 | AfroBeatz rig v7 candidate, wrist attachment, gate PASS |
| Dec 20 10:33 AM | 860dda38 | Cold open correct cut: v6 approved, title card fade on v6 |
| Dec 20 10:32 AM | d4977f54 | BROTHERMAN v15 wrist centering + perfect-first-version rig standard |
| Dec 20 10:27 AM | 9a22561a | Jerome rig v3, no-crop window gate PASS, NOT APPROVED |
| Dec 20 10:08 AM | 65851875 | Rig approval status Dec 20 (approved / superseded / pending) |
| Dec 20 9:30 AM | 68d27897 | Nosferatu beat: vocal-ready MP3, NOT APPROVED, pending ear verdict |
| Dec 20 9:30 AM | f4a113c1 | Nosferatu beat: master MP3, NOT APPROVED |
| Dec 20 9:29 AM | 53c0d75a | Nosferatu beat: make_beat.py, NOT APPROVED |
| Dec 20 9:29 AM | 7b88539c | Nosferatu beat: README, NOT APPROVED |
| Dec 20 2:05 AM | 961c3b82 | AfroBeatz rig v6 candidate, gate PASS |

All by mhvnsnt.

### Most recent files added (last 5 commits)

- **AfroBeatz rig v7** (49 files, 0 deletions): `production/characters/afrobeatz/rig-v7/`
  — body/head/eye/mouth/hand/forearm/sleeve/fist pieces, grease-pencil sheets,
  HAND-STANDARD.md, WRIST-STANDARD.md, proof poses and gate JSON; plus updates
  to `docs/APPROVAL-REGISTRY.md` and `docs/UNIVERSAL-RIG-GATE.md`.
- **Cold open cut** (4 files): `production/cold-open-pensive-window/scene-titlecard-fade/`
  — README, contact sheet, and the v6 title-card-fade video split in two parts
  (`pensive-window-v6-titlecard-fade.mp4.part-aa` / `.part-ab`).
- **BROTHERMAN v15** (61 files): `production/2d-parking-lot/brotherman-fla/full-gp-v15/`
  — full piece set (boots, face/viseme set, eyes, hands, heads, mouths),
  build script, README; plus `docs/PERFECT-FIRST-VERSION-RIG-STANDARD.md`.
- **Jerome rig v3** (33 files): `production/characters/jerome/rig-v3/` — pieces,
  grease-pencil sheets, no-crop gate script, proof video
  `renders/jerome-rig-v3-nocrop-proof.mp4`; plus `docs/NO-CROP-WINDOW-LAW.md`
  and a gate tool in `tools/rig/`.
- **Approval status** (1 file): `docs/RIG-APPROVAL-STATUS-DEC20.md`.

So the most recent stuff lives in `production/characters/`,
`production/2d-parking-lot/`, and `production/cold-open-pensive-window/`.

### Last 10 merged pull requests

| PR | Merged (CST) | Title |
|---|---|---|
| #477 | Dec 19 1:22 PM | Purple Lot 3D round 1: build, render, grade, floor gate (render in progress) |
| #476 | Dec 18 11:59 AM | Purple Lot v5: v4 floor gate, Marq's line at 15.8 s, mouth retimed |
| #475 | Dec 18 11:31 AM | Purple Lot: Blender + Grease Pencil figure pass video |
| #474 | Dec 18 11:27 AM | Purple Lot round 4: v4 cut, standalone + TRIPPEDD deliverables, proof |
| #473 | Dec 18 11:20 AM | Purple Lot round 4: color key relight, Blender/Grease Pencil lane, Tahoma XDTS, track, gates |
| #472 | Dec 18 10:42 AM | Purple Lot 2D round 3: hand-piece swap for the glove gag, drawn mouth set |
| #471 | Dec 18 10:18 AM | Dev log: push all clean work every turn (Marq, verbatim) |
| #470 | Dec 18 10:09 AM | Purple Lot 2D: 2D rig, cape collar behind the torso, layer and cowl gate |
| #429 | Dec 14 2:27 PM | AnimLab smoke verdict: PROVEN placement + export (kernels v4–v15), peg partial |
| #469 | Dec 14 1:19 PM | Purple Lot: 2D test cut on the clean-sliced rig |

Open PRs: **none (0)**. Nothing is waiting in PR form; today's rigs/beat are
on main but several are marked NOT APPROVED / pending Mars's verdict in their
own commit messages (Jerome v3, Nosferatu beat) — that approval step is the
owed part, not the landing.

---

## 2. mhvnsnt/western-heart

- Public repo, about 25.6 GiB. Main branch: `main`.
- **Main head: `601d00f6f73ff8d11ccac7429d17c5196ebe16b6`**
- **Last commit on main: 2026-12-18 5:32 PM CST, author mhvnsnt**
  "Merge pull request #1919 from handoff/spawn-repos-20261214"
  (added `docs/HANDOFF_2026-12-14.md`).
- Last push anywhere in the repo: Dec 18 6:01 PM CST — about 29 minutes after
  the last main commit, so something was pushed to a branch then; this audit
  did not identify which branch.
- **No work has landed on main since Dec 18** (18 commits total on main since
  Dec 18 midnight UTC, all on Dec 18).
- Open pull requests: **38** (7 drafts, 31 ready). Open issues: 3 real issues
  (#1545 PR Status Board, updated Dec 18; #1901 Dec 9; #866 Nov 5);
  GitHub's open count of 41 = 38 PRs + 3 issues.

### Last 10 commits on main

| When (CST) | Commit | Author | What |
|---|---|---|---|
| Dec 18 5:32 PM | 601d00f6 | mhvnsnt | Merge PR #1919 (handoff doc) |
| Dec 18 5:32 PM | 84ce7ce1 | mhvnsnt | Merge PR #1835 (Kutz Chordz canon) |
| Dec 18 5:32 PM | eeb7479e | mhvnsnt | Merge PR #1072 (music rotation pools) |
| Dec 18 11:57 AM | 74efb33b | mhvnsnt | Merge PR #1914: knee-hinge leg fix, textured gated renders, roster leg audit, T7 reactions |
| Dec 18 11:19 AM | 0eb0fba9 | Claude | Handoff note: stale T7 code-map line, both open |
| Dec 18 11:19 AM | 648a42af | Claude | Revert of the Star/Xiaoyu code-map fix |
| Dec 18 11:14 AM | d3f6f4c4 | Claude | T7 code map: Star under Eddy, not Xiaoyu |
| Dec 18 10:59 AM | ee673bd2 | Claude | SHA-256 manifests for Nov 15 / Dec 14 / Dec 18 proof renders |
| Dec 18 10:46 AM | 49db4fde | Claude | Test fix: bf-maime select portrait, stance tests |
| Dec 18 10:37 AM | 018a4e2b | Claude | Canon-gate layout fix; roster leg gate (fail frames 479 → 324) |

### Most recent files added (last 5 commits)

- `docs/HANDOFF_2026-12-14.md` (PR #1919 merge).
- `roster/chordz/CANON.md` updated (PR #1835 merge).
- Music wiring (PR #1072 merge, 9 files): `docs/research/TEKKEN-ALL-GAMES-MUSIC-SYSTEMS-2026-10-24.md`,
  `game/data/music-library.json`, `game/js/music.js`, music tests, GPU track tools.
- The big one (PR #1914 merge, 300 files): canon/worklog updates, moveset
  coverage docs and archived pre-strip movesets under `docs/`, handoff doc,
  and dated proof renders under `docs/proof/2026-11-15/`, `docs/proof/2026-12-14/`
  (including fighter proof MP4s and sheets, e.g. burger-bob-t7).
- `docs/handoff/HANDOFF-2026-12-14-rig-anim-thread.md` updated.

So the most recent stuff lives in `docs/` (handoffs, proof renders, canon),
`roster/`, and `game/` music wiring. It is game work — fighters, movesets,
music — not a video cut.

### Last 10 merged pull requests

| PR | Merged (CST) | Title |
|---|---|---|
| #1919 | Dec 18 5:32 PM | Handoff: Spawn games + all-repos index links |
| #1835 | Dec 18 5:32 PM | canon(chordz): Kutz Chordz — one fighter, two names |
| #1072 | Dec 18 5:32 PM | feat(music): rotation pools for every stage + mode, cutscene hook, research |
| #1914 | Dec 18 11:57 AM | Fix: 26 fighters loading no moves, guard snapping, Mixamo bone mapping (PARTIAL, renders pending) |
| #1921 | Dec 14 7:08 PM | Baker banned — never add to Western Heart |
| #1920 | Dec 14 3:17 PM | Extracted DOA5LR Bass + Christie moveset files (PARTIAL) |
| #1910 | Dec 14 2:27 PM | docs(anim): all-models inventory, batch plan, handoffs |
| #1893 | Dec 14 2:27 PM | bf-maime: fixed Maime out of quarantine; A/B pose probe |
| #1918 | Dec 14 2:19 PM | VF/DOA clips hunt (PARTIAL) |
| #1917 | Dec 14 1:42 PM | Decoded Virtua Fighter and Dead or Alive movesets |

### Open pull requests: 38 — this is the owed pile

Newest is 14 days old, oldest 65 days. None opened since Dec 5.
In plain groups (age counted to Dec 20):

- **Dec 5 batch, 14 days old (6):** #1898, #1897, #1896, #1895, #1894, #1892 —
  landing outside Tekken source/tools/frame-data into the repo.
- **Late Nov, 24–31 days old (10):** #1861 (draft, God Within wiring),
  #1851, #1837, #1820, #1818, #1817, #1798, #1797, #1796, #1762 (a deletion PR).
- **Early–mid Nov, 40–47 days old (10):** #1714, #1702, #1701, #1696, #1678,
  #1600, #1569 (draft), #1527, #1526, #1525 (creation-suite drafts).
- **October, 56–65 days old (12):** #1090 (draft, held for approval), #1073,
  #1057, #970, #908, #875, #826, #714, #713, #706, #377 (do-not-merge), #182 (draft, do-not-merge).

6 + 10 + 10 + 12 = 38. Several are explicitly marked do-not-merge / proof /
held, so not all 38 are meant to land — but none has moved since Dec 5.
Unfinished, counted: **38 open PRs, 0 of them updated in the last 14 days
(0% moved recently); 7 of 38 (18%) are drafts.**

---

## 3. The Western Heart cut — what exists, what does not

Searched: both repos' file trees, commit messages, PR titles, issue titles,
and local disc (`~/workspace`, limited depth, names with western/cut).

### In western-heart (the game repo)

- **No episode, no assembled cut, no edit/assembly folder found.**
  There is no `production/`, `episode/`, `cut/`, `render/` or `renders/`
  folder at the top level. PR/issue title searches: "cut" = 3 PRs (canon
  "Cuts/Realist" correction, GPU-cut music MP3s, a no-cut asset gate — none
  is a video cut); "episode" = 1 PR (in-game Character Episodes menu, Oct 19);
  "assembly" = 5 PRs (moveset/model assembly, October); "render" = 48 PRs,
  newest #1914 (Dec 18, "PARTIAL, renders pending").
- What video does exist is **short proof renders of fighters**, under
  `docs/proof/<date>/` (latest folders Dec 18 `textured-gates`, Dec 14
  burger-bob-t7 / byou-wired / dio-akuma-t7 / pond-ryusan-t7 / star-christie /
  star-xiaoyu-t7 / t7-hit-reactions / t7-roster-batch / t7-side-hits, with
  MP4s and sheets), plus `proof/` and `promo/pantera-entrance-v1/`.
  Commit search for "mp4" finds 11 commits, newest Dec 9 (pose/throw proof
  videos). These are test clips, not a cut of an episode.
- Honest limit of this search: GitHub refused the full recursive file tree
  for western-heart (500 error — the repo is too big, ~25.6 GiB), and GitHub
  code search does not index video files (it returned 0 MP4s even though
  proof MP4s provably exist), so a stray video file deep in an unlisted
  folder cannot be 100% ruled out by filename search alone. Everything that
  could be checked — top-level folders, dated proof folders, all PR/issue
  titles, commit messages — shows no cut.

### In cape-jones (the show repo)

- Only **1 file** in the tree mentions western: `docs/HANDOFF-CAPE-JONES-X-WESTERN-HEART.md`.
  No Western Heart cut there either.
- The episode cut that does exist: **`episode-cj01-cj30-clean-20261101/`**
  (Nov 1, PR #354) — `episode-cj01-cj30-clean-20261101.mp4` (about 37 MiB),
  a smaller chat MP4, clean audio WAV, dialogue line sheet, and report.
  That is the Sunset Punch CJ01–CJ30 clean cut. It is from Nov 1 — no newer
  full-episode assembly was found.
- Newer, smaller cuts since then: Purple Lot 2D test cut (Dec 14, #469),
  Purple Lot v4 cut (Dec 18, #474), Purple Lot v5 (Dec 18, #476), and today's
  cold-open v6 title-card-fade cut (Dec 20, on main). Also episode reels from
  Nov 5 in `production/episode-reels/` (animated reel v1, ep01-alive v1).
  In total the cape-jones tree (truncated by GitHub at 53,966 entries, so a
  floor count) holds at least **424 MP4/MOV files** — mostly rig/proof clips.

### On local disc

- No Western Heart cut file found. `~/workspace` names with western/cut are:
  `mochiichao-work/western-heart-anims/` (animation batch check notes, still
  being written today Dec 20 — no-change checks, not a cut),
  `western-heart-update-20261102/` (Nov 2 status/scripts),
  `cj-wh-wire/` and `wh-sparse/` (Nov 2 wiring/handoff), and the usual
  cape-jones-rig cut-limb folders. The only episode MP4s at shallow depth are
  the Nov 1 CJ01–CJ30 picture/clean cuts in `cape-jones-rig/`.

### State and what is owed, with percentages

- **Western Heart assembled cut: 0 found — 0% done as a landed file.**
  If Mars means a video cut of/for Western Heart, it does not exist in
  either repo or on disc under any cut/episode/edit/assembly/render name
  that could be checked; it would need to be built, or Mars needs to point
  to the file he means. If he means the fighter proof renders, those exist
  and are current to Dec 18 (`docs/proof/2026-12-18/`), with PR #1914 itself
  saying renders are still pending (PARTIAL).
- **Cape Jones full episode: clean cut landed Nov 1 (100% landed as a file);
  a newer full-episode assembly: 0 found.** Scene-level cuts are current
  (Purple Lot Dec 18, cold open Dec 20).
- **cape-jones approvals owed:** Jerome rig v3 and the Nosferatu beat landed
  today marked NOT APPROVED / pending verdict; AfroBeatz v7 and BROTHERMAN
  v15 landed as candidates. Landing is done; Mars's eye/ear verdict is the
  open step.
- **western-heart PR pile:** 38 open, 0 updated in 14+ days (0% moved);
  main untouched since Dec 18 5:32 PM CST.

## Bottom line for Mars

Last message/work: **cape-jones today Dec 20 10:36 AM CST** (rigs + cold-open
cut + beat, straight to main, 0 open PRs); **western-heart Dec 18 5:32 PM CST**
(game fixes/music/handoff merged, then quiet, 38 PRs waiting). The most
recent show work is in cape-jones `production/characters/`,
`production/2d-parking-lot/` and `production/cold-open-pensive-window/`;
the most recent game work is in western-heart `docs/`, `roster/` and
`game/` music. There is no Western Heart cut — the only episode cut is the
Nov 1 CJ01–CJ30 clean episode in cape-jones, with scene cuts since.
