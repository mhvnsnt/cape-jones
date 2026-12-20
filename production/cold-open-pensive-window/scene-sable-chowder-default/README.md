# Sable Chowder pattern fix + DEFAULT pixel sizing (Dec 20, 2026)
Owner Dec 20 15:40 CST: Velvet and Roxie patterns perfect; Sable pattern
not matching her cold-open outfit scale/pattern, fix hers; save this way
of doing Chowder texture as the DEFAULT pixel sizing for all three unless
owner says bigger, smaller, or different. Pattern/texture/colour may be
replaced sometimes, sizing method stays default.

## Measured cold-open Sable print
Baked marks in upper/lower torso pieces: tiny ~3px dots (rosette
clusters), rgb ~141,129,130 pale mauve-grey, core coverage 0.07-0.15.
Old lane drew solid grey ellipses (11px median, rgb 102,108,116, alpha
0.88): too big, too dark, wrong shape.

## Fix, Sable only (Velvet/Roxie untouched, perfect)
Snow-leopard = pale ROSETTE clusters: ring of 5-7 tiny dots (dot
0.9-1.6 rig units) around a pale centre, ring radius 4.4-6.4 rig units,
step 40 rig units, mark rgb 158,144,148 alpha 0.66, seed 19. Screen-space
Unmoving Plaid masked to outfit only, shaded by clean plate so shadows
and linework stay over print; body moves through pattern.

## DEFAULT pixel sizing (all dancers, locked)
Pattern features defined in RIG UNITS x SPEC scale, never absolute
canvas pixels; scenes pass scale=scene_scale; supersample below 0.65.
Velvet cheetah step30 rx3.5-7 ry2.5-5 (perfect, unchanged). Roxie tiger
period34 width9 (perfect, unchanged). Sable snow-leopard rosette above.
Never bigger/smaller/different, never randomize/recolor identity,
unless owner orders it.

## Gate PASS (gate.json)
Dot median width 3px at rig scale (baked 3px), 2px scene scale; pattern
byte-identical screen-fixed while outfit travels 202px; outside-outfit
0px; pattern on outfit 537-541px.
Status: Sable fix NOT APPROVED pending owner verdict; Velvet/Roxie
pattern APPROVED perfect by owner Dec 20 15:40 CST.
