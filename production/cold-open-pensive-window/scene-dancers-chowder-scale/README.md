# Dancers Chowder pattern SCALE fix (Dec 20, 2026)
Owner Dec 20 15:13 CST: pattern must be "just like how when we made the
cold open, the same scale the pattern... now you got the pattern showing
up too big not like the scale on their outfits... get this right so we
can do it correct for whatever texture or whatever pattern whatever
color or whatever outfit they're doing and have it at the correct scale
and looking correct" (moving Chowder pattern, shadows/linework kept).

## Measured cold-open scale (not guessed)
Baked print measured in the cold-open outfit torso pieces (piece/rig
units): Velvet cheetah spot median ~12px wide x ~12px, Roxie tiger
stripe ~10px thick, Sable snow-leopard spot ~8-9px wide. The Dec 20
14:46 moving-pattern lane used ABSOLUTE canvas pixels (spots rx8-17 =
16-34px wide, step 62, tiger period 68 width 21): ~2.5x too big at rig
scale, and worse relative to the outfit in small-in-frame shots because
pattern size did not follow character scale.

## Fix, in every dancer rig (attached to model, default on)
Pattern feature size is now in RIG UNITS x SPEC['scale'] (_CHOWDER_SCALE
in rig.py): cheetah step 30, rx 3.5-7, ry 2.5-5; snow-leopard step 27,
rx 3-6, ry 2-4.5; tiger period 34, width 9. Same rule for any
texture/pattern/colour/outfit: define features in rig units, multiply
by character scale, lay screen-space masked to outfit, shaded by clean
plate so shadows/linework stay over it. chowder_pattern(canvas, kind,
scale=scene_scale) for scenes compositing a sub-canvas; supersampled
below scale 0.65 so coverage does not inflate. Identity pattern/colour
unchanged: Velvet yellow cheetah, Roxie orange tiger, Sable white
snow-leopard, seed 19. Never randomize/recolor/rescale unless owner
orders it.

## Gate (proof/gate.json) PASS
Spot median width 11px at rig scale (Velvet/Sable, was 16-34), 5px at
scene scale; tiger band 7px at rig scale (period 26.5), coverage
0.078-0.096 spots / 0.235-0.264 tiger; pattern layer byte-identical
(screen-fixed) while outfit travels 171-202px; outside-outfit 0px.
Proof: dancers-chowder-scale-dance.mp4, compare-old-big-vs-coldopen-
scale.jpg, zoom-outfits-coldopen-scale.jpg.
Status: NOT APPROVED pending owner verdict.
