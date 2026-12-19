# RIG STANDARD — Gumball-level and beyond (owner law Dec 19 00:23 CST)

Agents generate exploded cutout sheets + clean alphas themselves (free-unlimited),
never bad square crops, never hand-holding. Build Gumball-level rigs and beyond
by default. This doc + `tools/rig/` is wired into AGENTS.md; every rig lane
reads it before building.

## What Duet did differently (repo evidence, docs/DUET-STANDARD.md)
1. Owner words verbatim in repo first; verdicts mapped to measured fixes.
2. Search/reuse first, negative results written; locked material read-only.
3. Cut-from-concept: rest pose IS the approved concept (diff-gated ≤1.5 RGB),
   socket cuts following ink, named hidden underlap, pivots measured on art,
   swaps registered on same pivots. Never redraw, never square-crop.
4. Finished watchable thing every round, same day; video for movement.
5. Gate script round 1, measured numbers, floors only rise, APPROVED-FLOOR.json
   with owner words; FAIL never shown as done.
6. Land main same turn, docs+devlog same commit, gate result in commit subject.
Comprehension = inferring in-between parts (underlap, swaps, pivots, gates)
without owner spelling them out. That inference is now mandatory checklist below.

## Industry methods pulled in
- **Gumball hybrid** (Animate symbol puppets + Maya 3D + AE comp; repo holds
  138 study .fla catalogue, docs/GUMBALL-FLA.md): puppet for holds/walks/dialogue,
  break off-rig hand-drawn smears/squash for jokes, library faces, on twos.
  One medium per character; shared light/grade/contact shadow unifies picture.
- **Foster's**: vector puppet hierarchies, massive symbol-swap libraries,
  strict line-weight discipline.
- **Metalocalypse (Titmouse)**: modular Flash/Animate puppets for fast turnaround
  + hand-drawn key acting + cel-shade comp passes.
- **Harmony**: peg hierarchy (animate pegs, not drawings), node graph, curve/
  envelope/bone deformers, master controllers, cutters for mattes, Z-nudge
  0.001 for arm front/back, drawing swaps, palette tokens.
- **OpenToonz** (free): cutout hierarchy + Plastic mesh deformer hybrid,
  Stage Schematic nodes, FX schematic texture-in-color (unmoving plaid route).
- **Moho**: Smart Bones corrective poses (elbow/mouth/eye) driven by bone angle,
  Smart Warp mesh, action libraries reused across cast.
- **Animate**: symbol swaps single-frame picker, nested frame-by-frame inside
  puppet parts, circle-cap joint design.

## Mandatory rig build checklist (no owner prompting needed)
1. Approval registry check: APPROVED only as build base; SUPERSEDED/NOT APPROVED
   never used (Jerome Dec 18 concept = superseded).
2. Exploded sheet generated free-unlimited from locked likeness: back/front hair,
   head+jaw, neck, upper/lower torso, arms/forearms L/R, thighs/calves/heels L/R,
   swap hands ≥6, visemes Preston Blair 12, eye swaps, props separate.
   5 views FR/QF/PR/QB/BK for full rigs; QF is workhorse.
3. Cut clean alpha: `tools/rig/cut_sheet.py` (flood-key + connected components,
   alpha follows silhouette, fringe decontaminated). NEVER square crops.
4. Gate: `tools/rig/rig_gate.py <pieces>` — square-crop edge detector, white
   fringe, AA edge audit. PASS required before assembly. (Dec 19: 87/87 PASS
   Velvet/Sable/Roxie pieces; gate caught 3 title/eye-patch rectangles.)
5. Naming: `CH_NAME_RIG_Vn`, `NAME_Part_01/02` (L/R), `Part-P` pegs, `Part-G`
   groups, `MC_VIEW_TYPE_Part` controllers, `VIEW_MOOD_DESC` swaps.
6. Hierarchy: Master-P → Pelvis-P → Torso/Neck/Head/Hair/Mouth + Arm chains;
   Pelvis → Thigh/Calf/Heel. Pivots on anatomical joints, circle caps, hidden
   underlap at every socket. Extreme-pose stress ±130° elbows/knees, zero gaps.
7. Deformers over rigid cutout: spine curve (one-piece torsos), hair envelope
   lag 2–3f, bangs bounce, strap floating peg averaging torso/pelvis, pendant
   pendulum, Smart-Bone-style correctives at joint extremes; past range = swap
   drawing, never over-bend.
8. Palette tokens, never baked light: flat swatches per character, comp applies
   day/club/spot overrides cast-wide.
9. Unmoving plaid (Chowder): screen-space pattern unparented full-frame,
   outfit fill = mask, ink + cel shadow multiply ON TOP, pattern scale per shot,
   optional 20–30% follow. Straps/solid parts stay unmasked on top.
10. Hybrid acting: puppet holds/walks, hand-drawn smears/extremes on jokes,
    nested FBF inside parts, everything on twos, comp rim/shadow/grade last.
11. Proof: stress+dance video, contact sheets, eye-check vs approved floor,
    defects named, land main same turn, gate result in commit.

## Next sheets owed (generate, don't wait)
- Jerome: canon look pending owner approval — new concept first, no rig on
  superseded version.
- BROTHERMAN flex arms / open hands / grab swaps on Rig Jones 3 pivots.
- Jones QF/PR/QB/BK views from approved 2D rig + head turnaround library.
- Roxie/Sable/Velvet QF+PR sheets after FR stress pass.


# Dancers rig v4 — rebuild after owner rejection (Dec 19 2026 00:44 CST)

Owner verdict on v3: bad/broken/slop, crop windows around clean-alpha pieces,
not put together, shown without eye-check. Root causes found and fixed:

1. **Parts themselves were clipped at extraction** (calves/heels/hands/mouths
   cut in half by crop boxes). Fix: whole connected-component extraction from
   owner sheets, alpha follows silhouette, no crop boxes anywhere.
2. **Per-part guessed resizing destroyed proportions.** Fix: parts at native
   sheet scale, ONE uniform scale per character.
3. **Guessed limb lengths** caused joint gaps/floating hands. Fix: measured
   pivot-to-pivot segment lengths (diagonal length for Sable's angled arms).
4. **Per-character crop window** clipped heels/bodies. Fix: full-frame alpha
   layer, expanded-canvas rotation, GATE fails render if any character pixel
   touches frame edge (caught a 1px clip during build; centres moved in).
5. Velvet bang cluster removed (head art carries bangs at Roxie's level);
   Sable arms straightened from sheet diagonal (+45/-45) with measured pivots;
   arms drawn after torso; pattern mask per character (no bleed onto skin);
   pivot cap dots inpainted.

Proof rule (owner Dec 19 00:45): exploded/floating/spinning pieces are never
proof; stress tests internal only. Proof = assembled character performing,
eye-checked frame by frame first. No invisible window gate (00:49): clean
alpha needs no window; gate detects bound clipping + square edges, fails.

## Research wired in (web, Dec 19 2026)
- Names: Claude Duet = Anthropic agent app (not a model); ultracode = Claude
  Code dynamic-workflow keyword (script orchestrating subagents), not a model;
  Fable 5.2 / Opus 5.5 = Anthropic models (secondary summaries, vendor numbers
  unverified); Qwable = Qwen+Fable open distill (experimental, provenance
  check before any default use). Sources: code.claude.com/docs/en/workflows,
  huggingface.co/BOOOMJIAO/Qwable-v1.
- Transferable workflow: verification first (evidence not assertions),
  explore→plan→implement→commit, repo memory in layers (short rules file,
  skills, subagents, deterministic hook/script gates), orchestrator-worker
  with full briefs, synthesis stays with lead, verifier separate from worker.
- Open routes: OpenCode/Cline/Aider/Qwen Code harnesses; DeepSeek/Kimi/GLM/
  Qwen3-Coder open models; benchmark on house golden tasks before standardising.
- Reverse-engineering method: freeze artifacts+hashes → mechanical extraction
  → golden-master/characterization tests → hypothesis ledger (extracted vs
  inferred, confidence, falsifying test) → model → smallest slice diff vs
  golden. (Chikofsky & Cross; Feathers golden masters.)
- Broadcast cutout standard: Harmony peg hierarchy centre-out, pivots at
  anatomical joints on pegs, rounded underlap past every joint, layer order
  recorded per pose, substitutions + deformers + master controllers,
  Gumball hybrid off-rig redraws, Foster's skew + swap libraries,
  proportion measurement in head units with guides, QC gates: neutral vs
  model sheet, joint stress internal, face set, performance proof,
  golden-pose regression diff. Sources: docs.toonboom.com Harmony character
  building + game rig guideline; Foster's/Gumball/Metalocalypse production
  accounts. Numeric tolerances are house gates, not industry-published.

## Golden rig gate (owner law 2026-12-19 12:53 CST)

Step 4 gate is now `tools/rig/golden_rig_gate.py` + per-rig golden gates, standard in `docs/GOLDEN-RIG-GATE.md`: shaped clean alpha, zero opaque border px, no square crops/invisible windows, no visible stretch/distortion (similarity transforms only, approved pixels never warped), fringe <2%, no straight alpha run >70px, proof = assembled character performing with self-audit empty. Velvet/Roxie golden dancers are the floor; never regress beneath it.
