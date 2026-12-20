# In-Engine Rendering Preset — Cape Jones (2026-12-20)

Mars quality rule: optimized highest-quality routes only. Never a
fast-shortcut, never lower lighting / VFX / occlusion / ambient / rig
quality, never drop gates. If a machine cannot run the preset, the job
moves (Kaggle GPU / capable machine) — the preset does not shrink.
Drafts are labelled drafts and never shipped as finals.

## Gates that must never be lowered (all engines)
1. **Lighting**: dual-light rig named in shot spec — warm gold key front
   (255,180,80 family) + cool cyan back/rim as tertiary source with god
   rays; soft fill; ground bounce. Single-light rim hue follows key
   within ±20°. Named-power rim override is per-shot only, recorded.
2. **Ambient**: world/ambient fill always on (deep blue-violet), never
   zeroed for speed. Ambient occlusion always on at full quality.
3. **Occlusion/shadows**: soft shadows, full shadow map/ray quality,
   contact hardening where available. No shadow-off renders.
4. **VFX**: volumetrics/god rays, bloom, motion blur (0.5 shutter),
   depth of field, particles/Niagara at full count. No VFX-off finals.
5. **Rig**: full deformation quality, no decimated proxy rigs in final
   render, no baked-down joint counts; anatomy/arm-snap rules checked
   on the actual rendered frames (evidence gate: frames in hand).
6. **Output**: 1920×1080 minimum at 100% resolution scale, 16-bit PNG
   master (EXR for Unreal MRQ), AgX (Blender) / filmic tone mapping,
   no upscaled or %-scaled finals.

## Per engine
### Blender Cycles (finals, Kaggle GPU or capable machine)
512 samples, OIDN denoise, adaptive threshold 0.01, bounces 12/8/8/12/4,
caustics on, fast-GI OFF, AO bounces 8, OptiX/CUDA GPU when present.
Script: `blender_full_quality_preset.py --engine CYCLES`.

### Blender Eevee Next (fast finals / previz that still ships clean)
TAA render 128, shadows on (ray 4 / step 16), volumetric shadows on,
volumetric samples 128 tile 2, SSR + refraction, GTAO, soft shadows,
bloom. Script: `blender_full_quality_preset.py --engine EEVEE`.
Eevee is a different renderer, not a lowered Cycles — same lighting
rig, same gates; if a shot needs path-traced GI/caustics, it goes to
Cycles/Kaggle instead of accepting less.

### Unreal Engine 5 (capable machine only — see unreal/ script)
Scalability Cinematic; Lumen GI + reflections (Epic), Nanite on,
Virtual Shadow Maps, hardware RT where supported, TSR Epic at 100%
screen percentage, volumetrics on, Niagara full, GTAO Epic, bloom,
motion blur, DOF. Movie Render Queue: spatial 8 / temporal 8+ AA,
16-bit EXR/PNG. Blocked on this VM (7.8GB RAM, no GPU, 37GB free vs
32GB RAM / RTX 2080-class 8GB VRAM / ~130GB needed) — never fake it.

### GDevelop 5 (2D scene/game route)
1920×1080, linear scale mode, smoothed sprites at original resolution
(no recompression/downscale of Cape Jones pieces), lighting layer with
ambient light on, layer effects (bloom/blur) at full strength, 60 FPS
cap with no frame-skip quality trade. Project: `gdevelop/cape-jones-project/`.

### Kaggle GPU (compute route, not an engine)
T4 x2, quota checked live in editor before every job (~30 GPU-h/week
free), 12h session cap, stop session when done. Runs the exact Blender
preset above — GPU changes speed, never settings.
Notebook: `kaggle/cape-jones-blender-gpu.ipynb`.
