# Cape Jones Episode 1 (2D) — PURPLE LOT — finish pack

**User decision 2026-12-16 10:35 CST, finish-first law:** Cape Jones Ep1, real
2D version, gets finished first — ahead of So Real Ep1 and repo wiring. This
pack locks the scope so a watchable rough cut actually gets finished. Polish
after. No new pipeline/inventory lane jumps ahead of this deliverable.

## Locked scope (up front, no drift)

- **Episode 1 = "PURPLE LOT"**, the parking-lot LED remote short. It is the
  only Cape Jones story in the repo that is fully boarded (7/7 boards), posed
  (8/8 poses), and timed frame-by-frame. The 11-minute pilot does **not**
  exist on paper: `production/PILOT-NOTES.md` says the owner has not picked
  among the 8 bible premises and there is no pilot script. Inventing an
  11-minute episode would break finish-first. PURPLE LOT is Ep1; a longer
  pilot is a later, separate lock.
- **Locked runtime: 20.0 seconds** (480 frames @ 24fps, per BOARD-LIST).
- **Shot count: 4 Kling generations** (21 generated seconds, 1.0s trimmed in
  edit), covering boards CJ-PL-01..07 in order. Jones + the Cape alone; the
  Fan does not appear (canon).
- **One line only:** "ah, that's better" — owner's recorded voice only,
  never synthesized, never Kling native audio. Silent otherwise; no sting,
  no music bed (canon).
- **Rough cut = definition of done:** one watchable file
  `cape-jones-ep01-2d_PURPLE-LOT_roughcut_v1_1920x1080.mp4`, 20.0s ±0.5s,
  all 4 shots in order, glove gag + purple shift + pupil button reading
  clearly, hard cut to black, no watermark, QC gates passed (identity, layer
  order, hands — see ASSEMBLY_CHECKLIST.md). A 480p-draft assembly of all 4
  shots counts as the first finish proof; 1080p finals replace shots in the
  same edit. If the owner's voice line has not landed, v1 ships silent with
  the line flagged — the picture still finishes; voice drops in without
  re-editing picture.
- **What this beats:** V1 (17 drawings, held/static hero, silent), V2
  (owner-rejected 2026-11-26: square crops, missing forearms/hands, swapped
  rig), clean-rig test cut 2026-12-14 (test, not called final). This pack
  finishes the same locked boards properly, it does not re-board anything.

## The law: 2D is 2D

Real 2D only: drawings, Grease Pencil rigs/cleanup, generated frames/video
made the 2D way. The 3D Cape Jones stays separate; never flat-angle 3D or
2.5D presented as this 2D episode. Kling/Wan here is a 2D-route tool:
locked board stills in, 2D shots out, Grease Pencil cleanup to finish.
Every manifest row is `dimension: "2d"`.

## Source files actually read (mhvnsnt/cape-jones @ main 7402d11, via GitHub connector)

- `production/PILOT-NOTES.md` — pilot premise unpicked, voice casting owner's call.
- `production/2d-parking-lot/` listing (18 dirs) + `boards/BOARD-LIST.md`
  (7 boards, frame ranges, palette, glove gag, pupil rule, voice gap) +
  `poses/POSE-LIST.md` (8 poses, pose-03 open item) +
  `clean-rig-cut/CLEAN-RIG-CUT.md` (Dec 14 test cut, honest gaps).
- `docs/2D-PARKING-LOT-PRODUCTION.md` — pipeline, V1 grade/timing, gaps.
- `docs/2D-RIG-LAYER-ORDER.md` — back-to-front layer order, collar behind torso.
- `docs/CANON-MASTER-SHOW.md` — master show, LED test short, glove gag, V2 rejection.
- `docs/SHOW-BIBLE.md` — §5A/5B lighting, §7/§8 LED remote gag + canon scenes,
  8 premises, 11-min format (future pilot, not this lock).
- `characters/cape-jones.md` + `characters/sheets/` listing (01–10 sheets;
  sheet 03 = locked palette) + `cape-jones-rig/` listing (clean-sliced rig).
- `animation-study/` does **not** exist in this repo (connector 404 + code
  search 0 hits); the bible points to a local
  `workspace/toon-mash-studio/animation-study/gumball-s2-rigs/` path instead.
  Model sheets/rigs used here are `characters/sheets/` + `cape-jones-rig/`.
- Local: `~/workspace/higgsfield-anime-pipeline/research.md` (verified
  Higgsfield facts), `pack/ROUTE_2D.md`, prompt template. Local
  `xxxsl-git/refetch/cape-jones/*.blend` are 3D — not used, per the law.

## Money split

- **Today, $0:** export disposable start/end stills from the 7 boards (S03
  orange start graded/drawn from board 05), Grease Pencil cleanup prep on
  the clean-sliced rig, edit skeleton timed to BOARD-LIST frame ranges with
  board stills, caption file for the one line, owner records
  "ah, that's better" on his phone. **No Kling 4.5 at $0** (paid plans
  only; free plan = 10 credits once, watermark, no Kling 4.5). No payment,
  sign-up, or upload made for this pack; sign-in card is with the user.
- **$19 Starter word:** one month Higgsfield Starter (270 credits + free
  gens 2×480p + 1×1080p, web hand-run only) finishes the whole episode —
  drafts (2 attempts/shot) + 1080p finals fit inside 270 credits **even at
  full post-promo rates** (168.5 cr with free gens spent on longest shots;
  246.75 cr ignoring free gens). Promo rates to ~Dec 21 make it cheaper
  still. Full math: COSTS.md.
- **Upload rule:** disposable board-derived frames only, never source
  character packs/sheets — inputs may train Higgsfield below Enterprise.

## Pack files

| File | What |
|---|---|
| `SHOT_LIST.md` | 4 shots: action, camera, start/end prompts, full Kling prompt, dialogue, SFX, fallback |
| `shot_manifest.json` / `.csv` | Same 4 shots, machine-readable |
| `GREASE_PENCIL_CLEANUP.md` | Cleanup/rig steps per shot type, his layer order |
| `COSTS.md` | Draft-first arithmetic, Starter coverage, Wan alt, $ scenarios |
| `ASSEMBLY_CHECKLIST.md` | Stills → drafts → picks → finals → voice → edit → QC → rough cut |

**Primary draft route: owner's paid Google AI Pro / Flow** (Frames-to-Video + Ingredients character reference), anti-slop method in ANTI_SLOP_METHOD.md, readiness gate in READINESS_GATE.md — no credits spent anywhere until gate passes and owner sees this pack.

Coordinator lands this into cape-jones `production/ep01-2d/`; this pack does
not write to GitHub.
