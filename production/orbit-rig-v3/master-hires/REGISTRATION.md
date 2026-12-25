# Hires head candidate + Godot run verify — lane godot-hires (Dec 22)
PENDING OWNER VERDICT. NOT a frozen master; `assets/master/` untouched (hashes gate-verified).

## Godot run verify ($0)
- Binary: official Godot 4.3.stable (77dcf97d8) linux x86_64 zip from github.com/godotengine releases, run from /tmp (not committed, 107MB).
- BEFORE fix: project did NOT run — parse error orbit_face.gd:49 (match-arm `;` chains), then Key.* match patterns, arm indent, untyped `w := o.fore`.
- Fixes in `godot/orbit_face.gd` (lane-claimed): expanded match arms, `Key.KEY_*`, typed vars, master-sampled colors (hood 90,39,114 / tan 233,171,130 / near-black cape; was white-hood/black-void), face-ellipse feature clip, `--capture/--yaw/--pitch` verification hook.
- Headless: `godot --headless --path godot --quit-after 30` exit 0, no script errors (log: godot-run.log).
- Rendered captures (Xvfb + OpenGL Mesa llvmpipe, 1280x900): `godot/proof/orbit-front.png` (yaw0 front), `orbit-3q.png` (yaw35 pitch10, bucket 3Q), `orbit-yaw-60.png`.
- HONEST: orbit art is still procedural ellipse placeholder, NOT master pieces; features orbit/clip correctly but identity fidelity is OWED. Orbit proof gate: FAIL (source-is-master undeclared — it is procedural, not master pixels; sharpness lap 388.8 < 400 sheet floor). Verification artifact only, not a shippable sheet.

## Hires head candidate
- `head-front-hires-candidate.png` 1800x888 RGBA (4x native 450x222). Generated-drawn identity-locked redraw of native master (raw webp alongside), white-bg flood-key clean alpha, ONE LANCZOS resample bbox-registered to master bbox x4 (16,16,1784,872). Sidecar `.gate.json` declares master source, resamples=1.
- Registration (native 450x222 coords): alpha bbox exact by construction; eye-white centroids master L(206.4,95.7) R(267.3,95.7) -> candidate L(198.3,96.3) R(263.2,96.2): drift L -8.1/+0.6, R -4.1/+0.5 px (eyes ~4px wider apart, centre -6px). Head proportion larger/angular-er than master — owner verdict item.
- Eyes: all-white, NO pupils (visual + white-centroid audit; gate pupil boxes at master coords catch shifted outline: 143/672 + 57/672 dark px = outline overlap from drift, not pupils).
- Colors: hood median (80,21,122) vs master (90,39,114) — more saturated; tan median (242,176,116) vs master (238,172,129). No lips (stern line only); pink-formula px are tan cheek shadow ~(202,131,78), not outer lip. Flat-fill exact px = 0.
- Clean alpha: black-halo 8px (0.00% opaque) vs native master 3.14%, deprecated fake-hires 3.85%.
- Sharpness lap-var: candidate 1789.1 | native master 519.2 | 2x-frozen 254.4 | deprecated fake-hires (1800x888 upscale+blur) 118.2. Candidate is genuinely drawn hires, ~15x fake-hires lap.
- GATE: `python3 gate.py master-hires/head-front-hires-candidate.png --lane godot-hires` = PASS all 9 checks (frozen hashes, lane, proofs-never-inputs, source-is-master, one-resample, sharpness 1789>=400, flat-fill, clean-alpha).

## Owed / verdict asks
1. Owner verdict on candidate identity/proportion/hood saturation before any master promotion.
2. Godot orbit scene needs master-piece sprites (currently procedural) for identity fidelity.
3. Godot binary not in repo (size); re-download official 4.3 zip to reproduce, or vendor via release asset.

— Muse Cape (lane godot-hires)
