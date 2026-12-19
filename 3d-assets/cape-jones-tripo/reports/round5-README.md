# Cape Jones Tripo — Round 5 (Dec 18, 2026, lane A)

Built on round-4 GLB (`cape-pantera-round4/cape-tripo/`, main d468adf0). Existing
material only, no paid generation, nothing pushed (coordinator lands).
**All 27 round-4 clips preserved identical** (animation JSON unchanged, original
binary chunk is a prefix of the new one; verified in build). New work is additive:
morph targets on the existing Body mesh, cape material/tangents, 19 new clips.

Output: `cape-jones-tripo-rigged-round5.glb` (20,208,756 B, sha256
`50eb63f87fa7d2fdf6e0b4e15347de04230388f15338cf8d46db5324be449778`, 46 animations).
Proof: `proof/cape-jones-round5-proof.mp4` (13.9 s, 560x640, 15 fps, labeled:
viseme sequence face, talk morphs, smile/cheek, runtime IK off/on on uneven
ground, cape-push back view), `proof/contact_sheet.png`.
Numbers: `reports/build_report.json`, `reports/metrics.json`,
`reports/runtime_foot_ik.json`. Viewer: `viewer/foot_ik_viewer.html` +
`viewer/runtime_foot_ik.js` (three.js CDN, load the GLB via file picker).

## 1) Lip/cheek morphs + visemes (was jaw-only)

10 morph targets authored as symmetric displacement fields on the existing Body
head vertices (mouth located from MouthCavity/Teeth geometry: centre
(0, 1.560, -0.185), half-width 33 mm), gated by front-facing normals + Head/Jaw
skin weights, stored sparse (POSITION+NORMAL deltas, ~4.6–11.1k verts moved each):
`viseme_A/E/I/O/U/MBP/FV/S`, `smile`, `cheek_raise`.
Landmark mouth width (neutral 61.3 mm): A 66.9, E 75.6, I 80.2, O 37.7, U 31.8,
MBP 57.3 (lip height 18.3→4.3 mm pressed), FV 65.2, S 71.5, smile 78.5 mm.
Max delta 5.5–16.7 mm. Eye-checked contact sheet: A wide open, E/I stretched
teeth, O/U narrowed+protruded, MBP pressed line, FV lower-lip tuck, S teeth-close,
smile corners up + cheek raise + blink squeeze — all readable, distinct shapes,
not jaw-only. Defects: mouth cavity reads as a dark rectangle at full A (existing
cavity mesh), O/U corners slightly squared, upper teeth a white bar.

Clips: `viseme_{A,E,I,O,U,MBP,FV,S}_r5` (0.9 s morph+jaw envelope on idle body;
jaw A13 E6 I4 O9 U5.5 MBP0 FV2.5 S3 deg), `smile_cheek_r5`,
`viseme_sequence_r5` (4 s loop, 0.45 s each + smile tail + blinks),
`talk_morphs_r5` (talk_gesture_r4 body/jaw/blinks + procedural syllable morph
stream scaled by jaw flap with MBP closures; timing is procedural, NOT audio
lip-sync). Round-4 jaw-only viseme clips preserved for comparison.
Coordinator check owed: sparse morph targets are glTF-legal and three.js loads
them, but Blender/Godot import was not verifiable on this VM (no Blender in
PATH; proof is a software painter render). If an importer rejects sparse
targets, `build_round5.py` can emit dense targets (file +~11 MB).

## 2) Cape double-sided + tangents

Cape primitive now uses cloned material `CJ_Cape` (from CJ_Tripo) with
`doubleSided: true` (Eyes keep single-sided CJ_Tripo — the material was shared).
Per-vertex TANGENT (vec4, Lengyel from existing UVs, Gram–Schmidt vs normal;
9 degenerate-UV verts fallback, max |t·n| 1e-6, handedness + on 4.4%).
Body mesh still has no tangents (out of lane scope).

## 3) Cape-body penetration: measured, pushed, honest remainder

Signed-distance approx (nearest body vertex normal), cape/body subsampled ×2.
Free cape (bind y<1.25) barely penetrates: 0.05–0.41% of verts >5 mm inside
across the 8 r4 clips. The shoulder attachment drape (bind y≥1.25) is 42–55%
>5 mm "inside" — that is the baked drape emerging through the upper back/traps,
not free-cloth clipping, and depths reach ~90 mm, so no bone offset eliminates
it without detaching the collar or a cloth re-sim.
Fix shipped as `*_r5_capepush` variants of all 8 r4 clips (originals intact):
cape bone translations pushed backward (+Z world) tapered by down-row
30/24/16/8/3/0/0/0 mm × across factor. Result: attachment penetration
idle 52.6→46.9%, talk 54.7→50.0%, wave 52.6→49.8%, laugh 52.9→50.4%,
run 42.1→39.2%, walk 50.0→47.5%, campy 48.3→44.5%, comedic 41.9→38.4%;
free-cape penetration → 0.0–0.22%. Back-view stills eye-checked: cape sits
fuller over shoulders, no visible gap/detachment. Still no cloth solver and no
collision guarantee — that remains the real fix for the attachment zone.

## 4) Runtime foot IK (proof + viewer)

`scripts/runtime_foot_ik.py` is the measured proof; `viewer/runtime_foot_ik.js`
is the same solver for three.js (hips share + analytic two-bone IK, stance
gate, foot orientation restored, call after mixer update). Terrain the clips
were never baked for: h(x,z)=0.055·sin(2.3z+0.6)+0.035x, toe target +16 mm.
Stance error before→after runtime IK: idle L 1.46→0.19 cm, R 2.28→0.40;
walk_clean L 2.53→0.87, R 3.00→0.77; run L 3.87→0.69, R 3.45→0.78;
comedic L 1.44→0.47, R 2.24→0.58. Stance penetration frames (err<−8 mm):
idle 240→0, walk 23→2, run 9→4, comedic 22→7 (residual = leg reach/caps at
terrain extremes). Flat-ground sanity walk 0.94→0.35 cm. Swing clearance
preserved. JS viewer was NOT browser-tested (no live browser in this lane);
the Python proof runs the identical algorithm per frame and is what's measured.

## Honest percentages (suggested, proof-backed)

Cape Tripo: rig 92 (unchanged), motion 94→95 (runtime IK proven on uneven
ground + viewer code; residual penetration frames, JS untested in browser),
cloth/cape 89→91 (double-sided, tangents, penetration measured+pushed;
attachment drape still inside torso, no cloth sim), mouth/blinks 92→96
(real lip/cheek morph shapes for all 8 visemes + smile/cheek; cavity rectangle
at full A, squared O/U corners, no brow morphs, talk timing procedural).
Next: verify sparse morphs in Blender/Godot (dense fallback ready), cloth
re-sim with body collision for attachment zone, audio-driven lip-sync timing,
brow/eye morphs, channel pruning (file 13.9→20.2 MB).
