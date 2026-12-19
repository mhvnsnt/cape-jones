# Cape Jones approved default walk — APPROVED-DEFAULT-WALK-2026-12-19

<!-- APPROVED-DEFAULT-WALK-2026-12-19 -->
## Cape Jones approved default walk/idle (owner Dec 19, 2026 17:22 CST)
- APPROVED PERFECT / NEW DEFAULT: frontfix walk/idle in
  `spawn/quality/walkmasc-capecloth-frontfix/` (landed 69e235a9c1).
  Owner: "Okay perfect make that the approved new default... he should
  never regress or do any other different walk unless I say so. Or unless
  we are planning it for like a scene or something like that or like you
  just author something new or it's in the animation."
- Default clips: `walk_default_masc` / `idle_default_masc` (front-fixed:
  upright unhunched, arms outward never inward, elbows clear of waist,
  hands outside thighs, feet flat floor-tracked heel-strike/flat/toe-off,
  cape bone-collider cloth). Actor speed 1.12 m/s.
- Model: `cape-jones-spawn-walkmasc-capecloth-frontfix.glb`
  48,276,016 B sha256
  1674299887f8eb84dd81cdcac9a885766fc2049ba8d326523d9b6e76e9cf4acd
  (chunks + manifest + reassemble.py in the folder above).
- NEVER REGRESS: no other walk/idle as Cape Jones default in Spawn, 3D
  show, game, or proof renders. Campy hunched bent-arm walk is a labelled
  OPTION only. Exceptions only: owner says so, a planned scene reason, or
  a newly authored animation with a stated reason. Any different default
  is a regression and fails the gate before showing.
- Spawn/Savi: swap this GLB in as the Jones model, default walk/idle clips
  above, speed 1.12 m/s, campy selectable only; play-test front+side.
  Full instructions: docs/APPROVED-DEFAULT-WALK.md.
<!-- /APPROVED-DEFAULT-WALK-2026-12-19 -->

## Savi / Spawn swap instructions
1. Reassemble GLB from `spawn/quality/walkmasc-capecloth-frontfix/`
   chunks (reassemble.py), verify sha256 above.
2. Swap in as the Cape Jones model in Spawn Cape Jones game; keep purple
   grade/lighting already in spawn/game.
3. Actor defaults: walk=`walk_default_masc`, idle=`idle_default_masc`,
   speed 1.12 m/s. Campy hunched = selectable option (KeyF), never default.
4. Play-test front and side: upright, elbows clear, hands outside thighs,
   feet flat, cape collides not clips. Report video proof.
5. After Savi round, repeat Spawn pull into spawn/game/ per
   m-spawn docs/SPAWN_PULL_METHOD.md.

## All agents / all 3D repos
This is the canonical pointer. Every 3D Cape Jones use (Spawn, show,
games, proofs) references this default. Do not re-derive, substitute CMU/
legacy/hunched/feminine walks, or present a different default. Read
docs/APPROVAL-REGISTRY.md + HANDOFF.md + AGENT_COMMS.md before walk work.
