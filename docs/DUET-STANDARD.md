# DUET STANDARD — the working method that ships finished videos fast

Owner order (2026-12-18 20:52 CST): study how Claude Duet worked from this repo's
documentation — fast finished videos, 2D and 3D rigs, quality, not lazy — make that
workflow the standard/gate, only improve it, never lower the bar, keep showing
finished work fast.

Status of this doc: ready to land as `docs/DUET-STANDARD.md` (proposed path) plus the
AGENTS.md paragraph at the end. Every claim below cites the repo path or commit it was
read from. Note on naming: the word "Duet" does not appear in the repo (code search
2026-12-18: 0 hits); the work is authored `Claude` in commit history and logged as
"Claude, <lane> thread" in `TEAM-CONVERSATION.md`. This standard is extracted from
that documented work, chiefly the 2026-12-18 rounds.

---

## 1. What the record shows (the evidence base)

One day, many parallel lanes, every lane shipping watchable proof the same day
(100 commits 2026-12-18T16:42Z → 2026-12-19T02:52Z, 89 authored `Claude`):

| Lane | Rounds in one day | Shipped proof | Gate |
|---|---|---|---|
| Cold open "The Pensive Window" (`production/cold-open-pensive-window/`) | r1 scene+rigs → r2 animatic+1080p cut → r3 IK hands/seat → r4 full-scale hands/both-eyes → r5 true steeple → r5b Velvet bangs/house | `cold-open-pensive-window.mp4` (30 s, 1080p, sound), `animatic/cold-open-animatic.mp4`, 24 proof stills `proof/r1-*`…`r5-*` | `tools/check_cold_open.py` 15/15 → 25/25 → 37/37, growing each round |
| BROTHERMAN Rig Jones 3 (`production/2d-parking-lot/brotherman-v3/`) | r1 cut-from-concept rig → r2 accepted + mustache-as-hair + head swaps → r2c single-point tips → r3 3/4 kit | `renders/brotherman-rj3-test-cut.mp4`, 6 proof sheets | `check_rig_v3.py` + CI `.github/workflows/brotherman-rig-gate.yml`, `APPROVED-FLOOR.json` |
| Turnaround 2D rig (`cape-jones-rig/turnaround-rig-20261218/`) | r1 8 angles → r2 → r3 → r4 Blender + Tahoma2D XDTS | turn-test videos A/B, angle/eye/mouth sheets `proof/round4/` | gate per round (commits `f0eab58a`, `7f2792f2`, `82b702b5`, `d573edc6`, `28ccd920`) |
| Pantera show rig, 3D in the 2D show (`characters/pantera/show-rig/`, `production/pantera-show/`) | r1 weight repair → r2 six attires + test shot (Claude); r3–r5 continued same pattern (`5dc8fef4`, `d468adf0`, `d79578d6`) | swap-gag scene videos, all-6 motion video, contact sheets | `tools/show/pantera/check_pantera_rig.py` wired into `.mspawn/still_works.txt` |
| Five influences + influence gate (`docs/influences/`, `production/standards/`) | study + standards IS-01..12 + gate in one round | gate proof picture, Purple Lot v3/v4/v5 reports | `production/standards/influence_gate.py` + CI `influence-gate.yml`, `influence-floor.json` |
| Purple Lot 2D, M Spawn world, Tripo Cape Jones | parallel rounds same day | cuts, world proof, GLB proof videos | floor gates, `check_*.mjs` in `.mspawn/still_works.txt` |

The pattern is identical in every lane. That pattern is the standard.

## 2. The Duet workflow, step by step

### 2.1 Start from the owner's words, verbatim, in the repo
- The lane's first artifact is a doc quoting the owner exactly, with `[...]`
  marking relay truncation, never paraphrase-as-quote
  (`production/cold-open-pensive-window/SCENE.md`, `characters/pantera/show-rig/DEVLOG.md`,
  `docs/influences/DEVLOG.md`, `TEAM-CONVERSATION.md`).
- Verdicts and corrections are logged the same way, per round, with the agent's
  report and the exact file list under each entry (`TEAM-CONVERSATION.md`).

### 2.2 Search before building; reuse first; say where you looked
- Every lane opens with a documented search of what already exists, including
  negative results ("no steepled hand exists", "Brotherman art lives only in…",
  "Bannon-game has only move clips, no models") — `SCENE.md` §"Where the pensive
  pose comes from", `BROTHERMAN-2D-RIG-V3.md` §"Where the source art was found",
  `characters/pantera/show-rig/README.md` §"Where I looked".
- Locked/approved material is read-only input, never edited in place: the cold
  open poses the locked sitting rig from outside it (`tools/cj_sit_rig.py` reads
  `cape-jones-rig/rig-34-locked-default-sitting-20261101`, writes nothing there;
  the gate fails if it does). Rig Jones 1 and 2 stay untouched when Rig Jones 3
  supersedes them.
- This is the repo's REUSE-FIRST LAW (`AGENTS.md`, owner 2026-11-23) applied
  literally, plus CHECK-RESEARCH-WIRE-DO order.

### 2.3 Existing material first: cut, don't redraw; repair, don't replace
- **2D rigs are cut out of the owner-approved concept itself**, so the rest pose
  IS the concept (Brotherman: mean RGB diff 1.05, gate ≤1.5). Cuts follow the
  art's own ink lines; socket cuts with named hidden underlap, no caps; pivots
  measured on the art; swap libraries registered on the same pivots; face sets
  drawn in the art's own ink (`BROTHERMAN-2D-RIG-V3.md`, `RIG-METHOD-GUMBALL-VS-OURS.md`).
- **3D rigs keep the real model and repair what is broken, measured**: Pantera's
  zero-weight clavicles/chest/feet and mirrored skeleton were found by audit,
  fixed in the builder, and reported before/after per attire
  (`characters/pantera/show-rig/README.md`, `reports/<id>.json`).
- **One medium per character** (Gumball way): 2D Jones from the 2D rig only, 3D
  Pantera from his full 3D rig only, shared light/grade/contact shadow/ink
  contour make one picture; both animated on twos. 2D is 2D, 3D is 3D — the cold
  open gate fails if any 3D file is even opened.
- A defect in the source art is fixed as a **named, reviewed module with its own
  mask and gate checks**, never silently repainted (`mustache_v3.py`; recorded in
  `rig_v3.json` under `source_fixes`).

### 2.4 A finished, watchable thing every round — same day
- Round 1 already ends in something the owner can watch or judge: a scene with
  rigs and sets, an animatic, a test cut, a swap scene. No round is "pipeline
  only". Beat sheet first (frames, shots, sound per beat — `SCENE.md`), then
  animatic with shot labels and sound, then full cut, all in rounds 1–2.
- Proof is **video for movement, contact/close-up sheets for detail**, named by
  round and frame (`proof/r5-steeple-fingertips-only-f390.png`), landed in the
  repo next to the work, and listed at the top of the round doc under
  "Proof (watch these)" (`characters/pantera/show-rig/ROUND3-2026-12-18.md`).
- The builder is one command, documented in the lane doc, with dependencies
  named (`python3 tools/render_cold_open.py`, rebuild line in
  `BROTHERMAN-2D-RIG-V3.md`). Anyone can re-render the proof.

### 2.5 Every round answers the owner's last note exactly, then raises the bar
- Round docs open with the owner's note and map each complaint to a measured fix:
  hands "floating loosely" → wrist gap 0.00 px every frame; hands 60–75% scale →
  124×200, 1.02× head piece; palms overlapping → fingertip-only contact, palms
  ≥8 px apart (`SCENE.md` round log r3–r5).
- Known gaps are labelled honestly in the same doc, never hidden ("forearms still
  read stiff", "legs are still one piece with the Body", "Not 100 yet, remaining
  defects named"). A round that cannot do something says so and names what it
  needs (e.g. dancer concept art waiting on the owner's paid-GPU yes; nothing
  spent without his word).

### 2.6 The gate: measured floors that only rise
This is the core mechanism. Every lane builds an automated gate in round 1 and
**adds the owner's approved level to it the moment he approves it**, so the work
can never drop below it again:
- Gate = a script in the lane (`check_cold_open.py`, `check_rig_v3.py`,
  `check_pantera_rig.py`, `influence_gate.py`), run before merge, wired into CI
  or `.mspawn/still_works.txt` where the lane is permanent.
- Checks are **numbers measured from the actual deliverable**, not vibes: pixel
  gaps, diffs vs concept, coverage %, joint range ends bent both ways, window
  colour vs approved RGB with tolerance, frame-alive %, colour-key shift.
- Approval is recorded as data: `APPROVED-FLOOR.json` carries the owner's words
  and time; the gate fails if anyone lowers a floor
  (`production/cold-open-pensive-window/APPROVED-FLOOR.json`,
  `production/2d-parking-lot/brotherman-v3/APPROVED-FLOOR.json`,
  `production/standards/influence-floor.json`).
- Each round's gate is strictly larger than the last (cold open 15 → 25 → 37
  checks). A FAIL is never shown to the owner as done.
- Percentages, where used, are **proof-backed and move only on measured fixes**,
  with the remaining defects named next to them (Pantera/Cape ROUND3–5 docs:
  "rig/weights 90->94 … NOT 100 yet"). No percentage without the proof video and
  the defect list in the same doc.

### 2.7 Landing: every turn, into main, nothing held hostage
- Owner order 2026-12-18 17:17 UTC, logged verbatim in three dev logs: push
  every turn, merge into main, all lanes. The record shows it happening:
  parallel `claude/project-thread-*` branches merging `origin/main` back in
  constantly, small round commits, dev-log entries landing the same turn.
- Commit messages name the round, the change, and the gate result
  ("Cold open round 3: IK hands pinned to wrists, seat contact, shaded dancers,
  rig-traced eye insert, gate 25/25", `81c48e90`).
- Docs land with the work, same commit: scene/round doc, dev log, HANDOFF entry,
  TEAM-CONVERSATION entry. A later agent can pick the lane up from the repo alone.
- Big binaries that cannot land single-file land as verified chunks + manifest +
  reassemble script, with the single-file gap stated plainly
  (`characters/pantera/show-rig/glb/leopard_king.glb.chunks/`, commit `de1da6e2`).
- Anti-clobber discipline stays in force (`AGENTS.md`): deletion check before
  every commit, no `git add -A` in a tree you did not populate, deletions named
  in the commit message.

### 2.8 Naming and layout conventions observed
- Lane folder per scene/character under `production/` or `characters/`, containing
  `SCENE.md`/`README.md` (words + beat sheet + process), `DEVLOG.md` or
  `ROUND<n>-<date>.md`, `tools/` (builders + gate), `proof/`, `concepts/`,
  `APPROVED-FLOOR.json`.
- Rounds are `r1…r5b` / `round 3` in file names, proof names, and commit subjects,
  so any proof still traces to the round that made it.
- Working names are labelled as working names the owner can rename
  (`production/cold-open-pensive-window/DANCERS.md`).

## 3. The standard (gate) — every lane, every round

A round is done only when ALL of these are true. This is the floor; improve it,
never lower it.

**Before building**
- [ ] Owner's words for this lane/round are in the repo verbatim (dev log or scene doc).
- [ ] Searched the repo (and named sister repos) for existing material; search and
      negative results written down. Reuse first; from-scratch only with the
      explicit "nothing exists" note.
- [ ] Locked/approved material identified and treated read-only.

**The deliverable**
- [ ] One finished, watchable thing this round (cut, test shot, turn test, scene),
      not pipeline/inventory alone. Movement proof is video.
- [ ] Built on existing approved material (cut from concept / real model repaired /
      locked rig posed), in its own medium: 2D is 2D, 3D is 3D.
- [ ] One documented rebuild command; dependencies named; proof re-renderable.
- [ ] Proof landed in-repo: video + contact/close-up sheets, round- and
      frame-named, listed first in the round doc ("Proof (watch these)").
- [ ] Looked at with own eyes before showing (OWN-EYES-BEFORE-DELIVERY, `AGENTS.md`);
      defects found are named in the round doc, not left for the owner to spot.

**The gate**
- [ ] Automated gate script in the lane, run this round, result in the commit
      message and round doc. FAIL = not shown as done.
- [ ] Gate checks are measured numbers from the deliverable (gaps, diffs, coverage,
      range ends, colours, timing), including close-up checks where the owner
      judges close-ups.
- [ ] Every level the owner approved is added to the gate/`APPROVED-FLOOR.json`
      with his words + time, same round. Floors only rise; lowering one fails CI.
- [ ] Percentages only with proof + named remaining defects in the same doc;
      they move only on measured fixes. "Not 100 yet" is stated when it is not 100.

**Landing**
- [ ] Pushed and merged to main the same turn; nothing held hostage locally.
- [ ] Docs land with the work: round doc, dev log, HANDOFF/TEAM-CONVERSATION entry.
- [ ] Commit subject: lane + round + what changed + gate result. Deletions named.
- [ ] Oversized binaries: verified chunks + manifest + reassemble, gap stated.
- [ ] Money/credits: nothing spent without the owner's explicit word; the free
      route and its limits are stated while waiting.

## 4. Quality bar (what "good" meant in the record)
- Rest pose = approved concept (diff-gated), likeness locks checked pre-delivery
  (`AGENTS.md` BROTHERMAN/Cape Jones likeness rules, clean-alpha law, hand rules).
- Joints are real joints: measured pivots, parented chains, IK where hands must
  pin, range-of-motion written down and gated at both ends; past the range, swap
  a drawing — never over-bend (Gumball rule, `RIG-METHOD-GUMBALL-VS-OURS.md`).
- No dead bones/weights in 3D; full-body motion in every clip; sides mapped by
  body, not by bone name; banned names never on screen (Pantera gate).
- Whole-frame colour/light: the lot light takes over the frame, measured as a
  colour-key shift against a rising floor (`production/standards/`).
- The five influences are the bar — Metalocalypse, Aqua Teen Hunger Force,
  Gumball, JoJo (universe languages only), $UPEREGO — standards IS-01..12,
  influence gate run before any cut is shown as done (`AGENTS.md` 2026-12-18).

## 5. Proposed AGENTS.md paragraph (ready to paste)

> ## DUET STANDARD (owner 2026-12-18 20:52 CST) — how work ships here
> The Claude Duet workflow documented in this repo (Dec 18 rounds: cold open,
> BROTHERMAN Rig Jones 3, turnaround rig, Pantera show rig, influence gate) is
> the standard and the gate for every lane. Full text: `docs/DUET-STANDARD.md`.
> In short: owner's words verbatim in the repo first; search and reuse existing
> material before building (locked material read-only); cut 2D rigs from the
> approved concept and repair real 3D models, one medium per character; a
> finished watchable video/proof every round, same day, built by one documented
> command; an automated measured gate from round 1 that only grows — every
> level the owner approves becomes a floor (`APPROVED-FLOOR.json`, his words +
> time) that can never be lowered; percentages only proof-backed with remaining
> defects named; push and merge to main every turn with docs landing beside the
> work, nothing held hostage. Only improve this standard, never lower the bar:
> the floor keeps rising, the ceiling keeps rising, and finished work keeps
> being shown fast.

---

## Appendix A. Velvet / Roxie / Sable — exact existing material

All of it lives in `production/cold-open-pensive-window/` (40 files). There is no
`characters/` entry for the dancers and no separate dancer rig folder.

**Design (documented, locked as working names)**
- `DANCERS.md` — design sheet: one base body reskinned three ways, retro TV-cartoon
  feel. Velvet: deep brown skin `#6b3f2a`, big dark-brunette curls, cheetah
  one-piece, height 1.00. Roxie: fair `#f3d3c0`, long red hair with bangs over her
  eyes, tiger one-piece, 1.07 (tallest), red lipstick, eyes never shown. Sable:
  tan `#c08a5e`, brown waves, snow-leopard one-piece, 0.94, wider hips.
- `concepts/PROMPTS.md` — generation-ready concept prompts: shared style block,
  per-dancer consistency blocks, group shot block, and the owner's outfit
  direction (Velvet full one-piece; Roxie bandeau tube top + bikini bottoms;
  Sable strappy villain two-piece; Velvet curly bangs over eyes). Method stated:
  generated concept first, locked by consistency block, then 2D rig cut straight
  out of the approved concept (Rig Jones 3 method), never hand-redrawn.

**Rig (procedural vector rig, in the scene tools — not cut from concept art)**
- `tools/dancers.py` (38 KB) — joint skeleton (hip, chest, neck, head, shoulders,
  elbows, wrists, hips, knees, ankles), one `Dancer` class reskinned by the
  `velvet`/`roxie`/`sable` parameter dicts (skin/hair/lips/height/hip/bust/print),
  tileable cheetah/tiger/snow-leopard print generators, `dance_pose()` beat-driven
  with freeze switch for the record-scratch beat; shaded continuous limbs and
  head-turn added round 3, Velvet curly bangs round 5b.
- Rendered by `tools/render_cold_open.py` with `tools/sets.py`, `tools/cj_sit_rig.py`,
  `tools/sound.py`; gated by `tools/check_cold_open.py` (incl. window silhouette
  composition, suit coverage, Velvet bangs check 21, approved window floor).

**Proof / finished work containing them**
- `cold-open-pensive-window.mp4` (16.3 MB, 30 s 1080p cut with sound),
  `animatic/cold-open-animatic.mp4` (4.4 MB).
- Proof stills: `proof/r1-dancers-lineup.png`, `r2-window-silhouettes-f130.png`,
  `r3-room-wide-seat-contact-f300.png`, `r3-scratch-heads-turn-f470.png`,
  `r5-room-upgrade-velvet-bangs-f240.png`, `r5-velvet-curly-bangs-closeup.png`
  (plus the r1–r5 set/steeple proofs).
- `APPROVED-FLOOR.json` — owner's approved window/silhouette colours locked.

**Missing (stated in repo, not yet landed)**
- No generated concept art: `concepts/` holds only `PROMPTS.md`; no
  `concepts/manifest.json`, no concept images. Blocked on owner's yes to paid
  Hugging Face GPU time (free routes closed) — `TEAM-CONVERSATION.md` r5b entry.
- No cut-from-concept rig pieces: `rigs/` and `boards/` and `plates/` contain only
  `.gitkeep`. Update 2026-12-18 late: `tools/dancers.py` DESIGNS now carry the PROMPTS.md outfits (Velvet onepiece, Roxie bandeau, Sable strappy) — verified in the dancers dance proof landed with this doc.
- No per-dancer face/mouth/blink set, no turnaround/angle kits, no standalone
  dancer test cut; dancers exist only inside the cold-open scene.

## Appendix B. BROTHERMAN — exact existing material

**Concept art (locked likeness)** — `production/2d-parking-lot/brotherman/` (5 webp):
`brotherman-v3-exact-bald-top.webp` (default), `brotherman-v3-pink-bandana.webp`,
`brotherman-v3-no-bandana-full-hair.webp` (flashback only),
`brotherman-v4-bald-top-long-hair.webp`, `brotherman-v4-cape-jones-correct.webp`.
Likeness/continuity lock: `docs/BROTHERMAN.md`, `AGENTS.md`, `HANDOFF.md`.
(The incorrect-Cape v2 concept was deleted on owner's order; do not re-upload.)

**Accepted rig: Rig Jones 3** — `production/2d-parking-lot/brotherman-v3/`
(59 files, ~18 MB), accepted by owner 2026-12-18 11:23 CT:
- Docs: `BROTHERMAN-2D-RIG-V3.md` (process, rounds, honest not-done list),
  `RIG-METHOD-GUMBALL-VS-OURS.md`, `APPROVED-FLOOR.json`.
- Builders: `make_parts_v3.py`, `make_swaps_v3.py`, `make_head_swaps_v3.py`,
  `make_34_v3.py`, `mustache_v3.py`, `face_v3.py`, `rig_v3.py`,
  `render_test_cut_v3.py`, `proof_r2_v3.py`, `proof_34_v3.py`.
- Rig data: `rig_v3.json` (15 pieces, measured pivots, underlaps, source fixes),
  `view34/rig_34.json` (3/4 kit, per-joint ROM).
- Pieces: `parts/` 15 PNGs (Head, Torso, Pelvis, UpperArm/Forearm/Hand L+R,
  Thigh/Shin/Foot L+R); `swaps/` `HandL_point.png`, `Head_bandana.png`,
  `Head_fullhair.png`; `view34/parts/` 8 PNGs (Body, Head, near/far arms+hands).
- Face set in code: 7 mouths × 3 lid states on all three heads, mustache on top.
- Proof: `renders/brotherman-rj3-test-cut.mp4` + sheet; `proof/rj3-vs-concept.jpg`,
  `rj3-pose-range.jpg`, `rj3-face-set.jpg`, `rj3-mustache-closeup.jpg`,
  `rj3-swap-library.jpg`, `rj3-34-kit.jpg`.
- Gate: `check_rig_v3.py` + CI `.github/workflows/brotherman-rig-gate.yml`.
- Work mattes kept: `work/` (concept/head/bandana mattes, mustache masks).

**Superseded rigs (kept untouched, do not use for new cuts)**
- Rig Jones 1: `production/2d-parking-lot/brotheman/` (53 files; note spelling) —
  `BROTHERMAN-REPORT.md`, `SHEET-JONES.md`, 3 `.blend`, builders, 31 part PNGs,
  3 model sheets.
- Rig Jones 2: `production/2d-parking-lot/brotheman-v2/` (60 files) —
  `BROTHERMAN-RIG-JONES-2-REPORT.md`, 6 `.blend`, 4 test mp4s, parts, sheets.

**Missing (stated in `BROTHERMAN-2D-RIG-V3.md` "Not done yet")**
- Flex arms and open/grab hands: no source drawing in his concepts; needs new
  drawings (image-model route stopped by a safety check, waiting on owner's yes).
- 3/4 kit: legs still one piece with Body; no 3/4 mouth/blink set; side and back
  views not started.
- Mouth timing waits for owner's recorded read; small elbow/armpit seams at far
  swings; no Blender/Grease Pencil export of Rig Jones 3 yet.
- No 3D BROTHERMAN model/rig in cape-jones (2D only so far).
