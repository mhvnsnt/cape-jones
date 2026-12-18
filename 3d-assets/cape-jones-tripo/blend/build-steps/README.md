# Build-step Blender files

Each file is the scene after one pipeline step (see ../../README.md for the order).
- step1: Tripo mesh split and fitted to the skeleton
- step1b: first skin weights
- step2: face rig (jaw, mouth cavity, blink shapes)
- step3: mocap clips retargeted
- step3b: skin weights v2 (reskin2)
- step4 / step4b: earlier cloth passes (kept for history)
- step4c: cloth baked with body collision (input to export)
The final scene is ../cape-jones-tripo-rigged.blend (step5).
- step3c_r: shoulder rhythm (collarbone lift) added to the clips
- step3c: shoulder helper bones, weights and keys
- step4d: cloth re-baked on the step3c skin (input to export, replaces step4c)
