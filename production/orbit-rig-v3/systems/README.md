# Cape Jones — Lane B Systems (production-shot-ready modules)

Claimed lane: `systems/` + `proof/systems/` only. Golden law throughout:
exact drawn frames, raw clean alphas untouched, no square crop/window,
no crossfade (pose/param interpolation only), UNUSED blocklist via gate,
default all-white eyes (pupils expression-only). Builds on existing
`assets/puppet/{ik,cape-deformer,lipsync,cycles}.js` — nothing overwritten.

| Module | What |
|---|---|
| `ikfk.js` | `LimbRig` IK/FK switch with pose-match snap + eased blend frames (no pop); deformers: volume-preserving squash/stretch, bend, taper, envelope warp; `CapeSpring` verlet cape (pinned collar) + analytic cape mesh re-export |
| `lipsync-auto.js` | ARPAbet + IPA + Rhubarb A–H + grapheme fallback phoneme→viseme; audio sync automation: word timings (Whisper/Gentle) → timed phonemes, amplitude envelope → intensity tiers, exposure sheet (1f anticipation, MBP closure ≥2f surviving twos, ones/twos holds, held≠drawings) |
| `timing.js` | Onion-skin plan (red prev/green next, exact drawings), spacing charts (favor/breakdown), pose-to-pose with holds, exposure summary, timing-chart SVG |
| `controls.js` | Slider/Dial/OrbitDial (11.25° detents) models, LabelPicker (search/fav/recents/cycle over banks), pose + skew presets, `CONTROL_DEFS` single source web+Godot |
| `controls-ui.js` | DOM panel mounted into `index.html` (`#systems-panel`): orbit dial canvas, label search wired to existing selects, onion sliders, master-clock readout |
| `cycles-polish.js` | Blink schedule (seeded cadence), master clock sync idle/walk/fight/cape/blink, cycle QA (loop wrap vs median step, contacts), anticipation/overshoot accent envelope, cape sync |
| `shots.js` | Shot/scene reuse library: register/instantiate/version+content-hash/diff, seed shots, grounding/contact shadow library + foot-height interpolation |
| `comp.js` | Comp templates (hero/day/interior): ordered stack parallax→shadow→character→rim→fg→grain→vignette, parallax/DOF math, deterministic seeded grain, canvas shadow/rim helpers |
| `godot/systems_lane_b.gd` | Godot 4 mirror: IK/FK blend, cycle frames, blink, onion, shadow, orbit snap, parallax/DOF |
| `index.js` | Barrel export |

Tests: `node proof/systems/test-systems.mjs` (43 tests). Proof:
`proof/systems/systems-proof.png` (gate PASS) + `proof-data.json`.

OWED (honest): production shot with acting+dialogue audio proving all
systems together in motion (owner verdict); Godot in-engine run of
`systems_lane_b.gd` (no Godot binary in this lane); aligner (MFA/Rhubarb)
run on real dialogue audio; per-angle expression pieces (Lane A/art);
FLA/XFL Animate verification (other lane).

— Muse Cape (complete rig lane B)
