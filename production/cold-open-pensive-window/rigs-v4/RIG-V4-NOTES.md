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
