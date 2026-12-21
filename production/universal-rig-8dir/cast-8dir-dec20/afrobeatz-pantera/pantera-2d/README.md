# AfroBeatz + Pantera-2D 8-direction measured rig packs (owner Dec 20 20:32 CST)
Status: NOT APPROVED pending owner verdict. Parent lands batched; not landed here.

Method (same as Cape Jones/BROTHERMAN measured packs): whole-figure identity-locked
references (5 authored: front, 3Q-front-right, side-right, 3Q-back-right, back),
opposite 3 baked vertical-axis mirrors (re-eye-checked: dorsal fists, thumb top/inside,
no text to flip), chroma shaped alpha (border alpha 0, no square crops), canonical
similarity-only normalize (1000x1500, height 1400, baseline 1460), DWPose RTMW 133pt
landmarks (valid pivot = visibility>=0.3 and inside dilated silhouette), dual GP color
overlays skeleton + full linework/shadow separate + combined (palette:
cape-gp-color-standard-dec20/rig-swap-registry.json), 8-dir sheet + turntable mp4
(hard cuts held, no crossfade) + zoom joints + manifest.json (dial 0-7 pivots/swaps)
+ proof/gate.json per character. Reproduce: shared/build.py with cape-measure-dec20-venv.

## AfroBeatz (afrobeatz/)
Dial 0 front = APPROVED rig v7 render extracted unchanged (face v5 exact, nose visible);
generated turnaround front in source/ is identity reference only, not dial 0.
Gold katana chain diagonal present in EVERY direction (gate gold_px 4,539-7,009).
Chain-off authored front: directions/01-front-chain-off.png (approved v7 pieces);
chain-off for other dirs = chain layer removal at FLA piece stage (owed, in manifest).
Swaps: mouth rest/grin/shout/o, eyes, hands open/back/grab/fist/point, chain on/off.
Gate: border alpha 0, height dev max 0.07%, pose 8/8, landmarks 23/23 valid all dirs,
limb bone deviation 3.9-13.4% (width/foot foreshortening larger by view, in gate.json).
Honest defects: side dirs katana handle reads slightly detached at chest edge;
3Q-back katana tip peeks at silhouette edge; generated dirs' afro slightly larger
than v7 front afro at same canonical height; belt knot side swaps with mirror (authored).

## Pantera 2D (pantera-2d/)
2D IS 2D, 3D IS 3D: occasional fun 2D Pantera + attire rig only. 3D Pantera remains
show default (Gumball style); this pack never replaces/flattens 3D Pantera.
Identity from classic V6 3D proof sheet (source/): black panther mask, yellow eyes,
fangs, collar, bare muscular torso, red/black armbands+gloves, purple spotted tights,
knee pads, red-strap boots, tail. Attire swap slots in manifest (classic-purple default;
mask/armbands/gloves/tights/knee_pads/boots/tail swap on same pivots; crimson/bronze/
snow-leopard 2D versions owed per attire).
Gate: border alpha 0, height dev max 0.14%, pose 8/8, landmarks 23/23 valid except
side-right 22/23 (foot_smalltoe_L rejected, null pivot in manifest), purple_px
29,645-72,019 every direction, limb bone deviation 5.5-12.1%.
Honest defects: tights spots are soft black smudges (from 3D source), not crisp jaguar
rosettes; armbands read as elbow pads in back views; tail hidden in front view (behind
body, authored); mask expression fixed snarl (swap owed).
