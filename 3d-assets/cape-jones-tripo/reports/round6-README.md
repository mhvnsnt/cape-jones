# Cape Jones Tripo — Round 6 (Dec 18, 2026, lane A)

Built on round-5 GLB (`cape-pantera-round5/cape-tripo/`, main d79578d6). Existing
material only, no paid generation, nothing pushed (coordinator lands). Mouth/
blinks/visemes untouched (user verdict Dec 18: talking/mouth really good — do
not regress). Walk/idle arm/torso pose channels NOT modified in this lane
except cape cloth-sim variants (walk pose fix is a separate top lane; clip
inventory at the bottom so it merges cleanly).

Output: `cape-jones-tripo-rigged-round6.glb` (23,516,536 B, sha256
`deaea9f4889e5e895492262b9fb1bb4025fa5ad97120b97656a102e5e4ca6e1b`, 58 animations).
Proof: `proof/cape-jones-round6-proof.mp4` (18.1 s, 560x640, 15 fps, labeled:
brow closeups, expression combos, lip-sync placeholder face WITH Ep1 SFX audio
at 7.2 s, cape clothsim walk back/side + idle + run back), `proof/contact_sheet.png`
(eye-checked). Numbers: `reports/build_report.json`, `reports/metrics.json`,
`reports/lipsync_timing.json`, `reports/three_verify.json`.

All 46 round-5 clips preserved: every channel identical except body weights
channels padded 10→13 values/frame (zero brow weights, glTF weights count must
match target count) in the 11 clips that have one; original binary chunk is a
prefix of the new one (both verified in build). 12 clips added (below).

## 1) Brow morphs + expression clips

3 morph targets appended after the 10 round-5 morphs on the existing Body head
(eyes measured from Eyes mesh: centres x=±0.042, y=1.636; brow band y≈1.668),
symmetric displacement fields gated by front normals + Head weight, sparse
POSITION+NORMAL: `brow_raise` (3,214 verts, max 13.0 mm), `brow_frown`
(2,220, 12.6 mm), `brow_sad` (2,235, 10.5 mm).
Landmarks (mm): brow-mid height above eye 26.9 → raise 39.2 (+12.3 at landmark),
frown 23.2, sad 29.6; inner-brow separation 41.4 → frown 29.4 (inner down
10.8 + in 5.9), sad 34.4 (inner up 9.8, outer down 5.0), raise inner up 8.3.
Eye-checked contact sheet: cowl has no painted brow, so the read is cowl/lens
shape — raise lifts/opens the eye lenses, frown drives inner cowl down into a
narrow angry lens, sad obliques inner-up/outer-down. Readable, distinct;
subtler than the mouth shapes (known limit of the masked head).
Clips (idle_r4 body segment, envelope): `brow_raise_r6`, `brow_frown_r6`
(+0.35 blink squint), `brow_sad_r6`, `expr_surprised_r6` (raise+viseme_O+jaw 9°),
`expr_angry_r6` (frown+S 0.55/FV 0.45+squint), `expr_sad_r6` (sad+MBP 0.6),
`brow_viseme_talk_r6` (talk_morphs_r5 viseme stream + brow raise/frown accents).

## 2) Lip-sync placeholder timed to Ep1 SFX (no generated voice)

`lipsync_placeholder_r6` (4 s, talk_gesture_r4 body): placeholder line
"Cape Jones stands for the city!" — **placeholder timing for Marq's recorded
voice, no speech synthesis/generated voice**. Syllable onsets snapped to RMS
envelope peaks of existing Ep1 SFX (`CJEP01_PURPLE_LOT_cut_v2_tight_sfx.mp4`,
0–4 s segment): Cape 0.22 A, Jones 0.85 O, stands 1.20 A, for 1.58 O, the 2.07 E,
ci- 2.50 I, ty! 3.25 I; viseme lead 40 ms, jaw amplitude scaled by audio RMS
envelope, brow-raise accents on Cape/stands, smile tail. Timing table +
retime instructions: `reports/lipsync_timing.json`; clip extras carry the
placeholder label. Proof video muxes the actual Ep1 SFX segment at the segment.
Sync measured: onset-to-audio-peak error median 0 ms, mean |error| 22.9 ms
(one 150 ms outlier where a larger SFX peak sits 150 ms after the chosen onset);
jaw peak 90–320 ms after onset (jaw follows the sustained SFX envelope).
Cross-correlation jaw-vs-RMS is weak on an SFX bed (0.16 at zero lag, 0.27 at
+100 ms, best 0.33 at a −320 ms bed-period alias) — onset error is the primary
measure. Honest limit: this is SFX-timed placeholder, not speech lip-sync;
retime onsets to the real recorded line when it exists.

## 3) Cape cloth re-sim with collision

Two stacked parts, originals + capepush variants intact:
(a) **Vertex-level collision drape morph** `cape_drape_collision` on the Cape
mesh (6,454 verts moved, mean 41.8 mm, max 100 mm capped): the attachment drape
is ~55% Spine2-weighted (49% Spine2-dominated), so bone motion alone cannot
reach it. Per-vertex push-out to body surface +4 mm, worst case over sampled
idle/walk/talk/run capepush poses, mapped to bind space via inverse skin
rotation, 3 passes, Laplacian smoothed, collar pinned within 35–80 mm of the
neck axis, free cape (bind y<1.12) untouched. Weight is 0 by default, so every
pre-round6 clip renders pixel-identical; clothsim clips set weight 1.
(b) **Bone-grid PBD** (11×8 cape bones, verlet, structural+bending distance
constraints, shape spring to authored clip, gravity 0.15 g, damping 0.90,
10 iterations, body collision push-out via nearest-body-vertex normal —
margin 4 mm rows 0–1 / 0 below, push capped 4 mm/iteration, deviation from
authored capped 35/55 mm, ground) baked into `idle/walk_clean/run/
talk_gesture_r6_clothsim`. Particle deviation from authored: mean 1.7–2.8 mm,
p95 5.2–10.4 mm. Exactly what this is: bone-grid PBD dynamics + vertex
collision morph — not a per-frame full vertex cloth bake (not representable
as standard glTF animation without per-frame morphs).
Penetration, same method as round 5 (nearest-body-vertex signed approx,
subsampled ×2), attachment zone (bind y≥1.25) capepush → clothsim:
idle 46.9→15.2%, walk 47.5→13.3%, run 39.2→15.3%, talk 50.0→19.0%.
Free cape: 0.0→0.0, 0.05→0.03, 0.03→0.02, 0.22→0.17% (no regression).
Collar (bind y>1.42) mean signed distance −11…−9 mm (inside) → +5…+16 mm
(sitting on/proud of the surface); verts >40 mm off surface 1–4% → 1–11%.
Eye-checked back/side/front stills + video: cape sits fuller over shoulders,
collar attached, no visible gap/detachment, no ballooning, side flow clean.
Residual 13–19% attachment penetration is mostly deep drape verts the capped/
smoothed morph cannot fully extract without detaching the collar; the visible
surface reads clean in proof.

## 4) Sparse morph importer verification (three.js)

Node + three.js r180 GLTFLoader (existing local install used read-only, no
install/paid; texture image decode stubbed in node, geometry/morph/animation
parse is the test; no Blender/Godot claim). Round-6 GLB parses: 58 animations;
Body 13 morph targets (10 round-5 + 3 brow), Cape 1 (`cape_drape_collision`),
Eyes 2 (blinks); sparse targets expand to full counts (64,584 / 23,559 / 684).
Weights animate correctly sampled through AnimationMixer: brow_frown=1.0 at
peak, expr_angry frown 1.0 + S 0.55/FV 0.45 + blink 0.4, lipsync viseme_O=1.0
at "Jones", cape morph=1.0 in clothsim clips, and round-5 clips unchanged in
behaviour (viseme_sequence_r5 E=1.0 @0.675 s, smile 1.0/cheek 0.7 @3.8 s;
talk_morphs_r5 stream intact) — padded weights channels verified working.
Full dump: `reports/three_verify.json`. No glTF validator present on this VM.

## Clip inventory (walk-fix merge map)

Round 1–5 clips (46, unchanged except weights padding noted above):
idle, react_laugh, run, talk_gesture, walk, wave,
bended up comedic arms and walk, bended up comedic arms and walk - fixed campy,
walk_clean, blink, idle_r4, talk_gesture_r4, wave_r4, react_laugh_r4, run_r4,
walk_clean_r4, bended up comedic arms and walk - fixed campy_r4,
bended up comedic arms and walk_r4, viseme_{A,E,I,O,U,MBP,FV,S}_procedural_jawonly,
viseme_sequence_procedural, viseme_{A,E,I,O,U,MBP,FV,S}_r5, smile_cheek_r5,
viseme_sequence_r5, talk_morphs_r5, idle_r5_capepush, talk_gesture_r5_capepush,
wave_r5_capepush, react_laugh_r5_capepush, run_r5_capepush, walk_clean_r5_capepush,
bended up comedic arms and walk - fixed campy_r5_capepush,
bended up comedic arms and walk_r5_capepush.
Round 6 added (12): brow_raise_r6, brow_frown_r6, brow_sad_r6,
expr_surprised_r6, expr_angry_r6, expr_sad_r6 (all derived idle_r4 segment;
only Jaw + weights channels differ from source segment),
lipsync_placeholder_r6, brow_viseme_talk_r6 (derived talk_gesture_r4 /
talk_morphs_r5; only Jaw + weights differ),
idle_r6_clothsim, walk_clean_r6_clothsim, run_r6_clothsim,
talk_gesture_r6_clothsim (derived *_r5_capepush; only cape-bone translation
channels + cape weights channel differ — body/arm/torso channels byte-identical
to source, so the walk-fix lane can apply its pose fix to walk_clean_r6_clothsim
body channels and keep the cape sim, or re-derive clothsim from fixed walk).
Walk pose defect (arms bent up/backwards, wrist bend, torso crumple) is visible
in proof walk segments and deliberately untouched here per coordinator order.

## Honest percentages (suggested, proof-backed)

Cape Tripo: rig 92 (unchanged), motion 95 (unchanged; walk pose fix pending
separate lane), cloth/cape 91→94 (attachment penetration 47–50% → 13–19% with
collision morph + PBD bake, free cape still ~0, collar attached in proof;
residual deep-drape penetration + collar sitting proud remain),
mouth/blinks 96→97 (brow raise/frown/sad + expression combos + SFX-timed
lip-sync placeholder added, mouth/visemes/blinks verified unregressed in
three.js; brow read limited by cowl, lip-sync is placeholder until Marq's
recorded voice, cavity rectangle at full A remains).
Next: apply walk-fix + re-derive walk clothsim, retime lip-sync to recorded
voice, channel pruning (file 20.2→23.5 MB), dense-morph fallback only if an
importer other than three.js rejects sparse targets.
