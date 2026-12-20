# Kaggle GPU — exact browser delegation for parent (2026-12-20)

Generic subagent cannot operate the browser; NO Kaggle run was done in
this lane. Notebook is ready: `cape-jones-blender-gpu.ipynb` (6 cells,
JSON-validated). Parent delegates these exact steps to a browser agent:

1. Open kaggle.com, sign in with saved Google login **fmmg.mars@gmail.com**
   (account Mars FMMG / marsfmmg). If Kaggle rejects that login: STOP and
   report — do not try another account. GitHub sign-in alone gives no GPU.
2. **Quota check first**: notebook editor / kaggle.com/notebooks header
   shows GPU hours used/remaining this week (free ~30 GPU-h/week, T4 x2,
   12h session, 4 CPU / 29GB RAM / 20GB disk per standing notes — re-read
   live values, never quote old ones). If quota exhausted: stop, report
   reset timing shown in UI, do not run a lowered-quality substitute.
3. Create → New Notebook → import/upload `cape-jones-blender-gpu.ipynb`
   (or paste cells). Right panel: **Accelerator = GPU T4 x2** (not P100),
   **Internet = On**. Phone verification is required for GPU+internet —
   if prompted, stop and report to Mars (his action).
4. Optional but preferred: attach Dataset with sliced PNGs
   (`~/workspace/cape-jones-rig/sliced/*.png` in folder
   `cape-jones-sliced/`). Without it the notebook renders a labelled
   material/lighting test scene — report which one actually ran.
5. Run all cells. Cell 1 asserts a Tesla GPU; Cell 2 installs pinned
   Blender 5.2.3 from verified mirrors; Cell 4 renders Cycles 512
   samples / OIDN / AgX / 1920×1080 / 16-bit PNG, dual-light +
   volumetrics — settings must not be lowered in the notebook.
6. Evidence gate: download PNG + `.blend` from Output, verify file
   sizes, show the frame. A submission receipt is not a render.
7. Stop the session (Active Events → stop) so idle time does not burn
   weekly quota. Free only — no paid run without Mars's explicit
   approval for that specific run.
