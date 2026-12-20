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


## HAND/JOINT STANDARD (owner Dec 20 2026 01:25 CST, all characters)
# Universal hand/joint standard (all characters, owner Dec 20 2026 01:25 CST)

Owner: hands scaling/rotating wrong on all characters/models; gate and
standard for joints, rotations, limits, scaling on hands, never regress.

1. Canonical scale is proximal-to-distal LENGTH per hand type measured
   against the character native hand length, never one ink-width for
   differently oriented pieces (point/open/grab/fist differ). Deviation
   >3% FAIL (broadcast contract).
2. Each swap registers proximal (wrist) and distal (fingertip/knuckle)
   fractions; authored distal vector is rotated to the forearm axis
   (shoulder+elbow cumulative single-axis Euler) plus wrist bend.
3. Joint limits gated: shoulder |85|deg, elbow bend 130deg /
   hyperextension 15deg, wrist bend clamped and gated +-35deg
   (broadcast hard fail >90deg remains).
4. Proximal anchor placed at wrist pulled back under forearm cuff;
   hand under forearm/wrist tape; baked L/R, no runtime mirroring
   (mirror baked, authored vector mirrored in registry math).
5. Palm/back/side view pose-authored, thumb medial palm-to-viewer.
6. Proof: zoom hands sheet + full poses + gate JSON hand_standard
   table (canon len, rendered len, deviation, ink size, rotation).
