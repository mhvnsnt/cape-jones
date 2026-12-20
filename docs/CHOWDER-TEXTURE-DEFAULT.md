# CHOWDER TEXTURE DEFAULT (owner Dec 20, 2026 15:40 CST)
Velvet and Roxie Chowder patterns are PERFECT as-is. Sable fixed to
cold-open pale snow-leopard rosettes. This method is the DEFAULT for
all dancers/outfits/textures/colours: pattern features in RIG UNITS x
SPEC scale (never absolute canvas pixels), screen-space Unmoving Plaid
masked to outfit only, clean plate underneath so shadows/linework stay
over the print, body moves through the pattern, scenes pass
scale=scene_scale, supersample below 0.65, seed 19.
Default pixel sizing: Velvet cheetah step30 rx3.5-7 ry2.5-5; Roxie tiger
period34 width9; Sable snow-leopard rosette step40 ring4.4-6.4
dot0.9-1.6, mark rgb158,144,148 alpha0.66.
Never bigger, smaller, or different, and never randomize/recolor
identity pattern/colour, unless owner orders it. Pattern/texture/colour
replacements keep this sizing method by default.
Rig source: production/cold-open-pensive-window/rigs-golden/{velvet,roxie,sable}/rig.py
Proof: production/cold-open-pensive-window/scene-sable-chowder-default/

## Masking law (owner Dec20 15:56 CST)
Pattern/masking behind/within clothing only, never covering rig/body parts. Visible-surface owner map in z-order: mask = outfit fill is topmost visible surface, minus dilated ink linework; detail pixels excluded; scene print applied per character before another character covers her. Union-of-torso mask with post-composite stamp is banned (spots arms/hands/hair over outfit).

## Zoom + slow proof gate (owner Dec 20 15:57 CST)
To prove Chowder movement, zoom in (>=2x screen-fixed outfit crop) and slow the proof to <=1/4 speed. Proof-only inspection: finished scenes keep normal speed/framing and default pixel sizing. Never judge movement from a small full-frame normal-speed clip alone.
