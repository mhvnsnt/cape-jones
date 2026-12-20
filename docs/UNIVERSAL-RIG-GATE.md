# Universal rig gate, golden standard, all characters
Owner Dec 20 2026 00:03 CST verbatim direction: clean alphas, no hand-tooled
crops, all character rigs built to the golden standard, no regression for any
of them; mouth and eye parts zoomed out and zoomed in, computing and automatic
placing, measured, industry standard with all rigs; standard in the gate so
nothing falls beneath it universally across all characters and rigs.

## Gate: tools/rig/universal_rig_gate.py
Every rig, every version, before showing or landing:
- Clean shaped alpha only: padded border alpha 0, no square crops, no hand
  crops, no straight partition cuts (straight alpha run >60px FAIL), no
  clipped pieces (border alpha >128 FAIL, feather touch = pad-fixable warn),
  no baked white spaces/fringe (white fringe >400px FAIL; wrist tape, teeth,
  eye whites are legit art below that).
- Dual Grease Pencil overlays separate and combined: skeleton, full linework
  (outlines, inner lines, shadows), combined, plus landmarks JSON. Placement
  measured from landmarks, never guessed.
- Mouth/eye swaps: computed placement registry (alpha-bbox anchors, locked
  canonical scale, deviation >3% FAIL per broadcast contract), swaps cover
  brows/eyes/mouth beneath cleanly, nose stays visible, zoom-in face proof
  and zoom-out full proof both required.
- Broadcast contract still applies: canonical pivot/scale swaps, single-axis
  Euler, baked L/R hands, ball-socket/overlap or owner-opted mesh skinning,
  wrist bend >90deg FAIL, anatomy feet/knees rules, no pivot dots on art,
  no invisible window/clip rect.
- Approved rigs are never modified by the fixer; fixes write copies and the
  owner verdict decides. Fixer safe ops only: pad border, decontaminate
  baked white fringe. Never crops, never redraws approved art.

## Audit Dec 20 2026 (audit-dec20.json)
- AfroBeatz v4 lane: PASS. Jerome rebuild lane: PASS.
- Velvet APPROVED PERFECT: pieces clean, GP overlays not registered (predates
  GP standard; generate from approved assembly, do not touch approved art).
- Roxie APPROVED PERFECT: front_hair border alpha 255 clipped top; GP
  overlays generated Dec 20 from approved neutral assembly. Pad-fix copy
  only, owner verdict before replacing approved piece.
- Sable NOT APPROVED: back_hair/front_hair/straps border alpha 255;
  pad-fixed copies generated Dec 20 (fixed/sable-parts), GP overlays
  generated from neutral assembly.
- BROTHERMAN v14 lane active: face_viseme_rest empty piece; skeleton and
  combined GP overlays + landmarks missing in v14 grease-pencil dir (full
  linework present). Lane fixes before verdict; gate FAIL stands until then.
- Placement registries computed for all six cast members Dec 20
  (placement-registries/), eye/mouth/viseme anchors from alpha bboxes.

## No crop window in scenes (owner Dec 20 00:47-00:48 CST)
Clean-alpha characters never get a crop/clip window in rig or scene render. Render oversized full-canvas alpha, composite with scene frame as only bounds, gate every distinct layer border alpha = 0 before showing/landing. Never crop a rig or anything unless owner says so. AfroBeatz v4 clean (owner); BROTHERMAN v14 crop window removed in afrobeatz-intro-v3.
