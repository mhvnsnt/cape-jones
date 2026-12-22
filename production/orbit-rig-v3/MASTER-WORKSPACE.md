# MASTER WORKSPACE — Cape Jones rig (Dec 22 law)

Owner analogy, verbatim intent: work inside the workspace like Sketchbook/Canva
layers — add/edit layers in the project. Never screenshot the work and edit
the screenshot. Proofs are exports; editing an export destroys layers beneath
and degrades every step after.

## Single editable source
`master/rig.json` is the layered master project: nested tree, layering laws,
pivots (`assets/pivots/`), placement (`assets/banks/placement.json`), labels
(eyes 37 / mouths 144 / brows 16), piece index, cell manifests
(144/178/266/354), frozen hashed masters (`assets/master/`).
Pieces live native clean-alpha under `assets/` and are referenced, never
baked into proofs as source.

## Structure
- `master/` editable source + `SCRIPT-AUDIT.md`
- `assets/` native pieces/banks/cells/libraries/tricks (referenced)
- `proof/`, `verdict/` EXPORTS ONLY — never inputs, never re-encoded
- Canonical exporter: `render_master_proofs.py`
- Legacy `render_v*`/`build_*`/`fix_*`: audit-listed, old-base/NEAREST flags;
  do not chain from them. Migrate references to `master/rig.json`.

## Gate (blocking)
`python3 gate.py <export> --lane NAME` — export must declare sources in
`<export>.gate.json`, every source under `master/` or native `assets/`
piece dirs; `proof/`/`verdict/`/hires sources FAIL; undeclared FAIL.
Plus frozen-master hash, placement diff, sharpness floor, pupil/flat-fill/
pink audits, clean alpha, provenance, lane ownership.

## Workflow
1. Edit piece/layer/pivot/placement in master. 2. Export proof from master
(one resample max). 3. Gate. 4. Show owner. 5. Verdict recorded in master
manifests. Never edit the export; fix the layer and re-export.
