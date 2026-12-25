# QUALITY FREEZE — Cape Jones rig (Dec 22)

Owner: quality regressing around pieces. Freeze effective immediately.

## Cause (audited, measured)
1. **No true hires source exists.** Placement-true front head is native
   **450×222** (`pieces-front/head.png`, exact pixel match inside the
   644×1416 front figure at offset 97,7). Eye whites are ~90×12px native.
   Anything larger is interpolation, never new detail.
2. **Fake-hires chain softened everything.** `base-head-clean-nopupils-hires.png`
   (1800×888) = 4× LANCZOS upscale of the 450px head + GaussianBlur(2) eye
   mask + outline threshold restore. Proofs then composited pieces upscaled
   to 1800, cropped 720×728, downscaled to 540×546 — three resamples deep.
   Measured face-crop sharpness: native Laplacian var **1324.9** / gradient
   **631.1** vs fake-hires **191.8 / 102.5**. That is the regression around
   the pieces: purple/tan/outline all blurred, only eye whites looked clean.
3. **NEAREST magnification** in verdict rendering (3×) made source pixels
   blocks — the pixely stage. 7 scripts still contain NEAREST.
4. **Parallel lanes overwrote the same proof/base filenames** with different
   methods (flat fill → sampled inpaint → minimal pupil → hires blur) within
   minutes; no single master, no hash gate, so quality oscillated per lane.
5. JPEG verdict sheets (11) and GIFs exist as presentation copies — never
   sources. PNG proofs must never be re-encoded as inputs.

## Frozen masters (read-only, hash in assets/master/master-manifest.json)
- `assets/master/MASTER-head-front-nopupils-native.png` 450×222, sha256
  a4bd5d4e… (57px interior-only pupil removal; outline/gradient untouched)
- `assets/master/MASTER-figure-front-nopupils-native.png` 644×1416
- `assets/master/MASTER-head-front-nopupils-2x-frozen.png` 900×444, sha256
  7eb8f41f… derived ONCE from native (2× LANCZOS + owner-approved AA
  eye-white treatment + outline restore), frozen. This is the proof base.
- DEPRECATED, do not use: `assets/banks/base-head-clean-nopupils-hires.png`

## Freeze rules (all lanes, all characters)
1. Render only from frozen master + native pieces. No lane re-derives a base.
2. Pieces resampled **once** to master scale; cards/sheets crop exact master
   pixels — zero final resample. Never upscale-then-downscale.
3. No NEAREST magnification for presentation (pixel-audit zooms only, labelled).
4. No JPEG/GIF as source or proof-of-quality. PNG only.
5. Proofs are outputs only — never inputs to another render.
6. Master files read-only; change requires new versioned filename + hash +
   owner verdict. No overwriting a proof filename with a different method;
   suffix the method/version.
7. Placement/scale from placement.json records; diff-gate before showing.

## Regenerated under freeze
- `verdict/mouths-targeted-14-master.png` (current targeted list after owner
  removals of 54/88) via `render_master_proofs.py`
- `proof/quality-freeze-eye-compare.png`, `proof/quality-freeze-metrics.json`

## Metrics (Laplacian var / gradient energy, higher = sharper)
| sheet | size | lap | grad |
|---|---|---|---|
| targeted-14 master (new) | 1460×1612 | **550.2** | **319.3** |
| targeted-16 fake-hires chain (old) | 2176×2360 | 287.1 | 188.9 |
| bank-v8 eyes (owner-approved) | 2224×1475 | 517.3 | 311.1 |

New sheet exceeds approved-proof sharpness at smaller size; old chain was
~half. Honest ceiling: native 450px head limits true detail — real hires
requires regenerating the head art at higher resolution identity-locked,
not upscaling.
