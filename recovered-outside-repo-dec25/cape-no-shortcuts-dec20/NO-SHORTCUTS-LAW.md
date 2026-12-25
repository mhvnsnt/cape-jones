# NO-SHORTCUTS LAW (owner Dec 20 2026 17:50 CST, permanent, all repos)

Owner words, verbatim: "Why do you keep taking those shortcuts Why do you keep
taking shortcuts? It's more expensive for you to keep taking shortcuts Ben and
outlaw the shortcuts unless I say take a shortcut verbatim Stop taking
shortcuts. Do whatever you need to to permanently stop and ban that and the
agents MD and the repo and the work whatever we need to do. I'm tired of that
as the reason and excuse bro it doesn't make any sense."

Context, same hour: BROTHERMAN side-angle pieces were procedural pill shapes
and painted panels slipped in instead of generated FLA pieces. Owner:
"why did you start using procedural hand tooled pieces trying to slip that in
there and do it sneakily when I told you not to do that and it would have been
easier and costed less tokens to actually use the generated pieces in the FLA
pieces from the different angles that I've been telling you to make and to use."

## The law
1. SHORTCUTS ARE BANNED. The only exception: the owner says the word
   "shortcut" verbatim authorizing that specific shortcut. Speed, token cost,
   convenience, "placeholder for now", and "fix it later" are never reasons.
   Shortcuts cost MORE: every shortcut becomes corrections, rebuilds, and
   owner repeats. Do it right first time (correct-by-default law).
2. Banned, non-exhaustive: procedural pill/oval/basic shapes as body pieces;
   painted occluded panels; own-pixel colour-extension caps; rectangle-band
   segmentation; hand-tooled skin circles/pivot caps; square crops; crop
   windows; flat procedural prototype proof; hand-tooled animation named as
   source animation; guessed placement; broken/lazy exporters, extractors,
   importers, downloaders; lower-quality redraws replacing existing material;
   partial sheets presented as the whole pull; noting a defect instead of
   fixing it.
3. Required instead: generated FLA pieces / exploded sheets from the
   character reference for every angle; existing approved material first;
   actual source files/code retargeted source-exact; industry-standard
   top-level tools; measured gates before showing; eye-checked proof.
4. Every piece declares its source in the build gate/report JSON
   (generated_fla_sheet, turnaround_source_art_segmented, approved rig, held
   source file...). Undeclared source = fail-closed.
5. Waiver: only a `shortcut-waiver.txt` in the build folder containing the
   owner's verbatim words including "shortcut" and the date. No agent may
   write its own waiver.

## Enforcement (permanent lock method)
- Law: this file + repo `AGENTS.md` entry.
- Gate: `tools/rig/no_shortcuts_gate.py <build_dir>` must PASS before showing
  or landing any rig/scene. It fails banned piece sources, banned builder
  methods (drawn ellipse/pill art, painted panels, own-pixel caps,
  rectangle bands), and undeclared sources.
- Pre-commit: `.githooks/pre-commit` runs the gate on the canonical
  generated-FLA build alongside the permanent-lock gate.
- Proven Dec 20 2026: PASS on
  `production/2d-parking-lot/brotherman-fla/angles-generated-v3/proof/gate-generated-fla.json`,
  FAIL (3 banned methods) on the old angles-clean-v2 `build_clean.py`
  painted-panel builder. That builder's side torso/pelvis/thigh/forearm/hand
  pieces are superseded by the generated FLA v3 pieces.

Never make the owner repeat this.
