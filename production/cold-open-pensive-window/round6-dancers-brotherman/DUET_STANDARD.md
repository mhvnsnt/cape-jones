# DUET STANDARD — the gate for this round (Round 6 lane E, Dec 18 2026)

Distilled from the documented Claude Duet workflow: cape-jones `AGENTS.md` /
`HANDOFF.md` (repo-docs snapshot in `~/workspace/cape-tekken-duet-dec18/lane-duet/`),
the Dec 18 Duet audit (`~/workspace/claude-duet-audit-dec18/AUDIT_2026-12-18.md`:
94 Claude commits on cape-jones main that day, rounds landing same-day with proof +
dev log), and Marq's Dec 18 20:52 CST order: study how Duet worked, match the
speed/quality, never lower the bar, keep showing finished videos fast.

## What Duet actually did (evidence, not vibes)
- **Finished video fast, every round.** Rounds are small, named, and end in a
  watchable cut/proof the same session (Turnaround r4, Pantera show-rig round 2,
  cold-open r5/r5b Velvet bangs) — never a pipeline/inventory lane instead of a cut.
- **Proof per round, whole video not frames.** "Prove small, then land cleanly:
  prove the pulled-in thing with a short test (whole video, not frames) before a
  full cut" (cape-jones AGENTS.md). Movement is judged on video.
- **Gates before claims.** Claim gate (`production/pipeline/claim_gate.py`: blocks
  any completion claim without evidence), rig gates (`check_rig_v3.py`,
  `check_turnaround.py`, layer-order gate), detail/approved-floor gates
  (`APPROVED-FLOOR.json` — floors only rise), influence gate before a cut is shown
  as done. A FAIL is never shown as done; defects are named, not hidden.
- **Existing material first, cut don't redraw.** Rig Jones 3 was cut straight out
  of the approved concept, rest pose = the concept, gate-measured. No lower-quality
  substitute art to prove movement.
- **Land same session, verified.** Branch → PR → merge, verified on main; deletion
  list read before merging; never commit from a sparse checkout; no blind merges of
  draft/HELD work. (This lane does NOT push — coordinator lands main + dev log.)
- **Dev log verbatim.** Owner words and round results go in the dev log / handoff
  the same session so no agent re-asks a settled rule.
- **Exact state language.** Owned ≠ in hand, listed ≠ downloaded, prepared ≠
  landed. Percentages only on proof, denominators stated.

## Concrete checklist applied to THIS round
- [x] Inventory first, from repo evidence: what exists / what does not, named exactly
      (Velvet/Roxie/Sable design + `dancers.py` rig exist; generated concept art does
      not; BROTHERMAN Rig Jones 3 exists; flex/open-hand source drawings do not).
- [x] No credits spent: paid HF/FLUX concept + flex-source generation still waits on
      Marq's money word. Free route only — existing rig/material + authored sheets
      labelled concept v1 for approval, never presented as final likeness.
- [x] Existing material on top, not replaced: dancers rendered by the repo's own
      `tools/dancers.py`; BROTHERMAN posed from Rig Jones 3 cut parts at measured
      pivots (`rig_v3.json`), likeness checked against `docs/BROTHERMAN.md`.
- [x] Finished VIDEO proof per character group: dance loop + flex/laugh loop,
      eye-checked frames extracted from the actual mp4s.
- [x] Concept/pose sheets eye-checked as images before reporting; defects named in
      README, failed-looking poses fixed or labelled, never silently shipped.
- [x] Rig files layered + machine-readable (part PNGs + rig JSON with pivots/poses),
      so the next lane animates without re-deriving anything.
- [x] README with exact state per character, % only on proof, ranked next steps.
- [ ] Coordinator: land to cape-jones main + dev-log entry verbatim, verify on
      origin/main. (Not this lane — no GitHub push from here.)
