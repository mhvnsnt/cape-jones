# Round 5 lane B — Pantera swap composite: Jones 2D reaction + audio + feet smudge (Dec 18, 2026)

## Deliverable
- `pantera-swap-scene-round5.mp4` — 1280x720, 24fps, 240 frames, 10.0s, h264 + AAC audio
  (sha256 95067e515ee933ca8c2567686be53910e7314a6f91a7ce4b4c7c9a3c12487c2b)
- `contact-sheet.png` — 8 scene picks + Jones reaction strip (f71/73/76/80, f191/193/197)
- `build.py` — regenerates everything (`python3 build.py`, ~6 min on this VM)
- `work/checks.json`, `work/plate_purple.png`, `work/plate_nojones.png`,
  `work/feet_smudge_before_after.png`, `work/jones_cutout_check.png`, `work/round5_wave.png`
No GitHub push (coordinator lands). No paid generation. Round 4 untouched.
Scene/timeline/Pantera render unchanged from round 4 (composite 90); this lane
only adds the three round-4 defects below.

## 1. Jones 2D body/cape reaction (existing art only, no redraw)
- Jones segmented from the existing plate art into body + cape layers
  (37,856 px layer, 6,730 px cape; colour core + gated dark cape + ink outline,
  eye-checked on checker in `work/jones_cutout_check.png`). Plate behind him
  inpainted (push-pull + mirrored lot texture) with a static grounded shadow,
  so the figure can move without leaving a ghost.
- Per frame, transforms of that art only: body lean/recoil rotating about the
  feet (lean range -3.8° recoil-away to +4.0° toward Pantera), recoil impulse
  + spring-back + crouch/hop dip at every swap (bigger at the punchline),
  cape per-row sway/flare lagging the recoil (-6.1..+10.6 px at the hem),
  idle breathing bob + cape sway, plus round-4 head tilt/blink/mouth on top.
- No Jones 2D rig frames exist in local assets (searched cape-jones* dirs);
  this is the plate-art transform route, labelled as such.

## 2. Audio (existing SFX only, no voice, nothing synthesized)
- No standalone wav/mp3 SFX exist locally. Source used:
  `CJEP01_PURPLE_LOT_cut_v2_tight_sfx.mp4` — the Ep1 cut whose docs record
  "generated SFX kept, generated voice removed". Spectrogram/waveform checked
  (`work/ep01_sfx_spectro.png`): lot ambience + clicks/footsteps/swell, no
  speech formants. Slices only, re-timed:
  ambience bed looped (0.15-3.95s, crossfaded), existing footsteps under the
  strut-in (9.55-10.95s slice), existing click/pop transients at each swap
  (3.0/4.0/5.0/6.0/7.0/8.0s), existing swell under the punchline bubble.
- Mix: peak -1.72 dB, RMS -30.94 dB (quiet ambience, pops read). Dialogue
  stays bubbles; owner's recorded voice can replace/overlay later.

## 3. Feet smudge clean
- Extra plate pass in the Pantera feet/streak zone: pixels that are both
  low temporal-mode-count (<20/48, figure-ghost remnants) and dark vs local
  lot get inpainted + mirrored ink texture: 4,220 px. Dark speckle/streak
  largely gone (see `work/feet_smudge_before_after.png`, left r4 / right r5).
- First attempt inpainted the whole low-count silhouette (20,907 px) and left
  a smooth ghost blob — eye-checked, rejected, replaced with the targeted pass.

## Measured checks
- ffprobe: h264 1280x720 24fps 240 frames + AAC, 10.000s.
- Motion: mean abs frame diff 2.409 (r4: 1.732, Jones body now moves);
  weakest segment 1.181. No static segment.
- Eye-checked contact sheet + Jones strip + plate before/after + cutout.

## Honest defects / remaining gaps
1. Jones reaction is whole-figure lean/recoil + cape warp of the plate pose —
   arms/legs stay in the plate pose (no rig frames exist). Lean reads at crop
   and in motion, subtle at full-frame still size.
2. Faint diffuse streak remains in the plate behind Pantera (mostly covered
   by the figure + contact shadow in the video); removing it fully needs a
   clean lot plate without the figure ever in frame.
3. Small dark background remnants ride the Jones cutout edges (left shoulder,
   feet speckles) — dark-on-dark, not visible in the composite picks.
4. Audio ambience is quiet (-31 dB RMS) and pops are repurposed Ep1 clicks,
   not purpose-made swap sounds; no voice by design.
5. Round-4 Pantera defects carry over (intro_b three-quarter turn, dark
   attires near-black in shadow, vertex-colour texture softness).
