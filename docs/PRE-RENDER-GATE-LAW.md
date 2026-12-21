# PRE-RENDER GATE LAW (owner Dec 20 2026 23:15 CST, permanent)

Owner: "How do we get the builder method gated before the render for
everything that I've made rules for and everything that you've made me
repeat a million times? How can you go ahead and do that right now so we
never have any problems from any of that stuff again"

## The system (now, not later)
1. **Registry** `docs/repeated-rules-registry.json` — every repeated rule
   (no shortcuts, clean alpha/no square crop/no crop window, no procedural
   or segmentation-partition pieces, wrist flush, hand scale/anatomy,
   elbow forward, head seated, arms-front layer, cape top layer, no
   duplicate parts, concept dress exact, Cape white eyes/no pupils default,
   girls default attire 40, Chowder screen-space, Pantera design exact,
   spherical 40 cells, measured-not-guessed, dual GP overlays, approval
   gate, proof assembled performing, exact named defect, voice context,
   no em dash, 2D/3D, finish-first snowball, land/verbatim/sweep) with
   owner date, plain rule, and executable check name + thresholds.
2. **Gate** `tools/rig/pre_render_gate.py` — fail-closed. Builder calls
   `assert_gate(build_dir)` as the FIRST build step, before rendering a
   single frame. Missing `build-manifest.json`, missing declaration, or
   missing measurement = FAIL. FAIL = no render, no proof shown, no landing.
3. **Manifest** `build-manifest.json` per build declares character, base
   version+approval status, identity (pupils/attire/design), every piece
   (role/path/source/z/place/hand anatomy), joints, measurements, GP
   overlay files, proof files, cell counts. Undeclared = fail-closed.
4. **Measured checks, not opinions**: piece border alpha 0 + margin,
   joint socket overlap >=150px (segmentation partition pieces tile with
   zero overlap — that is the measurable tell), duplicate roles /
   whole-figure base layer, identical near/far hands, z-order
   near-arm > head > far-arm and cape top layer, hand deviation <=3%,
   wrist overlap >=8, junction background 0, elbow -145..+10, wrist +-35,
   canonical height deviation <=1%, GP skeleton/full/combined files exist
   with skeleton inside body, eye-check/zoom/contact proof exists.
5. **Builder-method scan**: procedural drawn pieces, bone-distance/
   voronoi segmentation, band/triangle/rectangle partition, painted
   panels/own-pixel caps, pupil-fill, runtime negative-X mirror,
   quaternion, crop window, head-only turn — any hit in builder code
   FAILS before render.
6. **Pre-commit** `.githooks/pre-commit` runs permanent-lock gate +
   no-shortcuts gate + `tools/rig/precommit_gate.py`: staged builders
   that render without `assert_gate()` fail; staged build dirs must PASS.
   Enable once per clone: `git config core.hooksPath .githooks`.
7. **Waiver** only `shortcut-waiver.txt` with owner verbatim words
   including "shortcut" + date. No agent-written waivers.
8. **CI** workflow yaml staged in docs/CI-RIG-GATE.md; activates when a
   workflow-scope credential is granted (current token lacks workflow
   scope — honest limit, pre-commit + builder assert are live now).

## Proven both ways (Dec 20 2026)
- PASS: approved BROTHERMAN side v8 back-of-fist build + manifest
  (`production/universal-rig-8dir/pre-render-gate-dec20/fixtures/good-brotherman-v8/`).
- FAIL (25 named failures): spherical-FLA segmentation build — banned
  builder methods, pupils, superseded base, duplicate torso, palm/thumb-
  bottom hand, zero joint overlap, baby-hand deviation, missing
  measurements/GP/proof.
- FAIL: no-pupils band-slice builder — pupil-fill banned method + missing
  manifest. FAIL: no manifest at all (fail-closed).

## Builder template (copy this shape, every build)
```python
import sys; sys.path.insert(0, "tools/rig")
from pre_render_gate import assert_gate
assert_gate(BUILD_DIR)   # FIRST. Before rendering a single frame.
# ... render only after PASS ...
```

New repeated rule from owner = add registry entry + executable check +
fixture proving FAIL/PASS in the same session. Chat/memory note alone is
never a lock again.
